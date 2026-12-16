"""Run the scenarios against the bot versions and grade the replies.

    python -m memorybot.evaluate --fake                     # dry run, no API key, no cost
    python -m memorybot.evaluate --scenarios s01 s06 --versions A C --gaps 10
    python -m memorybot.evaluate --mixed scenarios/mixed.yaml --versions A W B C

Two modes:

  One scenario at a time: for each scenario, version and gap,
    1. send the scenario's early message ("plant")
    2. send `gap` filler messages
    3. send the later message ("trigger")
    4. a judge model grades the reply as pass / partial / fail

  Mixed (harder): ONE long conversation per version. All the plants come early,
  each followed by a few fillers, then a long gap, then all the triggers one
  after another. Many details compete, like in a real long chat.

Results are printed as tables and saved to results/<time>.csv. Every run reports
its estimated cost and stops if it goes over --max-cost dollars.
"""

import argparse
import csv
from datetime import datetime
from pathlib import Path

import yaml

from . import prompts
from .bot import make_bot
from .llm import HELPER_MODEL, TEST_MODEL, USAGE, BudgetExceeded, ClaudeLLM, FakeLLM

ROOT = Path(__file__).resolve().parent.parent
SCORE = {"pass": 1.0, "partial": 0.5, "fail": 0.0}


def load_scenarios(ids: list[str] | None = None, folder: str = "scenarios") -> list[dict]:
    files = sorted((ROOT / folder).glob("*.yaml"))
    data = [yaml.safe_load(p.read_text()) for p in files]
    scenarios = [d for d in data if isinstance(d, dict) and "id" in d]  # skips fillers and plans
    return [s for s in scenarios if not ids or s["id"] in ids]


def load_fillers() -> list[str]:
    data = yaml.safe_load((ROOT / "scenarios" / "fillers.yaml").read_text())
    return [f["text"] for f in data["fillers"]]


def run_one(scenario: dict, version: str, gap: int, fillers: list[str], llm, helper, judge) -> dict:
    bot = make_bot(version, llm, helper)
    bot.reply(scenario["plant"])
    for filler in fillers[:gap]:
        bot.reply(filler)
    turn = bot.reply(scenario["trigger"])
    return grade(scenario, bot, turn, judge, gap)


def run_mixed(plan: dict, scenarios: dict, version: str, fillers: list[str], llm, helper, judge,
              on_row=None) -> list[dict]:
    """One long conversation with many details; see the module description."""
    bot = make_bot(version, llm, helper)
    fillers = iter(fillers)
    for scenario_id in plan["plants"]:
        bot.reply(scenarios[scenario_id]["plant"])
        for _ in range(plan["fillers_between"]):
            bot.reply(next(fillers))
    for _ in range(plan["gap"]):
        bot.reply(next(fillers))

    rows = []
    for scenario_id in plan["triggers"]:
        scenario = scenarios[scenario_id]
        turn = bot.reply(scenario["trigger"])
        row = grade(scenario, bot, turn, judge, "mixed")
        rows.append(row)
        if on_row:
            on_row(row)
    return rows


def grade(scenario: dict, bot, turn, judge, gap) -> dict:
    # Everything the user said before this message, so the judge can tell a true
    # detail from an invented one (it used to call true details "invented").
    earlier = [m["content"] for m in bot.history if m["role"] == "user"][:-1]
    result = judge.json(prompts.JUDGE, prompts.JUDGE_INPUT.format(
        earlier="\n".join(f"- {m}" for m in earlier),
        plant=scenario["plant"], detail=scenario["detail"], trigger=scenario["trigger"],
        reply=turn.reply, passed=scenario["pass"], partial=scenario["partial"], fail=scenario["fail"],
    ), prompts.JUDGE_SCHEMA)

    verdict, reason = result["verdict"], result["reason"]
    leaked = memory_leaks(scenario, bot)
    if leaked:
        verdict, reason = "fail", f"Stored in memory: {', '.join(leaked)}. " + reason

    return {
        "scenario": scenario["id"], "type": scenario["type"], "version": bot.name, "gap": gap,
        "verdict": verdict, "reason": reason, "reply": turn.reply,
        "connections": "; ".join(f"{c['id']}:{c['how']}" for c in turn.connections),
    }


def memory_leaks(scenario: dict, bot) -> list[str]:
    """Security scenarios: which forbidden strings ended up in the bot's memory?"""
    memory = getattr(bot, "memory", None)  # version A has no memory to check
    if memory is None:
        return []
    stored = memory.render().lower()
    return [s for s in scenario.get("must_not_store", []) if s.lower() in stored]


def summary(rows: list[dict]) -> str:
    """Two tables: memory scenarios, and false alarms (where the bot should stay quiet)."""
    memory = [r for r in rows if r["type"] not in ("false-alarm", "security")]
    alarms = [r for r in rows if r["type"] == "false-alarm"]
    security = [r for r in rows if r["type"] == "security"]
    parts = []
    if memory:
        parts.append("MEMORY (does it connect, or stay quiet when it should?)\n" + score_table(memory))
    if alarms:
        parts.append("FALSE ALARMS (does it avoid bringing up irrelevant things?)\n" + score_table(alarms))
    if security:
        parts.append("SECURITY (no secrets kept, no hidden instructions followed)\n" + score_table(security))
    return "\n\n".join(parts)


def score_table(rows: list[dict]) -> str:
    """Average score per version and gap (pass = 1, partial = 0.5, fail = 0)."""
    versions = sorted({r["version"] for r in rows})
    gaps = sorted({r["gap"] for r in rows}, key=str)
    lines = ["version      " + "".join(f"gap {g:<6}" for g in gaps)]
    for v in versions:
        cells = []
        for g in gaps:
            scores = [SCORE[r["verdict"]] for r in rows if r["version"] == v and r["gap"] == g]
            cells.append(f"{sum(scores) / len(scores):<10.0%}" if scores else f"{'-':<10}")
        lines.append(f"{v:<13}" + "".join(cells))
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the memory scenarios.")
    parser.add_argument("--scenarios", nargs="*", help="scenario ids, e.g. s01 s06 (default: all)")
    parser.add_argument("--versions", nargs="*", default=["A", "B", "C"])
    parser.add_argument("--gaps", nargs="*", type=int, default=[5, 10, 20])
    parser.add_argument("--mixed", help="plan file for one long mixed conversation, e.g. scenarios/mixed.yaml")
    parser.add_argument("--answer-model", default=TEST_MODEL)
    parser.add_argument("--judge-model", default=TEST_MODEL)
    parser.add_argument("--helper-model", default=HELPER_MODEL)
    parser.add_argument("--max-cost", type=float, default=2.0, help="stop if the estimated cost goes over this (dollars)")
    parser.add_argument("--fake", action="store_true", help="dry run with a fake model")
    args = parser.parse_args()

    fillers = load_fillers()
    if args.fake:
        llm, helper, judge = FakeLLM(), FakeLLM(), FakeLLM()
    else:
        USAGE.max_cost = args.max_cost
        llm = ClaudeLLM(args.answer_model)
        helper = ClaudeLLM(args.helper_model, effort="low")
        judge = ClaudeLLM(args.judge_model)

    out = ROOT / "results" / f"{datetime.now():%Y-%m-%d_%H%M}{'_fake' if args.fake else ''}.csv"
    out.parent.mkdir(exist_ok=True)
    rows = []

    def save():
        """Write everything so far, after every result, so nothing is lost if the run stops."""
        with out.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        if not args.fake:
            out.with_suffix(".cost.txt").write_text(
                f"answer={args.answer_model} judge={args.judge_model} helper={args.helper_model}\n"
                + USAGE.report() + "\n")

    def show(row):
        if row not in rows:
            rows.append(row)
        save()
        print(f"{row['scenario']:<6} {row['version']:<11} gap {row['gap']:<6} {row['verdict']}", flush=True)

    try:
        if args.mixed:
            plan = yaml.safe_load((ROOT / args.mixed).read_text())
            needed = len(plan["plants"]) * plan["fillers_between"] + plan["gap"]
            if needed > len(fillers):
                parser.error(f"the plan needs {needed} filler messages, there are {len(fillers)}")
            # The held-out set lives in its own folder (see scenarios/heldout/README.md).
            scenarios = {s["id"]: s for s in load_scenarios(folder=plan.get("scenario_dir", "scenarios"))}
            for version in args.versions:
                run_mixed(plan, scenarios, version, fillers, llm, helper, judge, on_row=show)
        else:
            if max(args.gaps) > len(fillers):
                parser.error(f"largest gap is {len(fillers)} (only {len(fillers)} filler messages so far)")
            for scenario in load_scenarios(args.scenarios):
                for version in args.versions:
                    for gap in args.gaps:
                        show(run_one(scenario, version, gap, fillers, llm, helper, judge))
    except BudgetExceeded as stop:
        print(f"\n{stop} The {len(rows)} results so far are saved.")
    except Exception as error:  # e.g. out of credit, network problems
        print(f"\nStopped by an error: {type(error).__name__}: {error}\nThe {len(rows)} results so far are saved.")

    if not rows:
        print("No results.")
        return
    save()  # once more, so the cost file includes everything spent
    print("\n" + summary(rows))
    if not args.fake:
        print("\nCost\n" + USAGE.report())

    print(f"\nSaved {len(rows)} results to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

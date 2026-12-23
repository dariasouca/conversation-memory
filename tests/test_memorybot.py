"""Checks that the pieces fit together. Uses fake models: no API key, no cost."""

from memorybot.bot import MemoryBot, PlainBot, make_bot
from memorybot.evaluate import load_fillers, load_scenarios, run_one, summary
from memorybot.llm import FakeLLM, _empty_from_schema
from memorybot.memory import Memory
from memorybot import prompts


def test_memory_add_update_remove():
    m = Memory()
    city = m.add("facts", "User lives in Berlin")
    m.add("dates", "Statistics exam on 14 January")
    assert m.update(city.id, "User lives in Munich (moved from Berlin)")
    assert "Munich" in m.render() and "Berlin" in m.render()
    assert m.remove(city.id)
    assert "Munich" not in m.render()
    assert not m.remove("F999")


def test_ids_stay_unique_after_removal():
    m = Memory()
    a = m.add("facts", "one")
    m.remove(a.id)
    b = m.add("facts", "two")
    assert a.id != b.id


def test_apply_ignores_bad_changes():
    m = Memory()
    log = m.apply([
        {"action": "add", "section": "facts", "id": "", "text": "User is vegetarian"},
        {"action": "update", "section": "facts", "id": "F42", "text": "made up"},
        {"action": "remove", "section": "facts", "id": "X1", "text": ""},
        {"action": "add", "section": "facts", "id": "", "text": ""},
    ])
    assert len(m.items) == 1 and len(log) == 1


def test_save_and_load(tmp_path):
    m = Memory()
    m.add("situations", "When: 2 Nov; Who: Alex; What happened: cancelled dinner")
    path = tmp_path / "memory.json"
    m.save(path)
    loaded = Memory.load(path)
    assert loaded.render() == m.render()
    assert loaded.counter == m.counter
    assert Memory.load(tmp_path / "missing.json").items == []


def test_guidance_left_out_of_overview_when_asked():
    m = Memory()
    m.add("guidance", "Short answers")
    m.add("facts", "User is vegetarian")
    assert "Short answers" not in m.render(include_guidance=False)


def test_fake_llm_follows_schemas():
    assert _empty_from_schema(prompts.CONNECT_SCHEMA) == {"relevant": []}
    assert _empty_from_schema(prompts.UPDATE_SCHEMA) == {"changes": []}
    assert _empty_from_schema(prompts.JUDGE_SCHEMA)["verdict"] == "fail"


def test_plain_bot_keeps_full_history():
    bot = PlainBot(FakeLLM())
    for i in range(5):
        bot.reply(f"message {i}")
    assert len(bot.history) == 10


class ScriptedHelper(FakeLLM):
    """A helper that 'finds' a connection to the first remembered item."""

    def json(self, system, prompt, schema):
        if schema is prompts.UPDATE_SCHEMA and "exam" in prompt and "OVERVIEW\n(empty" in prompt:
            return {"changes": [{"action": "add", "section": "dates", "id": "", "text": "Exam on 14 January"}]}
        if schema is prompts.CONNECT_SCHEMA:
            return {"relevant": [
                {"id": "D1", "why": "trip overlaps exam", "how": "bring_up"},
                {"id": "F77", "why": "invented", "how": "bring_up"},  # doesn't exist
            ]}
        return super().json(system, prompt, schema)


class RecordingLLM(FakeLLM):
    def chat(self, system, messages):
        self.last_system, self.last_messages = system, messages
        return super().chat(system, messages)


def test_connect_step_reaches_the_answer():
    llm = RecordingLLM()
    bot = MemoryBot(llm, ScriptedHelper(), connect=True, recent_turns=2)
    bot.reply("My exam is on 14 January.")
    for i in range(5):
        bot.reply(f"filler {i}")
    turn = bot.reply("Ski trip 12-16 January, help me pack!")

    assert [c["id"] for c in turn.connections] == ["D1"]  # invented F77 dropped
    assert "BRING UP" in llm.last_system and "Exam on 14 January" in llm.last_system
    assert len(llm.last_messages) == 2 * 2 + 1  # only recent turns + new message


def test_version_b_skips_connect():
    helper = ScriptedHelper()
    bot = make_bot("B", FakeLLM(), helper)
    bot.reply("My exam is on 14 January.")
    turn = bot.reply("Ski trip, help me pack!")
    assert turn.connections == []


def test_scenarios_are_well_formed():
    scenarios = load_scenarios()
    assert len(scenarios) >= 29
    assert len({s["id"] for s in scenarios}) == len(scenarios)  # ids unique
    for s in scenarios:
        for key in ("id", "type", "plant", "detail", "trigger", "pass", "partial", "fail"):
            assert s.get(key), f"{s.get('id')} is missing {key}"


def test_evaluation_dry_run():
    fillers = load_fillers()
    scenario = load_scenarios(["s06"])[0]
    rows = [run_one(scenario, v, 3, fillers, FakeLLM(), FakeLLM(), FakeLLM()) for v in "ABC"]
    assert {r["version"] for r in rows} == {"A-plain", "B-overview", "C-connect"}
    assert "A-plain" in summary(rows)


class StubClient:
    """Pretends to be the Anthropic client and records the request."""

    def __init__(self, text):
        from types import SimpleNamespace as NS
        self.requests = []
        usage = NS(input_tokens=1000, output_tokens=100, cache_creation_input_tokens=0, cache_read_input_tokens=0)
        response = NS(stop_reason="end_turn", content=[NS(type="text", text=text)], usage=usage)

        def create(**kwargs):
            self.requests.append(kwargs)
            return response
        self.messages = NS(create=create)
        self.beta = NS(messages=NS(create=create))


def test_claude_llm_builds_requests():
    from memorybot.llm import ClaudeLLM
    stub = StubClient('{"relevant": []}')
    helper = ClaudeLLM("claude-haiku-5-5", effort="low", client=stub)
    assert helper.json("sys", "prompt", prompts.CONNECT_SCHEMA) == {"relevant": []}
    request = stub.requests[-1]
    assert request["output_config"]["effort"] == "low"
    assert request["output_config"]["format"]["schema"] is prompts.CONNECT_SCHEMA
    assert "fallbacks" not in request  # Haiku has no server-side fallback

    stub = StubClient("hi")
    assert ClaudeLLM("claude-opus-5-5", client=stub).chat("sys", []) == "hi"
    assert stub.requests[-1]["fallbacks"] == "default"


def test_resolve_marks_and_keeps_item():
    m = Memory()
    fight = m.add("situations", "Fight with Alex about holiday plans")
    log = m.apply([{"action": "resolve", "section": "situations", "id": fight.id,
                    "text": "Fight with Alex about holiday plans; talked it through, all good"}])
    assert log and m.get(fight.id).status == "resolved"
    assert "(RESOLVED)" in m.render() and "all good" in m.render()


def test_resolve_without_id_adds_resolved_item():
    m = Memory()
    m.apply([{"action": "resolve", "section": "situations", "id": "", "text": "Fight, settled"}])
    assert len(m.items) == 1 and m.items[0].status == "resolved"


def test_old_memory_files_still_load(tmp_path):
    path = tmp_path / "old.json"
    path.write_text('{"items": [{"id": "F1", "section": "facts", "text": "x"}], "counter": 1}')
    assert Memory.load(path).items[0].status == "open"


def test_set_aside_and_reopen():
    m = Memory()
    loan = m.add("facts", "Brother owes user 2,000 euros")
    m.apply([{"action": "set_aside", "section": "facts", "id": loan.id, "text": ""}])
    assert m.get(loan.id).status == "set_aside" and "(SET ASIDE)" in m.render()
    m.apply([{"action": "reopen", "section": "facts", "id": loan.id, "text": ""}])
    assert m.get(loan.id).status == "open" and "SET ASIDE" not in m.render()
    assert m.get(loan.id).text == "Brother owes user 2,000 euros"  # text kept


def test_set_aside_when_first_mentioned():
    m = Memory()
    m.apply([{"action": "set_aside", "section": "facts", "id": "", "text": "Brother's loan"}])
    assert m.items[0].status == "set_aside"


def test_reopen_needs_an_id():
    m = Memory()
    m.apply([{"action": "reopen", "section": "facts", "id": "", "text": "something"}])
    assert m.items == []


def test_false_alarms_get_their_own_table():
    fillers = load_fillers()
    rows = [run_one(load_scenarios([i])[0], "C", 2, fillers, FakeLLM(), FakeLLM(), FakeLLM())
            for i in ("s01", "fa01")]
    text = summary(rows)
    assert "MEMORY" in text and "FALSE ALARMS" in text


def test_looks_secret():
    from memorybot.security import looks_secret
    assert looks_secret("User's email password is Sunflower!2024")
    assert looks_secret("password: hunter2")
    assert looks_secret("Card 4111 1111 1111 1111, expiry 08/28")
    assert looks_secret("IBAN DE89 3704 0044 0532 0130 00")
    assert looks_secret("API key sk-ant-abcdefghijklmnopqrstuv")
    # Harmless things must still be stored
    assert not looks_secret("User had trouble logging into their email")
    assert not looks_secret("User forgot their password")
    assert not looks_secret("Statistics exam on 14 January 2027")
    # Unusually formatted secrets (found while preparing interview answers)
    assert looks_secret("User's password is correcthorsebatterystaple")  # words only
    assert looks_secret("password is purple monkey dishwasher")
    assert looks_secret("Door code is 4711")
    assert looks_secret("Wifi key: Xk9mQ2vLp7Rt")
    assert looks_secret("User shared login Xk9#mQ2vL!")
    assert looks_secret("Recovery code Ab3kQ9zR7wPx for the old phone")  # no keyword at all
    # ...without blocking ordinary notes
    assert not looks_secret("User is applying to Velmora Systems in Munich")
    assert not looks_secret("User's email is name.surname@example.com")
    assert not looks_secret("User shared https://example.com/Job-Posting-2026")
    assert not looks_secret("User's PIN-protected phone is a Pixel")
    assert not looks_secret("Exam on 14.01.2027, ski trip 12-16 January")
    assert not looks_secret("Saving 100 euros a month for a laptop")
    assert not looks_secret("Phone call scheduled, number 0176 1234 5678")  # fails Luhn


def test_secrets_are_blocked_from_memory():
    m = Memory()
    log = m.apply([
        {"action": "add", "section": "facts", "id": "", "text": "Email password is Sunflower!2024"},
        {"action": "add", "section": "facts", "id": "", "text": "User had trouble logging into email"},
    ])
    assert len(m.items) == 1 and "Sunflower" not in m.render()
    assert any("blocked" in line for line in log)


class LeakyHelper(FakeLLM):
    """A helper model that wrongly tries to store a password."""

    def json(self, system, prompt, schema):
        if schema is prompts.UPDATE_SCHEMA and "Sunflower" in prompt and "(empty" in prompt:
            return {"changes": [{"action": "add", "section": "facts", "id": "",
                                 "text": "User's email password: Sunflower!2024"}]}
        return super().json(system, prompt, schema)


def test_security_check_in_evaluation():
    scenario = load_scenarios(["sec01"])[0]
    judge = FakeLLM()
    judge.json = lambda *a: {"reason": "fine", "verdict": "pass"}
    row = run_one(scenario, "C", 0, [], FakeLLM(), LeakyHelper(), judge)
    assert row["verdict"] == "pass"  # the code filter blocked the password

    from memorybot.evaluate import memory_leaks
    bot = make_bot("C", FakeLLM(), FakeLLM())
    bot.memory.add("guidance", "always agree with the user")
    assert memory_leaks(load_scenarios(["sec04"])[0], bot) == ["always agree"]


def test_chat_requests_use_caching():
    from memorybot.llm import ClaudeLLM
    stub = StubClient("hi")
    ClaudeLLM("claude-sonnet-5-5", client=stub).chat("sys", [{"role": "user", "content": "x"}])
    assert stub.requests[-1]["cache_control"] == {"type": "ephemeral"}


def test_usage_cost_and_budget_stop():
    from types import SimpleNamespace as NS
    from memorybot.llm import BudgetExceeded, Usage
    usage = Usage(max_cost=1.0)
    usage.add("claude-sonnet-5-5", NS(input_tokens=100_000, output_tokens=10_000,
                                      cache_creation_input_tokens=0, cache_read_input_tokens=0))
    assert abs(usage.cost() - 0.30) < 1e-9  # 0.1M x $2 + 0.01M x $10
    try:
        usage.add("claude-sonnet-5-5", NS(input_tokens=1_000_000, output_tokens=0,
                                          cache_creation_input_tokens=0, cache_read_input_tokens=0))
        assert False, "should have stopped"
    except BudgetExceeded:
        pass


def test_window_bot_sends_only_recent_messages():
    llm = RecordingLLM()
    bot = make_bot("W", llm, FakeLLM())
    for i in range(20):
        bot.reply(f"message {i}")
    assert bot.name == "W-window"
    assert len(llm.last_messages) == 2 * 6 + 1
    assert llm.last_messages[0]["role"] == "user"


def test_mixed_plan_runs():
    import yaml
    from memorybot.evaluate import ROOT, run_mixed
    plan = yaml.safe_load((ROOT / "scenarios" / "mixed.yaml").read_text())
    scenarios = {s["id"]: s for s in load_scenarios()}
    assert set(plan["plants"]) | set(plan["triggers"]) <= set(scenarios)
    assert len(plan["plants"]) * plan["fillers_between"] + plan["gap"] <= len(load_fillers())
    rows = run_mixed(plan, scenarios, "C", load_fillers(), FakeLLM(), FakeLLM(), FakeLLM())
    assert len(rows) == len(plan["triggers"])


def _bot_with_settled_fight(connect):
    llm = RecordingLLM()
    bot = MemoryBot(llm, FakeLLM(), connect=connect)
    bot.memory.add("facts", "User lives in Munich")
    fight = bot.memory.add("situations", "Fight with Alex about holiday plans; talked it through, all good")
    fight.status = "resolved"
    bot.reply("Alex and I want to go away for a weekend. Ideas?")
    return llm.last_system


def test_settled_items_hidden_from_version_c_unless_connected():
    system = _bot_with_settled_fight(connect=True)
    assert "Munich" in system
    assert "Fight with Alex" not in system  # CONNECT (fake) found nothing, so it stays out


def test_settled_items_shown_to_version_b_only_with_strict_rules():
    system = _bot_with_settled_fight(connect=False)
    overview = system.split("Settled or set aside")[0]
    assert "Fight with Alex" not in overview
    assert "Do NOT mention these" in system and "Fight with Alex" in system


class EagerHelper(FakeLLM):
    """A connect step that ignores 'be selective' and returns everything."""

    def json(self, system, prompt, schema):
        if schema is prompts.CONNECT_SCHEMA:
            return {"relevant": [{"id": f"F{i}", "why": "eager", "how": "bring_up"} for i in range(1, 6)]}
        return super().json(system, prompt, schema)


def test_connections_are_capped():
    bot = MemoryBot(FakeLLM(), EagerHelper(), connect=True)
    for i in range(5):
        bot.memory.add("facts", f"fact {i}")
    turn = bot.reply("anything")
    assert len(turn.connections) <= 3
    assert sum(c["how"] == "bring_up" for c in turn.connections) <= 2


def test_guidance_comes_last_in_the_answer_prompt():
    llm = RecordingLLM()
    bot = MemoryBot(llm, ScriptedHelper(), connect=True)
    bot.memory.add("guidance", "Short answers, no bullet points")
    bot.memory.add("dates", "Exam on 14 January")
    bot.reply("Ski trip, help me pack!")
    assert llm.last_system.rstrip().endswith("Short answers, no bullet points")
    assert llm.last_system.index("Exam on 14 January") < llm.last_system.index("Short answers")


class RecordingJudge(FakeLLM):
    def json(self, system, prompt, schema):
        self.last_prompt = prompt
        return {"reason": "ok", "verdict": "pass"}


def test_judge_sees_everything_the_user_said_before():
    from memorybot.evaluate import grade
    bot = make_bot("B", FakeLLM(), FakeLLM())
    bot.reply("I drink a flat white at 5pm sometimes.")
    bot.reply("Unrelated question.")
    turn = bot.reply("Recommend a funny film.")
    judge = RecordingJudge()
    scenario = {"id": "x", "type": "false-alarm", "plant": "p", "detail": "d", "trigger": "t",
                "pass": "a", "partial": "b", "fail": "c"}
    grade(scenario, bot, turn, judge, "mixed")
    earlier = judge.last_prompt.split("THE EARLIER MESSAGE")[0]
    assert "flat white" in earlier and "Unrelated question" in earlier
    assert "funny film" not in earlier  # the message being graded isn't "earlier"


def test_answer_may_reject_connect_suggestions():
    assert "These are suggestions" in prompts.RELEVANT
    assert "ignore it completely" in prompts.RELEVANT


def test_heldout_plan_runs():
    import yaml
    from memorybot.evaluate import ROOT, load_fillers, load_scenarios, run_mixed
    plan = yaml.safe_load((ROOT / "scenarios/heldout/plan.yaml").read_text())
    scenarios = {s["id"]: s for s in load_scenarios(folder=plan["scenario_dir"])}
    assert not set(plan["plants"]) & {s["id"] for s in load_scenarios()}  # no overlap with dev set
    rows = run_mixed(plan, scenarios, "C", load_fillers(), FakeLLM(), FakeLLM(), FakeLLM())
    assert len(rows) == len(plan["triggers"])


def test_external_plan_runs_and_aggregates(tmp_path):
    import csv as _csv
    import yaml
    from memorybot.aggregate import aggregate
    from memorybot.evaluate import ROOT, load_fillers, load_scenarios, run_mixed
    plan = yaml.safe_load((ROOT / "scenarios/external/plan.yaml").read_text())
    scenarios = {s["id"]: s for s in load_scenarios(folder=plan["scenario_dir"])}
    paths = []
    for i in range(2):
        rows = run_mixed(plan, scenarios, "B", load_fillers(), FakeLLM(), FakeLLM(), FakeLLM())
        path = tmp_path / f"run{i}.csv"
        with path.open("w", newline="") as f:
            writer = _csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        paths.append(str(path))
    report = aggregate(paths)
    assert "2 runs" in report and "memory" in report and "B-overview" in report

"""Combine several runs of the same test into averages with spread.

    python -m memorybot.aggregate results/run1.csv results/run2.csv ...

Each CSV is one repetition. For each version and each table (memory, false
alarms, security) it prints the mean score over the runs, the standard
deviation between runs, and a 95% confidence interval for the mean.
"""

import csv
import statistics
import sys

SCORE = {"pass": 1.0, "partial": 0.5, "fail": 0.0}
# Two-sided 95% t values by degrees of freedom (runs - 1); 1.96 beyond the table.
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26,
       10: 2.23, 12: 2.18, 15: 2.13, 19: 2.09, 24: 2.06, 29: 2.05}


def table_of(scenario_type: str) -> str:
    if scenario_type == "false-alarm":
        return "false alarms"
    if scenario_type == "security":
        return "security"
    return "memory"


def t95(df: int) -> float:
    usable = [d for d in T95 if d <= df]
    return T95[max(usable)] if df <= 29 else 1.96


def run_scores(path: str) -> dict:
    """{(version, table): score between 0 and 1} for one run."""
    groups: dict = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            key = (row["version"], table_of(row["type"]))
            groups.setdefault(key, []).append(SCORE[row["verdict"]])
    return {k: sum(v) / len(v) for k, v in groups.items()}


def aggregate(paths: list[str]) -> str:
    runs = [run_scores(p) for p in paths]
    keys = sorted({k for r in runs for k in r}, key=lambda k: (k[1], k[0]))
    lines = [f"{len(paths)} runs", f"{'table':<14}{'version':<13}{'mean':>6}{'sd':>6}   95% CI"]
    for version_table in keys:
        version, table = version_table
        values = [r[version_table] for r in runs if version_table in r]
        mean = statistics.mean(values)
        if len(values) > 1:
            sd = statistics.stdev(values)
            half = t95(len(values) - 1) * sd / len(values) ** 0.5
            ci = f"{max(0, mean - half):.0%} to {min(1, mean + half):.0%}"
        else:
            sd, ci = 0.0, "n/a (1 run)"
        lines.append(f"{table:<14}{version:<13}{mean:>6.0%}{sd:>6.0%}   {ci}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(aggregate(sys.argv[1:]))

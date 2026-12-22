"""Exploratory: which assumptions does the ACT-R result depend on?

These runs were added after the main results were known. They explain the main
result and never replace it: criteria K1-K6 use the main runs only.

Usage:  python -m analysis.sensitivity
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from itertools import product

import pandas as pd

from agents.actr.actr_agent import ActrAgent
from analysis.criteria import SUMMARY
from env.knowledge import needs_deliberation, reference_action
from env.scenarios import make_blocks

SEEDS = range(10)
LONG_BLOCKS = 40

# One factor at a time; "main" repeats the parameters of the main experiment.
VARIANTS: dict[str, dict] = {
    "main": {},
    "initial utility 5 (:iu 5)": {"extra_parameters": {"iu": 5}},
    "less selection noise (:egs 0.25)": {"extra_parameters": {"egs": 0.25}},
    "little selection noise (:egs 0.1)": {"extra_parameters": {"egs": 0.1}},
    "slower utility learning (:alpha 0.1)": {"extra_parameters": {"alpha": 0.1}},
    "faster utility learning (:alpha 0.4)": {"extra_parameters": {"alpha": 0.4}},
    "weaker prior knowledge (5 uses)": {"prior_uses": 5},
    "stronger prior knowledge (20 uses)": {"prior_uses": 20},
}


def run(variant: str, seed: int, n_blocks: int) -> pd.DataFrame:
    agent = ActrAgent(learning=True, seed=seed, **VARIANTS[variant])
    rows = []
    try:
        for block_no, block in enumerate(make_blocks(seed, n_blocks), start=1):
            for config in block:
                result = agent.decide(config)
                correct = result.action == reference_action(config)
                agent.feedback(correct)
                rows.append(
                    {
                        "variant": variant,
                        "seed": seed,
                        "block": block_no,
                        "deliberate": needs_deliberation(config),
                        "correct": correct,
                        "time_ms": result.time_ms,
                        "retrievals": result.retrievals,
                    }
                )
    finally:
        agent.close()
    return pd.DataFrame(rows)


def by_block(data: pd.DataFrame) -> pd.DataFrame:
    """Cost relative to block 1 and the mix of 0, 1 and 2 retrievals per block."""
    cost = data.groupby(["variant", "seed", "block"])["time_ms"].mean()
    table = cost.groupby(["variant", "block"]).mean().rename("time_ms").to_frame()
    first = table["time_ms"].groupby("variant").transform("first")
    table["relative"] = 100 * table["time_ms"] / first
    table["accuracy"] = data.groupby(["variant", "block"])["correct"].mean()
    hard = data[data["deliberate"]]
    for n in (0, 1, 2):
        share = (hard["retrievals"] == n).groupby([hard["variant"], hard["block"]]).mean()
        table[f"share_{n}_retrievals"] = share
    return table.reset_index()


def main() -> None:
    SUMMARY.mkdir(parents=True, exist_ok=True)
    jobs = [(v, s, 10) for v, s in product(VARIANTS, SEEDS)]
    jobs += [("main", s, LONG_BLOCKS) for s in SEEDS]
    with ProcessPoolExecutor(max_workers=8) as pool:
        frames = list(pool.map(run, *zip(*jobs, strict=True)))

    short = pd.concat(frames[: -len(SEEDS)])
    table = by_block(short)
    last = table[table["block"] == 10].drop(columns=["block", "time_ms"])
    last = last.rename(columns={"accuracy": "accuracy_block10"})
    last["accuracy_all"] = last["variant"].map(short.groupby("variant")["correct"].mean())
    last = last.set_index("variant").loc[list(VARIANTS)].reset_index()
    last.to_csv(SUMMARY / "exploratory_sensitivity.csv", index=False, float_format="%.4f")
    print(last.round(3).to_string(index=False))

    long = by_block(pd.concat(frames[-len(SEEDS) :]))
    long.to_csv(SUMMARY / "exploratory_long_practice.csv", index=False, float_format="%.4f")
    print(long[long["block"].isin([1, 10, 20, 30, 40])].round(3).to_string(index=False))


if __name__ == "__main__":
    main()

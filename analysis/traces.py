"""Worked examples for the report: ACT-R traces of four single decisions.

Usage:  python -m analysis.traces
"""

from __future__ import annotations

from agents.actr.actr_agent import ActrAgent
from analysis.criteria import SUMMARY
from env.knowledge import reference_action
from env.scenarios import make_blocks

CONFLICT = dict(
    light="yellow", distance="near", speed="mid", surface="dry", follower="none",
    pedestrian="none",
)  # fmt: skip
DILEMMA = CONFLICT | {"distance": "mid", "follower": "close"}


def practised_decision() -> list[tuple[str, dict, object, list[str]]]:
    """The same conflict seen for the first time and after compilation took over."""
    agent = ActrAgent(learning=True, seed=1)
    try:
        cases = []
        for encounter in range(1, 201):
            result, lines = agent.trace(CONFLICT)
            agent.feedback(result.action == reference_action(CONFLICT))
            if encounter == 1:
                cases.append(("A. First encounter: deliberation", CONFLICT, result, lines))
            if result.retrievals == 0:
                title = f"B. Encounter {encounter} in a row: the first fully compiled response"
                fired = next(line.split()[-1] for line in lines if "PRODUCTION-FIRED" in line)
                rule = next(r for r in agent.learned_rules() if r["name"] == fired.lower())
                text = [
                    "",
                    "   The rule that fired, as ACT-R prints it:",
                    *rule["text"].split("\n"),
                ]
                cases.append((title, CONFLICT, result, lines + text))
                break
        return cases
    finally:
        agent.close()


def dilemma() -> tuple[str, dict, object, list[str]]:
    agent = ActrAgent(learning=False, seed=1)
    try:
        result, lines = agent.trace(DILEMMA)
        return "C. Boundary case: dilemma zone, a close follower decides", DILEMMA, result, lines
    finally:
        agent.close()


def first_error() -> tuple[str, dict, object, list[str]]:
    """Replay the baseline runs up to the first wrong answer of the experiment."""
    for seed in range(10):
        agent = ActrAgent(learning=False, seed=seed)
        try:
            for block_no, block in enumerate(make_blocks(seed), start=1):
                for trial_no, config in enumerate(block, start=1):
                    result, lines = agent.trace(config)
                    correct = result.action == reference_action(config)
                    agent.feedback(correct)
                    if not correct:
                        where = f"learning off, seed {seed}, block {block_no}, trial {trial_no}"
                        return f"D. Failure case ({where}): recall fails", config, result, lines
        finally:
            agent.close()
    raise SystemExit("No error occurred in the baseline runs.")


def main() -> None:
    parts = []
    for title, config, result, lines in [*practised_decision(), dilemma(), first_error()]:
        cues = ", ".join(f"{name}={value}" for name, value in config.items())
        parts += [
            title,
            f"   cues: {cues}",
            f"   answer: {result.action} (reference: {reference_action(config)}), "
            f"{result.time_ms} ms, {result.steps} productions, {result.retrievals} retrievals",
            *[line for line in lines if line.strip()],
            "",
        ]
    SUMMARY.mkdir(parents=True, exist_ok=True)
    (SUMMARY / "actr_traces.txt").write_text("\n".join(parts))
    print("results/summary/actr_traces.txt")


if __name__ == "__main__":
    main()

"""Symbolic experiment loop.

Usage:  python -m env.runner --arch actr --condition both --seeds 0-9
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from env.agent_api import CONDITIONS, make_agent
from env.knowledge import reference_action
from env.scenarios import make_blocks, make_transfer_block

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
N_BLOCKS = 10
TRIALS_PER_BLOCK = 40
YELLOW_SHARE = 0.5

COLUMNS = [
    "architecture", "condition", "seed", "block", "trial",
    "light", "distance", "speed", "surface", "follower", "pedestrian",
    "action", "reference_action", "correct", "steps", "time_ms", "retrievals",
    "impasse", "learned_total",
]  # fmt: skip


def run_one(arch: str, condition: str, seed: int, out_dir: Path = RESULTS) -> Path:
    """Run one model through practice, plus the wet block when learning is on."""
    blocks = make_blocks(seed, N_BLOCKS, TRIALS_PER_BLOCK, YELLOW_SHARE)
    if condition != "off":
        blocks.append(make_transfer_block(seed, TRIALS_PER_BLOCK, YELLOW_SHARE))

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{arch}_{condition}_seed{seed}"
    path = out_dir / f"symbolic_{stem}.csv"
    agent = make_agent(arch, condition, seed)
    try:
        with path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, COLUMNS)
            writer.writeheader()
            for block_no, block in enumerate(blocks, start=1):
                for trial_no, config in enumerate(block, start=1):
                    result = agent.decide(config)
                    expected = reference_action(config)
                    correct = result.action == expected
                    agent.feedback(correct)
                    row = {
                        "architecture": arch,
                        "condition": condition,
                        "seed": seed,
                        "block": block_no,
                        "trial": trial_no,
                        **config,
                        "reference_action": expected,
                        "correct": int(correct),
                        **vars(result),
                    }
                    writer.writerow(row)
        # Models may offer extra, architecture-specific logs and settings.
        if hasattr(agent, "save_details"):
            agent.save_details(out_dir, stem)
        meta = {
            "architecture": arch,
            "condition": condition,
            "seed": seed,
            "n_blocks": N_BLOCKS,
            "trials_per_block": TRIALS_PER_BLOCK,
            "yellow_share": YELLOW_SHARE,
            "python": platform.python_version(),
            "agent": agent.describe() if hasattr(agent, "describe") else {},
        }
        (out_dir / f"run_meta_{stem}.json").write_text(json.dumps(meta, indent=2) + "\n")
    finally:
        agent.close()
    return path


def parse_seeds(text: str) -> list[int]:
    """'0-4' -> [0, 1, 2, 3, 4];  '0,3' -> [0, 3]"""
    seeds: list[int] = []
    for part in text.split(","):
        first, _, last = part.partition("-")
        seeds += range(int(first), int(last or first) + 1)
    return seeds


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arch", choices=["soar", "actr", "both"], default="both")
    parser.add_argument("--condition", choices=["off", "on", "both", "flawed"], default="both")
    parser.add_argument("--seeds", type=parse_seeds, default=parse_seeds("0-4"))
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = parser.parse_args()

    archs = ["soar", "actr"] if args.arch == "both" else [args.arch]
    conditions = ["off", "on"] if args.condition == "both" else [args.condition]
    jobs = [(a, c, s) for a in archs for c in conditions if c in CONDITIONS[a] for s in args.seeds]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for path in pool.map(run_one, *zip(*jobs, strict=True)):
            print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()

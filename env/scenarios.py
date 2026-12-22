"""The 216 configurations, the train/transfer split and the seeded trial order."""

from __future__ import annotations

import random
from collections.abc import Iterator
from itertools import product

from env.knowledge import FEATURES

Config = dict[str, str]


def all_configs() -> list[Config]:
    return [dict(zip(FEATURES, values, strict=True)) for values in product(*FEATURES.values())]


def train_configs() -> list[Config]:
    return [c for c in all_configs() if c["surface"] == "dry"]


def test_configs() -> list[Config]:
    return [c for c in all_configs() if c["surface"] == "wet"]


test_configs.__test__ = False  # not a pytest test


def _deck(configs: list[Config], rng: random.Random) -> Iterator[Config]:
    """Deal configurations from a deck that is reshuffled only when empty.

    This keeps the number of encounters per configuration balanced within a run.
    """
    while True:
        yield from rng.sample(configs, len(configs))


def _blocks(
    configs: list[Config], rng: random.Random, n_blocks: int, trials: int, yellow_share: float
) -> list[list[Config]]:
    yellow = _deck([c for c in configs if c["light"] == "yellow"], rng)
    other = _deck([c for c in configs if c["light"] != "yellow"], rng)
    n_yellow = round(trials * yellow_share)
    blocks = []
    for _ in range(n_blocks):
        block = [next(yellow) for _ in range(n_yellow)]
        block += [next(other) for _ in range(trials - n_yellow)]
        rng.shuffle(block)
        blocks.append([dict(c) for c in block])
    return blocks


def make_blocks(
    seed: int, n_blocks: int = 10, trials_per_block: int = 40, yellow_share: float = 0.5
) -> list[list[Config]]:
    """Practice blocks on dry road. The same seed always gives the same order."""
    rng = random.Random(f"train-{seed}")
    return _blocks(train_configs(), rng, n_blocks, trials_per_block, yellow_share)


def make_transfer_block(seed: int, trials: int = 40, yellow_share: float = 0.5) -> list[Config]:
    """One block on wet road, which never occurs during practice."""
    rng = random.Random(f"transfer-{seed}")
    return _blocks(test_configs(), rng, 1, trials, yellow_share)[0]

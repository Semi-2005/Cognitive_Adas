from collections import Counter

from env import scenarios


def test_config_counts():
    assert len(scenarios.all_configs()) == 216
    assert len(scenarios.train_configs()) == 108
    assert len(scenarios.test_configs()) == 108


def test_blocks_are_seeded():
    assert scenarios.make_blocks(3) == scenarios.make_blocks(3)
    assert scenarios.make_blocks(3) != scenarios.make_blocks(4)
    assert scenarios.make_transfer_block(3) == scenarios.make_transfer_block(3)


def test_block_shape_and_surface():
    blocks = scenarios.make_blocks(0)
    assert [len(b) for b in blocks] == [40] * 10
    assert all(sum(c["light"] == "yellow" for c in b) == 20 for b in blocks)
    assert {c["surface"] for b in blocks for c in b} == {"dry"}
    transfer = scenarios.make_transfer_block(0)
    assert len(transfer) == 40
    assert {c["surface"] for c in transfer} == {"wet"}


def test_practice_is_balanced_over_yellow_configs():
    trials = [tuple(c.items()) for b in scenarios.make_blocks(0) for c in b]
    counts = Counter(t for t in trials if ("light", "yellow") in t)
    assert len(counts) == 36
    assert max(counts.values()) - min(counts.values()) <= 1

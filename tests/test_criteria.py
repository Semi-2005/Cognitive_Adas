"""The analysis must also work once Soar results are added, so fake both models."""

import csv
import math

import pytest

from analysis import criteria
from env.knowledge import needs_deliberation, reference_action
from env.runner import COLUMNS, parse_seeds
from env.scenarios import make_blocks, make_transfer_block


def write_fake_run(folder, arch, automatic_from):
    """A model that becomes automatic at a known encounter with each configuration."""
    seen = {}
    with (folder / f"symbolic_{arch}_on_seed0.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS)
        writer.writeheader()
        for block_no, block in enumerate([*make_blocks(0), make_transfer_block(0)], start=1):
            for trial_no, config in enumerate(block, start=1):
                key = tuple(config.values())
                seen[key] = seen.get(key, 0) + 1
                hard = needs_deliberation(config) and seen[key] < automatic_from
                action = reference_action(config)
                writer.writerow(
                    dict(
                        architecture=arch, condition="on", seed=0, block=block_no, trial=trial_no,
                        **config, action=action, reference_action=action, correct=1,
                        steps=10 if hard else 2, learned_total=0,
                        time_ms=(1000 if hard else 300) if arch == "actr" else None,
                        retrievals=(2 if hard else 0) if arch == "actr" else None,
                        impasse=hard if arch == "soar" else None,
                    )
                )  # fmt: skip


@pytest.fixture
def both_models(tmp_path):
    write_fake_run(tmp_path, "soar", automatic_from=2)
    write_fake_run(tmp_path, "actr", automatic_from=4)
    return criteria.load(tmp_path)


def test_first_automatic_encounter(both_models):
    table = criteria.first_automatic(both_models, "config")
    medians = table.groupby("architecture")["first_automatic"].median()
    assert medians.to_dict() == {"soar": 2, "actr": 4}


def test_never_automatic_counts_as_infinity(tmp_path):
    write_fake_run(tmp_path, "actr", automatic_from=99)
    table = criteria.first_automatic(criteria.load(tmp_path), "config")
    assert set(table["first_automatic"]) == {math.inf}


def test_verdicts_compare_the_models(both_models):
    table = criteria.verdicts(both_models).set_index(["criterion", "condition"])["outcome"]
    assert table["K1", "soar-on"] == "met"
    assert table["K3", "actr vs soar"] == "met"


def test_block_one_is_the_baseline(both_models):
    table = criteria.relative_cost(both_models)
    assert set(table[table["block"] == 1]["relative"]) == {100.0}
    assert (table[table["block"] == 10]["relative"] < 100).all()


def test_same_mix_removes_the_effect_of_block_composition(both_models):
    table = criteria.same_mix_cost(both_models).set_index("architecture")
    # Every trial of block 10 is automatic here, so the cost must be exactly 2 cycles.
    block1 = both_models[(both_models["architecture"] == "soar") & (both_models["block"] == 1)]
    assert table.loc["soar", "relative_same_mix"] == pytest.approx(200 / block1["cost"].mean())


def test_parse_seeds():
    assert parse_seeds("0-3") == [0, 1, 2, 3]
    assert parse_seeds("0,4-5") == [0, 4, 5]

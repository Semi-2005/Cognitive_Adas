import pytest

from env.knowledge import (
    clear_facts,
    is_dilemma,
    reference_action,
    stop_facts,
    stopping_distance,
)
from env.scenarios import all_configs


def config(**changes):
    base = dict(
        light="yellow", distance="mid", speed="mid", surface="dry", follower="none",
        pedestrian="none",
    )  # fmt: skip
    return base | changes


@pytest.mark.parametrize(
    ("speed", "surface", "metres"),
    [
        ("low", "dry", 19.9), ("low", "wet", 25.7), ("mid", "dry", 46.0),
        ("mid", "wet", 62.1), ("high", "dry", 82.5), ("high", "wet", 114.0),
    ],
)  # fmt: skip
def test_stopping_distance(speed, surface, metres):
    assert stopping_distance(speed, surface) == pytest.approx(metres, abs=0.06)


def test_stop_table():
    safe = {key for key, result in stop_facts().items() if result == "safe"}
    assert len(stop_facts()) == 18
    assert safe == {
        ("low", "dry", "mid"), ("low", "wet", "mid"),
        ("low", "dry", "far"), ("low", "wet", "far"),
        ("mid", "dry", "far"), ("mid", "wet", "far"), ("high", "dry", "far"),
    }  # fmt: skip


def test_clear_table():
    safe = {key for key, result in clear_facts().items() if result == "safe"}
    assert len(clear_facts()) == 9
    assert safe == {("near", "low"), ("near", "mid"), ("near", "high"), ("mid", "high")}


def test_dilemma_zone():
    zone = {(c["distance"], c["speed"], c["surface"]) for c in all_configs() if is_dilemma(c)}
    assert zone == {("mid", "mid", "dry"), ("mid", "mid", "wet"), ("far", "high", "wet")}


@pytest.mark.parametrize(
    ("changes", "action"),
    [
        ({"pedestrian": "crossing", "light": "green"}, "yield"),
        ({"pedestrian": "crossing", "light": "red"}, "yield"),
        ({"light": "red"}, "stop"),
        ({"light": "green"}, "go"),
        ({"light": "unknown"}, "stop"),
        ({"distance": "far"}, "stop"),
        ({"distance": "near"}, "go"),
        ({"distance": "mid", "speed": "high"}, "go"),
        ({"follower": "close"}, "go"),
        ({"follower": "none"}, "stop"),
        ({"distance": "far", "speed": "high", "surface": "wet", "follower": "close"}, "go"),
    ],
)
def test_reference_action(changes, action):
    assert reference_action(config(**changes)) == action


def test_follower_matters_only_in_the_dilemma_zone():
    for c in all_configs():
        differs = reference_action(c | {"follower": "none"}) != reference_action(
            c | {"follower": "close"}
        )
        in_zone = c["light"] == "yellow" and c["pedestrian"] == "none" and is_dilemma(c)
        assert differs == in_zone

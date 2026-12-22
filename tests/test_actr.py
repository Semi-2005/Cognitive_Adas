"""Tests of the ACT-R model. They need the ACT-R build from tools/setup_actr.py."""

import pytest

from env.knowledge import needs_deliberation, reference_action
from env.scenarios import make_blocks, train_configs
from env.scenarios import test_configs as wet_configs
from tools.setup_actr import CORE_PATH

if not CORE_PATH.exists():
    pytest.skip("ACT-R is not built", allow_module_level=True)

from agents.actr.actr_agent import ActrAgent

YELLOW = dict(
    light="yellow", distance="near", speed="mid", surface="dry", follower="none",
    pedestrian="none",
)  # fmt: skip
SINGLE_STEP_RULES = {"pedestrian-yield", "red-stop", "green-go", "unknown-light-stop"}


@pytest.fixture
def make_agent():
    agents = []

    def make(**kwargs):
        agents.append(ActrAgent(**kwargs))
        return agents[-1]

    yield make
    for agent in agents:
        agent.close()


def play(agent, configs):
    results = []
    for config in configs:
        results.append(agent.decide(config))
        agent.feedback(results[-1].action == reference_action(config))
    return results


@pytest.mark.parametrize("configs", [train_configs(), wet_configs()], ids=["dry", "wet"])
def test_every_config_is_answered_correctly_unless_recall_fails(make_agent, configs):
    agent = make_agent(learning=False, seed=0)
    results = play(agent, configs)
    for config, result, detail in zip(configs, results, agent._details, strict=True):
        if "FAILURE" in detail["retrieved"]:
            assert result.action == "stop"
        else:
            assert result.action == reference_action(config)
        assert (result.retrievals > 0) == needs_deliberation(config)


def test_unknown_light_is_a_safe_stop(make_agent):
    assert make_agent(learning=False, seed=0).decide(YELLOW | {"light": "unknown"}).action == "stop"


def test_same_seed_same_behaviour(make_agent):
    trials = make_blocks(1)[0]
    first = play(make_agent(learning=True, seed=1), trials)
    assert play(make_agent(learning=True, seed=1), trials) == first
    assert play(make_agent(learning=True, seed=2), trials) != first


def test_learning_off_compiles_nothing(make_agent):
    results = play(make_agent(learning=False, seed=0), [YELLOW] * 30)
    assert {r.learned_total for r in results} == {0}
    assert {r.retrievals for r in results} == {2}


def test_practice_makes_decisions_faster_and_partly_retrieval_free(make_agent):
    """The compiled rule competes with its parents, so it wins often but not always."""
    results = play(make_agent(learning=True, seed=0), [YELLOW] * 60)
    assert results[0].retrievals == 2
    assert results[-1].learned_total > 0
    assert any(r.retrievals == 0 for r in results[-20:])
    early = sum(r.time_ms for r in results[:20])
    late = sum(r.time_ms for r in results[-20:])
    assert late < early / 2


def test_rules_are_compiled_within_a_trial_only(make_agent):
    """The pause between trials must keep unrelated trials from being merged."""
    agent = make_agent(learning=True, seed=0)
    play(agent, make_blocks(0)[0])
    rules = agent.learned_rules()
    assert rules
    for rule in rules:
        assert not any(name in rule["text"] for name in SINGLE_STEP_RULES)
        assert rule["text"].count("cmd press-key") <= 1

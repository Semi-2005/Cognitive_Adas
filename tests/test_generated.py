import re

import pytest

from env.knowledge import clear_facts, stop_facts
from tools.gen_knowledge import ROOT, TARGETS


@pytest.mark.parametrize("name", TARGETS)
def test_generated_file_is_current(name):
    assert (ROOT / name).read_text() == TARGETS[name]()


def test_actr_facts_match_the_tables():
    text = (ROOT / "agents/actr/generated/facts.lisp").read_text()
    stop = re.findall(r"can-stop speed (\w+) surface (\w+) distance (\w+) result (\w+)", text)
    clear = re.findall(r"can-clear distance (\w+) speed (\w+) result (\w+)", text)
    assert {(v, s, d): r for v, s, d, r in stop} == stop_facts()
    assert {(d, v): r for d, v, r in clear} == clear_facts()
    assert len(stop) + len(clear) == 27

"""Write the fact files of each architecture from env/knowledge.py.

Usage:  python -m tools.gen_knowledge
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from env.knowledge import clear_facts, stop_facts

ROOT = Path(__file__).resolve().parents[1]
HEADER = "GENERATED from env/knowledge.py by tools/gen_knowledge.py -- DO NOT EDIT"


def render_actr() -> str:
    """Declarative chunks. `relation` keeps facts apart from situation chunks,
    because ACT-R matches a retrieval request on slots, not on chunk types."""
    lines = [f";;; {HEADER}", "", "(add-dm"]
    for (speed, surface, distance), result in stop_facts().items():
        lines.append(
            f"  (stop-{speed}-{surface}-{distance} isa stop-fact relation can-stop"
            f" speed {speed} surface {surface} distance {distance} result {result})"
        )
    for (distance, speed), result in clear_facts().items():
        lines.append(
            f"  (clear-{distance}-{speed} isa clear-fact relation can-clear"
            f" distance {distance} speed {speed} result {result})"
        )
    return "\n".join(lines) + ")\n"


# The Soar renderer is added here on the SOAR branch, so that both files are
# generated from the same two tables:
#   "agents/soar/generated/knowledge.soar": render_soar
TARGETS: dict[str, Callable[[], str]] = {
    "agents/actr/generated/facts.lisp": render_actr,
}


def main() -> None:
    for name, render in TARGETS.items():
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render())
        print(name)


if __name__ == "__main__":
    main()

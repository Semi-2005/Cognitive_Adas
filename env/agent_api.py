"""The only interface the runners use, so they never know which model is running."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Result:
    action: str  # "go" | "stop" | "yield" | "wait"
    steps: int  # Soar: decision cycles, ACT-R: productions fired
    time_ms: float | None  # ACT-R only (Soar: None)
    retrievals: int | None  # ACT-R only
    impasse: bool | None  # Soar only
    learned_total: int  # chunks or compiled productions so far


class Agent(Protocol):
    name: str

    def decide(self, features: dict[str, str]) -> Result: ...

    def feedback(self, correct: bool) -> None: ...  # Soar: no-op, ACT-R: reward

    def close(self) -> None: ...


CONDITIONS = {"soar": ("off", "on", "flawed"), "actr": ("off", "on")}


def make_agent(arch: str, condition: str, seed: int) -> Agent:
    """Create a fresh model. Imports are lazy so each model can run without the other."""
    if condition not in CONDITIONS[arch]:
        raise ValueError(f"{arch} has no condition {condition!r}")
    if arch == "actr":
        from agents.actr.actr_agent import ActrAgent

        return ActrAgent(learning=condition == "on", seed=seed)
    from agents.soar.soar_agent import SoarAgent  # provided on the SOAR branch

    return SoarAgent(condition=condition, seed=seed)

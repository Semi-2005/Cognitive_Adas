"""Single source of domain knowledge for both architectures.

Every fact the Soar and ACT-R models use is computed here from one small physics
model, so any behavioural difference comes from the architecture and not from
different knowledge. The kinematic form follows Gazis, Herman and Maradudin
(1960); the numeric values are project assumptions.
"""

from __future__ import annotations

LIGHTS = ("green", "yellow", "red")
DISTANCES = ("near", "mid", "far")
SPEEDS = ("low", "mid", "high")
SURFACES = ("dry", "wet")
FOLLOWERS = ("none", "close")
PEDESTRIANS = ("none", "crossing")

FEATURES = {
    "light": LIGHTS,
    "distance": DISTANCES,
    "speed": SPEEDS,
    "surface": SURFACES,
    "follower": FOLLOWERS,
    "pedestrian": PEDESTRIANS,
}

REACTION_TIME_S = 1.0
DECEL_MS2 = {"dry": 3.0, "wet": 2.0}  # comfortable deceleration
YELLOW_S = 3.0
SPEED_MS = {"low": 30 / 3.6, "mid": 50 / 3.6, "high": 70 / 3.6}  # bin representatives
DIST_M = {"near": 15.0, "mid": 44.0, "far": 90.0}

# Practice each fact is assumed to have had before the session ("driving school").
# With d = 0.5 this gives a start activation of ln(10 / 0.5) - 0.5 * ln(1000) = -0.46:
# facts are slow to retrieve but stay above the retrieval threshold (-2) even if
# they are never used during a session.
PRIOR_FACT_USES = 10
PRIOR_FACT_AGE_S = 1000.0


def stopping_distance(speed: str, surface: str) -> float:
    """Reaction distance plus braking distance, in metres."""
    v = SPEED_MS[speed]
    return v * REACTION_TIME_S + v**2 / (2 * DECEL_MS2[surface])


def stop_fact(speed: str, surface: str, distance: str) -> str:
    """Can the car stop comfortably before the line?"""
    return "safe" if stopping_distance(speed, surface) <= DIST_M[distance] else "unsafe"


def clear_fact(distance: str, speed: str) -> str:
    """Can the car reach the line at constant speed before the light turns red?"""
    return "safe" if SPEED_MS[speed] * YELLOW_S >= DIST_M[distance] else "unsafe"


def stop_facts() -> dict[tuple[str, str, str], str]:
    """All 18 stopping facts, keyed by (speed, surface, distance)."""
    return {(v, s, d): stop_fact(v, s, d) for v in SPEEDS for s in SURFACES for d in DISTANCES}


def clear_facts() -> dict[tuple[str, str], str]:
    """All 9 clearing facts, keyed by (distance, speed)."""
    return {(d, v): clear_fact(d, v) for d in DISTANCES for v in SPEEDS}


def is_dilemma(config: dict[str, str]) -> bool:
    """True when neither stopping nor clearing is safe."""
    return (
        stop_fact(config["speed"], config["surface"], config["distance"]) == "unsafe"
        and clear_fact(config["distance"], config["speed"]) == "unsafe"
    )


def needs_deliberation(config: dict[str, str]) -> bool:
    """True when the cues conflict, i.e. no single cue settles the action."""
    return config["light"] == "yellow" and config["pedestrian"] == "none"


def reference_action(config: dict[str, str]) -> str:
    """The action that both models are scored against."""
    if config["pedestrian"] == "crossing":
        return "yield"
    if config["light"] == "red":
        return "stop"
    if config["light"] == "green":
        return "go"
    if config["light"] == "yellow":
        if stop_fact(config["speed"], config["surface"], config["distance"]) == "safe":
            return "stop"
        if clear_fact(config["distance"], config["speed"]) == "safe":
            return "go"
        return "go" if config["follower"] == "close" else "stop"
    return "stop"  # unknown light: safe default

"""Evaluation criteria K1-K6, computed from results/ and written to results/summary/.

The success rules are those of CLAUDE.md section 8. These working definitions were
fixed before the learning-on experiment was run:

cost        ACT-R: time_ms (stimulus to key press). Soar: decision cycles.
practice    blocks 1-10 (dry road). transfer: block 11 (wet road, learning on only).
K1          share of practice trials that match the reference action, per condition.
K2          block means averaged over seeds, divided by the value of block 1.
K3          only configurations that need deliberation (yellow light, no pedestrian).
            For each seed and configuration: the number of the first encounter that
            was automatic (Soar: no impasse, ACT-R: no retrieval). A configuration
            that never became automatic counts as infinity in the median.
K3b         the same per situation, i.e. ignoring the following car where it cannot
            change the decision. Supplementary, because rules generalise over it.
K4          standard deviation of the cost of one configuration in block 10 over
            seeds, averaged over configurations with at least two observations.
K5          block 11 cost relative to block 1, and retrieval times of wet and dry
            stopping facts. Descriptive.
K6          number of learned rules and the share that maps cues directly to an
            action. Descriptive.

Usage:  python -m analysis.criteria
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pandas as pd

from env.knowledge import is_dilemma, needs_deliberation

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
SUMMARY = RESULTS / "summary"
CUES = ["light", "distance", "speed", "surface", "follower", "pedestrian"]
LAST_PRACTICE_BLOCK = 10
TRANSFER_BLOCK = 11
K1_RULE = {"soar": 1.0, "actr": 0.95}


def load(results: Path = RESULTS) -> pd.DataFrame:
    """All symbolic runs, with ACT-R detail columns joined where they exist."""
    frames = []
    for path in sorted(results.glob("symbolic_*.csv")):
        # impasse stays text: joined with ACT-R's empty column, booleans become numbers
        frame = pd.read_csv(path, keep_default_na=False, na_values=[""], dtype={"impasse": str})
        detail = results / path.name.replace("symbolic_", "actr_detail_")
        if detail.exists():
            extra = pd.read_csv(detail, dtype={"retrieved": str, "retrieval_ms": str})
            if len(extra) != len(frame):
                raise ValueError(f"{detail.name} does not belong to {path.name}")
            frame = frame.join(extra.drop(columns="trial_index"))
        frames.append(frame)
    if not frames:
        raise SystemExit("No results yet. Run: python -m env.runner")
    data = pd.concat(frames, ignore_index=True)
    data["cost"] = data["time_ms"].where(data["architecture"] == "actr", data["steps"])
    cues = data[CUES].to_dict("records")
    data["deliberate"] = [needs_deliberation(c) for c in cues]
    data["config"] = [" ".join(c.values()) for c in cues]
    data["situation"] = [
        f"{c['distance']} {c['speed']} {c['surface']}"
        + (f" follower={c['follower']}" if is_dilemma(c) else "")
        for c in cues
    ]
    automatic = data["retrievals"] == 0
    is_soar = data["architecture"] == "soar"
    data["automatic"] = automatic.where(~is_soar, data["impasse"] == "False")
    return data


def practice(data: pd.DataFrame) -> pd.DataFrame:
    return data[data["block"] <= LAST_PRACTICE_BLOCK]


def accuracy(data: pd.DataFrame) -> pd.DataFrame:
    """K1"""
    groups = practice(data).groupby(["architecture", "condition"])["correct"]
    table = groups.agg(trials="size", errors=lambda x: int((x == 0).sum()), accuracy="mean")
    table = table.reset_index()
    table["rule"] = table["architecture"].map(K1_RULE)
    table["met"] = table["accuracy"] >= table["rule"]
    return table


def relative_cost(data: pd.DataFrame, cost: str = "cost") -> pd.DataFrame:
    """K2: one row per condition and block, block 1 = 100."""
    per_seed = data.groupby(["architecture", "condition", "seed", "block"])[cost].mean()
    table = per_seed.groupby(["architecture", "condition", "block"]).agg(["mean", "std"])
    first = table["mean"].groupby(["architecture", "condition"]).transform("first")
    table["relative"] = 100 * table["mean"] / first
    table["relative_sd"] = 100 * table["std"] / first
    return table.reset_index()


def same_mix_cost(data: pd.DataFrame) -> pd.DataFrame:
    """Supplement to K2, added after the main results: the last practice block, weighted
    as if it had the share of conflict trials of block 1. K2 itself is not changed."""
    rows = []
    for (arch, condition), group in practice(data).groupby(["architecture", "condition"]):
        first = group[group["block"] == 1]
        last = group[group["block"] == LAST_PRACTICE_BLOCK]
        share = first["deliberate"].mean()
        means = last.groupby("deliberate")["cost"].mean()
        same_mix = share * means[True] + (1 - share) * means[False]
        base = first["cost"].mean()
        conflict_base = first.loc[first["deliberate"], "cost"].mean()
        rows.append(
            {
                "architecture": arch,
                "condition": condition,
                "conflict_trials_block1": int(first["deliberate"].sum()),
                "conflict_trials_block10": int(last["deliberate"].sum()),
                "relative": 100 * last["cost"].mean() / base,
                "relative_same_mix": 100 * same_mix / base,
                "relative_conflict_only": 100 * means[True] / conflict_base,
            }
        )
    return pd.DataFrame(rows)


def first_automatic(data: pd.DataFrame, unit: str) -> pd.DataFrame:
    """K3: one row per seed and unit, with the first automatic encounter (or inf)."""
    trials = practice(data)
    trials = trials[trials["deliberate"]].copy()
    keys = ["architecture", "condition", "seed", unit]
    trials["encounter"] = trials.groupby(keys).cumcount() + 1
    seen = trials.groupby(keys).size().rename("encounters")
    first = trials[trials["automatic"]].groupby(keys)["encounter"].min().rename("first_automatic")
    return pd.concat([seen, first], axis=1).fillna({"first_automatic": math.inf}).reset_index()


def variability(data: pd.DataFrame, cost: str = "cost") -> pd.Series:
    """K4"""
    last = data[data["block"] == LAST_PRACTICE_BLOCK]
    stds = last.groupby(["architecture", "condition", "config"])[cost].std().dropna()
    return stds.groupby(["architecture", "condition"]).mean()


def variability_summary(data: pd.DataFrame) -> pd.DataFrame:
    """K4, plus the ACT-R decision time without the hand movement (supplementary)."""
    tables = {"cost": variability(data)}
    if "decision_ms" in data:
        tables["decision_ms"] = variability(data, "decision_ms")
        tables["decision_ms, conflict trials"] = variability(
            data[data["deliberate"]], "decision_ms"
        )
    table = pd.concat(tables, names=["measure"]).rename("mean_sd")
    return table.dropna().reset_index()


def stop_fact_times(data: pd.DataFrame) -> pd.DataFrame:
    """K5: every successful retrieval of a stopping fact with learning on."""
    rows = []
    trials = data[(data["architecture"] == "actr") & (data["condition"] == "on")]
    for trial in trials[trials["retrievals"] > 0].itertuples():
        times = str(trial.retrieval_ms).split()
        for fact, ms in zip(str(trial.retrieved).split(), times, strict=True):
            if fact.startswith("stop-"):
                rows.append((trial.seed, trial.block, fact, trial.surface, int(ms)))
    table = pd.DataFrame(rows, columns=["seed", "block", "fact", "surface", "ms"])
    table["use"] = table.groupby(["seed", "fact"]).cumcount() + 1
    return table


def rule_kinds(results: Path = RESULTS) -> pd.DataFrame:
    """K6: classify every compiled ACT-R rule by what it saves."""
    rows = []
    for path in sorted(results.glob("actr_rules_actr_on_*.json")):
        for rule in json.loads(path.read_text()):
            conditions, actions = rule["text"].split("==>")
            starts = "state start" in conditions
            answers = "press-key" in actions
            kind = (
                "cues -> action"
                if starts and answers
                else "skips the first retrieval"
                if starts
                else "skips the second retrieval"
            )
            seed = int(path.stem.rsplit("seed", 1)[1])
            wet = re.search(r"surface\s+wet", conditions) is not None
            rows.append((seed, rule["name"], kind, rule["utility"], wet))
    return pd.DataFrame(rows, columns=["seed", "name", "kind", "utility", "wet"])


def deliberate_blocks(data: pd.DataFrame) -> pd.DataFrame:
    """Conflict trials only, per block: where the time goes and what is retrieved."""
    trials = data[data["deliberate"]]
    table = trials.groupby(["architecture", "condition", "block"]).agg(
        trials=("cost", "size"),
        cost=("cost", "mean"),
        steps=("steps", "mean"),
        accuracy=("correct", "mean"),
        automatic=("automatic", "mean"),
    )
    if "decision_ms" in trials:
        groups = trials.groupby(["architecture", "condition", "block"])
        table["decision_ms"] = groups["decision_ms"].mean()
        table["retrievals"] = groups["retrievals"].mean()
    return table.reset_index()


def fact_time_summary(data: pd.DataFrame) -> pd.DataFrame:
    """K5: how long stopping facts take, by how much they have been used."""
    times = stop_fact_times(data)
    dry, wet = times[times["surface"] == "dry"], times[times["surface"] == "wet"]
    groups = {
        "dry fact, first use in the run": dry[dry["use"] == 1],
        "dry fact, last practice block": dry[dry["block"] == LAST_PRACTICE_BLOCK],
        "wet fact, first use in the transfer block": wet[wet["use"] == 1],
        "wet fact, later uses in the transfer block": wet[wet["use"] > 1],
    }
    rows = [(name, len(g), g["ms"].mean(), g["ms"].std()) for name, g in groups.items()]
    return pd.DataFrame(rows, columns=["case", "n", "mean_ms", "sd_ms"])


def speedup_sources(data: pd.DataFrame) -> pd.DataFrame:
    """Conflict trials by what the learned rules saved: faster or fewer retrievals?"""
    trials = data[data["deliberate"] & (data["architecture"] == "actr")]
    trials = trials[(trials["condition"] == "on") & trials["block"].isin([1, 10, 11])].copy()
    trials["saved"] = [
        "recall failed"
        if "FAILURE" in str(t.retrieved)
        else "nothing"
        if t.retrievals == 2
        else "both retrievals"
        if t.retrievals == 0
        else "second retrieval"
        if str(t.retrieved).startswith("stop-")
        else "first retrieval"
        for t in trials.itertuples()
    ]
    table = trials.groupby(["block", "saved"])["decision_ms"].agg(["size", "mean"])
    table.columns = ["trials", "decision_ms"]
    table["share"] = table["trials"] / table.groupby("block")["trials"].transform("sum")
    return table.reset_index()


def rule_summary() -> pd.DataFrame:
    """K6: learned rules per run, by kind."""
    rules = rule_kinds()
    counts = rules.groupby(["seed", "kind"]).size().unstack(fill_value=0)
    counts["all rules"] = counts.sum(axis=1)
    counts["of these, only for the wet road"] = rules.groupby("seed")["wet"].sum()
    table = counts.agg(["mean", "min", "max"]).T
    table["share"] = table["mean"] / table.loc["all rules", "mean"]
    return table.rename_axis("kind").reset_index()


def verdicts(data: pd.DataFrame) -> pd.DataFrame:
    """One line per criterion and condition, with the evidence and the outcome."""
    rows: list[tuple[str, str, str, str]] = []
    for r in accuracy(data).itertuples():
        evidence = f"{100 * r.accuracy:.2f}% correct ({r.errors} errors in {r.trials} trials)"
        rows.append(("K1", f"{r.architecture}-{r.condition}", evidence, _met(r.met)))

    last = relative_cost(data).query("block == @LAST_PRACTICE_BLOCK")
    for r in last.itertuples():
        met = abs(r.relative - 100) <= 10 if r.condition == "off" else r.relative <= 60
        evidence = f"block 10 at {r.relative:.1f}% of block 1"
        rows.append(("K2", f"{r.architecture}-{r.condition}", evidence, _met(met)))

    medians = {}
    for name, unit in (("K3", "config"), ("K3b", "situation")):
        table = first_automatic(data, unit)
        for (arch, condition), g in table[table["condition"] == "on"].groupby(
            ["architecture", "condition"]
        ):
            median = g["first_automatic"].median()
            medians[name, arch] = median
            reached = (g["first_automatic"] < math.inf).mean()
            shown = f"{median:g}" if median < math.inf else "not reached"
            evidence = (
                f"median first automatic encounter: {shown}; reached in {100 * reached:.0f}%"
                f" of cases within {g['encounters'].min()}-{g['encounters'].max()} encounters"
            )
            rows.append((name, f"{arch}-{condition}", evidence, "see comparison"))
    if ("K3", "soar") in medians and ("K3", "actr") in medians:
        supported = medians["K3", "actr"] > medians["K3", "soar"]
        rows.append(("K3", "actr vs soar", "ACT-R median > Soar median", _met(supported)))
    else:
        rows.append(("K3", "actr vs soar", "needs both models", "pending"))

    for (arch, condition), sd in variability(data).items():
        met = sd == 0 if arch == "soar" else sd > 0
        unit = "cycles" if arch == "soar" else "ms"
        rows.append(("K4", f"{arch}-{condition}", f"mean SD {sd:.1f} {unit}", _met(met)))
    return pd.DataFrame(rows, columns=["criterion", "condition", "evidence", "outcome"])


def _met(value: bool) -> str:
    return "met" if value else "NOT met"


def main() -> None:
    SUMMARY.mkdir(parents=True, exist_ok=True)
    data = load()
    tables = {
        "k1_accuracy": accuracy(data),
        "k2_relative_cost": relative_cost(data),
        "k2_same_mix": same_mix_cost(data),
        "k4_variability": variability_summary(data),
        "k3_first_automatic_config": first_automatic(data, "config"),
        "k3b_first_automatic_situation": first_automatic(data, "situation"),
        "conflict_trials_by_block": deliberate_blocks(data),
        "criteria": verdicts(data),
    }
    if (data["architecture"] == "actr").any() and (data["condition"] == "on").any():
        tables["k5_fact_times"] = fact_time_summary(data)
        tables["k6_learned_rules"] = rule_summary()
        tables["speedup_sources"] = speedup_sources(data)
    for name, table in tables.items():
        table.to_csv(SUMMARY / f"{name}.csv", index=False, float_format="%.4f")
    print(tables["criteria"].to_string(index=False))


if __name__ == "__main__":
    main()

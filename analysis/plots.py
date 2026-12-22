"""Report figures from results/. Soar is added as soon as its runs exist.

Usage:  python -m analysis.plots
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from analysis.criteria import LAST_PRACTICE_BLOCK, RESULTS, SUMMARY, load, practice, relative_cost

FIGURES = RESULTS / "figures"
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
# Each condition keeps its colour in every figure.
COLORS = {
    ("actr", "on"): "#257de0",
    ("soar", "on"): "#f47230",
    ("actr", "off"): "#00b894",
    ("soar", "off"): "#f2a600",
}
NAMES = {"actr": "ACT-R", "soar": "Soar"}
EXAMPLE = "near mid dry"  # the situation used in the worked trace

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 10,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": GRID,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "lines.linewidth": 2,
        "lines.solid_capstyle": "round",
        "figure.dpi": 100,
        "savefig.dpi": 300,
    }
)
MARKER = {"marker": "o", "markersize": 6, "markeredgecolor": "white", "markeredgewidth": 1}


def save(figure: plt.Figure, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    figure.savefig(FIGURES / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print(f"results/figures/{name}.png")


def practice_curve(data: pd.DataFrame) -> None:
    """Figure 1: relative cost per block, with the wet transfer block set apart."""
    table = relative_cost(data)
    figure, axis = plt.subplots(figsize=(6.6, 3.7))
    for (arch, condition), color in COLORS.items():
        rows = table[(table["architecture"] == arch) & (table["condition"] == condition)]
        if rows.empty:
            continue
        dry = rows[rows["block"] <= LAST_PRACTICE_BLOCK]
        wet = rows[rows["block"] > LAST_PRACTICE_BLOCK]
        name = f"{NAMES[arch]}, learning {condition}"
        low, high = dry["relative"] - dry["relative_sd"], dry["relative"] + dry["relative_sd"]
        axis.fill_between(dry["block"], low, high, color=color, alpha=0.1, linewidth=0)
        axis.plot(dry["block"], dry["relative"], color=color, label=name, **MARKER)
        axis.annotate(
            f"{dry['relative'].iloc[-1]:.0f}%",
            (LAST_PRACTICE_BLOCK, dry["relative"].iloc[-1]),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
        )
        if not wet.empty:
            axis.plot(wet["block"] + 0.6, wet["relative"], color=color, **MARKER)
            axis.annotate(
                f"{wet['relative'].iloc[0]:.0f}%",
                (wet["block"].iloc[0] + 0.6, wet["relative"].iloc[0]),
                xytext=(8, 0),
                textcoords="offset points",
                va="center",
            )
    axis.axhline(60, color=MUTED, linewidth=1.5, linestyle=(0, (4, 2.7)), zorder=1)
    axis.text(1, 57.5, "K2 target: 60% in block 10", color=MUTED, va="top", fontsize=9)
    axis.set(ylim=(0, 135), xlim=(0.6, 12.3), xlabel="Block (40 decisions each)")
    axis.set_ylabel("Decision cost (% of block 1)")
    axis.set_xticks([*range(1, 11), 11.6], [*map(str, range(1, 11)), "wet road"])
    axis.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncol=2)
    save(figure, "fig1_practice_curve")


def encounter_curve(data: pd.DataFrame) -> None:
    """Figure 2: cost of one conflict situation by encounter, one panel per model."""
    trials = practice(data)
    trials = trials[
        trials["deliberate"] & (trials["condition"] == "on") & (trials["situation"] == EXAMPLE)
    ].copy()
    keys = ["architecture", "seed"]
    trials["encounter"] = trials.groupby(keys).cumcount() + 1
    archs = [a for a in ("soar", "actr") if (trials["architecture"] == a).any()]
    figure, axes = plt.subplots(1, len(archs), figsize=(1.2 + 4.8 * len(archs), 3.5), squeeze=False)
    for axis, arch in zip(axes[0], archs, strict=True):
        rows = trials[trials["architecture"] == arch]
        color = COLORS[arch, "on"]
        for _, run in rows.groupby("seed"):
            axis.plot(run["encounter"], run["cost"], color=color, alpha=0.22, linewidth=1)
        complete = rows.groupby("encounter")["seed"].nunique() == rows["seed"].nunique()
        mean = rows.groupby("encounter")["cost"].mean()[complete]
        axis.plot(mean.index, mean, color=color, **MARKER)
        for x in (mean.index[0], mean.index[-1]):
            axis.annotate(
                f"{mean[x]:,.0f}",
                (x, mean[x]),
                xytext=(0, 9),
                textcoords="offset points",
                ha="center",
            )
        axis.set(ylim=(0, None), xlabel="Encounter with the same situation")
        axis.yaxis.set_major_formatter("{x:,.0f}")
        axis.set_ylabel("Response time (ms)" if arch == "actr" else "Decision cycles")
        axis.set_xticks(range(1, int(rows["encounter"].max()) + 1))
        axis.set_title(f"{NAMES[arch]}: mean of all runs (thin lines: single runs)", loc="left",
                       fontsize=10)  # fmt: skip
    save(figure, "fig2_single_situation")


def long_practice() -> None:
    """Exploratory figure: how many facts are still retrieved, over 40 blocks."""
    path = SUMMARY / "exploratory_long_practice.csv"
    if not path.exists():
        return
    table = pd.read_csv(path)
    figure, axis = plt.subplots(figsize=(6.6, 3.5))
    series = [
        (2, "two retrievals (deliberate)", "#257de0"),
        (1, "one retrieval", "#f47230"),
        (0, "no retrieval (automatic)", "#00b894"),
    ]
    for n, name, color in series:
        share = 100 * table[f"share_{n}_retrievals"]
        axis.plot(table["block"], share, color=color, label=name)
        axis.plot(table["block"].iloc[-1:], share.iloc[-1:], color=color, **MARKER)
        axis.annotate(
            f"{share.iloc[-1]:.0f}%",
            (table["block"].iloc[-1], share.iloc[-1]),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
        )
    axis.axvline(LAST_PRACTICE_BLOCK, color=MUTED, linewidth=1.5, linestyle=(0, (4, 2.7)), zorder=1)
    axis.text(10.5, 103, "end of main experiment", color=MUTED, fontsize=9, va="top")
    axis.set(ylim=(0, 105), xlim=(0.5, 42.5), xlabel="Block (40 decisions each)")
    axis.set_ylabel("Share of conflict decisions (%)")
    axis.legend(frameon=False, loc="lower left", bbox_to_anchor=(-0.01, 1), ncol=3, fontsize=9,
                columnspacing=1.2)  # fmt: skip
    save(figure, "figA_long_practice")


def main() -> None:
    data = load()
    practice_curve(data)
    encounter_curve(data)
    long_practice()


if __name__ == "__main__":
    main()

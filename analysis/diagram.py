"""Information flow in the ACT-R model, arranged by CoALA component.

Usage:  python -m analysis.diagram
"""

from __future__ import annotations

from analysis.plots import INK, MUTED, plt, save

FLOW, LEARNING = "#257de0", "#c2500f"
# (left, bottom, width, height), title, content
BOXES = [
    ((0.0, 2.2, 2.3, 1.3), "Input", "gap ahead, second gap,\nspeed"),
    ((0.0, 0.2, 2.3, 1.3), "External action", "key press: go, wait\nor change lane"),
    ((3.7, 4.2, 3.7, 1.3), "Procedural memory", "16 hand-written rules\n+ compiled rules"),
    (
        (3.7, 1.1, 3.7, 1.9),
        "Working memory",
        "imaginal buffer: situation\ngoal buffer: control state\nretrieval buffer: current fact",
    ),
    ((8.7, 1.35, 2.8, 1.4), "Semantic memory", "27 facts: is this gap\nsafe at this speed?"),
]


def main() -> None:
    figure, axis = plt.subplots(figsize=(7.8, 4.2))
    axis.set(xlim=(-0.6, 11.6), ylim=(-0.3, 5.7))
    axis.axis("off")

    def arrow(start, end, color=FLOW, style="-"):
        look = {"arrowstyle": "-|>", "color": color, "linewidth": 1.5, "linestyle": style}
        look |= {"shrinkA": 0, "shrinkB": 0, "mutation_scale": 12}
        axis.annotate("", xy=end, xytext=start, arrowprops=look)

    def label(x, y, text, color=INK, ha="center"):
        axis.text(x, y, text, color=color, ha=ha, va="center", fontsize=8)

    for (x, y, width, height), title, content in BOXES:
        look = {"facecolor": "#f5f7fa", "edgecolor": MUTED, "linewidth": 1}
        axis.add_patch(plt.Rectangle((x, y), width, height, **look))
        middle = x + width / 2
        axis.text(middle, y + height - 0.15, title, ha="center", va="top", weight="bold", size=8.5)
        axis.text(middle, y + (height - 0.4) / 2, content, ha="center", va="center", size=8)

    # One decision
    arrow((2.3, 2.7), (3.7, 2.7))
    label(3.0, 2.9, "1 perceive")
    arrow((4.8, 3.0), (4.8, 4.2))
    label(4.7, 3.6, "2 match", ha="right")
    arrow((6.0, 4.2), (6.0, 3.0))
    label(6.1, 3.6, "3 fire the rule with\nthe highest utility", ha="left")
    arrow((7.4, 2.35), (8.7, 2.35))
    label(8.05, 2.55, "4 request")
    arrow((8.7, 1.75), (7.4, 1.75))
    label(8.05, 1.55, "5 retrieve")
    arrow((3.7, 1.3), (2.3, 1.3))
    label(3.0, 1.1, "6 respond")

    # Learning
    axis.plot([0, -0.45, -0.45], [0.85, 0.85, 4.85], color=LEARNING, linewidth=1.5, linestyle="--")
    arrow((-0.45, 4.85), (3.7, 4.85), LEARNING, "--")
    label(1.6, 5.2, "utility learning:\nreward after the response", LEARNING)
    arrow((7.95, 4.85), (7.4, 4.85), LEARNING, "--")
    compilation = (
        "production compilation:\ntwo successive rules become\none, with the fact built in"
    )
    label(8.05, 4.85, compilation, LEARNING, "left")
    arrow((10.1, 0.85), (10.1, 1.35), LEARNING, "--")
    label(10.1, 0.5, "base-level learning:\neach use speeds up retrieval", LEARNING)
    save(figure, "fig0_actr_model")


if __name__ == "__main__":
    main()

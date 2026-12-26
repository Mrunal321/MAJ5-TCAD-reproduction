"""Render the two supplement figures and the larger-width table from CSVs."""

import csv
import os
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT = Path(
    os.environ.get("MAJ5_OUTPUT", Path(__file__).resolve().parents[1] / "build")
).resolve()
METHODS = ("HW_TH", "FB", "MAJ5")
LABELS = ("HW+TH", "FB", "MAJ5")
COLORS = ("#557D9F", "#D09143", "#288067")
HATCHES = ("", "//", "..")


def read(name):
    with (ROOT / "data" / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


def style(axis):
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", color="0.88", linewidth=0.5)
    axis.set_axisbelow(True)


def save(figure, name):
    figure.savefig(ROOT / "figures" / name, bbox_inches="tight", pad_inches=0.025)
    plt.close(figure)


plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42})
support = Counter(
    (row["method"], int(row["effective_support"])) for row in read("lut_support.csv")
)
fig = plt.figure(figsize=(7.0, 2.35), layout="constrained")
grid = fig.add_gridspec(2, 2, height_ratios=(0.13, 1), width_ratios=(2.35, 1))
legend_axis = fig.add_subplot(grid[0, :])
legend_axis.axis("off")
overview = fig.add_subplot(grid[1, 0])
detail = fig.add_subplot(grid[1, 1])

for ax, supports, title, limit in (
    (overview, (2, 3, 4, 5, 6), "All observed support sizes", 720),
    (detail, (2, 4), "Detail for support 2 and 4", 26),
):
    for i, (method, name, color) in enumerate(zip(METHODS, LABELS, COLORS)):
        positions = [index + (i - 1) * 0.30 for index in range(len(supports))]
        values = [support[method, size] for size in supports]
        ax.bar(
            positions,
            values,
            width=0.245,
            color=color,
            edgecolor="0.25",
            linewidth=0.55,
            hatch=HATCHES[i],
            label=name,
        )
        for x, size, value in zip(positions, supports, values):
            if ax is detail or size not in (2, 4):
                ax.annotate(
                    str(value),
                    (x, value),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=9 if ax is detail else 8,
                )
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold")
    ax.set(
        xlabel="Effective input support (signals)",
        ylabel="Logical LUT cells",
        ylim=(0, limit),
    )
    ax.set_xticks(range(len(supports)), supports)
    ax.set_xlim(-0.52, len(supports) - 0.48)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
    style(ax)

legend_axis.legend(
    *overview.get_legend_handles_labels(),
    loc="center",
    ncols=3,
    frameon=False,
    fontsize=9.5,
)
save(fig, "lut_support.pdf")

lanes = (8, 16, 32, 64)
hdc = {
    (int(float(row["lanes"])), row["method"]): row
    for row in read("hdc_resources.csv")
    if int(float(row["n"])) == 31 and int(float(row["dimension"])) == 4096
}
fig = plt.figure(figsize=(7.0, 2.40), layout="constrained")
grid = fig.add_gridspec(2, 2, height_ratios=(0.13, 1))
legend_axis = fig.add_subplot(grid[0, :])
legend_axis.axis("off")
area_axis = fig.add_subplot(grid[1, 0])
delay_axis = fig.add_subplot(grid[1, 1])
for ax, field, title, unit, limit, number_format in (
    (
        area_axis,
        "post_route_slice_luts",
        "(a) Occupied Slice LUTs",
        "Slice LUT count",
        3000,
        "%.0f",
    ),
    (
        delay_axis,
        "post_route_internal_datapath_delay_ns",
        "(b) Routed datapath delay",
        "Delay (ns)",
        14.0,
        "%.3f",
    ),
):
    for i, (method, name, color) in enumerate(zip(METHODS, LABELS, COLORS)):
        positions = [index + (i - 1) * 0.31 for index in range(len(lanes))]
        values = [float(hdc[lane, method][field]) for lane in lanes]
        bars = ax.bar(
            positions,
            values,
            width=0.25,
            color=color,
            edgecolor="0.25",
            linewidth=0.55,
            hatch=HATCHES[i],
            label=name,
        )
        ax.bar_label(bars, fmt=number_format, padding=3, fontsize=8, rotation=90)
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold")
    ax.set(xlabel="Parallel lanes", ylabel=unit, ylim=(0, limit))
    ax.set_xticks(range(len(lanes)), lanes)
    ax.set_xlim(-0.52, len(lanes) - 0.48)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
    style(ax)

legend_axis.legend(
    *area_axis.get_legend_handles_labels(),
    loc="center",
    ncols=3,
    frameon=False,
    fontsize=9.5,
)
save(fig, "hdc_lanes.pdf")

routes = {(int(row["n"]), row["method"]): row for row in read("large_routes.csv")}
lines = [
    r"\begin{center}\small",
    r"\captionof{table}{Larger-width Artix-7 routes at a 20 ns clock target.}\label{tab:large}",
    r"\begin{tabular}{@{}rrrrrrr@{}}\toprule",
    r"& \multicolumn{3}{c}{Occupied Slice LUTs} & \multicolumn{3}{c}{Routed delay (ns)} \\",
    r"\cmidrule(lr){2-4}\cmidrule(l){5-7}",
    r"$n$ & HW+TH & FB & MAJ5 & HW+TH & FB & MAJ5 \\ \midrule",
]
for width in (127, 255, 511, 1001):
    values = [
        routes[width, method][field]
        for field in ("slice_luts", "delay_ns")
        for method in METHODS
    ]
    lines.append(
        " & ".join(
            [str(width), *values[:3], *(f"{float(item):.3f}" for item in values[3:])]
        )
        + r" \\"
    )
lines += [r"\bottomrule\end{tabular}", r"\end{center}"]
(ROOT / "tables" / "large_routes.tex").write_text("\n".join(lines) + "\n")

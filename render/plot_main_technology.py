"""Regenerate Fig. 4 of the MAJ5 manuscript export ending in (14).pdf."""

import csv
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(
    os.environ.get("MAJ5_OUTPUT", Path(__file__).resolve().parents[1] / "build")
).resolve()
METHODS = ("HW_TH", "FB", "MAJ5")
LABELS = {"HW_TH": "HW+TH", "FB": "FB", "MAJ5": "MAJ5"}
COLORS = {
    "HW_TH": "#557D9F",
    "FB": "#D09143",
    "MAJ5": "#288067",
    "CG2025_k5": "#98615B",
    "CG2025_k9": "#4D949E",
}


def read(name):
    with (ROOT / "data" / name).open(newline="") as f:
        return list(csv.DictReader(f))


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2, lw=0.5)
    ax.set_axisbelow(True)


def plot_canonical(ax):
    totals = {
        (row["method"], int(row["k"])): int(row["lut_count_sum"])
        for row in read("tech_lut_size_aggregate.csv")
        if row["flow"] == "optimized"
    }
    capacities = range(3, 9)
    for method, marker, line in zip(METHODS, "os^", ("-", "--", ":")):
        values = [totals[method, capacity] for capacity in capacities]
        ax.plot(
            capacities,
            values,
            color=COLORS[method],
            marker=marker,
            ms=3,
            lw=1.2,
            ls=line,
            label=LABELS[method],
        )
    ax.set_title("(a) Optimized canonical LUT mapping", loc="left")
    ax.set_xlabel("LUT input capacity, $K$")
    ax.set_ylabel("Total LUT count")
    ax.set_xticks(capacities)
    ax.legend(ncol=3, frameon=False, fontsize=8.5, loc="upper right")
    clean(ax)


def plot_direct_mig(ax):
    totals = {
        (row["state"], row["method"]): row
        for row in read("tech_mig_to_lut_aggregate.csv")
        if row["k"] == "6"
    }
    states = ("raw", "light", "strong")
    x = np.arange(3)
    bars = (
        ("FB", "mig_nodes_sum", "", -0.285),
        ("MAJ5", "mig_nodes_sum", "", -0.105),
        ("FB", "lut_count_sum", "///", 0.105),
        ("MAJ5", "lut_count_sum", "///", 0.285),
    )
    for method, field, hatch, offset in bars:
        values = [int(totals[state, method][field]) for state in states]
        group = ax.bar(
            x + offset,
            values,
            width=0.17,
            color=COLORS[method],
            hatch=hatch,
            edgecolor="#303030",
            linewidth=0.65,
        )
        ax.bar_label(group, fmt="%d", padding=1, fontsize=8.5, rotation=90)
    ax.set_xticks(x, ["Raw", "Light", "Strong"])
    ax.set_ylabel("Total count (log scale)")
    ax.set_yscale("log")
    ax.set_ylim(500, 100000)
    ax.set_title("(b) Native MIG and direct LUT6 mapping", loc="left")
    handles = [
        Patch(facecolor=COLORS["FB"], label="FB"),
        Patch(facecolor=COLORS["MAJ5"], label="MAJ5"),
        Patch(facecolor="gray", label="MIG nodes"),
        Patch(facecolor="gray", edgecolor="#303030", hatch="///", label="LUT6s"),
    ]
    ax.legend(handles=handles, ncol=4, frameon=False, fontsize=8.5, loc="upper right")
    clean(ax)


def plot_artix7(ax):
    totals = {row["method"]: row for row in read("independent_summary.csv")}
    methods = ("HW_TH", "FB", "CG2025_k5", "CG2025_k9", "MAJ5")
    for i, method in enumerate(methods):
        for offset, field, filled in (
            (-0.18, "logical_lut_cells_sum", False),
            (0.18, "slice_luts_sum", True),
        ):
            value = int(float(totals[method][field]))
            group = ax.bar(
                i + offset,
                value,
                width=0.34,
                facecolor=COLORS[method] if filled else "none",
                edgecolor=COLORS[method],
                lw=1,
            )
            ax.bar_label(group, fmt="%d", padding=1, fontsize=8.5, rotation=90)
    ax.set_xticks(range(5), ["HW+TH", "FB", "CG ($k=5$)", "CG ($k=9$)", "MAJ5"])
    ax.tick_params(axis="x", labelsize=8.5)
    ax.set_ylabel("Total LUT count ($K=6$)")
    ax.set_ylim(0, 2100)
    ax.set_title("(c) Artix-7 logical and physical LUT counts", loc="left")
    handles = [
        Patch(facecolor="none", edgecolor="gray", label="Logical LUT cells"),
        Patch(facecolor="gray", label="Slice LUTs"),
    ]
    ax.legend(handles=handles, frameon=False, ncol=2, fontsize=8.5)
    clean(ax)


def plot_families(ax):
    totals = {
        (row["family"], row["method"]): int(float(row["aggregate_resources"]))
        for row in read("tech_cross_fpga_aggregate.csv")
    }
    x = np.arange(3) * 1.35
    families = ("artix7", "ultrascale_plus", "ecp5")
    for i, (method, hatch) in enumerate(zip(METHODS, ("", "//", ".."))):
        values = [totals[family, method] for family in families]
        group = ax.bar(
            x + (i - 1) * 0.21,
            values,
            width=0.19,
            color=COLORS[method],
            edgecolor="#303030",
            linewidth=0.6,
            hatch=hatch,
            label=LABELS[method],
        )
        ax.bar_label(group, fmt="%d", padding=1, fontsize=8.5, rotation=90)
    ax.set_xticks(
        x,
        [
            "Artix-7\nSlice LUTs ($K=6$)",
            "UltraScale+\nCLB LUTs ($K=6$)",
            "ECP5\nTRELLIS_COMB",
        ],
    )
    ax.set_ylabel("Total occupied resources")
    ax.set_ylim(0, 4300)
    ax.set_title("(d) Native FPGA resource counts", loc="left")
    ax.legend(frameon=False, ncol=3, fontsize=8.5)
    clean(ax)


def main():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.labelsize": 10,
            "pdf.fonttype": 42,
        }
    )
    fig, axes = plt.subplots(2, 2, figsize=(9, 4.4), layout="constrained")
    for ax, plot in zip(
        axes.flat, (plot_canonical, plot_direct_mig, plot_artix7, plot_families)
    ):
        plot(ax)
    fig.savefig(
        ROOT / "figures" / "technology_applicability_absolute_counts.pdf",
        bbox_inches="tight",
        pad_inches=0.015,
    )
    plt.close(fig)


if __name__ == "__main__":
    main()

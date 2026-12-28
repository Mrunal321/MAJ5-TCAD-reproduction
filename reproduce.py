#!/usr/bin/env python3
"""Run the experiments for the MAJ5 paper and supplement."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from experiments.aggregate import derive_plot_data
from experiments.countergraph import check_author_counts
from experiments.fpga import run_artix, run_clock, run_ecp5, run_large_routes, run_ultrascale
from experiments.hdc import run_hdc
from experiments.logic import run_abc, run_asic, run_mig
from experiments.structure import run_structure
from experiments.workflow import LARGE_WIDTHS, REPO, ROUTE_WIDTHS, WIDTHS, validate_inputs

EXPERIMENTS = (
    "structure",
    "abc",
    "mig",
    "artix7",
    "large",
    "ultrascale",
    "ecp5",
    "clock",
    "asic",
    "hdc",
    "power",
)


def render(root):
    derive_plot_data(root, strict=True)
    for name in ("figures", "tables"):
        (root / name).mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ, MAJ5_OUTPUT=str(root))
    for script in ("rebuild_tables.py", "make_figures.py", "plot_main_technology.py"):
        subprocess.run(
            [sys.executable, REPO / "render" / script], env=environment, check=True
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "experiments",
        metavar="EXPERIMENT",
        nargs="+",
        help="all, render, check-inputs, or any of " + ", ".join(EXPERIMENTS),
    )
    parser.add_argument(
        "--jobs", type=int, default=4, help="parallel cases per experiment (default: 4)"
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="output directory (default: build/ in this repository)",
    )
    parser.add_argument(
        "--width",
        action="append",
        type=int,
        help="limit a test run to a width, repeatable",
    )
    parser.add_argument("--genlib-dir", type=Path, default=os.getenv("MAJ5_GENLIB_DIR"))
    parser.add_argument(
        "--countergraph-reference",
        type=Path,
        help="optional author tcad.json for operation-count verification",
    )
    args = parser.parse_args()
    names = set(args.experiments)
    unknown = names - {*EXPERIMENTS, "all", "render", "check-inputs"}
    if unknown:
        parser.error("Unknown experiment(s): " + ", ".join(sorted(unknown)))
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if args.width and (args.output is None or names.intersection({"all", "render"})):
        parser.error(
            "A width-limited run requires its own --output and cannot use all or render."
        )
    if args.width and not set(args.width) <= {*WIDTHS, *LARGE_WIDTHS, *ROUTE_WIDTHS}:
        parser.error("At least one width is outside the publication cohort.")
    root = (args.output or (REPO / "build")).resolve()
    widths = tuple(n for n in WIDTHS if not args.width or n in args.width)
    larger = tuple(n for n in LARGE_WIDTHS if not args.width or n in args.width)
    routed = tuple(n for n in ROUTE_WIDTHS if not args.width or n in args.width)
    genlibs = args.genlib_dir.resolve() if args.genlib_dir is not None else None
    selected = set(EXPERIMENTS) if "all" in names else names
    runs = {
        "structure": lambda: run_structure(root, widths, larger),
        "abc": lambda: run_abc(root, widths, args.jobs),
        "mig": lambda: run_mig(root, widths, args.jobs),
        "artix7": lambda: run_artix(root, widths, args.jobs),
        "large": lambda: run_large_routes(root, routed, args.jobs),
        "ultrascale": lambda: run_ultrascale(root, widths, args.jobs),
        "ecp5": lambda: run_ecp5(root, widths, args.jobs),
        "clock": lambda: run_clock(root, widths, args.jobs),
        "asic": lambda: run_asic(root, widths, args.jobs, genlibs),
        "hdc": lambda: run_hdc(root, widths, args.jobs),
        "power": lambda: run_hdc(root, widths, args.jobs, include_power=True),
    }
    if "check-inputs" in names:
        validate_inputs()
        print("All benchmark inputs match their checksums.", flush=True)
    for name in EXPERIMENTS:
        if name in selected and not (name == "hdc" and "power" in selected):
            print(f"Running {name} → {root / 'data'}", flush=True)
            runs[name]()
    if args.countergraph_reference:
        check_author_counts(
            root / "data/counter_graph_operation_audit.csv", args.countergraph_reference
        )
    if "render" in names:
        render(root)
    elif selected.intersection(EXPERIMENTS):
        derive_plot_data(root)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))

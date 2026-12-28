"""Vivado and nextpnr experiments for the paper's registered majority circuits."""

import json
from itertools import product

from .ecp5_cone import routed_cec
from .lut_inventory import analyze_inventory
from .routed_sim import routed_simulation, vectors
from .workflow import (
    ARTIX,
    METHODS,
    PRIMARY,
    REPO,
    ROUTE_WIDTHS,
    ULTRASCALE,
    binary,
    circuit,
    csvwrite,
    jobs,
    quoted,
    read_csv,
    route_metrics,
    run,
    sha,
    vivado,
    yosys,
)

ARTIX_FLOW = REPO / "flows/artix7.tcl"
CROSS_FLOW = REPO / "flows/cross_vivado.tcl"
TOP = {
    "HW_TH": "maj_baseline_strict",
    "FB": "maj_fb",
    "MAJ5": "maj5_folded",
    "CG2025_k5": "construction",
    "CG2025_k9": "construction",
    "Selection4OE": "construction",
    "BDD_general": "testa",
    "BDD_small": "testa",
}
SUPPORT_FIELDS = (
    "n",
    "method",
    "effective_support",
    "nominal_inputs",
    "encoder_function",
    "five_group_plus_foreign_signal",
)
PAIR_FIELDS = (
    "n",
    "method",
    "slot",
    "same_encoder_verified",
    "shared_net_count",
    "function_a",
    "function_b",
)
ATTR_FIELDS = ("n", "method", "function", "group", "physical_slot", "polarity")
TIMING_WIDTHS = (15, 31, 47, 61)


def vivado_batch(flow, directory, label, args, timeout=2400):
    return run(
        [
            vivado(),
            "-mode",
            "batch",
            "-nojournal",
            "-nolog",
            "-notrace",
            "-source",
            flow,
            "-tclargs",
            *args,
        ],
        directory,
        label,
        timeout=timeout,
    )


def route(n, method, directory, period=20, part=ARTIX, flow=ARTIX_FLOW):
    marker = directory / "route_input_hashes.json"
    source = circuit(n, method)
    core, registered = source / "core.v", source / "registered.v"
    config = dict(
        flow=sha(flow),
        core=sha(core),
        registered=sha(registered),
        period=period,
        part=part,
        vivado=str(vivado()),
    )
    if not marker.exists() or json.loads(marker.read_text()) != config:
        marker.unlink(missing_ok=True)
        vivado_batch(
            flow,
            directory,
            "vivado",
            [
                core,
                f"{TOP[method]}_{n}",
                registered,
                directory,
                period,
                part,
                int(flow == ARTIX_FLOW),
            ],
        )
        metrics, utilization = route_metrics(directory)
        if int(metrics["ff_cells"]) != n + 1:
            raise RuntimeError(f"Incorrect registered boundary in {directory}")
        marker.write_text(json.dumps(config, indent=2) + "\n")
    else:
        metrics, utilization = route_metrics(directory)
    return metrics, utilization


def inspect_routes(root, instances, workers):
    def extract(batch):
        number, cases = batch
        where = root / "runs/inventory" / f"batch{number}"
        where.mkdir(parents=True, exist_ok=True)
        tasks = where / "tasks.tsv"
        tasks.write_text(
            "".join(
                f"{d / 'routed.dcp'}\t{d / 'inventory'}\n" for _, _, d, _, _ in cases
            )
        )
        vivado_batch(REPO / "flows/physical_extract.tcl", where, "extract", [tasks])
        return [
            analyze_inventory(n, m, d / "inventory", metrics, count)
            for n, m, d, metrics, count in cases
        ]

    partitions = min(workers, len(instances))
    batches = [(i, instances[i::partitions]) for i in range(partitions)]
    result = jobs(extract, batches, workers)
    indexed = {}
    for (_, cases), rows in zip(batches, result, strict=True):
        for (n, method, *_), row in zip(cases, rows, strict=True):
            indexed[n, method] = row
    return indexed


def cross_row(n, method, family, part, resource, metrics, count, cec):
    setup, hold = metrics["setup_slack_ns"], metrics.get("hold_slack_ns", "")
    timing_met = float(setup) >= 0 and (hold == "" or float(hold) >= 0)
    return dict(
        n=n,
        method=method,
        family=family,
        part=part,
        resource=resource,
        physical_luts=count,
        delay_ns=metrics["delay_ns"],
        setup_slack_ns=setup,
        hold_slack_ns=hold,
        timing_met=timing_met,
        cec_status=cec,
    )


def run_artix(root, widths, workers):
    data = root / "data"
    work = root / "runs/artix7"
    model_dir = vivado().parent.parent / "data/verilog/src"
    if not (model_dir / "glbl.v").exists():
        raise RuntimeError(f"Vivado simulation models were not found in {model_dir}.")
    vector_paths = {}
    for n in widths:
        path = work / "vectors" / f"n{n}.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        vector_paths[n] = vectors(n, path)

    def one(case):
        n, m = case
        where = work / f"n{n}" / m / "p20"
        metrics, utilization = route(n, m, where)
        count = utilization(r"Slice LUTs\*?")
        sim = routed_simulation(n, where, vector_paths[n], model_dir)
        delay = float(metrics["delay_ns"])
        setup, hold = float(metrics["setup_slack_ns"]), float(metrics["hold_slack_ns"])
        record = dict(
            n=n,
            method=m,
            status="PASS",
            simulation="PASS",
            simulation_vectors=sim,
            device=ARTIX,
            period_ns=20,
            post_route_slice_luts=count,
            post_route_lut_cells=int(metrics["lut_cells"]),
            post_route_occupied_slices=utilization("Slice"),
            post_route_logic_levels=int(metrics["logic_levels"]),
            post_route_delay_ns=delay,
            post_route_adp_lut_ns=count * delay,
            post_route_setup_slack_ns=setup,
            post_route_hold_slack_ns=hold,
            post_route_setup_met=setup >= 0,
            post_route_hold_met=hold >= 0,
            source_rtl_sha256=sha(circuit(n, m) / "core.v"),
        )
        return record, (n, m, where, metrics, count)

    cases = list(product(widths, METHODS)) + [
        (n, "BDD_small") for n in widths if n in (5, 7, 9)
    ]
    routed = jobs(one, cases, workers)
    csvwrite(
        data / "physical.csv", (r for r, _ in routed if r["method"] != "BDD_small")
    )
    csvwrite(
        data / "bdd_small_physical.csv",
        (r for r, _ in routed if r["method"] == "BDD_small"),
        (
            "n",
            "method",
            "simulation",
            "simulation_vectors",
            "post_route_slice_luts",
            "post_route_delay_ns",
        ),
    )
    primary_routes = [case for r, case in routed if r["method"] in PRIMARY]
    inspected = inspect_routes(root, primary_routes, workers)
    csvwrite(
        data / "artix7_per_width.csv",
        (
            cross_row(
                n,
                m,
                "artix7",
                ARTIX,
                "occupied Slice LUT resources",
                metrics,
                count,
                inspected[n, m][0],
            )
            for n, m, _, metrics, count in primary_routes
        ),
    )
    for index, filename, fields in [
        (1, "tech_actual_bel_pairs", PAIR_FIELDS),
        (2, "lut_support", SUPPORT_FIELDS),
        (3, "tech_encoder_function_attribution", ATTR_FIELDS),
    ]:
        csvwrite(
            data / (filename + ".csv"),
            (row for inspection in inspected.values() for row in inspection[index]),
            fields,
        )


def run_large_routes(root, widths, workers):
    def one(case):
        n, m = case
        where = root / "runs/large" / f"n{n}" / m
        metrics, utilization = route(n, m, where)
        core = circuit(n, m)
        return dict(
            n=n,
            method=m,
            slice_luts=utilization(r"Slice LUTs\*?"),
            delay_ns=metrics["delay_ns"],
            setup_slack_ns=metrics["setup_slack_ns"],
            hold_slack_ns=metrics["hold_slack_ns"],
            part=ARTIX,
            period_ns=20,
            rtl_sha256=sha(core / "core.v"),
            wrapper_sha256=sha(core / "registered.v"),
            tcl_sha256=sha(ARTIX_FLOW),
        )

    selected = [n for n in widths if n in ROUTE_WIDTHS]
    csvwrite(
        root / "data/large_routes.csv", jobs(one, product(selected, PRIMARY), workers)
    )


def run_clock(root, widths, workers):
    artix = root / "data/physical.csv"
    baseline = (
        {(int(r["n"]), r["method"]): r for r in read_csv(artix)}
        if artix.exists()
        else {}
    )
    selected = [n for n in widths if n in TIMING_WIDTHS]

    def one(case):
        n, m, period = case
        if period == 20 and (n, m) in baseline:
            r = baseline[n, m]
            return dict(
                n=n,
                method=m,
                period_ns=period,
                physical_luts=r["post_route_slice_luts"],
                delay_ns=r["post_route_delay_ns"],
                setup_slack_ns=r["post_route_setup_slack_ns"],
                hold_slack_ns=r["post_route_hold_slack_ns"],
            )
        where = root / "runs/clock" / f"n{n}" / m / f"p{period}"
        metrics, utilization = route(
            n, m, where, period, flow=ARTIX_FLOW if period == 20 else CROSS_FLOW
        )
        return dict(
            n=n,
            method=m,
            period_ns=period,
            physical_luts=utilization(r"Slice LUTs\*?"),
            **{k: metrics[k] for k in ("delay_ns", "setup_slack_ns", "hold_slack_ns")},
        )

    cases = product(selected, PRIMARY, (8, 10, 12, 15, 20))
    csvwrite(
        root / "data/tech_timing_constraint_sensitivity_complete.csv",
        jobs(one, cases, workers),
    )


def run_ultrascale(root, widths, workers):
    def one(case):
        n, m = case
        where = root / "runs/ultrascale_plus" / f"n{n}" / m
        metrics, utilization = route(n, m, where, part=ULTRASCALE, flow=CROSS_FLOW)
        return n, m, where, metrics, utilization(r"CLB LUTs\*?")

    routed = jobs(one, product(widths, PRIMARY), workers)
    inspected = inspect_routes(root, routed, workers)
    csvwrite(
        root / "data/ultrascale_plus_per_width.csv",
        (
            cross_row(
                n,
                m,
                "ultrascale_plus",
                ULTRASCALE,
                "occupied CLB LUT resources",
                metrics,
                count,
                inspected[n, m][0],
            )
            for n, m, _, metrics, count in routed
        ),
    )


def run_ecp5(root, widths, workers):
    nextpnr = binary("NEXTPNR_ECP5_BIN", "nextpnr-ecp5")

    def one(case):
        n, m = case
        where = root / "runs/ecp5" / f"n{n}" / m
        design = where / "design.json"
        source = circuit(n, m) / "registered.v"
        cmd = f"read_verilog {quoted(source)}; synth_ecp5 -top reg_top -json {quoted(design)}"
        run([yosys(), "-Q", "-T", "-p", cmd], where, "synthesis")
        report_path = where / "report.json"
        run(
            [
                nextpnr,
                "--25k",
                "--package",
                "CABGA381",
                "--speed",
                6,
                "--json",
                design,
                "--out-of-context",
                "--freq",
                50,
                "--seed",
                1,
                "--threads",
                1,
                "--placer",
                "heap",
                "--router",
                "router1",
                "--timing-allow-fail",
                "--report",
                report_path,
                "--write",
                where / "routed.json",
                "--detailed-timing-report",
            ],
            where,
            "route",
        )
        report = json.loads(report_path.read_text())
        assert report["utilization"]["TRELLIS_FF"]["used"] == n + 1
        actual = report["fmax"]["clk"]["achieved"]
        paths = [
            p for p in report["critical_paths"] if p["from"] == p["to"] == "posedge clk"
        ]
        metrics = dict(
            delay_ns=max(sum(s["delay"] for s in p["path"]) for p in paths),
            setup_slack_ns=20 - 1000 / actual,
        )
        cec = routed_cec(n, m, where)
        return cross_row(
            n,
            m,
            "ecp5",
            "LFE5U-25F-6CABGA381",
            "TRELLIS_COMB occupied resources",
            metrics,
            report["utilization"]["TRELLIS_COMB"]["used"],
            cec,
        )

    csvwrite(
        root / "data/ecp5_per_width.csv", jobs(one, product(widths, PRIMARY), workers)
    )

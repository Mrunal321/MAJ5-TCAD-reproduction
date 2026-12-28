"""Derive plot source CSVs and manuscript summaries from the rerun data."""

from collections import Counter, defaultdict
from decimal import Decimal
from statistics import geometric_mean, mean

from .workflow import METHODS, PRIMARY, csvwrite, read_csv


def group(rows, fields):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[f] for f in fields)].append(row)
    return groups


def measurements(rows, fields):
    columns = {}
    for field in fields:
        values = [int(r[field]) for r in rows]
        columns.update(
            {
                f"{field}_sum": sum(values),
                f"{field}_mean": mean(values),
                f"{field}_max": max(values),
            }
        )
    return columns


def require(data, *names):
    paths = [data / (name + ".csv") for name in names]
    if not all(path.is_file() for path in paths):
        raise RuntimeError(
            "Missing input CSVs: "
            + ", ".join(path.name for path in paths if not path.is_file())
        )
    return [read_csv(path) for path in paths]


def derive_plot_data(root, strict=False):
    data = root / "data"
    if (data / "tech_lut_size_per_width.csv").exists():
        (capacity,) = require(data, "tech_lut_size_per_width")
        csvwrite(
            data / "tech_lut_size_aggregate.csv",
            (
                dict(
                    method=method,
                    k=k,
                    flow=flow,
                    widths=len(rows),
                    **measurements(rows, ("lut_count", "lut_depth")),
                )
                for (method, k, flow), rows in group(
                    capacity, ("method", "k", "flow")
                ).items()
            ),
        )

    if (data / "mig_to_lut.csv").exists():
        (mig,) = require(data, "mig_to_lut")
        csvwrite(
            data / "tech_mig_to_lut_aggregate.csv",
            (
                dict(
                    method=method,
                    k=k,
                    state=state,
                    widths=len(rows),
                    mig_nodes_sum=sum(int(r["mig_nodes"]) for r in rows),
                    mig_depth_mean=mean(int(r["mig_depth"]) for r in rows),
                    selected_cover_roots_sum=sum(int(r["cover_cells"]) for r in rows),
                    **measurements(rows, ("lut_count", "lut_depth")),
                )
                for (method, k, state), rows in group(
                    mig, ("method", "k", "state")
                ).items()
            ),
        )

    families = ("artix7", "ultrascale_plus", "ecp5")
    if strict or all(
        (data / f"{family}_per_width.csv").exists() for family in families
    ):
        cross = [
            r
            for rows in require(data, *(f"{family}_per_width" for family in families))
            for r in rows
        ]
        csvwrite(data / "tech_cross_fpga_per_width.csv", cross)
        summaries = group(cross, ("family", "method"))
        family_totals = []
        for (family, method), rows in summaries.items():
            refs = {
                m: {r["n"]: r for r in summaries[family, m]} for m in ("FB", "HW_TH")
            }
            pairs = [
                (int(r["physical_luts"]), int(refs["FB"][r["n"]]["physical_luts"]))
                for r in rows
            ]
            counts = Counter(
                (curr > baseline) - (curr < baseline) for curr, baseline in pairs
            )
            total = sum(x for x, _ in pairs)
            delays = [Decimal(r["delay_ns"]) for r in rows]
            family_totals.append(
                dict(
                    family=family,
                    method=method,
                    resource=rows[0]["resource"],
                    widths=len(rows),
                    aggregate_resources=total,
                    aggregate_adp=sum(
                        int(r["physical_luts"]) * delay
                        for r, delay in zip(rows, delays, strict=True)
                    ),
                    mean_delay_ns=mean(delays),
                    geomean_delay_ratio_to_FB=geometric_mean(
                        float(r["delay_ns"]) / float(refs["FB"][r["n"]]["delay_ns"])
                        for r in rows
                    ),
                    timing_met=sum(r["timing_met"] == "True" for r in rows),
                    wins_vs_FB=counts[-1],
                    ties_vs_FB=counts[0],
                    losses_vs_FB=counts[1],
                    **{
                        f"saving_vs_{m}_percent": 100
                        * (
                            1
                            - Decimal(total)
                            / sum(int(r["physical_luts"]) for r in base.values())
                        )
                        for m, base in refs.items()
                    },
                )
            )
        csvwrite(data / "tech_cross_fpga_aggregate.csv", family_totals)

    if strict or all(
        (data / f"{name}.csv").exists() for name in ("common_abc", "physical")
    ):
        abc, physical = require(data, "common_abc", "physical")
        optimized = [r for r in abc if r["flow"] == "optimized"]
        logic = {(r["n"], r["method"]): r for r in optimized}
        physical_index = {(r["n"], r["method"]): r for r in physical}
        paired = ("HW_TH", "FB", "CG2025_k5", "CG2025_k9", "MAJ5")
        widths = sorted({int(r["n"]) for r in physical})
        per_width = []
        for n in widths:
            record = {"n": n}
            for m in paired:
                record[f"{m}_ABC_LUT6"] = int(logic[str(n), m]["lut6"])
                record[f"{m}_Artix7_Slice_LUTs"] = int(
                    physical_index[str(n), m]["post_route_slice_luts"]
                )
            per_width.append(record)
        totals = {
            field: sum(r[field] for r in per_width)
            for field in per_width[0]
            if field != "n"
        }
        csvwrite(
            data / "manuscript_table_iv.csv", per_width + [dict(n="Total", **totals)]
        )

        summary = []
        for m in METHODS:
            physical_rows = [r for r in physical if r["method"] == m]
            abc_rows = [r for r in optimized if r["method"] == m]
            summary.append(
                dict(
                    method=m,
                    abc_lut6_sum=sum(int(r["lut6"]) for r in abc_rows),
                    abc_depth_mean=mean(int(r["depth"]) for r in abc_rows),
                    slice_luts_sum=sum(
                        int(r["post_route_slice_luts"]) for r in physical_rows
                    ),
                    logical_lut_cells_sum=sum(
                        int(r["post_route_lut_cells"]) for r in physical_rows
                    ),
                    occupied_slices_sum=sum(
                        int(r["post_route_occupied_slices"]) for r in physical_rows
                    ),
                    path_levels_mean=mean(
                        int(r["post_route_logic_levels"]) for r in physical_rows
                    ),
                    delay_mean_ns=mean(
                        Decimal(r["post_route_delay_ns"]) for r in physical_rows
                    ),
                    adp_sum=sum(
                        int(r["post_route_slice_luts"])
                        * Decimal(r["post_route_delay_ns"])
                        for r in physical_rows
                    ),
                )
            )
        csvwrite(data / "independent_summary.csv", summary)

        envelope = []
        for metric in ("abc_lut6", "slice_luts", "delay_ns", "adp"):

            def value(n, method):
                r = physical_index[str(n), method]
                if metric == "abc_lut6":
                    return Decimal(logic[str(n), method]["lut6"])
                if metric == "slice_luts":
                    return Decimal(r["post_route_slice_luts"])
                delay = Decimal(r["post_route_delay_ns"])
                return (
                    delay
                    if metric == "delay_ns"
                    else Decimal(r["post_route_slice_luts"]) * delay
                )

            reference = [
                min(value(n, m) for m in ("CG2025_k5", "CG2025_k9")) for n in widths
            ]
            proposed = [value(n, "MAJ5") for n in widths]
            reduce = mean if metric == "delay_ns" else sum
            best, maj5 = reduce(reference), reduce(proposed)
            outcomes = Counter(
                (a > b) - (a < b) for a, b in zip(proposed, reference, strict=True)
            )
            envelope.append(
                dict(
                    metric=metric,
                    best=best,
                    MAJ5=maj5,
                    reduction_percent=100 * (1 - maj5 / best),
                    wins=outcomes[-1],
                    ties=outcomes[0],
                    losses=outcomes[1],
                )
            )
        csvwrite(data / "counter_graph_envelope_summary.csv", envelope)

    figure_inputs = ("canonical_abc", "structural_fa_per_width", "physical")
    if all((data / f"{name}.csv").exists() for name in figure_inputs):
        canonical, structural, physical = require(data, *figure_inputs)
        tests = (
            (
                "FA instances excluding encoders",
                structural,
                lambda r: int(r["reducer_or_threshold_fa_instances"]),
            ),
            ("Canonical ABC LUT6 count", canonical, lambda r: int(r["optimized_luts"])),
            (
                "Post-route Slice LUTs",
                physical,
                lambda r: int(r["post_route_slice_luts"]),
            ),
            (
                "Aggregate ADP (Slice LUT ns)",
                physical,
                lambda r: int(r["post_route_slice_luts"])
                * Decimal(r["post_route_delay_ns"]),
            ),
        )
        overview = []
        for i, (label, observations, extract) in enumerate(tests):
            counts = {
                m: sum(extract(r) for r in observations if r["method"] == m)
                for m in PRIMARY
            }
            reductions = {
                f"reduction_vs_{base}": (
                    100 * (1 - Decimal(counts["MAJ5"]) / counts[base]) if i else ""
                )
                for base in ("FB", "HW_TH")
            }
            overview.append(dict(metric=label, **counts, **reductions))
        csvwrite(data / "figure_1d.csv", overview)

    if all((data / f"{name}.csv").exists() for name in ("canonical_abc", "mig_to_lut")):
        canonical, mig = require(data, "canonical_abc", "mig_to_lut")
        rows = []
        for method in PRIMARY:
            abc = [r for r in canonical if r["method"] == method]
            record = dict(
                method=method,
                abc_lut6_total=sum(int(r["optimized_luts"]) for r in abc),
                abc_lut6_mean_depth=mean(int(r["optimized_depth"]) for r in abc),
            )
            for mode in ("raw", "light", "strong"):
                cases = [
                    r
                    for r in mig
                    if r["method"] == method and r["state"] == mode and r["k"] == "6"
                ]
                record[f"{mode}_mig_nodes"] = sum(int(r["mig_nodes"]) for r in cases)
                record[f"{mode}_mig_mean_depth"] = mean(
                    int(r["mig_depth"]) for r in cases
                )
            rows.append(record)
        csvwrite(data / "manuscript_table_ii.csv", rows)

    if (data / "large_routes.csv").exists():
        (large,) = require(data, "large_routes")
        index = {(r["n"], r["method"]): r for r in large}
        rows = []
        for n in sorted({int(r["n"]) for r in large}):
            counts = {m: int(index[str(n), m]["slice_luts"]) for m in PRIMARY}
            rows.append(
                dict(
                    n=n,
                    **counts,
                    reduction_vs_fb=100 * (1 - Decimal(counts["MAJ5"]) / counts["FB"]),
                    reduction_vs_hw_th=100
                    * (1 - Decimal(counts["MAJ5"]) / counts["HW_TH"]),
                )
            )
        csvwrite(data / "manuscript_table_v.csv", rows)

    if (data / "hdc_resources.csv").exists():
        (hdc,) = require(data, "hdc_resources")
        csvwrite(
            data / "manuscript_table_vi.csv", (r for r in hdc if r["lanes"] == "32")
        )

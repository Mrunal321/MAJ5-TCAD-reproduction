"""Rebuild the submitted tables and audit their source measurements."""

import csv
import os
import json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

ROOT = Path(
    os.environ.get("MAJ5_OUTPUT", Path(__file__).resolve().parents[1] / "build")
).resolve()
PRIMARY = ("HW_TH", "FB", "MAJ5")
METHODS = (
    "BDD_general",
    "Selection4OE",
    "HW_TH",
    "CG2025_k5",
    "CG2025_k9",
    "FB",
    "MAJ5",
)
NAME = dict(zip(METHODS, ("BDD", "4OE", "HW+TH", "CG5", "CG9", "FB", "MAJ5")))
WIDTHS = range(5, 62, 2)
audit = {}


def read(name):
    with (ROOT / "data" / f"{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def index(rows, *fields):
    rows = list(rows)
    result = {tuple(row[k] for k in fields): row for row in rows}
    assert len(result) == len(rows), fields
    return result


def fmt(value, precision=0):
    return f"{D(value):.{precision}f}"


def change(ref, maj):
    return (D(ref) - D(maj)) * 100 / D(ref)


def percent(value):
    return fmt(value, 2) + r"\%"


def best(value, values, precision=0):
    value = D(value)
    label = fmt(value, precision)
    return r"\textbf{" + label + "}" if value == min(map(D, values)) else label


def wtl(proposed, baseline):
    comparisons = Counter(
        (x > y) - (x < y) for x, y in zip(proposed, baseline, strict=True)
    )
    return "/".join(str(comparisons[sign]) for sign in (-1, 0, 1))


def table(name, caption, headings, rows, align=None, group=0):
    columns = len(headings)
    align = align or ("l" + "r" * (columns - 1))
    header = " & ".join(headings) + r" \\"
    lines = [
        r"{\small\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.02}",
        r"\begin{longtable}{@{}" + align + r"@{}}",
        r"\caption{" + caption + r"}\label{stab:c_" + name + r"}\\",
        r"\toprule",
        header,
        r"\midrule\endfirsthead",
        rf"\multicolumn{{{columns}}}{{l}}{{Table \thetable\ (continued)}}\\\toprule",
        header,
        r"\midrule\endhead",
        r"\bottomrule\endfoot",
    ]
    for i, row in enumerate(rows):
        if row is None:
            lines.append(r"\midrule")
            continue
        if group and i and i % group == 0:
            lines.append(r"\addlinespace[2.5pt]")
        keep_with_next = (group and (i + 1) % group) or (
            name == "theory" and row[0] == "Total"
        )
        ending = r" \\*" if keep_with_next else r" \\"
        lines.append(" & ".join(map(str, row)) + ending)
    lines.append(r"\end{longtable}}")
    (ROOT / "tables" / f"{name}.tex").write_text("\n".join(lines) + "\n")


def matrix(name, caption, measurements, methods, fields, precision, route=False):
    def get(n, m, f):
        return D(measurements[str(n), m][f])

    rows = [
        [n]
        + [
            " / ".join(
                best(get(n, m, f), [get(n, other, f) for other in methods], p)
                for f, p in zip(fields, precision)
            )
            for m in methods
        ]
        for n in WIDTHS
    ]
    sums = [sum(get(n, m, fields[0]) for n in WIDTHS) for m in methods]
    avgs = [mean(get(n, m, fields[1]) for n in WIDTHS) for m in methods]
    if route:
        rows.extend(
            [None, ["Sum / mean"] + [f"{s} / {fmt(a, 3)}" for s, a in zip(sums, avgs)]]
        )
    else:
        rows.extend(
            [
                None,
                ["Total"] + [f"{s} / --" for s in sums],
                ["Mean"]
                + [f"{fmt(s / 29, 2)} / {fmt(a, 2)}" for s, a in zip(sums, avgs)],
            ]
        )
    table(
        name,
        caption,
        ["$n$"] + [NAME[m] for m in methods],
        rows,
        "r" + "c" * len(methods),
    )
    audit[name] = dict(zip(methods, zip(map(str, sums), map(str, avgs))))


structural = index(read("structural_fa_per_width"), "n", "method")
theory = []
for row in read("theoretical_budgets"):
    n = int(row["n"])
    t = (n + 1) // 2
    w = (t - 1).bit_length()
    g = n // 5
    fb = n + w - 1 - 2 * (t - 1).bit_count()
    maj = fb - 2 * g
    q = (2 * g + 1) // 3
    unfused = 3 * g + 2 * maj - w
    values = dict(
        threshold=t,
        w=w,
        K=2**w - t,
        g=g,
        F_FB=fb,
        F_MAJ5=maj,
        q=q,
        U_FB=2 * fb - w,
        U_5=unfused,
        U_6=unfused - 2 * q,
    )
    assert all(int(row[k]) == v for k, v in values.items())
    if n in WIDTHS:
        for method, count in zip(("FB", "MAJ5"), (fb, maj)):
            assert (
                int(structural[str(n), method]["reducer_or_threshold_fa_instances"])
                == count
            )
    hw = (
        int(structural[str(n), "HW_TH"]["reducer_or_threshold_fa_instances"])
        if n in WIDTHS
        else "--"
    )
    theory.append([n, g, hw, fb, maj, q, values["U_FB"], unfused, unfused - 2 * q])
assert {row[0] for row in theory} == {*WIDTHS, 1001}
totals = [sum(r[i] for r in theory if r[0] in WIDTHS) for i in range(1, 9)]
audit["theory_totals"] = totals
table(
    "theory",
    "Structural counts and constructive single-output LUT budgets. "
    "Full-adder counts exclude encoder logic. Totals and means cover the 29 primary widths. "
    "The separate 1001-input row reports structural counts and analytical budgets.",
    [
        "$n$",
        "$g$",
        "HW+TH FAs",
        "$F_{FB}$",
        "$F_{MAJ5}$",
        "$q(g)$",
        "$U_{FB}$",
        "$U_5$",
        "$U_6$",
    ],
    theory + [None, ["Total", *totals], ["Mean", *[fmt(D(x) / 29, 2) for x in totals]]],
)

ca = index(read("canonical_abc"), "n", "method")
abc = read("common_abc")
opt = index((r for r in abc if r["flow"] == "optimized"), "n", "method")
direct = index((r for r in abc if r["flow"] == "direct"), "n", "method")
physical = index(read("physical"), "n", "method")
for row in physical.values():
    assert abs(
        D(row["post_route_adp_lut_ns"])
        - D(row["post_route_slice_luts"]) * D(row["post_route_delay_ns"])
    ) < D("1e-8")
    row["adp"] = D(row["post_route_slice_luts"]) * D(row["post_route_delay_ns"])
matrix(
    "canonical",
    "Optimized canonical mapping (Protocol A). Entries give LUT6 count / depth.",
    ca,
    PRIMARY,
    ("optimized_luts", "optimized_depth"),
    (0, 0),
)
matrix(
    "common",
    "Optimized mapping after common RTL lowering (Protocol B). Entries give LUT6 count / depth.",
    opt,
    METHODS,
    ("lut6", "depth"),
    (0, 0),
)
matrix(
    "route_area_delay",
    "Registered Artix-7 implementation at a 20 ns target. Entries give occupied Slice LUTs / "
    "post-route datapath delay (ns). The summary row sums counts and averages delay.",
    physical,
    METHODS,
    ("post_route_slice_luts", "post_route_delay_ns"),
    (0, 3),
    route=True,
)


def vector(source, method, field):
    return [D(source[str(n), method][field]) for n in WIDTHS]


metrics = [
    (opt, "lut6"),
    (physical, "post_route_slice_luts"),
    (physical, "post_route_delay_ns"),
    (physical, "adp"),
    (direct, "lut6"),
]
paired = [
    [NAME[m]] + [wtl(vector(s, "MAJ5", f), vector(s, m, f)) for s, f in metrics]
    for m in METHODS[:-1]
]
audit["paired"] = paired
table(
    "paired",
    "MAJ5 wins / ties / losses at matching widths. The two ABC columns use Protocol B.",
    ["Baseline", "ABC optimized", "Slice LUTs", "Delay", "ADP", "ABC direct"],
    paired,
    "lccccc",
)
envelope = []
for label, (s, f), places in zip(
    ("ABC LUT6s", "Slice LUTs", "Mean delay (ns)", "ADP (Slice LUT ns)"),
    metrics,
    (0, 0, 3, 3),
):
    ref = list(map(min, zip(vector(s, "CG2025_k5", f), vector(s, "CG2025_k9", f))))
    maj = vector(s, "MAJ5", f)
    reduce = mean if f == "post_route_delay_ns" else sum
    b, m = reduce(ref), reduce(maj)
    envelope.append(
        [label, fmt(b, places), fmt(m, places), percent(change(b, m)), wtl(maj, ref)]
    )
audit["cg"] = envelope
table(
    "cg",
    "Reference selected per width and metric from the two evaluated counter-graph arities.",
    ["Metric", "CG reference", "MAJ5", "Reduction", "W/T/L"],
    envelope,
)
ba = index((r for r in read("bdd_small_abc") if r["flow"] == "optimized"), "n")
bp = index(read("bdd_small_physical"), "n")
rows = []
for n in ("5", "7", "9"):
    b, o = ba[n,], opt[n, "MAJ5"]
    p, v = bp[n,], physical[n, "MAJ5"]
    rows.append(
        [
            n,
            f'{b["lut6"]}/{b["depth"]}',
            f'{o["lut6"]}/{o["depth"]}',
            f'{p["post_route_slice_luts"]} / {fmt(p["post_route_delay_ns"],3)}',
            f'{v["post_route_slice_luts"]} / {fmt(v["post_route_delay_ns"],3)}',
        ]
    )
table(
    "bdd_small",
    "Separately optimized published BDD examples. ABC entries give LUT6 count / depth. "
    "Artix-7 entries give occupied Slice LUT count / post-route delay (ns).",
    ["$n$", "BDD ABC", "MAJ5 ABC", "BDD route", "MAJ5 route"],
    rows,
    "rcccc",
)

cap = index(read("tech_lut_size_per_width"), "n", "method", "k", "flow")
mig = index(read("mig_to_lut"), "n", "method", "k", "state")
rows = []
for k in range(3, 9):
    cohort = [[cap[str(n), m, str(k), "optimized"] for n in WIDTHS] for m in PRIMARY]
    counts = [sum(int(r["lut_count"]) for r in rr) for rr in cohort]
    depths = [mean(D(r["lut_depth"]) for r in rr) for rr in cohort]
    rows.append(
        [k]
        + [best(c, counts) + " / " + best(d, depths, 2) for c, d in zip(counts, depths)]
        + [percent(change(counts[1], counts[2]))]
    )
table(
    "capacity",
    "Optimized canonical LUT count (sum) / mapped depth (mean). "
    "Reduction compares MAJ5 with FB at the same input capacity.",
    ["$K$", "HW+TH", "FB", "MAJ5", "Count reduction"],
    rows,
    "rcccc",
)
audit["capacity"] = rows
rows = []
for state in ("raw", "light", "strong"):
    for m in PRIMARY:
        cohort = [mig[str(n), m, "6", state] for n in WIDTHS]
        rows.append(
            [
                state.capitalize(),
                NAME[m],
                sum(int(r["mig_nodes"]) for r in cohort),
                fmt(mean(D(r["mig_depth"]) for r in cohort), 2),
                sum(int(r["cover_cells"]) for r in cohort),
                sum(int(r["lut_count"]) for r in cohort),
                fmt(mean(D(r["lut_depth"]) for r in cohort), 2),
            ]
        )
table(
    "mig6",
    "Direct LUT6 mapping of the raw and optimized MIGs. Counts are summed and depths are averaged.",
    [
        "State",
        "Method",
        "$MAJ_3$ nodes",
        "MIG depth",
        "Cut roots",
        "LUT6s",
        "LUT depth",
    ],
    rows,
    group=3,
)
audit["mig6"] = rows

cross = index(read("tech_cross_fpga_per_width"), "n", "method", "family")
rows = []
for family, label in (
    ("artix7", "Artix-7"),
    ("ultrascale_plus", "UltraScale+"),
    ("ecp5", "ECP5"),
):
    total = {
        m: sum(int(cross[str(n), m, family]["physical_luts"]) for n in WIDTHS)
        for m in PRIMARY
    }
    for m in PRIMARY:
        rr = [cross[str(n), m, family] for n in WIDTHS]
        rows.append(
            [
                label,
                NAME[m],
                total[m],
                fmt(mean(D(r["delay_ns"]) for r in rr), 3),
                fmt(sum(D(r["physical_luts"]) * D(r["delay_ns"]) for r in rr), 3),
                fmt(change(total["FB"], total[m]), 2),
                f"{sum(r['timing_met']=='True' for r in rr)}/29",
            ]
        )
table(
    "cross",
    r"Counts are in the native units of each family (Artix-7 Slice LUTs, UltraScale+ CLB LUTs, "
    r"and ECP5 TRELLIS\_COMB cells). ADP is in native resources times ns. Reductions are relative to FB within each family.",
    [
        "Family",
        "Method",
        "Resources",
        "Mean ns",
        "Total ADP",
        r"Resource reduction (\%)",
        "Setup",
    ],
    rows,
    group=3,
)
audit["cross"] = rows

timing = read("tech_timing_constraint_sensitivity_complete")
rows = []
for n in ("15", "31", "47", "61"):
    for m in PRIMARY:
        rr = [r for r in timing if r["n"] == n and r["method"] == m]
        assert {int(r["period_ns"]) for r in rr} == {8, 10, 12, 15, 20}
        d = [D(r["delay_ns"]) for r in rr]
        slacks = [min(D(r[f]) for r in rr) for f in ("setup_slack_ns", "hold_slack_ns")]
        rows.append(
            [
                n,
                NAME[m],
                rr[0]["physical_luts"],
                f"{fmt(min(d),3)}--{fmt(max(d),3)}",
                *[fmt(x, 3) for x in slacks],
            ]
        )
table(
    "timing",
    "Artix-7 sensitivity to targets of 8, 10, 12, 15, and 20 ns. "
    "The delay range and minimum slacks use all five targets.",
    [
        "$n$",
        "Method",
        "Slice LUTs",
        "Delay range (ns)",
        "Min setup (ns)",
        "Min hold (ns)",
    ],
    rows,
    group=3,
)

asic = index(read("standard_cell_per_width"), "n", "method", "library")
rows = []
for library, label in (("asap7", "ASAP7"), ("mcnc", "MCNC"), ("sky130", "Sky130")):
    areas = [sum(D(asic[str(n), m, library]["area"]) for n in WIDTHS) for m in PRIMARY]
    rows.append(
        [label, *[fmt(x, 2) for x in areas], percent(-change(areas[1], areas[2]))]
    )
table(
    "asic",
    "Summed mapped combinational cell area in library-specific units. The increase is relative to FB.",
    ["Library", "HW+TH", "FB", "MAJ5", "Area increase"],
    rows,
)
audit["asic"] = rows

hdc = read("hdc_resources")
rows = []
configs = sorted(
    {tuple(int(D(r[f])) for f in ("n", "dimension", "lanes")) for r in hdc}
)
assert len(configs) == 9
hdc_fields = (
    "post_route_slice_luts",
    "post_route_ff_cells",
    "bram18_equivalents",
    "post_route_internal_datapath_delay_ns",
    "routed_area_delay_lut_ns",
)
for n, d, l in configs:
    selection = {
        r["method"]: r
        for r in hdc
        if tuple(int(D(r[f])) for f in ("n", "dimension", "lanes")) == (n, d, l)
    }
    assert set(selection) == set(PRIMARY)
    for m in PRIMARY:
        r = selection[m]
        lut, _, _, delay, adp = map(lambda k: D(r[k]), hdc_fields)
        assert abs(adp - lut * delay) < D("1e-8")
        assert [
            int(D(r[f]))
            for f in (
                "compute_done_cycles",
                "compute_launch_interval_cycles",
                "load_plus_compute_cycles",
            )
        ] == [d // l + 2, d // l + 3, (n + 1) * (d // l) + 3]
        rows.append(
            [n, d, l, NAME[m]]
            + [
                best(r[f], [s[f] for s in selection.values()], p)
                for f, p in zip(hdc_fields, (0, 0, 0, 3, 3))
            ]
        )
table(
    "hdc_resources",
    "Resources and internal post-route timing for all 27 bundling kernels. "
    "B18 denotes BRAM18-equivalent use. ADP is in Slice LUT ns.",
    ["$N$", "$D$", "$L$", "Method", "Slice LUTs", "FFs", "B18", "Delay (ns)", "ADP"],
    rows,
    "rrrlrrrrr",
    group=3,
)
ht = [
    sum(
        int(D(r["post_route_slice_luts"]))
        for r in hdc
        if r["method"] == m and D(r["lanes"]) == 32
    )
    for m in PRIMARY
]
audit["hdc_totals"] = [
    *ht,
    percent(change(ht[1], ht[2])),
    percent(change(ht[0], ht[2])),
]

power = read("hdc_power")
assert len(power) == 81
for r in power:
    assert int(r["bundles_in_window"]) == (
        8 if r["phase"] == "uniform_load_compute" else 64
    )
    for key in ("dynamic", "total"):
        assert abs(
            D(r[key + "_w"]) * D(r["duration_ns"]) / D(r["bundles_in_window"])
            - D(r[key + "_energy_nj"])
        ) < D("1e-7")
rows = []
for phase, label in (
    ("uniform_compute", "Uniform compute"),
    ("correlated_compute", "Correlated compute"),
    ("uniform_load_compute", "Fresh load + compute"),
):
    for m in PRIMARY:
        rr = [
            r
            for r in power
            if r["phase"] == phase and r["method"] == m and r["lanes"] == "32"
        ]
        assert len(rr) == 6
        rows.append(
            [
                label,
                NAME[m],
                *[
                    fmt(mean(D(r[f]) * scale for r in rr), 2)
                    for f, scale in (
                        ("dynamic_w", 1000),
                        ("total_w", 1000),
                        ("dynamic_energy_nj", 1),
                        ("total_energy_nj", 1),
                    )
                ],
            ]
        )
table(
    "power",
    "Estimated power and energy from post-route switching activity. Values are arithmetic means across the "
    "six principal configurations. The source power reports resolve 1 mW.",
    [
        "Workload",
        "Method",
        "Dynamic (mW)",
        "Total (mW)",
        "Dynamic (nJ/bundle)",
        "Total (nJ/bundle)",
    ],
    rows,
    "llrrrr",
    group=3,
)

assert len(abc) == 406 and all(r["mapping_cec"] == "PASS" for r in abc)
assert len(cap) == 1044 and all(r["cec_status"] == "PASS" for r in cap.values())
assert len(mig) == 1566 and all(r["cec_status"] == "PASS" for r in mig.values())
assert len(cross) == 261 and all(r["cec_status"] == "PASS" for r in cross.values())
assert len(physical) == 203 and all(
    r["simulation"] == "PASS" for r in physical.values()
)
audit["primary_aggregate"] = {
    NAME[m]: [
        str(x)
        for x in (
            sum(vector(physical, m, "adp")),
            mean(vector(physical, m, "post_route_logic_levels")),
        )
    ]
    for m in METHODS
}
audit["headline"] = [
    (name, str(ref), str(maj), percent(change(ref, maj)))
    for name, ref, maj in (
        (
            "Canonical LUT6 vs FB",
            sum(vector(ca, "FB", "optimized_luts")),
            sum(vector(ca, "MAJ5", "optimized_luts")),
        ),
        (
            "Canonical LUT6 vs HW+TH",
            sum(vector(ca, "HW_TH", "optimized_luts")),
            sum(vector(ca, "MAJ5", "optimized_luts")),
        ),
        (
            "Common RTL LUT6 vs FB",
            sum(vector(opt, "FB", "lut6")),
            sum(vector(opt, "MAJ5", "lut6")),
        ),
        (
            "Artix-7 LUTs vs FB",
            sum(vector(physical, "FB", "post_route_slice_luts")),
            sum(vector(physical, "MAJ5", "post_route_slice_luts")),
        ),
        (
            "Artix-7 LUTs vs HW+TH",
            sum(vector(physical, "HW_TH", "post_route_slice_luts")),
            sum(vector(physical, "MAJ5", "post_route_slice_luts")),
        ),
        (
            "Strong direct MIG LUT6 vs FB",
            sum(int(mig[str(n), "FB", "6", "strong"]["lut_count"]) for n in WIDTHS),
            sum(int(mig[str(n), "MAJ5", "6", "strong"]["lut_count"]) for n in WIDTHS),
        ),
        (
            "ECP5 resources vs FB",
            sum(int(cross[str(n), "FB", "ecp5"]["physical_luts"]) for n in WIDTHS),
            sum(int(cross[str(n), "MAJ5", "ecp5"]["physical_luts"]) for n in WIDTHS),
        ),
        ("HDC LUTs vs FB", ht[1], ht[2]),
        ("HDC LUTs vs HW+TH", ht[0], ht[2]),
    )
]
print(json.dumps(audit, indent=2))

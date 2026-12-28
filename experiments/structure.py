"""Structural counts, weighted-column checks, and exact constructive LUT covers."""

import itertools
import json
import re
from collections import Counter, defaultdict

from .workflow import (
    LARGE_WIDTHS,
    PRIMARY,
    REPO,
    WIDTHS,
    circuit,
    csvwrite,
    equivalence,
    sha,
)

FA_RE = re.compile(
    r"fa\s+\w+\(\s*\.a\(([^()]*)\),\s*\.b\(([^()]*)\),\s*\.cin\(([^()]*)\),\s*\.sum\((\w+)\),\s*\.cout\((\w+)\)\s*\);"
)


def params(n):
    t = (n + 1) // 2
    w = (t - 1).bit_length()
    k = (1 << w) - t
    g = n // 5
    fb = n + w - 1 - 2 * (t - 1).bit_count()
    m5 = fb - 2 * g
    q = (2 * g + 1) // 3
    return dict(
        n=n,
        threshold=t,
        w=w,
        K=k,
        g=g,
        F_FB=fb,
        F_MAJ5=m5,
        q=q,
        U_FB=2 * fb - w,
        U_5=3 * g + 2 * m5 - w,
        U_6=3 * g + 2 * m5 - w - 2 * q,
    )


def recurrence(n, encoded):
    p = params(n)
    f = []
    prev = 0
    for j in range(p["w"] + 2):
        a = (
            (n - 4 * p["g"] if encoded else n)
            if j == 0
            else (2 * p["g"] if encoded and j == 1 else 0)
        ) + ((p["K"] >> j) & 1)
        prev = (a + prev) // 2
        f.append(prev)
    return f


def sop(expr, values):
    out = 0
    for cube in expr.split("|"):
        val = 1
        for literal in cube.strip().strip("()").split("&"):
            literal = literal.strip()
            val &= values[literal.lstrip("~")] ^ int(literal.startswith("~"))
        out |= val
    return out


def parse_and_audit(path, n, encoded):
    text = path.read_text()
    assert "assign{cout,sum}=a+b+cin;" in re.sub(r"\s+", "", text), path
    # Published FB RTL names its constant-one bias wires K0, K1, ... .
    aliases = dict(
        re.findall(r"(?:assign\s+|wire\s+)(K\d+)\s*=\s*(1\x27b[01])\s*;", text)
    )
    for name, value in aliases.items():
        text = re.sub(r"\b" + name + r"\b", lambda _: value, text)
    p = params(n)
    ops = [tuple(s.strip() for s in op) for op in FA_RE.findall(text)]
    assert ops, path
    bank = Counter()
    enc = dict(re.findall(r"assign (g\d+_\w+) = ([^;]+);", text))
    if encoded:
        assert len(enc) == 3 * p["g"]
        for i in range(p["g"]):
            for bits in itertools.product((0, 1), repeat=5):
                vals = dict(zip([f"x[{5*i+j}]" for j in range(5)], bits))
                k = sum(bits)
                outputs = [sop(enc[f"g{i}_{s}"], vals) for s in ("p", "maj5", "h")]
                assert outputs == [k % 2, int(k >= 3), int(k in (2, 4, 5))]
                assert outputs[0] + 2 * outputs[1] + 2 * outputs[2] == k
            bank[0, f"g{i}_p"] += 1
            bank[1, f"g{i}_maj5"] += 1
            bank[1, f"g{i}_h"] += 1
        first = 5 * p["g"]
    else:
        first = 0
        assert not enc
    for i in range(first, n):
        bank[0, f"x[{i}]"] += 1
    for j in range(p["w"]):
        if p["K"] >> j & 1:
            bank[j, "1'b1"] += 1
    per_col = Counter()
    consumers = Counter(s for op in ops for s in op[:3])
    fusion = {}
    for a, b, c, s, carry in ops:
        col = int(re.search(r"_c(\d+)_", s)[1])
        per_col[col] += 1
        for sig in (a, b, c):
            if sig == "1'b0":
                continue
            assert bank[col, sig] == 1, (path, col, sig)
            bank[col, sig] -= 1
        bank[col, s] += 1
        bank[col + 1, carry] += 1
        if encoded:
            for sig in (a, b, c):
                match = re.fullmatch(r"g(\d+)_maj5", sig)
                if match and f"g{match[1]}_h" in (a, b, c):
                    i = int(match[1])
                    assert col == 1
                    assert consumers[f"g{i}_maj5"] == consumers[f"g{i}_h"] == 1
                    z = next(x for x in (a, b, c) if x not in (f"g{i}_maj5", f"g{i}_h"))
                    assert i not in fusion
                    fusion[i] = (s, carry, z)
    assert [per_col[j] for j in range(p["w"] + 2)] == recurrence(n, encoded)
    assert len(ops) == p["F_MAJ5" if encoded else "F_FB"]
    if encoded:
        assert len(fusion) == p["q"], (n, fusion, p)
    residual = {j: sig for (j, sig), count in bank.items() if count}
    assert all(count <= 1 for count in bank.values())
    assert len(residual) == sum(bank.values())
    root = re.search(r"assign maj\s*=\s*([^;]+);", text)[1].strip()
    assert residual[p["w"]] == root
    assert set(residual) == set(range(p["w"] + 1))
    omit = set(residual[j] for j in range(p["w"]))
    assert all(consumers[x] == 0 for x in omit)
    assert omit <= {op[3] for op in ops}
    return ops, fusion, omit, root


def lut_witness(n, ops, fusion, omit, root, fuse, directory):
    p = params(n)
    lines = [
        ".model majority",
        ".inputs " + " ".join(f"x[{i}]" for i in range(n)),
        ".outputs maj",
        ".names ZERO",
        ".names ONE",
        "1",
    ]
    nodes = []

    def add(name, pins, fun):
        assert len(pins) <= 6
        rows = [
            "".join(map(str, bits)) + " 1"
            for bits in itertools.product((0, 1), repeat=len(pins))
            if fun(bits)
        ]
        nodes.append(dict(name=name, pins=pins, on_set=rows))
        lines.append(".names " + " ".join(pins + [name]))
        lines.extend(rows)

    for i in range(p["g"]):
        pins = [f"x[{5*i+j}]" for j in range(5)]
        add(f"g{i}_p", pins, lambda b: sum(b) % 2)
        if not fuse or i not in fusion:
            add(f"g{i}_maj5", pins, lambda b: sum(b) >= 3)
            add(f"g{i}_h", pins, lambda b: sum(b) in (2, 4, 5))
    by_output = (
        {out: (i, z) for i, (s, c, z) in fusion.items() for out in (s, c)}
        if fuse
        else {}
    )
    for a, b, c, s, carry in ops:
        for out, is_carry in ((s, False), (carry, True)):
            if out in omit:
                continue
            if out in by_output:
                i, z = by_output[out]
                pins = [f"x[{5*i+j}]" for j in range(5)] + [
                    z.replace("1'b0", "ZERO").replace("1'b1", "ONE")
                ]

                def fn(bits, isc=is_carry):
                    k = sum(bits[:5])
                    total = int(k >= 3) + int(k in (2, 4, 5)) + bits[5]
                    return int(total >= 2) if isc else total % 2

                add(out, pins, fn)
            else:
                pins = [
                    x.replace("1'b0", "ZERO").replace("1'b1", "ONE") for x in (a, b, c)
                ]
                add(
                    out,
                    pins,
                    (lambda b: sum(b) >= 2) if is_carry else (lambda b: sum(b) % 2),
                )
    lines.extend([".names " + root + " maj", "1 1", ".end"])
    expected = p["U_6" if fuse else "U_5"]
    assert len(nodes) == expected, (n, len(nodes), expected)
    name = f"n{n}_" + ("fused" if fuse else "unfused")
    directory.mkdir(parents=True, exist_ok=True)
    dest = directory / f"{name}.blif"
    dest.write_text("\n".join(lines) + "\n")
    (dest.with_suffix(".json")).write_text(
        json.dumps(dict(n=n, luts=len(nodes), output=root, nodes=nodes), indent=2)
        + "\n"
    )
    return dest


def run_structure(root, widths, wide):
    theory = []
    structural = []
    selected = sorted(set(widths).intersection(WIDTHS) | set(wide).intersection({1001}))
    for n in selected:
        encoded = (
            REPO / "inputs/scalability/n1001.v"
            if n == 1001
            else circuit(n, "MAJ5") / "core.v"
        )
        ops, fusion, omit, decision = parse_and_audit(encoded, n, True)
        if n < 1001:
            parse_and_audit(circuit(n, "FB") / "core.v", n, False)
            for method in PRIMARY:
                rtl = (circuit(n, method) / "core.v").read_text()
                structural.append(
                    dict(
                        n=n,
                        method=method,
                        reducer_or_threshold_fa_instances=len(FA_RE.findall(rtl)),
                    )
                )
        where = root / "runs/structure" / f"n{n}"
        raw, fused = [
            lut_witness(n, ops, fusion, omit, decision, mode, where)
            for mode in (False, True)
        ]
        status = equivalence(raw, fused, where, "fusion_cec", use_names=True)
        theory.append(
            dict(
                **params(n),
                RTL_counts="PASS",
                RTL_connections="PASS",
                exclusive_fusion_pairs="PASS",
                constructed_LUT_counts="PASS",
                fusion_cec=status,
            )
        )

    scaled = []
    for n in sorted(set(wide).intersection(LARGE_WIDTHS)):
        path = REPO / f"inputs/scalability/n{n}.v"
        ops, _, _, decision = parse_and_audit(path, n, True)
        depth = defaultdict(int)
        for a, b, c, s, carry in ops:
            depth[s] = depth[carry] = 1 + max(
                depth[arg] if not arg.startswith("g") else 1 for arg in (a, b, c)
            )
        scaled.append(
            dict(
                n=n,
                encoder_groups=n // 5,
                encoder_local_fa=0,
                reduction_fa=len(ops),
                total_structural_fa=len(ops),
                abstract_decision_levels=depth[decision],
                rtl_sha256=sha(path),
                verification="compositional certificate PASS",
                method="MAJ5",
            )
        )
    csvwrite(root / "data/structural_fa_per_width.csv", structural)
    csvwrite(root / "data/theoretical_budgets.csv", theory)
    csvwrite(root / "data/large_width_structure.csv", scaled)

#!/usr/bin/env python3
import collections
import csv
import re
from workflow import circuit, equivalence


def pins(s):
    return {
        p.split("=", 1)[0]: (p.split("@", 1)[1] or p.split("=", 1)[1].split("@", 1)[0])
        for p in s.split(";")
        if p
    }


def effective(truth, signals, constants):
    variables = list(dict.fromkeys(s for s in signals if s not in constants))
    bits = []
    for code in range(1 << len(variables)):
        assign = {v: (code >> i) & 1 for i, v in enumerate(variables)}
        assign.update(constants)
        address = sum(assign[s] << i for i, s in enumerate(signals))
        bits.append((truth >> address) & 1)
    support = [
        i
        for i in range(len(variables))
        if any(bits[c] != bits[c ^ (1 << i)] for c in range(len(bits)))
    ]
    names = [variables[i] for i in support]
    reduced = []
    for c in range(1 << len(support)):
        old = sum(((c >> i) & 1) << j for i, j in enumerate(support))
        reduced.append(bits[old])
    return names, reduced


def analyze_inventory(n, m, directory, metrics, physical_count):
    d = directory
    with (d / "cells.tsv").open(newline="") as stream:
        cells = list(csv.DictReader(stream, delimiter="\t"))
    counts = collections.Counter(c["ref"] for c in cells)
    luts = [c for c in cells if re.fullmatch("LUT[1-6](?:_2)?", c["ref"])]
    groups = collections.defaultdict(list)
    constants = {}
    functions = {}
    lutrows = []
    for c in cells:
        if c["ref"] in ["GND", "VCC"]:
            for net in pins(c["outputs"]).values():
                constants[net] = int(c["ref"] == "VCC")
    for c in luts:
        bel = re.search(r"\.([A-H])[56]LUT$", c["bel"])
        assert bel, (n, m, c)
        key = (c["loc"], bel[1])
        groups[key].append(c)
        ip = pins(c["inputs"])
        op = pins(c["outputs"])
        truth = int(c["init"].split("'h")[-1], 16)
        for pin, net in op.items():
            if not net:
                continue
            arity = 5 if pin == "O5" else int(c["ref"][3])
            signals = [ip[f"I{i}"] for i in range(arity)]
            support, bits = effective(truth, signals, constants)
            functions[net] = (support, bits, c)
            lutrows.append(
                dict(
                    n=n,
                    method=m,
                    cell=c["cell"],
                    output=pin,
                    output_net=net,
                    nominal_inputs=arity,
                    effective_support=len(support),
                    support_nets=";".join(support),
                    truth_hex=hex(sum(v << i for i, v in enumerate(bits))),
                    loc=c["loc"],
                    bel=c["bel"],
                    physical_slot=c["loc"] + "/" + bel[1],
                    source=str(d / "cells.tsv"),
                )
            )
    # Registered combinational cone; its independent serialization is checked against frozen RTL-lowered input.
    inputs = {}
    for c in cells:
        if re.fullmatch(r"input_q_reg\[\d+\]", c["cell"]):
            inputs[int(re.search(r"\[(\d+)\]", c["cell"])[1])] = pins(c["outputs"])["Q"]
    output = [pins(c["inputs"])["D"] for c in cells if c["cell"] == "maj_reg"]
    assert len(inputs) == n and len(output) == 1
    lines = [
        ".model physical_cone",
        ".inputs " + " ".join(inputs[i] for i in range(n)),
        ".outputs " + output[0],
    ]
    for name, v in constants.items():
        lines += [".names " + name] + (["1"] if v else [])
    for net, (ss, tt, c) in functions.items():
        lines += [".names " + " ".join(ss + [net])]
        for addr, v in enumerate(tt):
            if v:
                lines.append(
                    "".join(str((addr >> i) & 1) for i in range(len(ss))) + " 1"
                    if ss
                    else "1"
                )
    for c in cells:
        if c["ref"] in ["MUXF7", "MUXF8", "MUXF9"]:
            ip = pins(c["inputs"])
            net = pins(c["outputs"])["O"]
            signals = [ip[k] for k in ["I0", "I1", "S"]]
            functions[net] = (
                signals,
                [int((addr >> (1 if (addr >> 2) & 1 else 0)) & 1) for addr in range(8)],
                c,
            )
            lines += [".names " + " ".join(signals + [net]), "1-0 1", "-11 1"]
        elif c["ref"] not in list(counts.keys() & {"GND", "VCC"}) and not c[
            "ref"
        ].startswith(("FD", "LUT")):
            raise ValueError(("Unsupported combinational primitive", c["ref"]))
    lines.append(".end")
    blif = d / "physical_cone.blif"
    blif.write_text("\n".join(lines) + "\n")
    cec = equivalence(circuit(n, m) / "common.blif", blif, d, "physical_cone_cec")
    util = (d / "utilization.rpt").read_text()
    physical = int(re.search(r"\|\s*(?:Slice|CLB) LUTs\*?\s*\|\s*(\d+)", util)[1])
    assert physical == len(groups) == physical_count
    assert len(luts) == int(metrics["lut_cells"])
    # PI support and exact small-cone truth values (not inferred from instance names).
    pi = {net: i for i, net in inputs.items()}
    memo = {}
    active = set()

    def pi_support(net):
        if net in memo:
            return memo[net]
        if net in pi:
            return {pi[net]}
        if net in constants:
            return set()
        assert net not in active
        active.add(net)
        result = set().union(*(pi_support(x) for x in functions[net][0]))
        active.remove(net)
        memo[net] = result
        return result

    def evaluate(net, assign, cache):
        if net in cache:
            return cache[net]
        if net in constants:
            return constants[net]
        if net in pi:
            return assign[pi[net]]
        ss, tt, c = functions[net]
        addr = sum(evaluate(s, assign, cache) << i for i, s in enumerate(ss))
        cache[net] = tt[addr]
        return cache[net]

    attr = []
    for r in lutrows:
        net = r["output_net"]
        ss = sorted(pi_support(net))
        r["primary_cone_support"] = len(ss)
        r["primary_cut_leaves"] = sum(
            s in pi for s in r["support_nets"].split(";") if s
        )
        direct = [pi[z] for z in functions[net][0] if z in pi]
        other = [z for z in functions[net][0] if z not in pi]
        r["five_group_plus_foreign_signal"] = bool(
            m == "MAJ5"
            and len(direct) == 5
            and len({v // 5 for v in direct}) == 1
            and sorted(direct)
            == list(range((min(direct) // 5) * 5, (min(direct) // 5) * 5 + 5))
            and other
            and all(pi_support(z).isdisjoint(direct) for z in other)
        )
        matches = []
        if (
            m == "MAJ5"
            and len(ss) == 5
            and len({i // 5 for i in ss}) == 1
            and ss == list(range((ss[0] // 5) * 5, (ss[0] // 5) * 5 + 5))
        ):
            tt = []
            for c in range(32):
                tt.append(
                    evaluate(net, {bit: (c >> j) & 1 for j, bit in enumerate(ss)}, {})
                )
            for name, fn in [
                ("parity", lambda k: k % 2),
                ("maj5", lambda k: int(k >= 3)),
                ("residual", lambda k: int(k in [2, 4, 5])),
            ]:
                wanted = [fn(code.bit_count()) for code in range(32)]
                if tt == wanted:
                    matches.append((name, "positive"))
                elif [1 - v for v in tt] == wanted:
                    matches.append((name, "complemented"))
        for name, pol in matches:
            attr.append(
                dict(
                    n=n,
                    method=m,
                    group=ss[0] // 5,
                    function=name,
                    polarity=pol,
                    cell=r["cell"],
                    output=r["output"],
                    loc=r["loc"],
                    bel=r["bel"],
                    physical_slot=r["physical_slot"],
                    evidence="exact full-cone 32-row truth table on the original five input indices",
                    source=r["source"],
                )
            )
        r["encoder_function"] = ";".join(name + "_" + pol for name, pol in matches)
    pairs = []
    for (loc, letter), cc in groups.items():
        if len(cc) == 2:
            a, b = cc
            aa = [r for r in lutrows if r["cell"] == a["cell"]]
            bb = [r for r in lutrows if r["cell"] == b["cell"]]
            shared = set(aa[0]["support_nets"].split(";")) & set(
                bb[0]["support_nets"].split(";")
            )
            enc_a = [r for r in attr if r["cell"] == a["cell"]]
            enc_b = [r for r in attr if r["cell"] == b["cell"]]
            pairs.append(
                dict(
                    n=n,
                    method=m,
                    slot=loc + "/" + letter,
                    cell_a=a["cell"],
                    cell_b=b["cell"],
                    bel_a=a["bel"],
                    bel_b=b["bel"],
                    shared_net_count=len(shared),
                    shared_nets=";".join(sorted(shared)),
                    support_a=aa[0]["effective_support"],
                    support_b=bb[0]["effective_support"],
                    same_encoder_verified=bool(
                        enc_a and enc_b and enc_a[0]["group"] == enc_b[0]["group"]
                    ),
                    function_a=aa[0]["encoder_function"],
                    function_b=bb[0]["encoder_function"],
                    output_pins_a=a["bel_pin_usage"],
                    output_pins_b=b["bel_pin_usage"],
                )
            )
            assert len({re.search(r"([56])LUT$", c["bel"])[1] for c in cc}) == 2
        else:
            assert len(cc) == 1
    return cec, pairs, lutrows, attr

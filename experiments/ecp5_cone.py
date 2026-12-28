"""Serialize the routed ECP5 cone for ABC equivalence checking."""

import json
from .workflow import circuit, equivalence


def routed_cec(n, m, d):
    module = next(iter(json.loads((d / "routed.json").read_text())["modules"].values()))
    cells = module["cells"]
    ports = module["ports"]

    def bit(c, port, default="0"):
        xs = c["connections"].get(port, [])
        return xs[0] if xs else default

    def data(c):
        return bit(c, "DI" if c["parameters"].get("SD", "0").strip() == "1" else "M")

    regs = [c for c in cells.values() if c["type"] == "TRELLIS_FF"]
    assert len(regs) == n + 1
    inputs = {}
    for i, b in enumerate(ports["x"]["bits"]):
        ff = [c for c in regs if data(c) == b]
        assert len(ff) == 1
        inputs[i] = bit(ff[0], "Q")
    output_ff = [c for c in regs if bit(c, "Q") == ports["maj"]["bits"][0]]
    assert len(output_ff) == 1

    def name(b):
        return "c" + b if isinstance(b, str) else "n" + str(b)

    lines = [
        ".model ecp5_physical",
        ".inputs " + " ".join(name(inputs[i]) for i in range(n)),
        ".outputs " + name(data(output_ff[0])),
        ".names c0",
        ".names c1",
        "1",
    ]
    for c in cells.values():
        if c["type"] == "TRELLIS_FF":
            continue
        assert c["type"] == "TRELLIS_COMB", c["type"]
        p = c["parameters"]
        init = int(p.get("INITVAL", "0"), 2)
        mode = p.get("MODE", "LOGIC")
        ins = [bit(c, k) for k in "ABCD"]
        tt = [(init >> addr) & 1 for addr in range(16)]
        if mode == "CCU2":
            ins += [bit(c, "FCI")]
            inject = p.get("CCU2_INJECT1", "NO") == "YES"
            tt = [
                ((init >> (addr & 15)) & 1) ^ (0 if inject else ((addr >> 4) & 1))
                for addr in range(32)
            ]
            co = []
            for addr in range(32):
                l4 = (init >> (addr & 15)) & 1
                l2 = 0 if inject else (init >> (addr & 3)) & 1
                co.append((not l4 and l2) or (l4 and ((addr >> 4) & 1)))
            lines += [".names " + " ".join(map(name, ins + [bit(c, "FCO")]))] + [
                "".join(str((i >> v) & 1) for v in range(5)) + " 1"
                for i, z in enumerate(co)
                if z
            ]
        else:
            assert mode == "LOGIC", mode
        if c["connections"].get("F") and len(set(tt)) == 1:
            lines += [".names " + name(bit(c, "F"))] + (["1"] if tt[0] else [])
        elif c["connections"].get("F"):
            lines += [".names " + " ".join(map(name, ins + [bit(c, "F")]))] + [
                "".join(str((i >> v) & 1) for v in range(len(ins))) + " 1"
                for i, z in enumerate(tt)
                if z
            ]
        if c["connections"].get("OFX"):
            a, b = (
                (bit(c, "FXA"), bit(c, "FXB"))
                if "FXA" in c["connections"]
                else (bit(c, "F"), bit(c, "F1"))
            )
            lines += [
                ".names " + " ".join(map(name, [a, b, bit(c, "M"), bit(c, "OFX")])),
                "1-0 1",
                "-11 1",
            ]
    lines += [".end"]
    out = d / "routed_cone.blif"
    out.write_text("\n".join(lines) + "\n")
    return equivalence(circuit(n, m) / "common.blif", out, d, "routed_cone_cec")

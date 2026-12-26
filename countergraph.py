"""Counter-Graph reconstruction for the two published baseline configurations."""

import itertools
import json
from collections import Counter
from majority_bdd import prove_majority
from workflow import circuit, equivalence, read_csv, sha


class Net:
    def __init__(self, n):
        self.n = n
        self.nodes = []
        self.out = None
        self.metadata = {}

    def gate(self, terms):
        # Each term is a list of (signal,required value). Empty disjunction is 0.
        y = f"g{len(self.nodes)}"
        self.nodes.append({"name": y, "terms": terms})
        return y

    def AND(self, *xs):
        return self.gate([[(x, 1) for x in xs]])

    def OR(self, *xs):
        return self.gate([[(x, 1)] for x in xs])

    def NOT(self, x):
        return self.gate([[(x, 0)]])

    def threshold(self, ins, t):
        return self.gate(
            [[(x, 1) for x in group] for group in itertools.combinations(ins, t)]
        )

    def write(self, d):
        blif = [
            f".model construction_{self.n}",
            ".inputs " + " ".join(f"x[{i}]" for i in range(self.n)),
            ".outputs maj",
            ".names zero",
            ".names one",
            "1",
        ]
        rtl = [
            f"module construction_{self.n}(input [{self.n-1}:0] x, output maj);",
            "wire zero=1'b0; wire one=1'b1;",
        ]
        for node in self.nodes:
            terms = node["terms"]
            ins = list(dict.fromkeys(x for term in terms for x, b in term))
            cubes = []
            expr = []
            for term in terms:
                req = {}
                valid = True
                for x, b in term:
                    if x in req and req[x] != b:
                        valid = False
                    req[x] = b
                if not valid:
                    continue
                cubes.append(
                    "".join(str(req[x]) if x in req else "-" for x in ins) + " 1"
                    if ins
                    else "1"
                )
                expr.append(
                    " & ".join((x if b else "~" + x) for x, b in term) or "1'b1"
                )
            node["inputs"] = ins
            node["cubes"] = cubes
            blif += [".names " + " ".join(ins + [node["name"]])] + cubes
            rtl += [
                f"wire {node['name']}; assign {node['name']} = "
                + (" | ".join("(" + x + ")" for x in expr) or "1'b0")
                + ";"
            ]
        blif += [f".names {self.out} maj", "1 1", ".end"]
        rtl += [f"assign maj={self.out};", "endmodule"]
        (d / "source.blif").write_text("\n".join(blif) + "\n")
        (d / "source.v").write_text("\n".join(rtl) + "\n")

    def prove_weighted_schedule(self, blif):
        # Parse the emitted functions and check each local truth table and FIFO transfer.
        tables = []
        for line in blif.read_text().splitlines():
            if line.startswith(".names "):
                *inputs, name = line.split()[1:]
                tables.append((name, inputs, []))
            elif line and not line.startswith("."):
                tables[-1][2].append(line)
        assert len(tables) == len(self.nodes) + 3
        assert tables[-1] == ("maj", [self.out], ["1 1"])
        if self.metadata.get("counters"):
            # Complete compositional arithmetic proof of the actual emitted counter SOPs,
            # including a serialized FIFO/weight audit of every consumed and emitted slot.
            tab = {y: (ins, cubes) for y, ins, cubes in tables}
            md = self.metadata
            c = md["max_counter_inputs"]
            m = self.n.bit_length()
            bins = [[f"x[{i}]" for i in range(self.n)]] + [[] for _ in range(m + 1)]
            for b in range(m):
                bins[b].append("one" if (md["bias"] >> b) & 1 else "zero")
            cases = 0
            covered = []
            for counter in md["counters"]:
                covered.extend(range(counter["node_begin"], counter["node_end"]))
                ins, outs, b = counter["inputs"], counter["outputs"], counter["column"]
                assert ins == bins[b][: min(c, len(bins[b]))]
                del bins[b][: len(ins)]
                for pattern in range(1 << len(ins)):
                    vv = {"zero": 0, "one": 1}
                    valid = True
                    for j, x in enumerate(ins):
                        val = (pattern >> j) & 1
                        if x in vv and vv[x] != val:
                            valid = False
                        vv[x] = val
                    if not valid:
                        continue
                    for node in self.nodes[counter["node_begin"] : counter["node_end"]]:
                        y = node["name"]
                        pins, cubes = tab[y]
                        value = 0
                        for cube in cubes:
                            if not pins:
                                value = 1
                                continue
                            pat, out = cube.split()
                            assert out == "1"
                            value |= int(
                                all(
                                    bit == "-" or vv[x] == int(bit)
                                    for x, bit in zip(pins, pat)
                                )
                            )
                        vv[y] = value
                    assert (
                        sum(vv[y] << j for j, y in enumerate(outs))
                        == pattern.bit_count()
                    )
                    cases += 1
                bins[b].append(outs[0])
                for j, y in enumerate(outs[1:], 1):
                    while b + j >= len(bins):
                        bins.append([])
                    bins[b + j].append(y)
            assert covered == list(range(len(self.nodes)))
            assert bins == md["bins_after"] and bins[m] == [self.out]
            assert all(len(bins[b]) == 1 for b in range(m + 1))
            assert self.n + md["bias"] < 1 << (m + 1)
            for w in range(self.n + 1):
                assert ((w + md["bias"]) >> m) == int(w >= md["threshold"])
            return cases
        return 0


def countergraph(n, k):
    net = Net(n)
    c = (k + 1) // 2
    m = n.bit_length()
    bias = (1 << m) - (n + 1) // 2
    if n <= k:
        net.out = net.threshold([f"x[{i}]" for i in range(n)], (n + 1) // 2)
        net.metadata = {
            "method": "2025_counter_graph_paper_reconstruction",
            "k": k,
            "source": "arXiv:2504.03262 Sec.5.2 small-n shortcut",
            "direct_native_majority": True,
            "padding_ones": (k - n) // 2,
            "padding_zeros": (k - n) // 2,
        }
        return net
    bins = [[f"x[{i}]" for i in range(n)]] + [[] for _ in range(m + 1)]
    for b in range(m):
        bins[b].append("one" if (bias >> b) & 1 else "zero")
    counters = []
    for b in range(m + 1):
        while len(bins[b]) > 1:
            ins = bins[b][:c]
            del bins[b][: len(ins)]
            node_begin = len(net.nodes)
            thresholds = [net.threshold(ins, t) for t in range(1, len(ins) + 1)]
            exact = [
                (
                    net.AND(thresholds[i], net.NOT(thresholds[i + 1]))
                    if i + 1 < len(ins)
                    else thresholds[i]
                )
                for i in range(len(ins))
            ]
            outs = [
                net.OR(*(exact[t - 1] for t in range(1, len(ins) + 1) if (t >> j) & 1))
                for j in range(len(ins).bit_length())
            ]
            bins[b].append(outs[0])
            for j, y in enumerate(outs[1:], 1):
                while b + j >= len(bins):
                    bins.append([])
                bins[b + j].append(y)
            counters.append(
                {
                    "column": b,
                    "inputs": ins,
                    "outputs": outs,
                    "thresholds": thresholds,
                    "native_majority_arity": k,
                    "control_ones_per_threshold": [
                        (k + 1) // 2 - t for t in range(1, len(ins) + 1)
                    ],
                    "node_begin": node_begin,
                    "node_end": len(net.nodes),
                }
            )
        assert len(bins[b]) == 1
    net.out = bins[m][0]
    net.metadata = {
        "method": "2025_counter_graph_paper_reconstruction",
        "k": k,
        "max_counter_inputs": c,
        "threshold": (n + 1) // 2,
        "bias": bias,
        "decision_weight": 1 << m,
        "counters": counters,
        "bins_after": bins,
        "source": "arXiv:2504.03262 Algorithm 1 / Figure 2",
        "schedule": "FIFO; append original threshold constant in every lower bin, including zeros; sum output returns to same bin; carry outputs to higher bins; stop after decision bin",
    }
    if n == 11 and k == 9:
        assert [len(x["inputs"]) for x in counters] == [
            5,
            5,
            4,
            4,
            5,
            3,
            2,
        ], "Fig.9(b) counter-size trace mismatch"
        o = [x["outputs"] for x in counters]
        expected = [
            [f"x[{i}]" for i in range(5)],
            [f"x[{i}]" for i in range(5, 10)],
            ["x[10]", "zero", o[0][0], o[1][0]],
            ["one", o[0][1], o[1][1], o[2][1]],
            ["zero", o[0][2], o[1][2], o[2][2], o[3][1]],
            ["one", o[3][2], o[4][1]],
            [o[4][2], o[5][1]],
        ]
        assert [x["inputs"] for x in counters] == expected and net.out == o[6][0]
        net.metadata["fig9b_all_counter_connections"] = "PASS"
    return net


def verify_countergraph(n, method, where):
    k = int(method.split("_k")[-1])
    graph = countergraph(n, k)
    graph.write(where)
    if sha(where / "source.v") != sha(circuit(n, method) / "core.v"):
        raise RuntimeError(
            f"Counter-Graph reconstruction differs from the frozen input in {where}"
        )
    source = where / "source.blif"
    cases = graph.prove_weighted_schedule(source)
    if not cases:
        prove_majority(source, n, where, "direct_threshold_cec")
    equivalence(
        source, circuit(n, method) / "common.blif", where, "graph_to_common_cec"
    )
    nodes = {node["name"]: node for node in graph.nodes}
    seen = set()
    pending = [graph.out]
    while pending:
        name = pending.pop()
        if name in seen or name not in nodes:
            continue
        seen.add(name)
        pending.extend(nodes[name]["inputs"])

    counters = graph.metadata.get("counters", [])
    majority = {name for counter in counters for name in counter["thresholds"]}
    disjunctions = {name for counter in counters for name in counter["outputs"]}
    if graph.metadata.get("direct_native_majority"):
        majority.add(graph.out)
    counts = Counter()
    for name in seen:
        terms = nodes[name]["terms"]
        if name in majority:
            kind = "sls.maj"
        elif name in disjunctions:
            kind = "sls.or"
        elif len(terms) == 1 and len(terms[0]) == 1 and terms[0][0][1] == 0:
            kind = "sls.not"
        else:
            kind = "sls.and"
        counts[kind] += 1
    return {
        "n": n,
        "k": k,
        "reachable_nodes": len(seen),
        **{key: counts[key] for key in ("sls.maj", "sls.not", "sls.and", "sls.or")},
    }


def check_author_counts(generated, reference):
    source = {(r["n"], r["k"]): r for r in json.loads(reference.read_text())}
    rows = read_csv(generated)
    checked = 0
    for row in rows:
        key = (int(row["n"]), int(row["k"]))
        if key not in source:
            continue
        for name in ("sls.maj", "sls.not", "sls.and", "sls.or"):
            if int(row[name]) != source[key].get(name, 0):
                raise RuntimeError(
                    f"Counter-Graph operation count mismatch at n={key[0]}, k={key[1]} ({name})."
                )
        checked += 1
    print(
        f"Counter-Graph operation counts match for {checked} author configurations. "
        f"{len(rows)-checked} configurations have no author row."
    )

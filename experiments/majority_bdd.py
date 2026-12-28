"""Exact ordered-BDD comparison of a single-output BLIF against majority."""

from functools import lru_cache


def prove_majority(source, n, directory, label):
    inputs, outputs, tables = [], [], {}
    for line in source.read_text().replace("\\\n", " ").splitlines():
        tokens = line.split("#", 1)[0].split()
        if not tokens:
            continue
        keyword, *args = tokens
        if keyword == ".inputs":
            inputs.extend(args)
        elif keyword == ".outputs":
            outputs.extend(args)
        elif keyword == ".names":
            *pins, node = args
            cover = []
            tables[node] = (pins, cover)
        elif not keyword.startswith("."):
            cover.append(tokens)
    if len(inputs) != n or len(outputs) != 1:
        raise ValueError(f"Unexpected BLIF interface in {source}")

    nodes = [(n, 0, 0), (n, 1, 1)]
    unique = {}

    def mk(v, low, high):
        if low == high:
            return low
        key = (v, low, high)
        if key not in unique:
            if len(nodes) >= 3_000_000:
                raise RuntimeError(f"BDD proof reached the node limit for {source}")
            unique[key] = len(nodes)
            nodes.append(key)
        return unique[key]

    @lru_cache(maxsize=None)
    def invert(i):
        if i < 2:
            return 1 - i
        v, low, high = nodes[i]
        return mk(v, invert(low), invert(high))

    @lru_cache(maxsize=None)
    def combine(a, b, is_and):
        if a == b:
            return a
        if a > b:
            return combine(b, a, is_and)
        if a == int(is_and):
            return b
        if a == int(not is_and):
            return a
        va, la, ha = nodes[a]
        vb, lb, hb = nodes[b]
        v = min(va, vb)
        return mk(
            v,
            combine(la if va == v else a, lb if vb == v else b, is_and),
            combine(ha if va == v else a, hb if vb == v else b, is_and),
        )

    @lru_cache(maxsize=None)
    def threshold(index, needed):
        if needed <= 0:
            return 1
        if needed > n - index:
            return 0
        return mk(index, threshold(index + 1, needed), threshold(index + 1, needed - 1))

    variables = {name: mk(index, 0, 1) for index, name in enumerate(inputs)}

    @lru_cache(maxsize=None)
    def evaluate(name):
        if name in variables:
            return variables[name]
        pins, covers = tables[name]
        summed = 0
        polarity = {tokens[-1] for tokens in covers}
        if len(polarity) > 1:
            raise ValueError(f"Mixed-polarity BLIF cover for {name} in {source}")
        for tokens in covers:
            term = 1
            if pins:
                for pin, bit in zip(pins, tokens[0], strict=True):
                    if bit != "-":
                        value = evaluate(pin)
                        term = combine(
                            term, value if bit == "1" else invert(value), True
                        )
            summed = combine(summed, term, False)
        return invert(summed) if polarity == {"0"} else summed

    try:
        decision = evaluate(outputs[0])
        reference = threshold(0, (n + 1) // 2)
        if decision != reference:
            raise RuntimeError(f"BDD comparison found a majority mismatch in {source}")
        (directory / f"{label}.log").write_text(
            f"Exact majority equivalence PASS ({len(nodes)} BDD nodes)\n"
        )
    finally:
        for cached in (evaluate, threshold, combine, invert):
            cached.cache_clear()

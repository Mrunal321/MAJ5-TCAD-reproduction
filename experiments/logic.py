"""Canonical ABC, common-lowered ABC, direct MIG mapping, and Genlib mapping."""

import re
from itertools import product
from urllib.request import urlopen

from .countergraph import verify_countergraph
from .majority_bdd import prove_majority

from .workflow import (
    METHODS,
    PRIMARY,
    REPO,
    abc,
    binary,
    circuit,
    csvwrite,
    equivalence,
    jobs,
    lower_majority,
    quoted,
    run,
    sha,
)

MOCKTURTLE_REVISION = "420f0271ab9f63a1644bf465ab47c970c173bd7b"
FLOWS = ("direct", "optimized")
CAPACITIES = tuple(range(3, 9))
RESYN = "balance; rewrite; refactor; balance; rewrite; rewrite -z; balance; refactor -z; rewrite -z; balance; "
MIG_STATES = {
    "raw": (0, "resub"),
    "light": (1, "resub"),
    "strong": (6, "resub_depth_resub2"),
}
LIBRARIES = {
    "asap7": "a49947a67b2d2a2432e16aa4a697a18cec5fbd90adf71243f3dc44ae8288d7fb",
    "mcnc": "acf4e5747460538c99cf61c776cf0ca30904cba2eba0463fb8f51e554455bbeb",
    "sky130": "c7b1c2b80ed2f877dec296e36eac6d0bb233efc143ab89e514b01c887ea76f6b",
}


def map_lut(source, directory, k, flow):
    mapped = directory / "mapped.blif"
    opt = RESYN * 3 if flow == "optimized" else ""
    log = run(
        [
            abc(),
            "-q",
            f"read_blif {quoted(source)}; strash; "
            f"{opt}if -K {k}; print_stats; write_blif {quoted(mapped)}",
        ],
        directory,
        "mapping",
    )
    lut_count = int(re.search(r"\bnd\s*=\s*(\d+)", log)[1])
    lut_depth = int(re.search(r"\blev\s*=\s*(\d+)", log)[1])
    cec = equivalence(source, mapped, directory)
    return dict(
        lut_count=lut_count,
        lut_depth=lut_depth,
        cec_status=cec,
        source_sha256=sha(source),
        output_sha256=sha(mapped),
    )


def run_abc(root, widths, workers):
    data = root / "data"
    work = root / "runs/abc"
    small = tuple(n for n in widths if n in (5, 7, 9))

    def frontend(case):
        n, method = case
        where = work / "common" / f"n{n}" / method / "frontend"
        source = circuit(n, method) / "common.blif"
        lowered = lower_majority(n, method, where)
        equivalence(lowered, source, where, "lowering_cec")
        if method.startswith("CG2025_"):
            return verify_countergraph(n, method, where)
        prove_majority(source, n, where, "reference_cec")
        if method in PRIMARY:
            prove_majority(
                circuit(n, method) / "canonical.blif", n, where, "canonical_cec"
            )

    common_cases = list(product(widths, METHODS)) + [(n, "BDD_small") for n in small]
    checked = jobs(frontend, common_cases, workers)
    csvwrite(
        data / "counter_graph_operation_audit.csv",
        (row for row in checked if row is not None),
    )

    def canonical(case):
        n, method, k, flow = case
        directory = work / "canonical" / f"n{n}" / method / f"k{k}" / flow
        result = map_lut(circuit(n, method) / "canonical.blif", directory, k, flow)
        return dict(n=n, method=method, k=k, flow=flow, **result)

    sweep = jobs(canonical, product(widths, PRIMARY, CAPACITIES, FLOWS), workers)
    csvwrite(data / "tech_lut_size_per_width.csv", sweep)
    csvwrite(
        data / "canonical_abc.csv",
        (
            dict(
                n=r["n"],
                method=r["method"],
                optimized_luts=r["lut_count"],
                optimized_depth=r["lut_depth"],
            )
            for r in sweep
            if r["k"] == 6 and r["flow"] == "optimized"
        ),
    )

    def common(case):
        (n, method), flow = case
        source = circuit(n, method) / "common.blif"
        directory = work / "common" / f"n{n}" / method / flow
        r = map_lut(source, directory, 6, flow)
        return dict(
            n=n,
            method=method,
            flow=flow,
            lut6=r["lut_count"],
            depth=r["lut_depth"],
            mapping_cec=r["cec_status"],
            source_sha256=r["source_sha256"],
            mapped_sha256=r["output_sha256"],
        )

    mapped = jobs(common, product(common_cases, FLOWS), workers)
    csvwrite(data / "common_abc.csv", (r for r in mapped if r["method"] != "BDD_small"))
    csvwrite(
        data / "bdd_small_abc.csv",
        (dict(r, cec=r["mapping_cec"]) for r in mapped if r["method"] == "BDD_small"),
        fields=("n", "method", "flow", "lut6", "depth", "cec"),
    )


def run_mig(root, widths, workers):
    mapper = binary("MIG_MAPPER", REPO / "build/mapper/direct_mig_lut")

    def remap(case):
        n, method, state = case
        where = root / "runs/mig" / f"n{n}" / method / state
        subject = where / "subject.blif"
        source = circuit(n, method) / "common.blif"
        rounds, recipe = MIG_STATES[state]
        log = run(
            [
                mapper,
                "--input",
                source,
                "--output",
                subject,
                "--rounds",
                rounds,
                "--recipe",
                recipe,
                "--max-pis",
                8,
                "--max-inserts",
                1,
                "--lut-dir",
                where,
            ],
            where,
            "map",
        )
        metrics = dict(
            re.findall(r"(\w+)=(\S+)", re.search(r"^RESULT (.*)$", log, re.M)[1])
        )
        rows = []
        for line in re.findall(r"^LUT (.*)$", log, re.M):
            lut = dict(re.findall(r"(\w+)=(\S+)", line))
            k = int(lut["k"])
            mapped = where / f"k{k}.blif"
            rows.append(
                dict(
                    n=n,
                    method=method,
                    state=state,
                    k=k,
                    executed_rounds=int(metrics["rounds"]),
                    mig_nodes=int(metrics["mig_after"]),
                    mig_depth=int(metrics["depth_after"]),
                    cover_cells=int(lut["cover_cells"]),
                    lut_count=int(lut["luts"]),
                    lut_depth=int(lut["depth"]),
                    cec_status=equivalence(source, mapped, where, f"k{k}_cec"),
                    subject_sha256=sha(subject),
                    output_sha256=sha(mapped),
                )
            )
        if {r["k"] for r in rows} != set(CAPACITIES):
            raise RuntimeError(f"Incomplete LUT-capacity sweep in {where}")
        return rows

    results = jobs(remap, product(widths, PRIMARY, MIG_STATES), workers)
    csvwrite(root / "data/mig_to_lut.csv", (r for batch in results for r in batch))


def genlib_inputs(root, existing):
    directory = existing if existing is not None else root / "dependencies/genlib"
    if existing is None:
        directory.mkdir(parents=True, exist_ok=True)
    libraries = {name: directory / (name + ".genlib") for name in LIBRARIES}
    upstream = (
        "https://raw.githubusercontent.com/lsils/mockturtle/"
        f"{MOCKTURTLE_REVISION}/experiments/cell_libraries"
    )
    for name, path in libraries.items():
        if existing is None and not path.exists():
            draft = path.with_suffix(".download")
            try:
                with urlopen(f"{upstream}/{path.name}", timeout=45) as stream:
                    draft.write_bytes(stream.read())
                if sha(draft) != LIBRARIES[name]:
                    raise RuntimeError(
                        f"Downloaded Genlib checksum mismatch: {path.name}"
                    )
                draft.replace(path)
            finally:
                draft.unlink(missing_ok=True)
        if sha(path) != LIBRARIES[name]:
            raise RuntimeError(f"The Genlib does not match the recorded input: {path}")
    return libraries


def run_asic(root, widths, workers, directory):
    libraries = genlib_inputs(root, directory)

    def map_cells(case):
        n, method, library = case
        source = circuit(n, method) / "common.blif"
        where = root / "runs/asic" / f"n{n}" / method / library
        genlib = libraries[library]
        mapped = where / "mapped.blif"
        log = run(
            [
                abc(),
                "-q",
                f"read_blif {quoted(source)}; strash; read_genlib {quoted(genlib)}; "
                f"map; print_stats; write_blif {quoted(mapped)}",
            ],
            where,
            "map",
        )
        area = re.search(r"\barea\s*=\s*([\d.]+)", log)[1]
        return dict(
            n=n,
            method=method,
            library=library,
            area=area,
            library_sha256=sha(genlib),
            mapping_cec=equivalence(source, mapped, where, genlib=genlib),
        )

    csvwrite(
        root / "data/standard_cell_per_width.csv",
        jobs(map_cells, product(widths, PRIMARY, libraries), workers),
    )

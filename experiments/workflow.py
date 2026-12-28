"""Shared file layout and execution helpers for the publication experiments."""

import csv
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PRIMARY = ("HW_TH", "FB", "MAJ5")
METHODS = PRIMARY + ("CG2025_k5", "CG2025_k9", "Selection4OE", "BDD_general")
WIDTHS = tuple(range(5, 62, 2))
ROUTE_WIDTHS = (127, 255, 511, 1001)
LARGE_WIDTHS = tuple(
    sorted(int(p.stem[1:]) for p in (REPO / "inputs/scalability").glob("n*.v"))
)
ARTIX = "xc7a100tcsg324-1"
ULTRASCALE = "xczu3eg-sbva484-1-e"


def circuit(n, method):
    return REPO / "inputs/majority" / f"n{n}" / method


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def csvwrite(path, records, fields=None):
    records = list(records)
    if not records and fields is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", newline="", dir=path.parent, delete=False
    ) as stream:
        draft = Path(stream.name)
        try:
            writer = csv.DictWriter(
                stream, fields or list(records[0]), extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(records)
            stream.flush()
            draft.replace(path)
        finally:
            draft.unlink(missing_ok=True)


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def binary(name, default):
    value = os.environ.get(name, str(default))
    found = shutil.which(value)
    if found is None:
        raise RuntimeError(f"Set {name} to the executable (looked for {value}).")
    return Path(found).resolve()


def abc():
    return binary("ABC_BIN", "abc")


def vivado():
    return binary("VIVADO_BIN", "vivado")


def yosys():
    return binary("YOSYS_BIN", "yosys")


def run(args, directory, label, timeout=180):
    directory.mkdir(parents=True, exist_ok=True)
    args = [str(arg) for arg in args]
    log = directory / f"{label}.log"
    (directory / f"{label}.command.json").write_text(json.dumps(args, indent=2) + "\n")
    with log.open("w") as stream:
        with subprocess.Popen(
            args,
            cwd=directory,
            stdout=stream,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        ) as process:
            try:
                status = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired as error:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                raise RuntimeError(f"{label} timed out. See {log}") from error
            except KeyboardInterrupt:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                raise
            if status != 0:
                raise RuntimeError(f"{label} failed with exit code {status}. See {log}")
    return log.read_text(errors="replace")


def quoted(path):
    return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'


def equivalence(source, mapped, directory, label="cec", genlib=None, use_names=False):
    prefix = f"read_genlib {quoted(genlib)}; " if genlib else ""
    match = "" if use_names else "-n "
    log = run(
        [abc(), "-q", f"{prefix}cec {match}{quoted(source)} {quoted(mapped)}"],
        directory,
        label,
        timeout=120,
    )
    # ABC can return zero on a failed command or when a proof did not complete.
    if "Networks are equivalent" not in log:
        raise RuntimeError(
            f"Equivalence check failed. See {directory / (label + '.log')}"
        )
    return "PASS"


def jobs(function, cases, workers):
    cases = list(cases)
    if not cases:
        return []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(function, cases))


def lower_majority(n, method, directory):
    core = circuit(n, method) / "core.v"
    prefix = {
        "HW_TH": "maj_baseline_strict",
        "FB": "maj_fb",
        "MAJ5": "maj5_folded",
        "CG2025_k5": "construction",
        "CG2025_k9": "construction",
        "Selection4OE": "construction",
        "BDD_general": "testa",
        "BDD_small": "testa",
    }[method]
    lowered = directory / "lowered.blif"
    command = (
        f"read_verilog {quoted(core)}; hierarchy -check -top {prefix}_{n}; "
        f"proc; flatten; opt; techmap; opt; abc -g simple; clean; write_blif {quoted(lowered)}"
    )
    run([yosys(), "-Q", "-T", "-p", command], directory, "lowering")
    return lowered


def validate_inputs():
    for line in (REPO / "inputs/SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        path = REPO / name
        if sha(path) != expected:
            raise RuntimeError(f"Input checksum mismatch: {path}")


def route_metrics(directory):
    metrics = dict(
        line.split(maxsplit=1)
        for line in (directory / "post_route_metrics.txt").read_text().splitlines()
    )
    report = (directory / "post_route_utilization.rpt").read_text()

    def utilization(label):
        return int(re.search(r"\|\s*" + label + r"\s*\|\s*(\d+)", report)[1])

    route_status = (directory / "route_status.rpt").read_text()
    errors = re.search(r"# of nets with routing errors\.*\s*:\s*(\d+)", route_status)
    if errors is None or int(errors[1]):
        raise ValueError(f"Routing was unsuccessful in {directory}")
    return metrics, utilization

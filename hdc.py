"""Rerun the reported HDC configurations with deterministic workloads."""

import random
import re
from itertools import product

from fpga import vivado_batch
from workflow import (
    ARTIX,
    PRIMARY,
    REPO,
    csvwrite,
    jobs,
    route_metrics,
    run,
    sha,
    vivado,
)

PERIOD = 20
CONFIGS = tuple((n, d, 32) for n, d in product((15, 31, 61), (1024, 4096))) + (
    (31, 4096, 8),
    (31, 4096, 16),
    (31, 4096, 64),
)
HDC_FLOW = REPO / "flows/hdc.tcl"

WORKLOADS = [
    "zeros",
    "ones",
    "threshold_minus_one",
    "threshold",
    "uniform_a",
    "uniform_b",
    "correlated",
    "sparse",
    "dense",
    "permuted_uniform",
]


def stimuli(n, d, l, out):
    out.mkdir(parents=True, exist_ok=True)
    words = d // l
    mask = (1 << l) - 1
    rng = random.Random(20261205 + n * 101 + d + l)
    frames = []
    for mode in WORKLOADS:
        if mode == "zeros":
            vectors = [[0] * words for _ in range(n)]
        elif mode == "ones":
            vectors = [[mask] * words for _ in range(n)]
        elif mode.startswith("threshold"):
            count = (n + 1) // 2 - (mode == "threshold_minus_one")
            vectors = [
                [
                    sum(int((i - bit - w) % n < count) << bit for bit in range(l))
                    for w in range(words)
                ]
                for i in range(n)
            ]
        elif mode == "permuted_uniform":
            vectors = list(reversed(frames[4]))
        elif mode == "correlated":
            shared = [rng.getrandbits(l) for _ in range(words)]
            vectors = [
                [
                    shared[w] ^ sum(int(rng.random() < 0.1) << bit for bit in range(l))
                    for w in range(words)
                ]
                for _ in range(n)
            ]
        elif mode in ["sparse", "dense"]:
            prob = 0.1 if mode == "sparse" else 0.9
            vectors = [
                [
                    sum(int(rng.random() < prob) << bit for bit in range(l))
                    for _ in range(words)
                ]
                for _ in range(n)
            ]
        else:
            vectors = [[rng.getrandbits(l) for _ in range(words)] for _ in range(n)]
        frames.append(vectors)
    golden = [
        [
            sum(
                int(sum((v[w] >> bit) & 1 for v in vectors) > n // 2) << bit
                for bit in range(l)
            )
            for w in range(words)
        ]
        for vectors in frames
    ]
    assert golden[4] == golden[9]
    digits = (l + 3) // 4
    (out / "vectors.mem").write_text(
        "\n".join(f"{v:0{digits}x}" for f in frames for vct in f for v in vct) + "\n"
    )
    (out / "golden.mem").write_text(
        "\n".join(f"{v:0{digits}x}" for frame in golden for v in frame) + "\n"
    )
    return out, len(frames)


PHASES = ["uniform_compute", "correlated_compute", "uniform_load_compute"]


def testbench(n, dim, l, m, stim):
    words = dim // l
    vaw = (n - 1).bit_length()
    waw = (words - 1).bit_length()
    return f"""`timescale 1ns/1ps
module power_tb;
reg clk=0;always #10 clk=~clk;
reg rst=1,load_valid=0,start=0;reg[{vaw-1}:0]load_vector_idx=0;
reg[{waw-1}:0]load_word_idx=0;reg[{l-1}:0]load_data=0;
wire busy,done,result_valid;wire[{waw-1}:0]result_word_idx;wire[{l-1}:0]result_data;
bundler_{m} dut(.clk(clk),.rst(rst),.load_valid(load_valid),.load_vector_idx(load_vector_idx),.load_word_idx(load_word_idx),.load_data(load_data),.start(start),.busy(busy),.done(done),.result_valid(result_valid),.result_word_idx(result_word_idx),.result_data(result_data));
reg[{l-1}:0] vectors[0:{10*n*words-1}];reg[{l-1}:0] golden[0:{10*words-1}];
integer i,w,r,frame=0,seen=0,jobs=0;reg checking=0;
always @(posedge clk) begin #9;
if(checking && result_valid) begin
 if(result_word_idx !== seen || result_data !== golden[frame*{words}+seen]) $fatal(1,"timing-netlist output mismatch frame=%0d word=%0d got=%h expected=%h",frame,seen,result_data,golden[frame*{words}+seen]);
 seen=seen+1;
end end
task load_frame(input integer target);
begin
 checking=0;
 for(i=0;i<{n};i=i+1) for(w=0;w<{words};w=w+1) begin
  load_valid=1;load_vector_idx=i;load_word_idx=w;load_data=vectors[(target*{n}+i)*{words}+w];@(negedge clk);
 end
 load_valid=0;
end endtask
task compute(input integer target);
begin
 frame=target;seen=0;checking=1;start=1;@(negedge clk);start=0;
 wait(done===1'b1);@(negedge clk);
 if(seen!={words}) $fatal(1,"wrong word count %0d",seen);
 checking=0;jobs=jobs+1;
end endtask
initial begin
 $readmemh("{stim}/vectors.mem",vectors);$readmemh("{stim}/golden.mem",golden);
 repeat(10) @(negedge clk);rst=0;
 load_frame(4);repeat(4) compute(4);
 $display("BEGIN uniform_compute time_ps=%0t",$time);$stop;
 repeat(64) compute(4);
 $display("END uniform_compute time_ps=%0t",$time);$stop;
 load_frame(6);repeat(4) compute(6);
 $display("BEGIN correlated_compute time_ps=%0t",$time);$stop;
 repeat(64) compute(6);
 $display("END correlated_compute time_ps=%0t",$time);$stop;
 $display("BEGIN uniform_load_compute time_ps=%0t",$time);$stop;
 for(r=0;r<8;r=r+1) begin load_frame(4+(r%2));compute(4+(r%2));end
 $display("END uniform_load_compute time_ps=%0t",$time);$stop;
 $display("POWER_SIM_PASS jobs=%0d",jobs);$finish;
end
initial begin #{(15*n*words+200*(words+3)+10000)*20};$fatal(1,"timeout");end
endmodule
"""


def simulate(c, case, stim):
    n, dim, l, m = c
    d = case / "power_timing"
    d.mkdir(exist_ok=True)
    tools = vivado().parent
    (d / "tb.sv").write_text(testbench(n, dim, l, m, stim))
    net = case / "routed_timesim.v"
    run(
        [
            tools / "xvlog",
            "--sv",
            net,
            d / "tb.sv",
            tools.parent / "data/verilog/src/glbl.v",
        ],
        d,
        "xvlog",
        300,
    )
    cmd = [
        tools / "xelab",
        "--debug",
        "all",
        "--mt",
        "2",
        "-L",
        "simprims_ver",
        "-L",
        "secureip",
        "--snapshot",
        "power_sim",
        "power_tb",
        "glbl",
    ]
    cmd += ["--sdfmax", f"/power_tb/dut={case}/routed.sdf"]
    run(cmd, d, "xelab", 900)
    script = ["run all"]
    for phase in PHASES:
        # Routed netlist is flat: log mapped wires, not BRAM model internals.
        script += [
            f"open_saif {{{d}/{phase}.saif}}",
            "log_saif [get_objects /power_tb/dut/*]",
            "run all",
            "close_saif",
        ]
        if phase != PHASES[-1]:
            script += ["run all"]
    script += ["run all", "quit"]
    (d / "simulate.tcl").write_text("\n".join(script) + "\n")
    run([tools / "xsim", "power_sim", "-tclbatch", d / "simulate.tcl"], d, "xsim", 1800)
    log = (d / "xsim.log").read_text()
    assert "POWER_SIM_PASS" in log
    assert not re.search(
        r"(?:Error:|Fatal:|Timing violation)", log, re.I
    ), "Simulation error or timing violation"
    phase_results = []
    for phase in PHASES:
        times = [
            int(re.search(rf"{edge} {phase} time_ps=(\d+)", log)[1])
            for edge in ["BEGIN", "END"]
        ]
        sf = d / (phase + ".saif")
        assert sf.stat().st_size > 1000

        # XSIM adds a Verilog escaped-identifier wrapper to flattened net names.
        # Remove only that wrapper; preserve interior SAIF escaping and all times.
        def name_only(match):
            name = match[2]
            if name.startswith("\\\\"):
                name = name[2:]
            if name.endswith("\\"):
                name = name[:-1]
            return match[1] + name + match[3]

        canonical = re.sub(
            r"^(\s*\()(\S+)(\s+\(T0 .*)$", name_only, sf.read_text(), flags=re.M
        )
        normalized = d / (phase + ".normalized.saif")
        normalized.write_text(canonical)
        phase_results.append(
            dict(
                phase=phase,
                begin_ps=times[0],
                end_ps=times[1],
                duration_ns=(times[1] - times[0]) / 1000,
                saif_sha256=sha(sf),
                normalized_saif_sha256=sha(normalized),
                simulation="post_route_timing",
            )
        )
    return d, phase_results


def power_reports(c, case, d, phases):
    script = [f"open_checkpoint {{{case}/routed.dcp}}"]
    # Reopen checkpoint between activity scenarios to avoid annotation carryover.
    for i, p in enumerate(PHASES):
        if i:
            script += ["close_design", f"open_checkpoint {{{case}/routed.dcp}}"]
        script += [
            f"read_saif -strip_path power_tb/dut -out_file {{{d}/{p}_unmatched.rpt}} {{{d}/{p}.normalized.saif}}",
            f"report_power -file {{{d}/{p}_power.rpt}}",
            f"report_power -format xml -file {{{d}/{p}_power.xml}}",
        ]
    script += ["exit"]
    (d / "power.tcl").write_text("\n".join(script) + "\n")
    run(
        [
            vivado(),
            "-mode",
            "batch",
            "-nojournal",
            "-nolog",
            "-notrace",
            "-source",
            d / "power.tcl",
        ],
        d,
        "power_reports",
        900,
    )
    logs = (d / "power_reports.log").read_text()
    matches = re.findall(r"Design nets matched\s*=\s*(\d+) of (\d+)", logs)
    assert len(matches) == 3
    rows = []
    for i, p in enumerate(PHASES):
        text = (d / f"{p}_power.rpt").read_text()
        r = dict(
            n=c[0],
            dimension=c[1],
            lanes=c[2],
            method=c[3],
            phase=p,
            simulation=phases[i]["simulation"],
            duration_ns=phases[i]["duration_ns"],
        )
        for key, label in [
            ("dynamic_w", "Dynamic"),
            ("static_w", "Device Static"),
            ("total_w", "Total On-Chip Power"),
        ]:
            match = re.search(
                r"\|\s*" + re.escape(label) + r" \(W\)\s*\|\s*([\d.]+)", text
            )
            assert match, (p, key)
            r[key] = float(match[1])
        confidence = re.search(r"\|\s*Confidence Level\s*\|\s*(\w+)", text)
        r["confidence"] = confidence[1] if confidence else "UNKNOWN"
        r.update(
            matched_nets=int(matches[i][0]),
            design_nets=int(matches[i][1]),
            matched_net_percent=100 * int(matches[i][0]) / int(matches[i][1]),
        )
        jobs = 8 if p == "uniform_load_compute" else 64
        r.update(
            bundles_in_window=jobs,
            service_time_ns=r["duration_ns"] / jobs,
            dynamic_energy_nj=r["dynamic_w"] * r["duration_ns"] / jobs,
            total_energy_nj=r["total_w"] * r["duration_ns"] / jobs,
        )
        expected_cycles = (
            (c[0] + 1) * (c[1] // c[2]) + 3
            if p == "uniform_load_compute"
            else c[1] // c[2] + 3
        )
        assert abs(r["service_time_ns"] - expected_cycles * PERIOD) < 0.01
        # Precise annotation coverage is read from log/reports by the audit step.
        r["annotation_report"] = str(d / f"{p}_unmatched.rpt")
        dumps = dict(phases[i])
        dumps.update(r)
        rows.append(dumps)
    return rows


def case_dir(root, case):
    n, dimension, lanes, method = case
    return root / f"n{n}_d{dimension}_l{lanes}" / method


def run_hdc(root, widths, workers, include_power=False, pilot=False):
    work = root / "runs/hdc"
    configs = (
        [(15, 1024, 32)] if pilot else [case for case in CONFIGS if case[0] in widths]
    )
    cases = [
        (*case, method)
        for case, method in product(configs, PRIMARY)
        if not pilot or method == "MAJ5"
    ]
    stimulus = {
        case: stimuli(*case, work / "stimuli" / f"n{case[0]}_d{case[1]}_l{case[2]}")[0]
        for case in configs
    }

    def implement(case):
        n, dimension, lanes, method = case
        where = case_dir(work, case)
        source = case_dir(REPO / "inputs/hdc", case)
        design, leaf = source / "design.sv", source / "leaf.v"
        key = sha(design) + sha(leaf) + sha(HDC_FLOW) + str(vivado())
        marker = where / "route_input_hashes.txt"
        if not marker.exists() or marker.read_text() != key:
            marker.unlink(missing_ok=True)
            vivado_batch(
                HDC_FLOW,
                where,
                "vivado",
                [design, leaf, f"bundler_{method}", where, ARTIX, PERIOD],
                timeout=3600,
            )
            route_metrics(where)
            marker.write_text(key)
        metrics, used = route_metrics(where)
        lut = used(r"Slice LUTs\*?")
        delay = float(metrics["internal_datapath_delay_ns"])
        words = dimension // lanes
        return dict(
            n=n,
            method=method,
            dimension=dimension,
            lanes=lanes,
            post_route_slice_luts=lut,
            post_route_ff_cells=int(metrics["ff_cells"]),
            bram18_equivalents=int(metrics["ramb18"]) + 2 * int(metrics["ramb36"]),
            post_route_internal_datapath_delay_ns=delay,
            routed_area_delay_lut_ns=lut * delay,
            post_route_worst_setup_slack_ns=metrics["worst_setup_slack_ns"],
            post_route_worst_hold_slack_ns=metrics["worst_hold_slack_ns"],
            compute_done_cycles=words + 2,
            compute_launch_interval_cycles=words + 3,
            load_plus_compute_cycles=(n + 1) * words + 3,
        )

    csvwrite(root / "data/hdc_resources.csv", jobs(implement, cases, workers))
    if include_power:

        def measure(case):
            where = case_dir(work, case)
            power_directory, phases = simulate(case, where, stimulus[case[:3]])
            return power_reports(case, where, power_directory, phases)

        fields = (
            "n",
            "method",
            "dimension",
            "lanes",
            "phase",
            "duration_ns",
            "bundles_in_window",
            "confidence",
            "matched_net_percent",
            "dynamic_w",
            "static_w",
            "total_w",
            "dynamic_energy_nj",
            "total_energy_nj",
        )
        csvwrite(
            root / "data/hdc_power.csv",
            (row for result in jobs(measure, cases, workers) for row in result),
            fields,
        )

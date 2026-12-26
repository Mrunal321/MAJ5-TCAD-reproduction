"""Functional simulation of Vivado routed majority circuits."""

import random
import re
from workflow import run


def vectors(n, path):
    vals = set(range(1 << n)) if n <= 13 else set()
    mask = (1 << n) - 1
    for k in range(n + 1):
        v = (1 << k) - 1
        for j in range(n):
            vals.add(((v << j) | (v >> (n - j))) & mask)
    rng = random.Random(20261206 + n)
    vals.update(rng.getrandbits(n) for _ in range(1000))
    path.write_text(
        "".join(f"{v:x} {int(v.bit_count()>=(n+1)//2)}\n" for v in sorted(vals))
    )
    return path


def routed_simulation(n, directory, vector_path, vendor_models):
    d = directory
    net = d / "routed_timesim.v"
    v = vector_path
    VDIR = vendor_models
    tb = d / "routed_functional_tb.v"
    # Icarus does not implement the $setuphold delayed signals selected by
    # XIL_TIMING. Select the vendor primitives' FUNCTIONAL branch instead.
    # The original routed netlist remains intact; no cell/connection is edited.
    functional = d / "routed_for_functional_sim.v"
    functional.write_text(
        net.read_text().replace(
            "`define XIL_TIMING",
            "// XIL_TIMING disabled for functional UNISIM simulation; STA supplies timing.",
        )
    )
    tb.write_text(f"""`timescale 1ns/1ps
module tb;
reg clk=0; reg [{n-1}:0] x=0; wire maj;
integer fileid,readok,expected,tests=0,errors=0;
reg_top dut(.clk(clk),.x(x),.maj(maj));
always #10 clk=~clk;
initial begin
 #200;
 fileid=$fopen("{v}","r");
 if(fileid==0) $fatal(1,"Vector file missing");
 while (!$feof(fileid)) begin
  @(negedge clk);
  readok=$fscanf(fileid,"%h %d\\n",x,expected);
  if(readok==2) begin
   @(posedge clk); @(posedge clk); #2;
   tests=tests+1;
   if(maj !== expected[0]) begin
    if(errors<5) $display("MISMATCH x=%h actual=%b expected=%d",x,maj,expected);
    errors=errors+1;
   end
  end
 end
 $display("ROUTED_FUNCTIONAL n={n} tests=%0d errors=%0d",tests,errors);
 if(errors>0) $fatal(1,"Routed netlist mismatch");
 $finish;
end
endmodule
""")
    cmd = [
        "iverilog",
        "-g2012",
        "-s",
        "tb",
        "-s",
        "glbl",
        "-y",
        VDIR / "unisims",
        "-o",
        d / "routed_functional_sim",
        tb,
        functional,
        VDIR / "glbl.v",
    ]
    run(cmd, d, "routed_functional_compile", timeout=180)
    out = run(
        ["vvp", d / "routed_functional_sim"],
        d,
        "routed_functional_simulation",
        timeout=300,
    )
    match = re.search(r"ROUTED_FUNCTIONAL n=\d+ tests=(\d+) errors=0", out)
    if not match or int(match[1]) != len(v.read_text().splitlines()):
        raise RuntimeError(f"Incomplete routed-netlist simulation in {d}")
    (d / "routed_functional_sim").unlink()
    return int(match[1])

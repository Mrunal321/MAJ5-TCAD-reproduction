# Reproducing the paper and supplement

The experiments start from the frozen Verilog, SystemVerilog, and pre-mapping BLIF benchmarks under `inputs/`. The BLIF inputs preserve the original structural and common-lowered representations so the downstream mapper receives the same network and ordering. The ABC workflow also lowers the RTL again and checks it against the common BLIF. `python3 reproduce.py check-inputs` verifies the benchmark manifest. Counts, timings, power measurements, mapped networks, checkpoints, logs, and plots are generated under `build/`.

## Reference tools

| Commands | Reference environment |
| --- | --- |
| All | Ubuntu 24.04 x86-64 and Python 3.12 |
| `structure`, `abc`, `mig`, `asic`, FPGA cone checks | [ABC](https://github.com/berkeley-abc/abc/tree/ee899284b854bbd37acc9ddbe1dc598c9a2cf151) 1.01 at the linked revision. Set `ABC_BIN` if it is outside `PATH`. |
| `abc`, `ecp5` | Yosys 0.33, revision `2584903a060` (Ubuntu `0.33-5build2`), including its bundled ABC. Set `YOSYS_BIN` to override. |
| `mig` | CMake 3.20 or later and a C++17 compiler. The included CMake target fetches Mockturtle at `420f0271ab9f63a1644bf465ab47c970c173bd7b`. The reference compiler was GCC 13.3. |
| `artix7`, `large`, `ultrascale`, `clock`, `hdc`, `power` | Vivado 2024.2 build 5239630, with Artix-7 and Zynq UltraScale+ device support. `VIVADO_BIN` can point to the installation's `bin/vivado`. `artix7` additionally uses Icarus Verilog 12.0 and the installed UNISIM models. `power` uses the XSim tools in the same Vivado installation. |
| `ecp5` | nextpnr-ecp5 0.6 at `ca2e328a5fa7c538c5dad843558c66822bc4d5af` and the 25k chip database from Ubuntu `nextpnr-ecp5-chipdb=0.6-3build5`. The reference binary was built with `ARCH=ecp5`, `BUILD_PYTHON=OFF`, and `EXTERNAL_CHIPDB=ON`. Set `NEXTPNR_ECP5_BIN` if needed. |
| `asic` | The ASAP7, MCNC, and Sky130 Genlibs are fetched from the same pinned Mockturtle revision and checked by SHA-256. For offline runs, pass `--genlib-dir` with the three matching files. |
| `render` | Matplotlib 3.6.3 and NumPy 1.26.4. On Ubuntu 24.04, install `python3-matplotlib` and `python3-numpy` for the reference Python 3.12 setup. A Python 3.11 virtual environment can install `requirements-figures.txt`. Font and FreeType versions may affect the PDF drawing even when the source CSVs agree. |

For the ECP5 source build, install the matching chip database and Boost/Eigen development packages, then configure the pinned nextpnr checkout with `-DARCH=ecp5 -DBUILD_GUI=OFF -DBUILD_PYTHON=OFF -DEXTERNAL_CHIPDB=ON -DEXTERNAL_CHIPDB_ROOT=/usr/share/nextpnr -DECP5_CHIPDB=/usr/share/nextpnr/ecp5`. Build the `nextpnr-ecp5` target. The reference `chipdb-25k.bin` SHA-256 is `7bfb8324686a8c3323ba5542b3146e0ceb2505c345b222715362c3faff9d5ca9`. Synthesis, placement, routing, delay, and power estimates can depend on the tool and device database builds.

## Result files

The manuscript uses odd widths 5–61 for its main comparisons. The larger comparison and HDC use their own cohorts. Run `python3 reproduce.py all` to produce all CSVs. Wait for all processes writing to the same output directory to finish before rendering.

| Command | Generated files of interest | Paper |
| --- | --- | --- |
| `structure` | `theoretical_budgets.csv`, `structural_fa_per_width.csv`, `large_width_structure.csv`, explicit fused and unfused LUT covers | Fig. 1(d), Table S1, larger-width structure |
| `abc` | `canonical_abc.csv`, `common_abc.csv`, `bdd_small_abc.csv`, `tech_lut_size_per_width.csv`, `counter_graph_operation_audit.csv` | Tables II–IV and S2–S7/S9 |
| `mig` | `mig_to_lut.csv`, `manuscript_table_ii.csv` after `abc` | Table II, Table S10 |
| `artix7` | `physical.csv`, `bdd_small_physical.csv`, `lut_support.csv`, `tech_actual_bel_pairs.csv`, `tech_encoder_function_attribution.csv`. Combined with `abc`, also writes `independent_summary.csv`, `manuscript_table_iv.csv`, and the paired Counter-Graph summary. With `structure`, it also writes `figure_1d.csv`. | Tables III–IV and S4–S7, Fig. S1 |
| `large` | `large_routes.csv`, `manuscript_table_v.csv` | Table V, Table S8 |
| `ultrascale`, `ecp5`, `artix7` | Per-family CSVs and merged `tech_cross_fpga_per_width.csv` | Table S11 |
| `clock` | `tech_timing_constraint_sensitivity_complete.csv` | Table S12 |
| `asic` | `standard_cell_per_width.csv` | Table S13 |
| `hdc` | `hdc_resources.csv`, `manuscript_table_vi.csv` | Table VI, Table S14, Fig. S2 |
| `power` | `hdc_resources.csv`, `hdc_power.csv` | Table S15 |

`abc` checks the canonical and common-lowered circuits against an independently constructed majority BDD. The Counter-Graph cases use a reconstruction of arXiv:2504.03262, with exhaustive local truth-table checks and a weighted-column audit. The generated RTL is checked against the frozen input, and ABC verifies the graph and its mapped networks. The operation-count CSV reports the recreated graphs. To check the third-party reference counts, download the pinned author [tcad.json](https://raw.githubusercontent.com/debjyoti0891/crumbly-majority/3d5835e31ab0424de7b131e9e66d5d2080e6c9cd/nk_decomposition/circt_exp/tcad.json) and pass `--countergraph-reference /path/to/tcad.json` to `reproduce.py abc`.

`artix7` simulates the actual routed majority netlists with deterministic vectors and computes LUT support from placed-cell truth tables and connectivity. `ultrascale` and `ecp5` verify the routed combinational cones. `power` runs maximum-SDF post-route simulation against deterministically generated HDC workloads, then computes per-bundle energy from the activity-annotated Vivado power reports. The HDC RTL and workloads are independent of the archived resource and power values.

## Experimental plot inputs

Each figure is plotted from the data generated by its experiment. The plot layouts reproduce the manuscript and supplementary exports used for this artifact.

| Plot | Direct CSV input in `build/data/` | Source measurements |
| --- | --- | --- |
| Fig. 4(a) | `tech_lut_size_aggregate.csv` | `tech_lut_size_per_width.csv`, optimized canonical mapping |
| Fig. 4(b) | `tech_mig_to_lut_aggregate.csv` | `mig_to_lut.csv`, matching MIG optimization states and capacity 6 |
| Fig. 4(c) | `independent_summary.csv` | `physical.csv` for logical LUT cells and occupied Slice LUTs |
| Fig. 4(d) | `tech_cross_fpga_aggregate.csv` | `tech_cross_fpga_per_width.csv`, counts summed within each device family |
| Fig. S1 | `lut_support.csv` | Placed Artix-7 logical LUT functions |
| Fig. S2 | `hdc_resources.csv` | Routed HDC kernels at `N=31`, `D=4096` |

`python3 reproduce.py render` rebuilds these PDFs and the 15 supplementary tables using the generated data. The repository contains only the experimental inputs and the code required for the reported cohorts. The experiment log beside each run records the tool invocation.

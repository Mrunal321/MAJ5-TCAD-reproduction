# MAJ5 majority-decomposition artifact

Regenerate the experimental data for *LUT-Efficient Exact Decomposition of n-Input Majority Functions Using Symmetric Weighted Encoding* and its supplement. The benchmark circuits, experiment scripts, and plotting scripts are included. Each run writes fresh CSVs to `build/data/`.

### Quick start

With Python 3.12, Yosys 0.33, and the standalone ABC executable installed:

```sh
python3 reproduce.py check-inputs
python3 reproduce.py structure abc --jobs 4
```

For a short smoke run, add `--width 15 --output build/smoke`. Once the tools in [REPRODUCIBILITY.md](REPRODUCIBILITY.md) are installed, run the full paper and supplement:

```sh
cmake -S mapper -B build/mapper -DCMAKE_BUILD_TYPE=Release
cmake --build build/mapper --parallel 4
python3 reproduce.py all --jobs 4
python3 reproduce.py render
```

Run experiments individually using `structure`, `abc`, `mig`, `artix7`, `large`, `ultrascale`, `ecp5`, `clock`, `asic`, `hdc`, or `power`. The FPGA and power runs require the corresponding EDA tools and can take substantially longer than the logic runs. Rendering reads the generated CSVs and writes the experimental PDFs to `build/figures/` and the supplementary LaTeX tables to `build/tables/`.

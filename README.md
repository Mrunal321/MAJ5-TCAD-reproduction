# MAJ5 majority decomposition

Reproduction code and benchmarks for *LUT-Efficient Exact Decomposition of n-Input Majority Functions Using Symmetric Weighted Encoding*.

## Quick start

With Python 3.12, Yosys 0.33, and the standalone ABC executable installed:

```sh
python3 reproduce.py check-inputs
python3 reproduce.py structure abc --width 15 --output build/smoke --jobs 4
```

Install the tools listed in [Reproducing the paper](REPRODUCIBILITY.md) before running the full workflow.

```sh
cmake -S mapper -B build/mapper -DCMAKE_BUILD_TYPE=Release
cmake --build build/mapper --parallel 4
python3 reproduce.py all --jobs 4
python3 reproduce.py render
```

Use `python3 reproduce.py --help` to list individual experiments. Results go to `build/data/`, `build/figures/`, and `build/tables/`.

The experiment code is in `experiments/`, frozen benchmarks are in `inputs/`, and plotting and table scripts are in `render/`.

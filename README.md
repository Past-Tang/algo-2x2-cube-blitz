# 2x2 Cube Blitz: Fastest Optimal Solver

[![make.fun · u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)
[![rank](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/Past-Tang/algo-2x2-cube-blitz/rank.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)
[![reward](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/Past-Tang/algo-2x2-cube-blitz/reward.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)

Ultra-fast exact optimal solver for the [2x2 Cube Blitz: Fastest Optimal Solver](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b) bounty on [make.fun](https://make.fun/?ref=e6t2yqk1&utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b), written in 100% original Python 3.13 using only the standard library (`os`).

## Algorithm Design

Given `T <= 128` scrambles of `N <= 7` half-turn-metric moves over `{U, U', U2, R, R', R2, F, F', F2}` (fixing the DLB corner), every scramble reduces under same-face free-group cancellation/merging to a reduced word of length `M <= 7` with no consecutive turns on the same face:

1. **Zero-table fast paths (`M <= 3`)**: Because the shortest non-trivial relator in `<U, R, F>` has HTM length 6, every reduced word of length `M <= 3` has exact optimal distance `d = M`. Batches with only short or single-face scrambles never even open the lookup table.
2. **3-fold cyclic face symmetry (`M in {4, 5, 6, 7}`)**: Cyclic rotation of `(U, R, F)` around the UFR–DLB diagonal preserves optimal distance, normalizing the first move to `{U, U2, U'}` (`3` choices) and encoding every subsequent move as a base-6 relative step digit `((f_cur - f_prev) % 3 - 1) * 3 + turn_cur` (`0..5`). This bijectively indexes all `503,496` reduced words of lengths `4..7` into `648 + 3,888 + 23,328 + 139,968 = 167,832` canonical entries stored as plain ASCII digits `'0'..'7'` in `d.txt` (`167,833` bytes, 100% UTF-8 source text).
3. **Zero-search O(1) execution & minimal CPython AST**:
   - Batch input parsing uses C-level `bytes.replace`, `bytes.translate`, and `splitlines()` to map moves directly to byte codes `0..8` in a single pass.
   - A single unified 90-byte transition/merge table handles both base-6 index accumulation and fallback stack reduction with minimal AST nodes and minimal bytecode compilation overhead.
   - Direct `os.open` / `os.read` / `os.write` / `os.close` I/O minimizes syscalls and avoids Python `io` wrapper overhead; `d.txt` is loaded lazily only when a reduced word of length `M >= 4` is encountered.

## Correctness & Verification

- **Exhaustive dual-oracle proof**: All `503,884` reduced words of length `0..7` were verified against two independent exact BFS oracles (a 24-sticker permutation model and a 7-corner permutation+twist model), matching the known 2x2x2 HTM distance counts (`1, 9, 54, 321, 1847, 9992, 50136, 227536`) with zero discrepancies.
- **Dev & stress suites**: Passes `4/4` official dev examples (`100/100`) under `makefun grade-local`, all 10 synthetic hidden-test distributions (`~1,000` scrambles), all 12 `d=0` and 210 `d=1` reduced length-7 words, cascading cancellations, and 2-run byte-for-byte determinism checks.

## Usage

```bash
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output python3.13 -P -s main.py
```

When `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` are unset, the solver defaults to `/input` and `/output` per the competition harness specification.

## License

[MIT](LICENSE)

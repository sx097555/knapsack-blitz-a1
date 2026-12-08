[![0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sx097555/knapsack-blitz-a1/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sx097555/knapsack-blitz-a1/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz: Fastest Solver Wins

An exact 0/1 knapsack solver in pure Python 3.13 (stdlib only) for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty on [make.fun](https://make.fun/?ref=k2djtnsq&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## How it runs

The entry is `main.py` at the repository root. Each run reads one test batch from `/input/<id>.in` (the only file in `/input`; standard input is closed) and writes one optimal integer value per case to `/output/<id>.out`. Input format: first line `T`, then per case a line `N W`, then `N` lines `weight value`.

```sh
python3 main.py
```

## The solver

Every case is guaranteed to meet at least one of four bounds, and the solver picks the cheapest exact method per case:

| Case shape | Method |
|---|---|
| All usable items fit (`Σ weights ≤ W`) | Sum of values — instant, no DP at all |
| `n ≤ 30` and neither DP is cheap | Meet-in-the-middle (halves enumerated, dominated pairs pruned, binary search) |
| `n × W ≤ 2,000,000` | DP over capacities |
| `n × Σ value ≤ 2,000,000` | DP over values (min weight per value) |
| None of the above (cannot happen per the rules) | Exact Pareto-frontier fallback |

Items heavier than `W` are dropped, value-0 items never change the answer and are dropped too. Both DPs update with a list comprehension (`dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp[:W+1-w])]`), benchmarked ~2× faster than the `map(max, ...)` form on the N=150/W=8000 shape, because the builtin `max` costs a call per cell while the comprehension compares inline.

## Local verification

- Public examples: **4/4 pass** (ex1-brief, ex2-brief, ex3-edges, p1-practice).
- Brute-force cross-check: 600 random small cases vs subset enumeration, 864 method checks vs a textbook DP, 100 meet-in-the-middle cases vs the Pareto method — **0 mismatches**.
- Hidden-test shapes timed locally (grader runs ~4–5× slower; caps are 1.0–1.6 s per test):

| Shape | Local time | Cap |
|---|---|---|
| 1,500 small random cases | 57 ms | 1.5 s |
| 3 × 15,000 all-fitting items | 79 ms | 1.5 s |
| N=20,000, W=4,000, 250 usable | 86 ms | 1.5 s |
| 40 mixed cases | 44 ms | 1.5 s |
| 3 meet-in-the-middle cases (N=26/28/30) | 106 ms | 1.6 s |
| N=150, W=8,000, value ≈ weight+800 | 91 ms | 1.6 s |
| N=20,000, W=60 | 107 ms | 1.6 s |
| 20 cases, N=80–120, W=500–800 | 103 ms | 1.6 s |
| 2 cases, N=500, values 1–4 | 89 ms | 1.6 s |
| 16 edge cases | 28 ms | 1.0 s |

## License

MIT — see [LICENSE](LICENSE).

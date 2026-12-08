"""0/1 Knapsack Blitz: adaptive exact solver (Python 3.13, stdlib only).

Reads a batch of cases from /input/<id>.in (the only file in /input;
argv[1]/argv[2] may override the input/output paths for local testing)
and writes one optimal integer value per case to /output/<id>.out.

Per case the solver picks the cheapest exact method the case's bounds
allow (RULES.txt guarantees every case meets at least one bound):
  * all usable items fit -> sum of values (fast path);
  * n <= 30 and neither DP is cheap -> meet-in-the-middle;
  * n*W small -> DP over capacities (list-comprehension update);
  * n*sum(value) small -> DP over values (list-comprehension update);
  * otherwise -> exact Pareto-frontier fallback.
Usable items are those with weight <= W; value-0 items never change
the answer and are dropped.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62          # larger than any possible total weight (<= 2e16)
DP_LIMIT = 2000000     # bound (1)/(2) from the rules
MITM_DP_CELLS = 50000  # below this a DP beats meet-in-the-middle


def dp_weight(items, W):
    """Max value with capacity W. items: list of (weight, value).
    dp[c] is the best value with total weight at most c, so dp is
    non-decreasing and dp[W] is the answer. The whole width is updated
    every item: narrowing the update to a running cap would leave stale
    zeros past the cap, which later items would read as source values.
    The update is a list comprehension, not map(max, ...): the builtin
    max costs a call per cell, the comprehension's inline comparison
    does not (benchmarked ~2.3x faster on the N=150/W=8000 shape).
    """
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[w:] = max(dp[w:], dp[:W+1-w] + v); the comprehension
        # materialises fully before the assignment overwrites dp.
        sh = dp[:W + 1 - w]
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], sh)]
    return dp[W]


def dp_value(items, W, sumv):
    """Min weight per exact value; answer is the largest value with
    weight <= W. items: list of (weight, value)."""
    dp = [INF] * (sumv + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        cur += v
        # dp[v:] = min(dp[v:], dp[:-v] + w); list comprehension, same
        # reason as dp_weight (benchmarked ~1.8x faster than map(min)).
        sh = dp[:cur + 1 - v]
        dp[v:cur + 1] = [a if a <= b + w else b + w
                         for a, b in zip(dp[v:cur + 1], sh)]
    return max((i for i, x in enumerate(dp) if x <= W), default=0)


def _subsets(part):
    res = [(0, 0)]
    for w, v in part:
        res += [(a + w, b + v) for a, b in res]
    return res


def _prune(pairs):
    """Keep Pareto-optimal (weight, value) pairs, sorted by weight,
    values strictly increasing."""
    pairs.sort()
    rw = []
    rv = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    return rw, rv


def mitm(items, W):
    """Meet-in-the-middle for n <= 30."""
    half = len(items) // 2
    left = _subsets(items[:half])
    rw, rv = _prune(_subsets(items[half:]))
    ans = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Exact Pareto-frontier method (fallback; only used if a case met
    none of the four bounds, which the rules say never happens)."""
    front = [(0, 0)]
    for w, v in items:
        new = [(a + w, b + v) for a, b in front if a + w <= W]
        merged = sorted(front + new)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                pruned.append((a, b))
        front = pruned
    return front[-1][1] if front else 0


def solve_case(items, W):
    """items: usable (weight <= W), value > 0 items. Returns optimum."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    sumw = 0
    sumv = 0
    for w, v in items:
        sumw += w
        sumv += v
    if sumw <= W:
        return sumv
    cost_w = n * W
    cost_v = n * sumv
    if n <= 30:
        if min(cost_w, cost_v) > MITM_DP_CELLS:
            return mitm(items, W)
        if cost_w <= cost_v:
            return dp_weight(items, W)
        return dp_value(items, W, sumv)
    if cost_w <= cost_v:
        if cost_w <= DP_LIMIT:
            return dp_weight(items, W)
    elif cost_v <= DP_LIMIT:
        return dp_value(items, W, sumv)
    return pareto(items, W)


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    elif len(sys.argv) > 1:
        in_path, out_path = sys.argv[1], None
    else:
        names = [f for f in os.listdir('/input') if f.endswith('.in')]
        in_path = '/input/' + names[0]
        out_path = None
    if out_path is None:
        base = os.path.basename(in_path)
        if base.endswith('.in'):
            base = base[:-3]
        out_path = '/output/' + base + '.out'
    with open(in_path, 'rb') as f:
        data = f.read().split()
    if not data:
        open(out_path, 'w').close()
        return
    nums = iter(map(int, data))
    t = next(nums)
    out = []
    for _ in range(t):
        n_in = next(nums)
        W = next(nums)
        items = []
        for _ in range(n_in):
            w = next(nums)
            v = next(nums)
            if w <= W and v > 0:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, 'w') as f:
        f.write('\n'.join(out))
        if out:
            f.write('\n')


if __name__ == '__main__':
    main()

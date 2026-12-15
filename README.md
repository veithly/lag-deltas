# lag-deltas

Keep exact integer lag products as sensor counts or other signed samples
enter and leave a fixed-width window. No third-party dependencies; Python
3.10+. Copy lag_deltas.py into your project.

    >>> from lag_deltas import LagWindow
    >>> w = LagWindow(3, [1, 2])
    >>> for x in [2, -1, 4]:
    ...     w.push(x)
    >>> old = w.snapshot()
    >>> old
    Profile(count=3, total=5, squares=21, products=((1, -6), (2, 8)))
    >>> w.push(3)
    >>> w.snapshot()
    Profile(count=3, total=6, squares=26, products=((1, 8), (2, -3)))
    >>> old.quadratic(3, {2: 1})
    28

A lag k records the sum of x[i] * x[i+k] over available pairs; no wrap
or normalization. Missing pairs contribute zero, including during warmup.
Repeated lag arguments coalesce. Width must be positive; lags must be
between 1 and width-1. All numeric inputs must be plain Python integers.
Snapshots are immutable; a window has one writer and no synchronization.

The optional quadratic query sums over **ordered** pairs i != j. The
coefficient for an absolute gap k is baseline + changes.get(k, 0).
A change for an untracked lag raises KeyError. With L tracked lags and
width W, updates, snapshots and queries each require O(L+1) arithmetic
operations; mutable storage is O(W+L). Costs of big-integer arithmetic
vary with operand size. A push subtracts each pair leaving at the old
end and adds its replacement at the new end, without rescanning.

Run tests from this directory:

    python3 -B -m unittest -q
    python3 -B -m doctest README.md

The checks compare every intermediate state to direct enumeration for
3,645 exhaustive and 320 seeded streams, plus 4,096-bit-scale inputs,
invalid arguments, ring wraparound and snapshot lifetime.

MIT licensed.

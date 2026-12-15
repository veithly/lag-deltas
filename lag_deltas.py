"""Exact lag products in a sliding integer stream. Python 3.10+, no dependencies."""
from collections.abc import Iterable, Mapping
from dataclasses import dataclass


def _int(value: int) -> int:
    if type(value) is not int:
        raise TypeError("expected a plain integer, not bool or a numeric approximation")
    return value


@dataclass(frozen=True, slots=True)
class Profile:
    """A detached summary of the current samples, oldest first."""

    count: int
    total: int
    squares: int
    products: tuple[tuple[int, int], ...]

    def quadratic(self, baseline: int, changes: Mapping[int, int]) -> int:
        """Evaluate the symmetric zero-diagonal lag form; changes are additive."""
        result = _int(baseline) * (self.total * self.total - self.squares)
        by_lag = dict(self.products)
        for lag, delta in changes.items():
            result += 2 * by_lag[_int(lag)] * _int(delta)
        return result


class LagWindow:
    """Maintain sum, sum of squares and selected lag products in a ring."""

    def __init__(self, width: int, lags: Iterable[int]):
        if _int(width) < 1:
            raise ValueError("width must be positive")
        keys = tuple(sorted({_int(lag) for lag in lags}))
        if any(not 1 <= lag < width for lag in keys):
            raise ValueError("lags must be positive and strictly below width")
        self._data = [0] * width
        self._next = self._count = self._sum = self._squares = 0
        self._products = dict.fromkeys(keys, 0)

    def push(self, sample: int) -> None:
        """Append one sample, evicting the oldest once the ring is full."""
        x = _int(sample)
        data = self._data
        width = len(data)
        pos = self._next
        old = data[pos]  # Unwritten slots are zero.
        for lag in self._products:
            # Read both endpoints before overwriting. Padding contributes zero.
            self._products[lag] += (data[(pos - lag) % width] * x
                                    - old * data[(pos + lag) % width])
        self._sum += x - old
        self._squares += x*x - old*old
        data[pos] = x
        self._next = (pos + 1) % width
        self._count = min(width, self._count + 1)

    def snapshot(self) -> Profile:
        """Return an immutable copy; later pushes cannot mutate this profile."""
        return Profile(self._count, self._sum, self._squares, tuple(self._products.items()))

"""Saiyan Sort: a joke sorting algorithm.

The array ends up sorted. The original power levels (your data) do not survive.

Stalin Sort removes every element that is out of order. Saiyan Sort removes
nothing: an element that falls behind the one before it is "nearly dead", and,
like a Saiyan, it comes back stronger (a Zenkai boost) until it beats its rival.
"""
from __future__ import annotations

from fractions import Fraction
from typing import List, NamedTuple, Optional, Tuple, Union

__all__ = ["saiyan_sort", "ZenkaiLog", "ScouterOverflowError"]

DEFAULT_MULTIPLIER = Fraction(3, 2)


class ZenkaiLog(NamedTuple):
    """One Zenkai boost: the element at ``index`` went from ``before`` to ``after`` to beat ``rival``."""

    index: int
    before: int
    rival: int
    after: int


class ScouterOverflowError(ValueError):
    """A boosted power level went over the scouter's limit. The scouter exploded."""

    def __init__(self, index: int, power: int, cap: int) -> None:
        super().__init__(f"It's over {cap}! (index {index} reached a power level of {power})")
        self.index = index
        self.power = power
        self.cap = cap


def _is_int(value: object) -> bool:
    # bool is a subclass of int, but True is not a power level.
    return isinstance(value, int) and not isinstance(value, bool)


def _to_multiplier(multiplier: object) -> Fraction:
    try:
        m = Fraction(multiplier)  # exact, so 1.5 becomes 3/2 and big ints never lose precision
    except (TypeError, ValueError, OverflowError) as exc:
        raise TypeError(f"multiplier must be a finite number, got {multiplier!r}") from exc
    if m <= 1:
        raise ValueError(f"multiplier must be greater than 1, got {multiplier!r}: that is not a Zenkai boost")
    return m


def saiyan_sort(
    arr: List[int],
    multiplier: Union[Fraction, int, float, str] = DEFAULT_MULTIPLIER,
    cap: Optional[int] = None,
) -> Tuple[List[int], List[ZenkaiLog]]:
    """Return ``(out, logs)``, where ``out`` is non-decreasing and ``logs`` records every Zenkai boost.

    Scanning left to right, an element smaller than the previous output value is replaced by
    ``max(prev + 1, floor(prev * multiplier))``. If ``cap`` is given and a boosted value exceeds it,
    ``ScouterOverflowError`` is raised. The input list is never modified.
    """
    if not isinstance(arr, list):
        raise TypeError(f"arr must be a list, got {type(arr).__name__}")
    for i, value in enumerate(arr):
        if not _is_int(value):
            raise TypeError(f"arr[{i}] must be an int, got {value!r}")
    m = _to_multiplier(multiplier)
    if cap is not None and not _is_int(cap):
        raise TypeError(f"cap must be an int or None, got {cap!r}")

    out = list(arr)
    logs: List[ZenkaiLog] = []
    for i in range(1, len(out)):
        rival, power = out[i - 1], out[i]
        if power >= rival:
            continue
        boosted = max(rival + 1, rival * m.numerator // m.denominator)
        if cap is not None and boosted > cap:
            raise ScouterOverflowError(i, boosted, cap)
        out[i] = boosted
        logs.append(ZenkaiLog(i, power, rival, boosted))
    return out, logs

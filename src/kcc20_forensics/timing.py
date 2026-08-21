"""Behavioral timing and fixed-target metrics without attribution claims."""

from __future__ import annotations

from datetime import datetime
from math import sqrt
from typing import Iterable, Sequence


def sample_coefficient_of_variation(values: Iterable[float]) -> float:
    rows = [float(value) for value in values]
    if len(rows) < 2:
        raise ValueError("at least two values are required")
    mean = sum(rows) / len(rows)
    if mean == 0:
        raise ValueError("coefficient of variation is undefined at zero mean")
    variance = sum((value - mean) ** 2 for value in rows) / (len(rows) - 1)
    return sqrt(variance) / abs(mean)


def inter_event_seconds(timestamps: Sequence[datetime]) -> tuple[float, ...]:
    ordered = sorted(timestamps)
    return tuple((right - left).total_seconds() for left, right in zip(ordered, ordered[1:]))


def target_band_counts(
    values: Iterable[float], targets: Iterable[float], *, absolute_tolerance: float
) -> tuple[dict[str, float | int], ...]:
    rows = [float(value) for value in values]
    if not rows or absolute_tolerance < 0:
        raise ValueError("values must be nonempty and tolerance nonnegative")
    result = []
    for target in targets:
        count = sum(abs(value - float(target)) <= absolute_tolerance for value in rows)
        result.append(
            {
                "target": float(target),
                "absolute_tolerance": absolute_tolerance,
                "count": count,
                "fraction": count / len(rows),
            }
        )
    return tuple(result)


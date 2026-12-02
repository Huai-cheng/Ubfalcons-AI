"""Evaluation metrics on recorded runs."""

from __future__ import annotations

import math


def point_to_polyline(px: float, py: float, line: list[tuple[float, float]]) -> float:
    """Shortest distance from a point to a polyline (cross-track error)."""
    if not line:
        raise ValueError('empty polyline')
    if len(line) == 1:
        return math.hypot(px - line[0][0], py - line[0][1])
    best = math.inf
    for (ax, ay), (bx, by) in zip(line[:-1], line[1:], strict=True):
        dx, dy = bx - ax, by - ay
        seg2 = dx * dx + dy * dy
        t = 0.0 if seg2 == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / seg2))
        best = min(best, math.hypot(px - (ax + t * dx), py - (ay + t * dy)))
    return best


def rmse(errors: list[float]) -> float:
    if not errors:
        raise ValueError('no errors given')
    return math.sqrt(sum(e * e for e in errors) / len(errors))

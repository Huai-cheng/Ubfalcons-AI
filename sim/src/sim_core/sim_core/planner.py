"""Midpoint planner stand-in: pair each blue cone with the nearest yellow cone.

Cones are in the car frame (x forward, y left). Blue = left boundary, yellow = right
(FS convention). This is a deliberately simple stand-in for Group 3's planner.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Cone:
    x: float
    y: float
    color: str  # 'blue' | 'yellow' | 'orange' | 'unknown'


def midpoint_path(
    cones: list[Cone], max_pair_dist: float = 6.0, min_x: float = 0.0
) -> list[tuple[float, float]]:
    """Return midpoints ahead of the car, sorted by distance. Empty list if no pairs."""
    blue = [c for c in cones if c.color == 'blue' and c.x >= min_x]
    yellow = [c for c in cones if c.color == 'yellow' and c.x >= min_x]
    pts: list[tuple[float, float]] = []
    for b in blue:
        best = min(yellow, key=lambda y: math.hypot(y.x - b.x, y.y - b.y), default=None)
        if best is None:
            continue
        if math.hypot(best.x - b.x, best.y - b.y) <= max_pair_dist:
            pts.append(((b.x + best.x) / 2.0, (b.y + best.y) / 2.0))
    pts = sorted(set(pts), key=lambda p: math.hypot(*p))
    return pts

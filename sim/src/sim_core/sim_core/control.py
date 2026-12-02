"""Pure pursuit stand-in controller (car frame: x forward, y left)."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class PurePursuitParams:
    wheelbase: float
    lookahead_min: float = 2.0  # m
    lookahead_gain: float = 0.5  # s  (Ld = gain * v + min)
    max_steer: float = 0.4  # rad


def lookahead_distance(p: PurePursuitParams, v: float) -> float:
    return p.lookahead_gain * max(0.0, v) + p.lookahead_min


def pick_target(path: list[tuple[float, float]], ld: float) -> tuple[float, float] | None:
    """First path point ahead of the car at distance >= ld; else the farthest point ahead."""
    ahead = [pt for pt in path if pt[0] > 0.0]
    if not ahead:
        return None
    for pt in ahead:
        if math.hypot(*pt) >= ld:
            return pt
    return max(ahead, key=lambda pt: math.hypot(*pt))


def steering(p: PurePursuitParams, target: tuple[float, float]) -> float:
    """Pure pursuit law: delta = atan(2 L sin(alpha) / Ld), clipped to max_steer."""
    tx, ty = target
    ld = math.hypot(tx, ty)
    if ld < 1e-6:
        return 0.0
    alpha = math.atan2(ty, tx)
    delta = math.atan2(2.0 * p.wheelbase * math.sin(alpha), ld)
    return max(-p.max_steer, min(p.max_steer, delta))

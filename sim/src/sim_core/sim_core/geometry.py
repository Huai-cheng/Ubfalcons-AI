"""Angles and 2D frame transforms."""

from __future__ import annotations

import math
from dataclasses import dataclass


def wrap_angle(a: float) -> float:
    """Wrap an angle to (-pi, pi]."""
    if not math.isfinite(a):
        raise ValueError(f'angle must be finite, got {a}')
    w = math.fmod(a + math.pi, 2.0 * math.pi)
    if w <= 0.0:
        w += 2.0 * math.pi
    return w - math.pi


@dataclass(frozen=True)
class Pose2D:
    """Position (m) and heading (rad) of a frame expressed in a parent frame."""

    x: float
    y: float
    yaw: float


def to_local(pose: Pose2D, px: float, py: float) -> tuple[float, float]:
    """Express a point given in the parent frame in the frame described by `pose`."""
    dx, dy = px - pose.x, py - pose.y
    c, s = math.cos(pose.yaw), math.sin(pose.yaw)
    return c * dx + s * dy, -s * dx + c * dy


def to_parent(pose: Pose2D, lx: float, ly: float) -> tuple[float, float]:
    """Express a point given in the `pose` frame in the parent frame."""
    c, s = math.cos(pose.yaw), math.sin(pose.yaw)
    return pose.x + c * lx - s * ly, pose.y + s * lx + c * ly

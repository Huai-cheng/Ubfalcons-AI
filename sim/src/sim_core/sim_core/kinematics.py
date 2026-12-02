"""Kinematic bicycle model and dead reckoning.

Used by the barebones test tool (ADR 0003) and the dead-reckoning stand-in.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from sim_core.geometry import wrap_angle


@dataclass(frozen=True)
class VehicleParams:
    wheelbase: float  # m
    max_steer: float  # rad
    max_accel: float  # m/s^2
    max_decel: float  # m/s^2 (positive number)


@dataclass(frozen=True)
class State:
    x: float = 0.0  # m
    y: float = 0.0  # m
    yaw: float = 0.0  # rad
    v: float = 0.0  # m/s, actual speed (>= 0)


def step(s: State, steer_req: float, v_req: float, dt: float, p: VehicleParams) -> State:
    """Advance the kinematic bicycle model by dt seconds.

    The actual speed moves towards the requested speed within accel/decel limits,
    so requested and actual speed are different values (Week 1 brief, Task 2).
    """
    if dt < 0.0:
        raise ValueError('dt must be >= 0')
    if dt == 0.0:
        return s
    steer = max(-p.max_steer, min(p.max_steer, steer_req))
    target = max(0.0, v_req)
    dv = target - s.v
    dv = max(-p.max_decel * dt, min(p.max_accel * dt, dv))
    v = s.v + dv
    v_mid = 0.5 * (s.v + v)
    yaw_rate = v_mid / p.wheelbase * math.tan(steer)
    yaw_mid = s.yaw + 0.5 * yaw_rate * dt
    return replace(
        s,
        x=s.x + v_mid * math.cos(yaw_mid) * dt,
        y=s.y + v_mid * math.sin(yaw_mid) * dt,
        yaw=wrap_angle(s.yaw + yaw_rate * dt),
        v=v,
    )


def turning_radius(wheelbase: float, steer: float) -> float:
    """Low-speed turning radius R = L / tan(delta). Infinite for zero steer."""
    t = math.tan(steer)
    return math.inf if t == 0.0 else wheelbase / abs(t)


def dead_reckon(s: State, speed: float, yaw_rate: float, dt: float) -> State:
    """Integrate measured speed and yaw rate (stand-in estimator)."""
    if dt <= 0.0:
        return s
    yaw_mid = s.yaw + 0.5 * yaw_rate * dt
    return State(
        x=s.x + speed * math.cos(yaw_mid) * dt,
        y=s.y + speed * math.sin(yaw_mid) * dt,
        yaw=wrap_angle(s.yaw + yaw_rate * dt),
        v=speed,
    )

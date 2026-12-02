import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from sim_core.kinematics import State, VehicleParams, dead_reckon, step, turning_radius

P = VehicleParams(wheelbase=1.55, max_steer=0.4, max_accel=3.0, max_decel=5.0)  # assumed values
DT = 0.01


def run(s: State, steer: float, v_req: float, seconds: float) -> State:
    for _ in range(int(round(seconds / DT))):
        s = step(s, steer, v_req, DT, P)
    return s


def test_zero_speed_stays_still() -> None:
    s = run(State(), steer=0.3, v_req=0.0, seconds=5.0)
    assert (s.x, s.y, s.v) == (0.0, 0.0, 0.0)


def test_straight_line() -> None:
    s = run(State(v=2.0), steer=0.0, v_req=2.0, seconds=1.0)
    assert s.x == pytest.approx(2.0, rel=1e-6)
    assert s.y == pytest.approx(0.0, abs=1e-9)


def test_requested_vs_actual_speed_differ() -> None:
    s = step(State(), 0.0, 10.0, 0.1, P)
    assert s.v == pytest.approx(P.max_accel * 0.1)


def test_constant_steer_circle_radius() -> None:
    steer, v = 0.2, 2.0
    s = State(v=v)
    xs, ys = [], []
    for _ in range(3000):
        s = step(s, steer, v, DT, P)
        xs.append(s.x)
        ys.append(s.y)
    r_expected = turning_radius(P.wheelbase, steer)
    # Left turn: centre at (0, R). Distances to centre must equal R within 2 %.
    dists = [math.hypot(x, y - r_expected) for x, y in zip(xs, ys, strict=True)]
    assert max(abs(d - r_expected) for d in dists) < 0.02 * r_expected


def test_steer_is_clipped() -> None:
    a = run(State(v=2.0), steer=5.0, v_req=2.0, seconds=1.0)
    b = run(State(v=2.0), steer=P.max_steer, v_req=2.0, seconds=1.0)
    assert (a.x, a.y, a.yaw) == pytest.approx((b.x, b.y, b.yaw))


def test_negative_dt_rejected() -> None:
    with pytest.raises(ValueError):
        step(State(), 0.0, 1.0, -0.01, P)


def test_zero_dt_no_change() -> None:
    s = State(1.0, 2.0, 0.3, 1.5)
    assert step(s, 0.2, 3.0, 0.0, P) == s


@given(st.floats(-1.0, 1.0), st.floats(-5.0, 20.0), st.floats(0.0, 0.1))
def test_speed_never_negative_and_yaw_wrapped(steer: float, v_req: float, dt: float) -> None:
    s = step(State(v=1.0), steer, v_req, dt, P)
    assert s.v >= 0.0
    assert -math.pi < s.yaw <= math.pi


def test_dead_reckon_matches_model_on_clean_data() -> None:
    s_true = State(v=3.0)
    s_est = State(v=3.0)
    for _ in range(500):
        prev = s_true
        s_true = step(s_true, 0.1, 3.0, DT, P)
        yaw_rate = (s_true.yaw - prev.yaw) / DT
        s_est = dead_reckon(s_est, s_true.v, yaw_rate, DT)
    assert math.hypot(s_true.x - s_est.x, s_true.y - s_est.y) < 0.05

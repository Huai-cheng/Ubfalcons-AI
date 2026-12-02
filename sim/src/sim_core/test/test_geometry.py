import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from sim_core.geometry import Pose2D, to_local, to_parent, wrap_angle

finite = st.floats(-1e4, 1e4, allow_nan=False)
angles = st.floats(-100.0, 100.0, allow_nan=False)


@given(angles)
def test_wrap_range(a: float) -> None:
    w = wrap_angle(a)
    assert -math.pi < w <= math.pi


@given(angles)
def test_wrap_same_direction(a: float) -> None:
    w = wrap_angle(a)
    assert math.isclose(math.cos(w), math.cos(a), abs_tol=1e-9)
    assert math.isclose(math.sin(w), math.sin(a), abs_tol=1e-9)


def test_wrap_edges() -> None:
    assert wrap_angle(math.pi) == pytest.approx(math.pi)
    assert wrap_angle(-math.pi) == pytest.approx(math.pi)
    assert wrap_angle(3 * math.pi / 2) == pytest.approx(-math.pi / 2)


@pytest.mark.parametrize('bad', [math.nan, math.inf, -math.inf])
def test_wrap_rejects_non_finite(bad: float) -> None:
    with pytest.raises(ValueError):
        wrap_angle(bad)


def test_brief_example_cone_ahead_left() -> None:
    # Car at (10, 5) facing +y (yaw = 90 deg). A cone at (9, 9) in the map is
    # 4 m ahead and 1 m to the left of the car.
    car = Pose2D(10.0, 5.0, math.pi / 2)
    lx, ly = to_local(car, 9.0, 9.0)
    assert (lx, ly) == (pytest.approx(4.0), pytest.approx(1.0))


@given(finite, finite, angles, finite, finite)
def test_round_trip(x: float, y: float, yaw: float, px: float, py: float) -> None:
    pose = Pose2D(x, y, yaw)
    bx, by = to_parent(pose, *to_local(pose, px, py))
    assert bx == pytest.approx(px, abs=1e-6)
    assert by == pytest.approx(py, abs=1e-6)

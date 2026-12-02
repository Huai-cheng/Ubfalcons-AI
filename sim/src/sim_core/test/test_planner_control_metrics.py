import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from sim_core.control import PurePursuitParams, lookahead_distance, pick_target, steering
from sim_core.metrics import point_to_polyline, rmse
from sim_core.planner import Cone, midpoint_path

PP = PurePursuitParams(wheelbase=1.55)


def straight_track(n: int = 6, width: float = 3.0, gap: float = 5.0) -> list[Cone]:
    cones = [Cone(i * gap, width / 2, 'blue') for i in range(n)]
    return cones + [Cone(i * gap, -width / 2, 'yellow') for i in range(n)]


# ---- planner ----
def test_straight_gives_centreline() -> None:
    path = midpoint_path(straight_track())
    assert len(path) == 6
    assert all(abs(y) < 1e-9 for _, y in path)
    assert [x for x, _ in path] == sorted(x for x, _ in path)


def test_no_cones_empty_path() -> None:
    assert midpoint_path([]) == []


def test_one_side_only_empty_path() -> None:
    assert midpoint_path([c for c in straight_track() if c.color == 'blue']) == []


def test_cones_behind_car_ignored() -> None:
    cones = [Cone(-5, 1.5, 'blue'), Cone(-5, -1.5, 'yellow')]
    assert midpoint_path(cones) == []


def test_duplicate_cones_no_duplicate_points() -> None:
    track = straight_track(3)
    assert len(midpoint_path(track + track)) == 3


def test_bend_path_inside_boundaries() -> None:
    # Left bend of radius 15 m, track width 3 m.
    cones = []
    for i in range(8):
        a = i * 0.15
        cones.append(Cone(16.5 * math.sin(a), 15 - 16.5 * math.cos(a), 'yellow'))
        cones.append(Cone(13.5 * math.sin(a), 15 - 13.5 * math.cos(a), 'blue'))
    for x, y in midpoint_path(cones):
        r = math.hypot(x, y - 15)
        assert 13.5 < r < 16.5


# ---- control ----
def test_straight_ahead_zero_steer() -> None:
    assert steering(PP, (5.0, 0.0)) == pytest.approx(0.0)


def test_target_left_steers_left() -> None:
    assert steering(PP, (5.0, 1.0)) > 0.0


def test_steer_saturates() -> None:
    assert steering(PP, (0.1, 5.0)) == pytest.approx(PP.max_steer)


def test_no_target_ahead() -> None:
    assert pick_target([(-1.0, 0.0), (-2.0, 1.0)], 3.0) is None


def test_path_shorter_than_lookahead_uses_farthest() -> None:
    assert pick_target([(1.0, 0.0), (2.0, 0.1)], 5.0) == (2.0, 0.1)


def test_lookahead_grows_with_speed() -> None:
    assert lookahead_distance(PP, 4.0) > lookahead_distance(PP, 1.0) >= PP.lookahead_min


@given(st.floats(0.01, 50), st.floats(-50, 50))
def test_steer_always_bounded(tx: float, ty: float) -> None:
    assert abs(steering(PP, (tx, ty))) <= PP.max_steer + 1e-12


# ---- metrics ----
def test_cte_on_and_off_line() -> None:
    line = [(0.0, 0.0), (10.0, 0.0)]
    assert point_to_polyline(5.0, 0.0, line) == pytest.approx(0.0)
    assert point_to_polyline(5.0, 0.7, line) == pytest.approx(0.7)
    assert point_to_polyline(12.0, 0.0, line) == pytest.approx(2.0)


def test_cte_empty_line_rejected() -> None:
    with pytest.raises(ValueError):
        point_to_polyline(0, 0, [])


def test_rmse() -> None:
    assert rmse([3.0, 4.0]) == pytest.approx(math.sqrt(12.5))

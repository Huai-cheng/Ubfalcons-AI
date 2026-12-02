import pytest

from sim_core.faults import Fault, FaultModel

DROP = Fault('drop', '/sensors/wheel_speed', 5.0, 7.0)


def test_drop_only_inside_window() -> None:
    m = FaultModel([DROP], seed=1)
    assert m.decide('/sensors/wheel_speed', 4.99).forward
    assert not m.decide('/sensors/wheel_speed', 5.0).forward
    assert not m.decide('/sensors/wheel_speed', 6.99).forward
    assert m.decide('/sensors/wheel_speed', 7.0).forward


def test_other_topic_untouched() -> None:
    m = FaultModel([DROP], seed=1)
    assert m.decide('/sensors/imu', 6.0).forward


def test_delay_and_stale() -> None:
    m = FaultModel([Fault('delay', '/a', 0, 10, 0.1), Fault('stale', '/a', 0, 10, 0.6)], seed=1)
    d = m.decide('/a', 1.0)
    assert d.forward and d.delay_s == pytest.approx(0.1) and d.stamp_shift_s == pytest.approx(0.6)


def test_same_seed_same_noise() -> None:
    a = FaultModel([], seed=42)
    b = FaultModel([], seed=42)
    assert [a.sample_noise(0.1) for _ in range(20)] == [b.sample_noise(0.1) for _ in range(20)]


def test_different_seed_different_noise() -> None:
    a = FaultModel([], seed=1)
    b = FaultModel([], seed=2)
    assert [a.sample_noise(0.1) for _ in range(5)] != [b.sample_noise(0.1) for _ in range(5)]


@pytest.mark.parametrize('bad', [Fault('explode', '/a', 0, 1), Fault('drop', '/a', 2, 2)])
def test_bad_faults_rejected(bad: Fault) -> None:
    with pytest.raises(ValueError):
        FaultModel([bad], seed=0)

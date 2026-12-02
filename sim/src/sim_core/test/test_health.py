import pytest

from sim_core.health import InputRule, InputStatus, classify, must_stop

RULE = InputRule('wheel_speed', timeout_s=0.2)


def test_ok() -> None:
    assert classify(RULE, 10.0, 9.95, 9.95, 4) is InputStatus.OK


def test_empty_is_not_missing() -> None:
    st = classify(RULE, 10.0, 9.95, 9.95, 0)
    assert st is InputStatus.EMPTY
    assert not must_stop(RULE, st)


def test_missing_never_received() -> None:
    assert classify(RULE, 10.0, None, None, None) is InputStatus.MISSING


def test_missing_after_timeout() -> None:
    st = classify(RULE, 10.0, 9.7, 9.7, 4)
    assert st is InputStatus.MISSING
    assert must_stop(RULE, st)


def test_stale_received_now_but_old_stamp() -> None:
    st = classify(RULE, 10.0, 9.99, 9.5, 4)
    assert st is InputStatus.STALE
    assert must_stop(RULE, st)


def test_empty_not_allowed_stops() -> None:
    rule = InputRule('path', timeout_s=0.3, empty_allowed=False)
    assert must_stop(rule, InputStatus.EMPTY)


@pytest.mark.parametrize('t', [0.0, 0.5, 0.8, -0.1])
def test_timeout_must_respect_rule_t974(t: float) -> None:
    with pytest.raises(ValueError):
        InputRule('x', timeout_s=t)

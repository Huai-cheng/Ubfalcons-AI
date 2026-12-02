"""Input health: empty, missing and stale data are different cases (docs/interfaces.md)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

MAX_ALLOWED_TIMEOUT_S = 0.5  # FS-AI AP rule T9.7.4: delay must not exceed 500 ms


class InputStatus(Enum):
    OK = 'ok'
    EMPTY = 'empty'  # message arrived, carries no items (e.g. zero cones)
    MISSING = 'missing'  # no message received within the timeout
    STALE = 'stale'  # message received, but its stamp is too old


@dataclass(frozen=True)
class InputRule:
    name: str
    timeout_s: float
    empty_allowed: bool = True

    def __post_init__(self) -> None:
        if not 0.0 < self.timeout_s < MAX_ALLOWED_TIMEOUT_S:
            raise ValueError(
                f'{self.name}: timeout {self.timeout_s}s must be in (0, {MAX_ALLOWED_TIMEOUT_S})'
            )


def classify(
    rule: InputRule,
    now_s: float,
    last_receive_s: float | None,
    last_stamp_s: float | None,
    item_count: int | None,
) -> InputStatus:
    """Classify one input stream at time `now_s` (all times in the same clock)."""
    if last_receive_s is None or now_s - last_receive_s > rule.timeout_s:
        return InputStatus.MISSING
    if last_stamp_s is None or now_s - last_stamp_s > rule.timeout_s:
        return InputStatus.STALE
    if item_count == 0:
        return InputStatus.EMPTY
    return InputStatus.OK


def must_stop(rule: InputRule, status: InputStatus) -> bool:
    """Default reaction: stop on missing or stale; empty only if not allowed."""
    if status in (InputStatus.MISSING, InputStatus.STALE):
        return True
    return status is InputStatus.EMPTY and not rule.empty_allowed

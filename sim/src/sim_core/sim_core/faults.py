"""Seeded fault model for the fault-injector node (scenario files)."""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Fault:
    type: str  # 'drop' | 'delay' | 'stale' | 'noise'
    topic: str
    start_s: float
    end_s: float
    value: float = 0.0  # delay/stale: seconds; noise: std dev

    def active(self, t: float) -> bool:
        return self.start_s <= t < self.end_s


@dataclass(frozen=True)
class Decision:
    forward: bool
    delay_s: float = 0.0
    stamp_shift_s: float = 0.0
    noise_std: float = 0.0


class FaultModel:
    """Decides what happens to each message of a topic. Same seed -> same decisions."""

    _KNOWN = {'drop', 'delay', 'stale', 'noise'}

    def __init__(self, faults: list[Fault], seed: int) -> None:
        for f in faults:
            if f.type not in self._KNOWN:
                raise ValueError(f'unknown fault type {f.type!r}')
            if f.end_s <= f.start_s:
                raise ValueError(f'fault window empty: {f}')
        self._faults = faults
        self._rng = random.Random(seed)

    def decide(self, topic: str, t: float) -> Decision:
        delay = shift = noise = 0.0
        for f in self._faults:
            if f.topic != topic or not f.active(t):
                continue
            if f.type == 'drop':
                return Decision(forward=False)
            if f.type == 'delay':
                delay += f.value
            elif f.type == 'stale':
                shift += f.value
            elif f.type == 'noise':
                noise = max(noise, f.value)
        return Decision(True, delay, shift, noise)

    def sample_noise(self, std: float) -> float:
        return self._rng.gauss(0.0, std) if std > 0.0 else 0.0

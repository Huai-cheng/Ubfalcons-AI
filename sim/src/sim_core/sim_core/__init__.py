"""Pure-Python core of the UBFalcons simulation loop.

No ROS imports in this package (ADR 0004). ROS nodes call these functions.
Conventions (docs/interfaces.md): SI units, REP-103 axes (x forward, y left),
yaw counter-clockwise positive, angles wrapped to (-pi, pi].
"""

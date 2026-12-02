# ADR 0005 – Code checks: Ruff + mypy daily, ament lint in ROS packages

- **Date:** 2 Dec 2026 · **Status:** Accepted
- **Context:** Need consistent, automatic code checks. ROS 2 standard is ament_flake8 / ament_pep257 run by `colcon test`; it cannot auto-fix and has no type checks.
- **Options:** Ruff + mypy; ament lint only; both.
- **Decision:** Both, aligned. Ruff (lint + format) and mypy run in pre-commit and CI. Each ROS package keeps ament lint tests.
- **Alignment rule:** Ruff configured to ROS 2 style (line length 99, flake8-equivalent rules, quote and import order matching ament_flake8). If the two disagree, change the Ruff config, not the code by hand.
- **Consequences:** one config in `pyproject.toml`; ament tests should pass whenever Ruff passes.

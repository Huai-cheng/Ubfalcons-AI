# ADR 0003 – Barebones kinematic model is a separate test tool

- **Date:** 2 Dec 2026 · **Status:** Accepted
- **Context:** Week 1 Task 1 requires our own minimal kinematic car model. The integrated loop must use the real simulator as the world.
- **Decision:** The barebones model is not part of the main loop. It is a separate tool for checking the simulator (same commands, compare paths), for fast unit and CI tests, and for Mac/no-GPU use.
- **Consequences:** It uses the same team topics so it can stand in when needed; its noise values are copied from measured simulator output, labelled.

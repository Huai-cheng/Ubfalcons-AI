# UBFalcons AI – Simulation & Validation workspace

Simulation team of the UBFalcons Racing AI team (FS-AI 2027 Autonomous Platform Cup, University of Birmingham Dubai).
Goal: a virtual car and repeatable experiments so all AI groups can test their software:
**simulator → sensor data → brain (our stand-ins, later other groups' code) → commands → simulator**.

## Start here
| I want to… | Read |
|---|---|
| Set up my laptop and drive the simulated car | `docs/guides/setup-eufs-sim2.md` |
| Understand why each setup step exists | `docs/journal/env-setup-explained_windows-wsl-docker-ros-eufs.md` |
| Know the current tasks and status | `docs/progress/week1.md` |
| Know topic names, frames, units | `docs/interfaces.md` |
| See the long-term plan | `docs/plans/roadmap.md` |
| Fix an error | `docs/troubleshooting.md` |

## Layout
```
README.md            this file
CLAUDE.md            rules for AI coding sessions
docs/
  guides/            step-by-step setup guides (eufs_sim2, FSDS)
  plans/             roadmap
  progress/          weekly status, handovers
  journal/           daily lab notebook (YYYY-MM-DD_<what>.md) and explainers
  decisions/         architecture decision records (ADRs)
  architecture/      system design (simulation loop)
  research/          research notes with sources
  sources/           briefs, rules, meeting notes (PDF)
  interfaces.md  glossary.md  troubleshooting.md
sim/                 ROS 2 workspace (mounted as /ws in the container)
  src/sim_core/      our code (pure Python core + tests)
  src/vendor/        EUFS code (git clone, not committed)
  docker/dev/        tools-only image (ROS 2 Humble + dependencies)
  docker/eufs/       old all-in-one image (not used; future CI base)
  scripts/dev.sh     shortcut for the raw commands
  eufs.repos  eufs.versions.txt   vendor list and exact commits
```

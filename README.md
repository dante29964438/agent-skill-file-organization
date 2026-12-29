# agent-skill-file-organization

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-blue.svg)](SKILL.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](scripts/plan_organization.py)
[![Tests passing](https://img.shields.io/badge/Tests-passing-brightgreen.svg)](tests/test_plan_organization.py)
[![GitHub stars](https://img.shields.io/github/stars/dante29964438/agent-skill-file-organization?style=social)](https://github.com/dante29964438/agent-skill-file-organization/stargazers)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/dante29964438/agent-skill-file-organization/pulls)

An agent skill for cleaning up a messy folder **without losing anything**:
the agent first produces a reversible plan that names, sorts, and flags
duplicate files, gets your approval, then applies the moves with an undo
manifest. A small dependency-free Python planner is included — it only ever
*writes a plan*; it never moves or deletes a file.

## How to use this skill

See **[docs/USAGE.md](docs/USAGE.md)** for the full guide: how to load the
skill into your agent, a copy-paste example request, every planner option,
what the plan output looks like, troubleshooting, and limitations.

Quick start:

```bash
python3 scripts/plan_organization.py ~/Downloads --hash-duplicates -o plan.json
```

Review `plan.json`, then ask your agent to apply it (or move files yourself).
Nothing has moved yet — that is the point.

## Layout

- `SKILL.md` — the skill itself: workflow and safety rules for the agent
- `docs/USAGE.md` — detailed usage guide for first-time visitors
- `scripts/plan_organization.py` — dependency-free planner (Python 3.9+)
- `tests/test_plan_organization.py` — unit tests (`python3 -m unittest discover tests`)
- `examples/` — a worked example: messy folder in, plan out
- `LICENSE` — MIT

## Who it helps

Anyone whose Downloads folder, project archive, or media dump has become a
pile — and any agent asked to tidy one without silently renaming, overwriting,
or deleting things.

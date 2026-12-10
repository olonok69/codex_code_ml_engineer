# Orientation (root, always loaded)

Lean onboarding: 30 seconds to read. Pointers, not copies.

## What this is
A Python service (`app/`) and its tests (`tests/`). Output contract: the JSON returned by `GET /metrics`.

## Gates
1. Plan → agree → implement (`/plan`, then stop for agreement).
2. Reproduce and verify at the output contract, not an internal helper.
3. Once a test is RED it is frozen; only the human approves weakening it.
4. The human owns push / PR / merge / deploy.

## Commands
- Tests: `pytest -q` · lint: `ruff check .`

## Pointers
- Live status: `data/changes/STATUS.md` · danger zones: `data/changes/SHARP_EDGES.md`
- Per-area rules: nested `AGENTS.md` files (e.g. `services/payments/AGENTS.md`).

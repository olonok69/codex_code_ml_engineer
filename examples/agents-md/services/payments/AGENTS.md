# Payments (loaded only when Codex runs inside services/payments/)

- Money is `Decimal`, never `float`. Round half-even at the boundary only.
- Every change here needs a contract test against `fixtures/payments_contract.json`.
- Do not touch `migrations/` without a plan the human agreed.

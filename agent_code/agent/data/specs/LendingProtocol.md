# LendingProtocol

> Workshop summary, simplified for training purposes. The authoritative specification is in the XRPLF/XRPL-Standards repository and the rippled source. Do not use this file as a protocol reference.

## Summary
A multi-object lending system built on SingleAssetVault. A **LoanBroker** manages lending out of a vault, with first-loss capital ("cover"). Individual **Loan** objects track principal, interest, payment schedule, and lifecycle state (for example active, impaired, defaulted, repaid).

## Changes
- New ledger objects: **LoanBroker**, **Loan**.
- New transactions for broker management (create/update, delete, cover deposit/withdraw) and for loans (create, manage, pay, delete). Exact transaction names may change while the amendment is in draft.
- Loan lifecycle is a state machine across transactions and time.

## Dependencies
- SingleAssetVault (required)
- MPTokensV1 (via vault shares)

## Data considerations
- Dependency chain must be resolved first: vault tables must exist before lending tables.
- Requires new silver parsing, several new gold tables (loans, brokers, payments, cover), and cross-table models (loan-to-vault exposure, default rates).

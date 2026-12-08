# fixAMMClawbackRounding

> Workshop summary, simplified for training purposes. The authoritative specification is in the XRPLF/XRPL-Standards repository and the rippled source. Do not use this file as a protocol reference.

## Summary
A fix amendment that corrects rounding behaviour when AMMClawback computes the amounts withdrawn from a pool.

## Changes
- Changes transaction processing results (amounts in metadata) only. No new fields, objects, or transaction types.

## Dependencies
- AMMClawback

## Data considerations
- Existing ETL logic is unchanged structurally; DQ checks on AMM balances may need tolerance updates around the activation ledger.

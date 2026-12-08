# fixIncludeKeyletFields

> Workshop summary, simplified for training purposes. The authoritative specification is in the XRPLF/XRPL-Standards repository and the rippled source. Do not use this file as a protocol reference.

## Summary
A fix amendment that adds fields to several existing ledger object types so that each object stores the values needed to recompute its own keylet (object ID). For example, objects that are keyed by an account sequence number gain a `Sequence` field.

## Changes
- New **optional** fields on existing ledger objects (for example `Sequence` on Escrow and PayChannel objects).
- No new transaction types. No new ledger object types.
- Objects created before activation do not have the new fields; objects created after do.

## Dependencies
None.

## Data considerations
- Silver ledger-object parsing should surface the new fields as nullable columns.
- A backfill is optional; pre-activation objects will be NULL for the new fields.

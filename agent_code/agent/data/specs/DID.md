# DID (Decentralized Identifiers)

> Workshop summary, simplified for training purposes. The authoritative specification is in the XRPLF/XRPL-Standards repository and the rippled source. Do not use this file as a protocol reference.

## Summary
Lets an account attach a W3C-style decentralized identifier to itself on-ledger.

## Changes
- New ledger object: **DID** (optional `URI`, `DIDDocument`, and `Data` fields).
- New transactions: **DIDSet**, **DIDDelete**.

## Dependencies
None.

## Data considerations
- Isolated: can be modelled as a new gold table fed by DIDSet / DIDDelete and DID objects.

# AMMClawback

> Workshop summary, simplified for training purposes. The authoritative specification is in the XRPLF/XRPL-Standards repository and the rippled source. Do not use this file as a protocol reference.

## Summary
Allows a token issuer that has clawback enabled to claw back its tokens from a holder's position in an AMM pool.

## Changes
- New transaction on existing AMM structures: **AMMClawback**. Withdraws the holder's share of the pool, returns the clawed-back token to the issuer and any paired asset to the holder.

## Dependencies
- AMM
- Clawback

## Data considerations
- AMM pool state and LP token balances change via a new transaction type; gold AMM models must handle it.

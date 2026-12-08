# SingleAssetVault

> Workshop summary, simplified for training purposes. The authoritative specification is in the XRPLF/XRPL-Standards repository and the rippled source. Do not use this file as a protocol reference.

## Summary
Introduces a new on-ledger primitive: a **Vault** that pools a single asset (XRP, a trust-line token, or an MPT). Depositors receive vault **shares**, represented as MPTs, in exchange for deposits. Other protocols (notably LendingProtocol) are built on top of vaults.

## Changes
- New ledger object: **Vault** (asset, total assets, available assets, share MPT issuance, owner, policy fields).
- New transactions: **VaultCreate, VaultSet, VaultDelete, VaultDeposit, VaultWithdraw, VaultClawback**.
- Shares are MPT issuances; deposits and withdrawals mint and burn shares.

## Dependencies
- MPTokensV1

## Data considerations
- New aggregate state (vault TVL, share price = assets / shares) must be modelled over time.
- Needs new silver parsing for six transaction types and a new ledger object, plus new gold models.

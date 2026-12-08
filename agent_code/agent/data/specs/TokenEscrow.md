# TokenEscrow

> Workshop summary, simplified for training purposes. The authoritative specification is in the XRPLF/XRPL-Standards repository and the rippled source. Do not use this file as a protocol reference.

## Summary
Extends the existing Escrow feature (EscrowCreate / EscrowFinish / EscrowCancel and the Escrow ledger object), which today only supports XRP, so that escrows can also hold issued tokens: trust-line tokens (IOUs) and Multi-Purpose Tokens (MPTs).

## Changes
- **EscrowCreate**: the `Amount` field may now be an issued-currency amount object (`{currency, issuer, value}`) or an MPT amount (`{mpt_issuance_id, value}`), not only an XRP drops string.
- **Escrow ledger object**: `Amount` can be a token amount. New optional fields record issuer-related state (for example a transfer rate captured at creation, and an issuer directory node).
- **Issuer opt-in**: issuers must allow their tokens to be escrowed (an account flag for trust-line tokens; an issuance flag for MPTs).
- **MPT balances**: escrowed MPT amounts are tracked as locked amounts on the holder's MPToken and on the MPTokenIssuance.
- **EscrowFinish / EscrowCancel**: unchanged transaction shape, but delivered amounts in metadata can be token amounts.

## Dependencies
- Escrow (existing, enabled)
- MPTokensV1 (for the MPT path)

## Data considerations
- Any pipeline that assumes an escrow `Amount` is an XRP drops string will break or mis-parse token escrows.
- Asset identity (currency + issuer, or MPT issuance ID) needs to be captured alongside amount.

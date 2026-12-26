# Blood Hookscan — the spell

**Status:** Cast

## Purpose

The spell inspects the Hooks installed on a Xahau account and returns them in a normalized shape with provenance. It speaks in two modes over recorded node data: `scan` renders an `account_objects` response (the installed Hook ledger entries), and `decode` renders a SetHook install blob decoded under the XAHAU protocol profile of the shared blood-xrpl package. The spell is the stage-3 consumer the Batch D reconnaissance promised: the Hook ledger entry type exists only in the Xahau profile, and the decode path names that profile explicitly (`xrpl.decode_blob_p(xrpl.Profile.Xahau, ...)`). No codec copy lives in this repo.

## The law of this spell

Hookscan never signs. Hookscan never submits. The spell holds no keys. No code path in this spell builds a transaction for submission, a signature, or a submission.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the shared `xrpl` package with `caps: []`, plus this spell's own Fs read of the one named input file and Stdio. No network capability is declared or used.
- **Enforced restriction:** the input file is refused above 1,048,576 bytes before any decoding (the house response ceiling, applied to the file this spell reads instead of a wire body); malformed JSON earns `bad_response`; a blob the Xahau profile refuses earns `refused`; usage errors exit 2 before any file is read beyond the size bound.
- **Stated plainly:** the spell reads only the file named in its argument. That is a discipline of this spell's code, stated in the open.

## Why files, not the wire

The Xahau testnet node speaks HTTPS only, and this house prohibits https in Blood spells (`pkg/tls` is unaudited; the read-family siblings state the same rule). The Blood side therefore casts at the **fixture tier**: it renders recorded node responses held in `fixtures/`. The live tier is carried by the independent cross-check: `hookscan.py` reads the six court accounts live from `https://xahau-test.net/` and compares the spell's render of each fresh capture against its own render of the same response, account for account. This chapter does not dress the fixture tier as a live Blood read.

## Protocol

Usage: `blood_hookscan scan <account-objects.json>` or `blood_hookscan decode <sethook-blob.hex>`.

Scan renders, per Hook ledger entry:

```
HOOKSCAN account=<a> entry=<index> hookhash=<H> params=<NAME=value;...|none> grants=<n> prev_txn=<id> prev_ledger=<n>
HOOKSCAN_TOTAL account=<a> hooks=<n>
WITNESS node=https://xahau-test.net/ ledger_index=<n> validated=<b>
```

Decode renders, per installed Hook:

```
HOOKSCAN_DECODE account=<a> hookhash=<H|none> createcode_bytes=<n> hookon=<hex|absent> namespace=<hex|absent> apiversion=<n|absent> params=<NAME=value;...|none> grants=<n>
```

Exit 0 on a rendered result. `HOOKSCAN_ERROR error=<e>` exits 1 (node error word verbatim, `bad_response`, `bad_hex`, `refused`); `too_large` and `usage` exit 2.

## The rendering

- The Hook ledger entry carries the installed HookHash, its parameters, and its grants. It carries **no namespace and no HookOn**: those live on the install side (the SetHook transaction) and on the HookDefinition entry. Scan renders what the entry carries; decode renders the install side. Neither mode invents a field its source does not hold.
- Parameter names render as ASCII when every byte is printable ASCII, and as `hex:<hex>` otherwise. Parameter values render as the hex the ledger carries.
- A CreateCode install carries no HookHash in the transaction; decode renders `hookhash=none` for it and reports the code length instead. The hash of installed code stands in the Hook entry, which scan renders.
- The witness line names the node, the ledger index the response answered from, and the node's validated flag. Provenance is part of the output.

## Limits

One file per run. The input bound is 1,048,576 bytes, declared here and in spell.yaml. No requests are made by the Blood side at all: requests per run is 0 for the spell itself; the cross-check's live reads are the cross-check's, and they are reads only.

## Failure modes

- An oversize file earns `too_large` before any decoding.
- Malformed JSON earns `bad_response`; the spell never renders a partial scan as if it were whole.
- A node error renders in the node's own word.
- A blob the Xahau profile refuses earns `refused`. The same SetHook type code (22) refuses under the XRPL profile by construction — a unit test proves both directions on a minimal blob.

## Proof tier

**Fixture tier for the Blood side; live reads by the independent cross-check.** Receipts: `blood check` ok, `blood lint` 0 findings, `blood test` 5/5; `hookscan.py check` AGREE on all 23 cases — 6 recorded-fixture scans, 7 SetHook decode comparisons against xahau-py, 4 refusal cases, and 6 live account reads compared account for account. The recorded fixtures are real node responses captured 2026-12-26 from the Xahau testnet (ledgers recorded in each WITNESS line); the SetHook blob corpus stands captured in `fixtures/` with its provenance in the blood-xrpl repo (`crosscheck/fixtures-xahau/PROVENANCE.md`), copied from there unchanged.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.

# blood-hookscan

<p align="center"><img src="assets/logo.png" width="280"></p>

**Status: ✅ CAST** — built and verified 2026-12-25 (Batch D.3).
**Stance:** Open — Local. **Capabilities:** the shared `xrpl` package (`caps: []`) plus this spell's own `Fs` read of the one named input file and `Stdio`. No network capability.
**Writing:** the Ledger writing. Hookscan speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

Inspect the Hooks installed on a Xahau account and return them in a normalized shape. Two modes over recorded node data: `scan` renders an `account_objects` response (the installed Hook ledger entries — a ledger entry type that exists only under the Xahau profile), and `decode` renders a SetHook install blob decoded under the XAHAU profile of the shared blood-xrpl package (`xrpl.decode_blob_p`), consumed as a path dependency. No codec copy lives in this repo. **The spell never signs. The spell never submits.**

## Protocol

```
$ blood_hookscan scan fixtures/account-objects-ribcage.json
HOOKSCAN account=rLDg9iqtNWSMhZJEr89TWLKsesKP5bTNqj entry=C1065C2A9AC8B951ABC1BBBDE9B0536DFDAE5B88690CB44507E6EFE60785F0BE hookhash=AE6321FD0FA9E514468B1659657C2849066AA7A24B2C6E35C3E02D98B91B4248 params=KILL=01 grants=0 prev_txn=C0F77E7D71CFACE6DB7381E43BEA4AF483EFAB132C2524D9CBA06B82A0796F3F prev_ledger=15237869
HOOKSCAN_TOTAL account=rLDg9iqtNWSMhZJEr89TWLKsesKP5bTNqj hooks=1
WITNESS node=https://xahau-test.net/ ledger_index=15247635 validated=true

$ blood_hookscan decode fixtures/ribcage-killswitch.hex
HOOKSCAN_DECODE account=rLDg9iqtNWSMhZJEr89TWLKsesKP5bTNqj hookhash=none createcode_bytes=4212 hookon=0000000000000000000000000000000000000000000000000000000000000000 namespace=DD3A53817945ECAFD78A2BA6EB90D4B3A71F57BEABBA0984C2E92A375C154451 apiversion=0 params=MAXTX=0000000001312D00;DCAP=0000000002160EC0;ALW1=82D052573E8DBDA04E5965DC42D68CB711764DA2;KILL=01 grants=0
```

The Hook ledger entry carries no namespace and no HookOn — those live on the install side, which decode renders. Scan renders what the entry carries and [SPELL.md](SPELL.md) says so in the open.

## Proof tier

**Fixture tier for the Blood side; live reads by the independent cross-check.** The Xahau node speaks HTTPS only and the house prohibits https in Blood spells, so the Blood side renders recorded responses; `hookscan.py` performs the live reads and compares account for account. The fixtures are real node responses captured 2026-12-26; the SetHook blob corpus stands captured in `fixtures/`, copied unchanged from blood-xrpl's `crosscheck/fixtures-xahau/` (provenance recorded there).

## Caller

`hookscan.py` is the independent cross-check. It ports both renders to Python (the decode side through xahau-py, from its own venv, inside its valid SetHook surface), runs the Blood binary on the fixtures and on fresh live captures, and compares line for line.

- `python3 hookscan.py check` — every line must read AGREE

## Receipts (2026-12-25, cast 0.1.0)

- `blood check` ok · `blood lint` 0 findings · `blood test` **5/5**
- Binary: `blood_hookscan`, 367,152 bytes, native ELF
- Cross-check: `hookscan.py check` — **AGREE 23/23**: 6 recorded-fixture scans, 7 SetHook decodes against xahau-py, 4 refusals (bad JSON, bad hex, usage, oversize input), 6 live account reads (S3, S4, Ribcage, Pulse, Transfusion, Bloodbank) compared account for account
- Live fact the fixtures rest on: every one of the six court accounts carries exactly one installed Hook entry on the validated ledger at capture time

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*

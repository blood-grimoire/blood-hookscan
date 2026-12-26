#!/usr/bin/env python3
"""Blood Hookscan — the independent cross-check.

An independent Python implementation of the Hookscan renders.
It runs the Blood binary on the recorded fixtures, renders the
same fixtures itself, and compares line for line. It then reads
the six court accounts live from https://xahau-test.net/ (the
Blood side cannot: the node speaks HTTPS only and the house
prohibits https in Blood spells) and compares the spell's
render of a fresh capture against its own render of the same
response, account for account. The decode side compares the
Blood render of each captured SetHook blob against an
independent decode by xahau-py (its valid surface covers
SetHook), run from its own venv.

Usage: python3 hookscan.py check
Every case prints AGREE or DISAGREE; the run exits 0 only when
every case agrees.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "blood_hookscan")
FIX = os.path.join(HERE, "fixtures")
NODE = "https://xahau-test.net/"
ACCOUNTS = {
    "s3": "r2zrdJX8rNxPUd6vBx9eMDZXL9AyfUHst",
    "s4": "rEqGQnc41DGxMvKiNF6Quh9oWKjfBKQtps",
    "ribcage": "rLDg9iqtNWSMhZJEr89TWLKsesKP5bTNqj",
    "pulse": "rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR",
    "transfusion": "rNJCXchxURSZVwwVgc3eJXoNn5GZsHmFAX",
    "bloodbank": "rPieNRwRwQafVf6ctcrh4ByxskXU2NT17o",
}
CORPUS = ["s3-install", "s4-install", "ribcage-install",
          "ribcage-killswitch", "pulse-install",
          "transfusion-install", "bloodbank-install"]

results = []


def report(case, ok, detail=""):
    results.append(ok)
    print(f"{'AGREE' if ok else 'DISAGREE'} {case} {detail}".rstrip())


def name_render(raw: bytes) -> str:
    if all(32 <= b <= 126 for b in raw):
        return raw.decode("ascii")
    return "hex:" + raw.hex().upper()


def render_scan_text(text: str) -> str:
    doc = json.loads(text)
    r = doc["result"]
    if r.get("error"):
        return f"HOOKSCAN_ERROR error={r['error']}\n"
    account = r.get("account", "")
    lines = []
    total = 0
    for obj in r.get("account_objects", []):
        if obj.get("LedgerEntryType") != "Hook":
            continue
        for w in obj.get("Hooks", []):
            h = w["Hook"]
            params = h.get("HookParameters")
            if not params:
                p = "none"
            else:
                p = ";".join(
                    f"{name_render(bytes.fromhex(x['HookParameter']['HookParameterName']))}={x['HookParameter'].get('HookParameterValue', '')}"
                    for x in params)
            grants = len(h.get("HookGrants", []))
            lines.append(
                f"HOOKSCAN account={account} entry={obj['index']} "
                f"hookhash={h.get('HookHash', 'none')} params={p} "
                f"grants={grants} prev_txn={obj.get('PreviousTxnID', 'none')} "
                f"prev_ledger={obj.get('PreviousTxnLgrSeq', 0)}")
            total += 1
    lines.append(f"HOOKSCAN_TOTAL account={account} hooks={total}")
    lines.append(
        f"WITNESS node={NODE} ledger_index={r.get('ledger_index', 0)} "
        f"validated={str(r.get('validated', False)).lower()}")
    return "\n".join(lines) + "\n"


def run_blood(*args):
    p = subprocess.run([BIN, *args], capture_output=True, text=True)
    return p.stdout, p.returncode


def rpc(method, params):
    body = json.dumps({"method": method, "params": [params]})
    p = subprocess.run(
        ["curl", "-s", "-A",
         "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
         "-H", "Content-Type: application/json", "-d", body, NODE],
        capture_output=True, text=True, timeout=60)
    return p.stdout


def xahau_decode(blob_hex):
    """Independent SetHook decode via xahau-py in its venv."""
    code = (
        "import sys,json;"
        "from xahau.core.binarycodec import decode;"
        "print(json.dumps(decode(sys.argv[1])))")
    env = dict(os.environ)
    venv = os.path.expanduser("~/workspace/tools/xahau-venv")
    import glob as g
    sp = g.glob(os.path.join(venv, "lib", "*", "site-packages"))[0]
    env["PYTHONPATH"] = sp
    p = subprocess.run([os.path.join(venv, "bin", "python"), "-c", code,
                        blob_hex], capture_output=True, text=True, env=env)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[-400:])
    return json.loads(p.stdout)


def render_decode_py(tx):
    account = tx.get("Account", "none")
    lines = []
    for w in tx.get("Hooks", []):
        h = w["Hook"]
        params = h.get("HookParameters")
        if not params:
            p = "none"
        else:
            p = ";".join(
                f"{name_render(bytes.fromhex(x['HookParameter']['HookParameterName']))}={x['HookParameter'].get('HookParameterValue', '')}"
                for x in params)
        lines.append(
            f"HOOKSCAN_DECODE account={account} "
            f"hookhash={h.get('HookHash', 'none')} "
            f"createcode_bytes={len(bytes.fromhex(h['CreateCode'])) if h.get('CreateCode') else 0} "
            f"hookon={h.get('HookOn', 'absent')} "
            f"namespace={h.get('HookNamespace', 'absent')} "
            f"apiversion={h.get('HookApiVersion', 'absent')} "
            f"params={p} grants={len(h.get('HookGrants', []))}")
    if not lines:
        lines.append(f"HOOKSCAN_DECODE account={account} hooks=0")
    return "\n".join(lines) + "\n"


def main():
    # Fixture scan cases.
    for name in ACCOUNTS:
        path = os.path.join(FIX, f"account-objects-{name}.json")
        out, code = run_blood("scan", path)
        want = render_scan_text(open(path).read())
        report(f"fixture-scan-{name}", code == 0 and out == want)

    # Decode corpus cases (Blood vs xahau-py).
    for name in CORPUS:
        path = os.path.join(FIX, f"{name}.hex")
        out, code = run_blood("decode", path)
        blob = open(path).read().strip()
        want = render_decode_py(xahau_decode(blob))
        report(f"decode-{name}", code == 0 and out == want,
               "" if out == want else f"\n  blood: {out!r}\n  py:    {want!r}")

    # L2 refusals.
    bad = os.path.join(FIX, "bad.json")
    open(bad, "w").write("{not json")
    out, code = run_blood("scan", bad)
    report("refusal-bad-json", code == 1 and out == "HOOKSCAN_ERROR error=bad_response\n")
    os.unlink(bad)
    out, code = run_blood("decode", os.path.join(FIX, "s4-install.hex"))
    badhex = os.path.join(FIX, "bad.hex")
    open(badhex, "w").write("zz")
    out2, code2 = run_blood("decode", badhex)
    report("refusal-bad-hex", code2 == 1 and out2 == "HOOKSCAN_ERROR error=bad_hex\n")
    os.unlink(badhex)
    out, code = run_blood()
    report("refusal-usage", code == 2 and out == "HOOKSCAN_ERROR usage\n")
    big = os.path.join(FIX, "big.json")
    open(big, "w").write(" " * 1_048_577)
    out, code = run_blood("scan", big)
    report("refusal-too-large", code == 2 and out == "HOOKSCAN_ERROR error=too_large\n")
    os.unlink(big)

    # Live reads: fresh capture per account, Blood render vs
    # Python render of the same response.
    for name, acct in ACCOUNTS.items():
        raw = rpc("account_objects", {"account": acct,
                                      "ledger_index": "validated"})
        tmp = f"/tmp/hookscan-live-{name}.json"
        open(tmp, "w").write(raw)
        out, code = run_blood("scan", tmp)
        want = render_scan_text(raw)
        report(f"live-scan-{name}", code == 0 and out == want)
        os.unlink(tmp)

    print(f"hookscan cross-check: {sum(results)}/{len(results)} AGREE")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

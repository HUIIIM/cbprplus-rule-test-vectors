#!/usr/bin/env python3
"""Manifest-driven, rule-level self-checker for the CBPR+ test vectors.

This is deliberately not a Swift MyStandards, FINplus, network, XSD, or
whole-message CBPR+ validator. For each manifest case it parses the XML,
optionally verifies the recorded hashes, evaluates only that case's target
rule, and compares the result with the expected PASS/FAIL outcome.
Python standard library only.
"""
import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path

UUID_V4 = re.compile(r"^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$")
# FIN X set, and the additional characters allowed only in names, postal
# addresses, (related) remittance information and proxy e-mail addresses.
FIN_X = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 /-?:().,'+")
EXTENDED_EXTRA = set('!#$%&*=_^{|}~";<>@[\\]')
EXTENDED_CONTEXTS = {"Nm", "PstlAdr", "RmtInf", "RltdRmtInf", "EmailAdr"}

def local(tag):
    return tag.rsplit("}", 1)[-1]

def children(elem, name=None):
    return [e for e in list(elem) if name is None or local(e.tag) == name]

def child(elem, name):
    found = children(elem, name)
    return found[0] if found else None

def descendants(elem, name):
    return [e for e in elem.iter() if local(e.tag) == name]

def text(elem):
    return (elem.text or "").strip() if elem is not None else ""

def path_text(elem, *names):
    cur = elem
    for name in names:
        if cur is None:
            return ""
        cur = child(cur, name)
    return text(cur)

def transactions(root):
    return descendants(root, "CdtTrfTxInf")

def rule_1(root):
    txs = transactions(root)
    if not txs:
        return "NO_CREDIT_TRANSFER_TRANSACTION"
    for tx in txs:
        pmt = child(tx, "PmtId")
        uetrs = children(pmt, "UETR") if pmt is not None else []
        if len(uetrs) != 1 or not text(uetrs[0]):
            return "UETR_MISSING"
        if not UUID_V4.fullmatch(text(uetrs[0])):
            return "UETR_NOT_UUID_V4"
    return None

def rule_2(root):
    for adr in descendants(root, "PstlAdr"):
        lines = children(adr, "AdrLine")
        others = [e for e in children(adr) if local(e.tag) != "AdrLine"]
        if len(lines) > 2:
            return "ADDRESS_LINE_LIMIT_EXCEEDED"
        if lines and not others:
            return "UNSTRUCTURED_ADDRESS_NOT_ALLOWED"
        if not text(child(adr, "TwnNm")) or not text(child(adr, "Ctry")):
            return "HYBRID_TOWN_COUNTRY_MISSING"
    return None

def rule_3(root):
    for ident in descendants(root, "FinInstnId"):
        if text(child(ident, "BICFI")) and (child(ident, "Nm") is not None or child(ident, "PstlAdr") is not None):
            return "AGENT_BIC_WITH_NAME_OR_ADDRESS"
    return None

def rule_4(header, body):
    app = descendants(header, "AppHdr")[0]
    grp = descendants(body, "GrpHdr")[0]
    fr = path_text(app, "Fr", "FIId", "FinInstnId", "BICFI")
    to = path_text(app, "To", "FIId", "FinInstnId", "BICFI")
    instg = path_text(grp, "InstgAgt", "FinInstnId", "BICFI")
    instd = path_text(grp, "InstdAgt", "FinInstnId", "BICFI")
    if not all((fr, to, instg, instd)):
        return "BAH_OR_AGENT_BIC_MISSING"
    if fr != instg:
        return "BAH_FROM_BIC_MISMATCH"
    if text(child(app, "CpyDplct")) not in {"COPY", "CODU"} and to != instd:
        return "BAH_TO_BIC_MISMATCH"
    return None

def rule_5(root):
    for tx in transactions(root):
        if text(child(tx, "ChrgBr")) not in {"DEBT", "CRED", "SHAR"}:
            return "CHARGE_BEARER_NOT_ALLOWED"
    return None

def rule_6(root):
    for tx in transactions(root):
        if text(child(tx, "ChrgBr")) != "CRED":
            continue
        charges = children(tx, "ChrgsInf")
        if not charges:
            return "CRED_CHARGES_INFORMATION_MISSING"
        for charge in charges:
            amt = child(charge, "Amt")
            try:
                value = Decimal(text(amt))
            except (InvalidOperation, ValueError):
                return "CRED_CHARGES_AMOUNT_INVALID"
            if value < 0 or not (amt is not None and amt.get("Ccy")):
                return "CRED_CHARGES_AMOUNT_INVALID"
    return None

def rule_7(root):
    for tx in transactions(root):
        if child(tx, "RltdRmtInf") is not None and child(tx, "RmtInf") is not None:
            return "RELATED_AND_REMITTANCE_INFORMATION_BOTH_PRESENT"
        rmt = child(tx, "RmtInf")
        if rmt is not None and children(rmt, "Ustrd") and children(rmt, "Strd"):
            return "REMITTANCE_STRUCTURED_AND_UNSTRUCTURED"
    return None

def rule_8(root):
    txs = transactions(root)
    headers = descendants(root, "GrpHdr")
    declared = text(child(headers[0], "NbOfTxs")) if headers else ""
    if len(txs) != 1 or declared != "1":
        return "SINGLE_TRANSACTION_ONLY"
    return None

def rule_9(root):
    txs = transactions(root)
    if not txs:
        return "NO_CREDIT_TRANSFER_TRANSACTION"
    for tx in txs:
        pmt = child(tx, "PmtId")
        e2e = child(pmt, "EndToEndId") if pmt is not None else None
        if e2e is None:
            return "END_TO_END_ID_MISSING"
        if not text(e2e):
            return "END_TO_END_ID_EMPTY"
    return None

def rule_10(root):
    # Leaf text only: extended characters are tolerated inside name, postal
    # address, (related) remittance and proxy e-mail contexts; every other
    # text value (references included) must stay inside the FIN X set.
    def walk(elem, extended):
        extended = extended or local(elem.tag) in EXTENDED_CONTEXTS
        value = (elem.text or "").strip()
        if value and not list(elem):
            allowed = FIN_X | EXTENDED_EXTRA if extended else FIN_X
            if any(ch not in allowed for ch in value):
                return ("EXTENDED_CHARACTER_NOT_ALLOWED" if extended
                        else "FIN_X_CHARACTER_NOT_ALLOWED")
        for kid in elem:
            failure = walk(kid, extended)
            if failure:
                return failure
        return None
    return walk(root, False)

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="package root (default: parent of tools/)")
    parser.add_argument("--skip-hashes", action="store_true",
                        help="evaluate rules without checking manifest hashes")
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    cases = manifest["cases"]
    errors = []
    print(manifest["version_handle"])
    print(f"cases: {len(cases)}")
    for case in cases:
        cid, rule = case["id"], case["rule"]
        roots = []
        try:
            for rel in case["files"]:
                path = root / rel
                if not args.skip_hashes and sha256(path) != case["file_sha256"][rel]:
                    raise ValueError(f"file hash mismatch: {rel}")
                roots.append(ET.parse(path).getroot())
            if not args.skip_hashes:
                payload = "".join(f"{f}\0{case['file_sha256'][f]}\n" for f in sorted(case["files"]))
                if hashlib.sha256(payload.encode()).hexdigest() != case["case_sha256"]:
                    raise ValueError("case hash mismatch")
            if rule == 4:
                if len(roots) != 2:
                    raise ValueError("Rule 4 requires header and body XML")
                failure = rule_4(roots[0], roots[1])
            else:
                failure = {1: rule_1, 2: rule_2, 3: rule_3, 5: rule_5, 6: rule_6,
                         7: rule_7, 8: rule_8, 9: rule_9, 10: rule_10}[rule](roots[0])
        except Exception as exc:  # report every bad case, then exit nonzero
            errors.append(cid)
            print(f"ERROR {cid}: {exc}")
            continue
        actual = "FAIL" if failure else "PASS"
        ok = actual == case["expected"] and failure == case["target_failure"]
        detail = f" ({failure})" if failure else ""
        print(f"{'OK  ' if ok else 'BAD '} {cid}: expected {case['expected']}, got {actual}{detail}")
        if not ok:
            errors.append(cid)
    if errors:
        print(f"RESULT: FAILED ({len(errors)} unexpected: {', '.join(errors)})")
        return 1
    print(f"RESULT: ALL {len(cases)} CASES MATCH EXPECTED TARGET-RULE OUTCOMES")
    return 0

if __name__ == "__main__":
    sys.exit(main())

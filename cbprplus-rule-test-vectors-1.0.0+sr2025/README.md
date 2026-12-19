# CBPR+ Rule Test Vectors

**Version:** `cbprplus-rule-test-vectors/1.0.0+sr2025`  
**Author:** Jiahui Miao, Founder, vertciti (VERTCITY LLC)  
**Governing release:** Swift CBPR+ SR2025  
**Prepared:** 10 December 2026

A small, runnable set of rule-level test vectors for implementers working with the CBPR+ usage guidelines. This release covers all ten rules of the set:

1. UETR is mandatory and must be a UUID version 4.
2. A hybrid postal address requires town name and country and allows at most two address lines.
3. An agent identified by BICFI must not also carry a name or postal address in the same identification block.
4. The Business Application Header From/To BICs must match the instructing/instructed agent BICs in the message body.
5. Charge bearer is restricted to `DEBT`, `CRED`, or `SHAR`.
6. `CRED` requires charges information, with zero stated explicitly when no deduction was taken.
7. Structured and unstructured remittance information are mutually exclusive.
8. One transaction per message: `NbOfTxs` is 1 and exactly one transaction block is present.
9. `EndToEndId` must be populated, with `NOTPROVIDED` when the debtor gave no reference.
10. Text and reference fields stay inside the FIN X character set; the extended set is allowed only in names, postal addresses and remittance information.

There are 25 cases: at least one positive and one negative case per rule, with additional cases for a non-v4 UETR, a third address line, separate header From and To mismatches, structured-only and unstructured-only remittance, and a missing as well as an empty `EndToEndId`. The Rule 8 negative is a real batched message, with `NbOfTxs` of 2 and two complete transaction blocks, not merely a changed counter. Rule 4 is cross-document, so each of its cases contains both a `head.001.001.02` header and a `pacs.008.001.08` body. The other cases are standalone `pacs.008.001.08` documents.

All names, BICs, account identifiers, references and amounts are fictional test data. Do not send any file in this package as a live payment instruction.

## Run the self-check

Python 3, standard library only:

```sh
python3 tools/validate_vectors.py
```

The checker reads `manifest.json`, verifies the recorded file and case hashes, parses every XML document, evaluates only the target rule for each case, and exits nonzero if any positive case fails, any negative case passes, or a negative case fails for a reason other than the one recorded in the manifest.

To experiment with edited copies without hash enforcement:

```sh
python3 tools/validate_vectors.py --skip-hashes
```

## Files

- `manifest.json` — version handle, rule references and message scope, source pointers, case files, expected outcomes, target failure codes, notes on cases that cannot be reduced to a single-element mutation, and SHA-256 fingerprints.
- `vectors/` — the XML cases.
- `tools/validate_vectors.py` — the manifest-driven self-checker.
- `CHANGELOG.md` — release history, including the unversioned sample delivered on 6 December 2026.
- `SHA256SUMS` — SHA-256 for every package file except `SHA256SUMS` itself and the outer archive.

## Sources and version note

SR2025 is the governing CBPR+ release for this package. The manifest gives the source pointer used for each rule. Rules 6 and 7, `CBPR_CRED_FormalRule` and `CBPR_Remittance_Mutually_Exclusive_FormalRule`, were read directly in Swift's CBPRPlus SR2025 (Combined) collection in MyStandards on 3 December 2026, including the pain.001 form of the remittance rule. Rule numbers for them (`R26`, `R24`) appear in secondary SR2026 material; SR2026 was postponed and Swift's published SR2025 guideline displays rule names rather than those numbers, so the numbers are recorded as historical notes only and are not used as current identifiers.

## Limitations

This package tests ten named rules in isolation. It is **not** a Swift MyStandards validator, a FINplus or network validator, or a substitute for either. No base XSD validation and no proprietary usage-guideline validation were run for this release, and neither is claimed. A `PASS` therefore means only that the case satisfies its target rule as implemented by the included checker; it does not certify that the whole message is CBPR+ compliant, deliverable, or acceptable to any agent or network.

The Rule 1 checker applies the lowercase UUID version-4 pattern given in the cited source material (`[a-f0-9]` hex digits, version nibble `4`, variant nibble `8`, `9`, `a` or `b`); an uppercase UUID is therefore reported as not version 4 by this checker, and no claim is made here about how any particular network or agent treats uppercase values.

Two cases deserve a plain warning. The Rule 9 missing and empty `EndToEndId` negatives are not usage-guideline-only failures: `EndToEndId` is mandatory, with a minimum length, in the base pacs.008 structure too, so both would also fail base XSD validation if it were run. They are in the set to pin the `NOTPROVIDED` convention. And the Rule 10 checker inspects leaf text values only: extended characters are tolerated inside name, postal address, (related) remittance and proxy e-mail contexts, every other text value must stay inside FIN X, and attributes, code lists and element-specific patterns are not character-checked.

Element names, namespaces and ordering follow the published ISO 20022 message structures as closely as the available sources allow, but implementers should confirm production messages against the current MyStandards guideline and their receiving agents' requirements.

## Use

You may copy, use and modify this set for implementer self-testing, consultation feedback and discussion. Keep the attribution to Jiahui Miao and the version handle above so that results can be tied to an immutable set of cases, and mark any modified version clearly as modified, with its own version handle. The set is provided as-is, without warranty; nothing in it guarantees that any agent, market practice group or network will accept a message built from these cases. Corrections and format suggestions are welcome at contact@vertciti.com.

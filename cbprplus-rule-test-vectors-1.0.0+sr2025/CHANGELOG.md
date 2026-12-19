# Changelog

## 1.0.0+sr2025 — 11 December 2026

The ten-rule set, complete.

- Added Rules 7–10: structured/unstructured remittance mutual exclusion, single transaction per message, `EndToEndId` populated or `NOTPROVIDED`, and the FIN X / extended character-set boundary.
- Ten new cases, 25 in total. Rule 7 carries structured-only and unstructured-only positives beside the both-present negative; the Rule 8 negative is a genuinely batched message (`NbOfTxs` 2, two complete transaction blocks); Rule 9 pins `NOTPROVIDED` against missing and empty references, with the manifest stating plainly that both negatives also break the base pacs.008 structure; Rule 10 shows `&`, `#`, `_` and `@` accepted in a name and remittance text and refused in a reference.
- The checker gained the four target rules. Rule 10 inspects leaf text only, tolerating extended characters in name, postal address, (related) remittance and proxy e-mail contexts and holding every other text value to FIN X.
- Rules 1–6 cases are unchanged in substance from 0.2.0+sr2025. The same limitations stand: no MyStandards, FINplus, network, base XSD or proprietary usage-guideline validation was run or is claimed.

## 0.2.0+sr2025 — 10 December 2026

First runnable, versioned increment (Rules 1–6). It was not distributed separately; the remaining four rules were finished the next day, so the set went out once, complete, as 1.0.0.

- Converted the Rule 1 and Rule 2 samples into standalone XML cases and added Rules 3–6.
- Fifteen cases in total: positive and negative coverage for every rule, plus additional negatives for a non-v4 UETR, three hybrid address lines, and separate Business Application Header From and To BIC mismatches.
- Rule 4 cases each contain a `head.001.001.02` header and a `pacs.008.001.08` body.
- Added `manifest.json` with rule references, message scope, source pointers, expected outcomes, target failure codes, case notes and SHA-256 fingerprints.
- Added `tools/validate_vectors.py`, a Python-standard-library checker that verifies hashes, parses the XML and evaluates each case's target rule.
- Added README limitations: no MyStandards, FINplus, network, base XSD or proprietary usage-guideline validation is claimed.
- Replaced the illustrative creditor IBAN used in the December sample with an explicitly fictional proprietary account identifier, and added instructing/instructed agents to the common pacs.008 body so the header-consistency cases use the same body shape as the rest of the set.

## Legacy sample — 6 December 2026

An unversioned Markdown sample set was delivered to the PMPG Secretariat on 6 December 2026: an index of ten CBPR+ rules with complete positive/negative examples for Rule 1 (UETR) and Rule 2 (hybrid postal address). It had no standalone case files, checker, changelog or version handle at the time, and is not retroactively renamed `0.1.0`.

- Attachment: 27,080 bytes
- Attachment SHA-256: `809cec1b98842e1cbd277ab5dc273409432e94789ad1c99e05fd8085ff90a8e2`

# Changelog

## 0.4.0 (2026-12-30)

First public release, early preview. Tested on a simulator only.

- `faults` prints `must_quote` with every stated reason; the answer pastes it.
- Clear rule for confirmed, likely and unknown.
- Required items for contract answers: ports, exceptions, zoning rules, drops,
  and "the contract is not the problem" when the port is allowed.
- Added "EPG can't reach EPG" phrasing to the description.
- Install instructions list the files to leave out.
- Release edits, not rerun: the compatibility line now names only what was tested,
  and test answer keys and saved sandbox copies are not part of the package.

## 0.3.0 (not released)

- A current configuration fault's stated reason is the cause, quoted exactly.
- Two routes with required steps; no answer before the method is finished.
- The helper lists missing objects in `not_found`.
- Stronger trigger description; no other systems or skills.
- Word limit kept at 100, not counting quoted fault text, with a budget per line.
- New example that matches no test case; new test case S6.

## 0.2.0 (not released)

- Added Safe setup, secrets rules and a lab-only TLS exception for the public DevNet sandbox.
- Added `scripts/apic_get.py`, a GET-only helper with named queries.
- Added the F0467 binding chain, deployed zoning rules and policy exceptions.
- Added rules for old and cleared faults, using APIC time.
- Answer is now Cause, Evidence, Fix, under 100 words.
- Wider trigger description in plain symptom words.

## 0.1.0

Draft opened as CiscoDevNet/skills pull request 29.

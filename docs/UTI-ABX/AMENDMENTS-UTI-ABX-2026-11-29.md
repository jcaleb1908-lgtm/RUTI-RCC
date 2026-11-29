---
name: amendments-uti-abx
description: Post-freeze change log for UTI-ABX; opens with DEV0, the exploratory U01 runs made before this protocol existed
---

# AMENDMENTS — UTI-ABX

Prespecification stamp: the commit SHA of the PI-signed `PROTOCOL-UTI-ABX-<date>.md` (not yet signed). Entries are appended, never edited. No counts.

| # | Date | Artifact and section | Was | Now | Why | Estimate visible when made? | Stage | PI approval | Commit |
|---|---|---|---|---|---|---|---|---|---|
| DEV0 | 2026-11-29 | Whole study (STUDY-LIFECYCLE order) | Protocol signed before any code or run | U01 code written and run four times (v1–v4, 2026-11-28) before this protocol. v1–v3 masked outputs were read to fix disclosure problems and not committed; v4 is the final analysis (committed, PR #17). The protocol records v4 as run | PI decision on 2026-11-28 (via Jonathan): no blinding, no staged gate, one run with every table | **Yes**: exploratory Q-A, Q-B, Q-C and Q-D estimates from v1–v3 were seen | before stage 4 | Dra. Yaritza Inostroza-Nieves, 2026-11-28, reported by Jonathan | this commit |

## Consequences for reporting
- The manuscript says the analysis was specified and run before this protocol was written (no blinding, PI decision), and that the protocol records it as run.
- Only U01 v4 numbers are reported. v1–v3 are never reported.

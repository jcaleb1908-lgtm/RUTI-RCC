---
name: amendments-uti-cer
description: Change log for UTI-CER (paper 2); opens with DEV0, the U01 runs made before this protocol existed, and DEV1, the main presentation chosen after seeing balance
---

# AMENDMENTS — UTI-CER

| DEV# | Date | Affects | Protocol said | What was done | Why | Seen estimates? | When | Approved by | Commit |
|---|---|---|---|---|---|---|---|---|---|
| DEV0 | 2026-11-29 | Whole study | Protocol signed before any code or run | U01 run four times (v1–v4, 2026-11-28) before this protocol; v4 is the final analysis (PR #17). This protocol records v4 as run | PI decision 2026-11-28 (via Jonathan): no blinding, one run with every table | **Yes**: Q-B and Q-C estimates from v1–v4 | before stage 4 | Dra. Yaritza Inostroza-Nieves, 2026-11-28, reported by Jonathan | this commit |
| DEV1 | 2026-11-29 | Primary presentation (B1 → B4) | — (no earlier protocol) | Lower-UTI-only IPTW Cox proposed as the main Q-B result | All-adult weights left upper vs lower UTI imbalanced (`U01.cer_balance`) | **Yes**: chosen after the balance table and HRs were seen; all-adult and lower-only HRs are similar | stage 4 | pending (D2) | this commit |

**Consequences.** Every paper 2 estimate is exploratory and the paper says so in the methods and limitations. Both the all-adult and lower-only results are reported.

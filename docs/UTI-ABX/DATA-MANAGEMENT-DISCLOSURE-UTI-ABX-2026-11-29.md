---
name: data-management-disclosure-uti-abx
description: Where UTI-ABX data, code and outputs live, who sees what, and the disclosure checks every output passes before it leaves the All of Us Workbench
---

# DATA MANAGEMENT AND DISCLOSURE PLAN — UTI-ABX

> **Covers both papers:** UTI-ABX (paper 1) and UTI-CER (paper 2) use the same run, outputs and rules.

> No counts and no participant data in this file. Rules come from the All of Us Data User Code of Conduct (DUCC), the Data and Statistics Dissemination Policy (DSDP) and BRAIN `projects/all-of-us/WORKBENCH-2.0-GUIDE.md` §7. The policy threshold (no count 1–20, shown or derivable) is to be rechecked on the program's policy page before submission; date of check: ____.

## 1. Where things live
| Item | Location | Leaves the Workbench? |
|---|---|---|
| Participant-level data, saved F02/F03 state, cohort frames | Workspace bucket `ruti_runs`, run folder `runs/<run>/state/` | **Never** |
| Unmasked review copy of every table | `runs/<run>/internal_unmasked/ALL_TABLES_UNMASKED_WORKBENCH_ONLY.txt` | **Never** (not downloaded, not sent to Claude, not committed) |
| Masked tables | `runs/<run>/tables/ALL_TABLES.txt` → home folder `COMPLETE_TABLES_v<k>.txt` | Yes, after the two checks in §3 |
| Code | GitHub `jcaleb1908-lgtm/RUTI-RCC` (private), cloned at `~/repos/AOUV` | Code only |
| Committed outputs | `workbench_outputs/YYYY-MM-DD_<what>_output.txt` (masked only) | Yes |
| Deliverables (PDF packet, figures) | Built by `reporting/make_packet_uti.py` from the committed masked output; project files `ruti-rcc/packet-uti-<date>/` | Yes |
| Decisions and lessons | Repo README (D#, O#, L#), this folder, BRAIN `projects/all-of-us/` | Yes |

No AI tool runs inside the Workbench (DUCC). Claude reads only the masked file.

## 2. Automatic disclosure controls (in code)
1. `aou_core.show()` on every table: counts 1–20 become `<=20`; complementary cells hidden so a total cannot give the small cell back; a percentage is blanked when its count or row total is hidden.
2. `aou_core.flow_mask()` on every flow: a step that removes 1–20 people is merged into the next shown step (M30).
3. Estimates (PR, OR, HR, level change) shown only when each compared level has ≥ 21 events and ≥ 21 non-events (O19).
4. U01 cross-table guard: `nested_show` hides a cell whose persons differ by 1–20 from a cell already shown in another table; `crosstab_drug_and_group` masks the drug and group tables together (the v3 fosfomycin leak); `suppress(protect=...)` avoids complementary hiding on cells shown elsewhere.
5. Last table `U01.disclosure_check` must say "none found".
6. Event counts by arm appear once per question.

## 3. Manual checks before anything leaves
| # | Check | Who |
|---|---|---|
| 1 | The run printed no `PART FAILED` and `U01.disclosure_check` says none found | Jonathan, in the Workbench |
| 2 | A second person reads the masked file for counts 1–20 and for subtraction across tables, rows and groupings (M29) | Valeria or the PI (P§14) |
| 3 | Claude reads the masked file and lists any derivable cell; the file is not committed until clean | Claude |
| 4 | Every figure is checked as an image (forest-plot labels, bins, at-risk tables; M31) | Claude + second person |
| 5 | `git diff --cached` shows no `person_id`, parquet, `_INTERNAL`, `internal_unmasked` or per-person dates (M32) | Claude before each commit |

## 4. Retention and the credit deadline
Free Workbench credits end **2026-12-24**; buckets may be deleted then. Copy each masked output out on the day it runs. Before that date: either move to a funded billing account or accept that the saved state is lost and a rerun means re-extracting F02/F03.

## 5. Small groups
Puerto Rican and other small Hispanic-origin groups, and cross-classifications such as men within a Hispanic origin, are expected to be masked. They are reported as "not shown (20 or fewer)" and never estimated from other cells.

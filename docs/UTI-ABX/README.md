# UTI-ABX document set (All of Us study lifecycle)

**Two papers, one run.** Every number for both papers already exists in U01 v4 (code `269ef38612d7`, 2026-11-28; masked output `workbench_outputs/2026-11-28_U01v4_complete_output.txt`, PR #17; packet `ruti-rcc/packet-uti-2026-11-28/`). No new Workbench run is planned.

UTI-ABX paper 1 asks who gets which antibiotic, and a urine culture, for an incident UTI in All of Us, by race and ethnicity, Hispanic origin and SES, compared with the guidelines. It is the successor of RUTI-RCC: same repo, same cohort extraction (F02/F03) and the U01 cell. The documents follow BRAIN `projects/all-of-us/STUDY-LIFECYCLE.md`. Lessons carried over: BRAIN `projects/all-of-us/LESSONS-FROM-RUTI-RCC.md`.

| Stage | Document | Status 2026-11-29 |
|---|---|---|
| 0 | `FEASIBILITY-GAP-CHECK-UTI-ABX-2026-11-28.md` (Jonathan's feasibility and gap check, masked aggregates) | done |
| 0 | Research Ideas gates: research-idea `ideas/2026-11-29-uti-antibiotic-choice-all-of-us.md` | APPROVE 73/100 |
| 1 | `CONCEPT-UTI-ABX-2026-11-29.md` | signed by the PI 2026-12-02 |
| 2 | `LIT-REVIEW-UTI-ABX-2026-11-29.md` | scoping search in PubMed (6 strings); Embase and the All of Us publications list still to search |
| 3 | `EXPECTED-LIMITATIONS-UTI-ABX-2026-11-29.md` | L1–L16 drafted |
| 4 | `PROTOCOL-UTI-ABX-2026-11-29-v1.0.md` | **v1.0, signed by the PI 2026-12-02**; D1–D10 approved |
| 4 | `MEASURES-UTI-ABX-2026-11-29.md`, `VARIABLE_DEFINITIONS-UTI-ABX-2026-11-29.csv` | drafted |
| 4 | `ANALYSIS-MAP-UTI-ABX-2026-11-29.csv` | drafted; S2–S8 and A10 optional, not run |
| 4 | `dag-UTI-ABX.txt` | drafted |
| 4 | Design timeline and planned flow | protocol §6–7 (figures come from the packet builder after the run) |
| 4–9 | `DATA-MANAGEMENT-DISCLOSURE-UTI-ABX-2026-11-29.md` | drafted |
| 5 | `IRB-AND-PUBLICATION-RECORD-UTI-ABX-2026-11-29.md` | IRB number and date to fill |
| after 4 | `AMENDMENTS-UTI-ABX-2026-11-29.md` | no amendments since signing |
| 7, 9 | `RUN-LOG-UTI-ABX-2026-11-29.md` | U01 v1–v4 logged; v4 final for both papers |
| 7–8 | EXPLORATION | not needed as a blind stage (PI decision); the v4 descriptive tables fill it |
| 10–12 | AUDIT, JOURNAL-SELECTION, REPORTING-CHECKLIST | next: audit of v4 and journal choice, next |

## Paper 2: UTI-CER (which first antibiotic leads to less recurrence; prophylaxis agents)

| Stage | Document | Status 2026-11-29 |
|---|---|---|
| 1 | `CONCEPT-UTI-CER-2026-11-29.md` | signed by the PI 2026-12-02 |
| 2 | `LIT-REVIEW-UTI-CER-2026-11-29.md` | builds on the paper 1 search; 3 searches still to run |
| 3 | `EXPECTED-LIMITATIONS-UTI-CER-2026-11-29.md` | L1–L14, with what v4 shows |
| 4 | `PROTOCOL-UTI-CER-2026-11-29-v1.0.md` | **v1.0, signed by the PI 2026-12-02**; D1–D8 approved |
| 4 | `MEASURES-UTI-CER-2026-11-29.md`, `ANALYSIS-MAP-UTI-CER-2026-11-29.csv`, `dag-UTI-CER.txt` | drafted; every analysis run in v4 |
| after 4 | `AMENDMENTS-UTI-CER-2026-11-29.md` | no amendments since signing |
| 9 | `RESULTS-SUMMARY-UTI-CER-2026-11-29.md` | v4 results, with what limits each |
| shared | Data and disclosure plan, IRB and publication record, run log | cover both papers |

The kidney function question (Q-D, `../PAPER2-RECURRENT-UTI-KIDNEY-PLAN-2026-11-28.md`; its "paper 2" label predates the split) stays parked.

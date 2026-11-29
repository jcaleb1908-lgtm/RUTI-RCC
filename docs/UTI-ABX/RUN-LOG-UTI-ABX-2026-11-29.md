---
name: run-log-uti-abx
description: One row per Workbench run for UTI-ABX (U01), including discarded exploratory runs
---

# RUN-LOG — UTI-ABX

> **Covers both papers:** UTI-ABX (paper 1) and UTI-CER (paper 2) use the same run, outputs and rules.

Aggregates only; no counts. Earlier rows are copied from RUTI-RCC README §6.

| Run ID | Date (UTC) | Code hash | Commit | CDR | Stages | Amendments in force | Ended | Output | Kept? |
|---|---|---|---|---|---|---|---|---|---|
| U01 v1 | 2026-11-28 | `ef5eafb80530` | `31e2010` | C2025Q4R6 | U01 in the RUTI-RCC blind run folder | DEV0 | ok | not committed | no: counts 1–20 recoverable across tables |
| U01 v2 | 2026-11-28 | `f870a3d9bfe0` | `5179a4f` | C2025Q4R6 | U01 | DEV0 | ok | not committed | no: nested-table subtraction; recurrence model did not converge |
| U01 v3 | 2026-11-28 | `5af51936120c` | `99bc847` | C2025Q4R6 | U01 | DEV0 | ok | not committed | no: hidden fosfomycin cells recoverable from the first-line total |
| U01 v4 complete | 2026-11-28 | `269ef38612d7` | `1215aa7` | C2025Q4R6 | cleanup, then U01 (F00–F10 tables kept) | DEV0 | ok | `workbench_outputs/2026-11-28_U01v4_complete_output.txt` (PR #17) | **yes, final for both papers**: 56 U01 tables, disclosure check none found. Packet `ruti-rcc/packet-uti-2026-11-28/` and the 12-slide deck built from it |

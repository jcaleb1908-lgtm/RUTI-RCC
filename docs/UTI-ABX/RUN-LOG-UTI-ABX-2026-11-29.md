---
name: run-log-uti-abx
description: One row per Workbench run for UTI-ABX (U01), including discarded exploratory runs
---

# RUN-LOG — UTI-ABX

Aggregates only; no counts. Earlier rows are copied from RUTI-RCC README §6.

| Run ID | Date (UTC) | Code hash | Commit | CDR | Stages | Amendments in force | Ended | Output | Kept? |
|---|---|---|---|---|---|---|---|---|---|
| U01 v1 | 2026-11-28 | `ef5eafb80530` | `31e2010` | C2025Q4R6 | U01 in the RUTI-RCC blind run folder | DEV0 | ok | not committed | no: counts 1–20 recoverable across tables |
| U01 v2 | 2026-11-28 | `f870a3d9bfe0` | `5179a4f` | C2025Q4R6 | U01 | DEV0 | ok | not committed | no: nested-table subtraction; recurrence model did not converge |
| U01 v3 | 2026-11-28 | `5af51936120c` | `99bc847` | C2025Q4R6 | U01 | DEV0 | ok | not committed | no: hidden fosfomycin cells recoverable from the first-line total |
| U01 v4 | 2026-11-28 or later | ____ | `11f29cf` (PR #16) | C2025Q4R6 | U01 (README §2.1) | DEV0 | ____ | `COMPLETE_TABLES_v4.txt` (to receive) | exploratory; disclosure review pending |
| U01 v5 (confirmatory) | planned by 2026-12-12 | ____ | ____ | C2025Q4R6 | U01 with S2–S8 and A10 | DEV0 + any signed amendments | ____ | ____ | ____ |

---
name: measures-uti-cer
description: Stage 4 measures for UTI-CER (paper 2) - exposure arms, outcomes, control outcomes and prophylaxis variables; cohort and covariate definitions are shared with paper 1
---

# MEASURES — UTI-CER

> Cohort, UTI episode, course, covariate and survey definitions are those of paper 1: `MEASURES-UTI-ABX-2026-11-29.md` and `VARIABLE_DEFINITIONS-UTI-ABX-2026-11-29.csv`. This file lists only what paper 2 adds. Code: `pipeline/uti_study.py` (`SPEC`, `ARM_OF_CLASS`, `PS_COVS`, `CONTROL_CODES`, `build_cer`, `build_proph`).

| Variable | Definition | Source in code | Type |
|---|---|---|---|
| arm | First course class: A nitrofurantoin/fosfomycin (reference), B TMP-SMX, C fluoroquinolone, D beta-lactam (penicillin, cephalosporin, carbapenem/aztreonam) | `ARM_OF_CLASS` | 4 levels |
| new user | No antibiotic course of any class in the 90 d before T0 | `SPEC.washout_days` | filter |
| T0 | Start of the index course | `build_cer` | date |
| fail30 | New urinary-indicated course or upper-UTI code on days 4–30 | `build_cer`, `SPEC.fail_days` | binary |
| recur (12 m), recur_all | Next qualifying UTI episode after the index episode, within 365 d / over follow-up | `next_ep`, `SPEC.recur_days` | time to event |
| pyelo | Next qualifying upper-tract episode within 365 d | `next_upper` | time to event |
| death_* | Death before the outcome inside the window (competing event in the CIF) | `build_cer` | binary |
| fu_end | Earliest of death, last EHR activity, ESRD, 2025-01-01 | shared | date |
| CDIFF | ICD A04.7*, 008.45 (name check "difficile"); none in 90 d before | `CONTROL_CODES` | control outcome |
| TENDON | ICD M66.2–9*, M76.6*, 727.6*, 726.71 (name check tendon/achilles/tendinitis); none in 90 d before | `CONTROL_CODES` | control outcome |
| cataract | ICD codes whose title is a cataract (RUTI-RCC O13; 366.11 dropped); none ever before | RUTI-RCC NCO set | control outcome |
| agent (Q-C) | First prophylaxis period agent: nitrofurantoin (reference), trimethoprim ± SMX, cephalexin, methenamine | `PROPH_AGENTS`, RUTI-RCC P§6.5 rules | 4 levels |
| starts_at_uti | Prophylaxis period starting within 7 d of a UTI code (possible repeated treatment) | `build_proph` | binary (sensitivity) |
| ontx / itt12 | Breakthrough UTI (qualifying episode > 7 d after start) to period end / within 365 d | `build_proph` | time to event |
| PS_COVS | 24 propensity covariates (protocol §5) | `PS_COVS` | covariates |

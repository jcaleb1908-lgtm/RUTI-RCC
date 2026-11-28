@README.md

Rules for Claude in this repo: BRAIN `projects/all-of-us/` (STUDY-LIFECYCLE, ANALYSIS-STANDARD, MISTAKES-REGISTER, aou-analysis skill).
Never put participant-level data, counts 1-20, or Workbench output other than masked ALL_TABLES.txt in this repo.
Run `python pipeline/test_synthetic.py` before every commit that touches pipeline/.
Every reply that involves the Workbench ends with **Workbench steps**: the full numbered list Jonathan runs, in order, copy-paste ready (terminal commands and whole notebook cells with the real values: repo `~/repos/AOUV`, CDR `wb-silky-artichoke-2408.C2025Q4R6`, bucket `ruti_runs`), plus the file to send back. Repeat the full list every time, even when nothing changed (Jonathan, 2026-11-28). The current list is README §2.1.

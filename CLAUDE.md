# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Research paper: "Who Should Pay for the Roads? How Distributional Burden Shapes Public Support for Transportation Funding Alternatives." Surveys 1,024 New Mexico residents on 13 transportation funding policies, microsimulates distributional burden, and tests whether burden predicts policy support. Target journal: Transportation Research Part A.

**Key finding:** Self-interest predicts support. EV ownership is the dominant channel (−0.449, p<0.001). Rural (−0.090, p=0.004) and income (−0.134, p=0.009) also significant.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install pandas numpy matplotlib statsmodels openpyxl scipy
```

Python 3.10 virtualenv.

## Replication Pipeline

```bash
python scripts/build_regression_panel.py    # survey CSV → regression panel
python scripts/run_regressions.py           # panel → LaTeX tables
python scripts/generate_paper_figures.py    # panel → PDF figures
cd Paper && xelatex main && bibtex main && xelatex main && xelatex main
```

Master script: `bash Replication/run_all.sh`

## Data

The `data/` directory is gitignored. It contains:
- **Survey exports (latest):** `data/survey/NMDOT project_April 15, 2026_10.53.csv` (text labels), `_10.52.csv` (numeric values). First two rows after header are Qualtrics metadata — must skip (`skiprows=[1,2]`).
- **Regression panel:** `data/regression_panel_final.csv` (1,024 × 13 = 13,312 rows, 21 columns). Built by `scripts/build_regression_panel.py`.
- **NHTS:** `data/nhts2022/` (Mountain Division, 304 HH, 605 vehicles)
- **Reference:** `nm_zip.xlsx`, `uszips.csv`

## Key Patterns

- Survey ZIP codes in column `Q_D_6`; extract 5-digit with `r"(\d{5})"`, validate against NM ZIP list
- Valid sample: `zip_in_nm == True` AND `clean == True` (attention checks + not speeder)
- Rural classification: USDA RUCC via county FIPS from `uszips.csv`. Metro FIPS: 35001, 35043, 35061, 35057, 35013, 35049.
- EV groups: owner (Q_D_11 = "I already own..."), intender ("Yes, within 5yr" or "Yes, but not within 5yr"), no-EV (remainder)
- Burden variables: `socio_burden` (income, normalized [-1,+1]), `rural_burden` (+1/-1), `ev_burden` (normalized from raw dollar costs)
- BWS design: 13 choice sets, BIBD, 4 policies per set. Score = best_count − worst_count per policy per respondent.

## Paper Structure

`Paper/main.tex` with sections in `Paper/sections/`:
- `introduction.tex`, `literature.tex`, `data.tex`, `incidence.tex`, `estimation.tex`, `results.tex`, `discussion.tex`

Tables in `Paper/tables/`, figures in `Paper/Figures/`.
Appendix: 10 tables (A.1–A.10), 3 figures (A.1–A.3).

## Authors

Yang (UNM, corresponding), Seong (NMDOT), Morrison (NMDOT), Boakye (NMDOT), Kwon (EDD).
IRB #2505200611.

# Replication Package

**Paper:** Roads, Revenue, and Rural Equity: Distributional Incidence and Public Acceptance of Transportation Funding Alternatives

**Authors:** Yuting Yang, Jisub Seong, Michael Morrison, Kwaku Boakye, Daye Kwon

**Journal:** Transportation Research Part A: Policy and Practice

---

## Overview

This package reproduces all tables and figures in the paper from raw survey data. The analysis proceeds in three steps:

1. **Build regression panel** from Qualtrics survey exports (CSV)
2. **Run regressions** to produce LaTeX tables
3. **Generate figures** (PDF) for the paper and appendix

## Requirements

### Software
- Python 3.10 or later
- LaTeX distribution with XeLaTeX and BibTeX (for paper compilation)

### Python packages
```
pandas>=1.5
numpy>=1.23
matplotlib>=3.6
statsmodels>=0.13
openpyxl>=3.0
scipy>=1.9
```

Install with: `pip install pandas numpy matplotlib statsmodels openpyxl scipy`

### Runtime
Approximately 2 minutes on a standard laptop (M1 MacBook Air or equivalent).

## Data

### Survey data (required, not included due to IRB restrictions)
Place in `data/survey/`:
- `NMDOT project_April 15, 2026_10.53.csv` — Qualtrics text-label export
- `NMDOT project_April 15, 2026_10.52.csv` — Qualtrics numeric-value export

### Reference data (included)
- `data/nm_zip.xlsx` — New Mexico ZIP code reference list
- `data/uszips.csv` — US ZIP to county FIPS crosswalk (for rural classification)

### External data (not included, publicly available)
- 2022 National Household Travel Survey (NHTS), version 2.1: https://nhts.ornl.gov
  - Used for microsimulation of distributional incidence (Section 4)
  - The microsimulated burden values are hardcoded in the build script based on NHTS Mountain Division analysis

## Instructions

### Quick start
```bash
cd Replication
bash run_all.sh
```

### Step-by-step
```bash
# Step 1: Build regression panel (survey data -> panel CSV)
python3 scripts/01_build_panel.py

# Step 2: Run regressions (panel CSV -> LaTeX tables)
python3 scripts/02_run_regressions.py

# Step 3: Generate figures (panel CSV -> PDF figures)
python3 scripts/03_generate_figures.py

# Step 4: Compile paper (LaTeX -> PDF)
cd Paper
xelatex main && bibtex main && xelatex main && xelatex main
```

## Output Map

### Tables (Paper/tables/)

| Table | File | Script |
|-------|------|--------|
| Table 1: Surveyed policies | `tab_policies.tex` | Manual |
| Table 2: Cost formulas | `tab_cost_formulas.tex` | Manual |
| Table 3: Normalized burden | `tab_burden_normalized.tex` | Manual |
| Table 4: Combined rankings | `tab_combined.tex` | Manual |
| Table 5: Main regression | `tab_main_result.tex` | `02_run_regressions.py` |
| Table 6: Policy heterogeneity | `tab_policy_heterogeneity.tex` | `02_run_regressions.py` |
| Table A.1: Raw burden | `tab_burden_raw.tex` | Manual |
| Table A.2: Preferences | `tab_preferences.tex` | `02_run_regressions.py` |
| Table A.3: Revenue detail | `tab_revenue_detail.tex` | `revenue_model.py` |
| Table A.4: Portfolio analysis | `tab_portfolio.tex` | `revenue_model.py` |
| Table A.5: Likert robustness | `tab_likert_robustness.tex` | `02_run_regressions.py` |
| Table A.6: Interactions | `tab_interactions.tex` | `02_run_regressions.py` |
| Table A.7: Two-way clustering | `tab_twoway_cluster.tex` | `02_run_regressions.py` |
| Table A.8: Raw robustness | `tab_raw_robustness.tex` | `02_run_regressions.py` |

### Figures (Paper/Figures/)

| Figure | File | Script |
|--------|------|--------|
| Figure 1: BWS rankings | `fig_bws_rankings.pdf` | `03_generate_figures.py` |
| Figure 2: Likert distribution | `fig_likert_distribution.pdf` | `03_generate_figures.py` |
| Figure A.1: Demographics | `fig_demographics.pdf` | `03_generate_figures.py` |
| Figure A.2: BWS by subgroup | `fig_bws_by_subgroup.pdf` | `03_generate_figures.py` |
| Figure A.3: Revenue frontier | `fig_revenue_acceptance.pdf` | `03_generate_figures.py` |

## Data Dictionary

The regression panel (`data/regression_panel_final.csv`) contains 13,312 rows (1,024 respondents x 13 policies) with the following columns:

| Column | Description |
|--------|-------------|
| ResponseId | Unique respondent identifier |
| Q_D_1 | Age bracket |
| Q_D_2 | Gender |
| Q_D_7 | Hispanic ethnicity |
| Q_D_10 | Political party |
| Q_D_11 | EV ownership plans |
| age_grp | Age group (18-34, 35-54, 55+) |
| race_simple | Race (White, Black, Asian, AI/AN, Multiracial, Other) |
| income_grp | Income group (<$35k, $35-75k, $75-150k, $150k+) |
| edu_grp | Education (HS or less, Some college, Bachelor's, Graduate) |
| ev_owner | EV owner indicator (0/1) |
| aware_tax_rates | Knows current gas/diesel tax rates (0/1) |
| rural_census | Rural classification via USDA RUCC (0/1) |
| policy_id | Policy identifier (1-13) |
| policy_name | Policy name |
| policy_category | Category (traditional, green, ev_specific, other) |
| bws_score | Best-Worst Scaling score (-4 to +4) |
| likert | Likert support rating (1-5) |
| socio_burden | Normalized income burden (-1 to +1) |
| rural_burden | Normalized rural burden (-1, 0, or +1) |
| ev_burden | Normalized EV burden (-1 to +1) |

## IRB

This study was approved by the University of New Mexico Institutional Review Board (IRB #2505200611).

## Contact

Yuting Yang, Department of Economics, University of New Mexico. Email: yutingyang@unm.edu

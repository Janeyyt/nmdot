#!/bin/bash
# ============================================================
# Master Replication Script
# Paper: Roads, Revenue, and Rural Equity
# Journal: Transportation Research Part A
# ============================================================
#
# Usage:
#   cd Replication
#   bash run_all.sh
#
# Prerequisites:
#   - Python 3.10+
#   - pip install pandas numpy matplotlib statsmodels openpyxl
#   - Survey data files in data/survey/
#   - NHTS, ZIP reference files in data/
#
# Runtime: ~2 minutes on a standard laptop
# ============================================================

set -e  # Exit on error

# Navigate to project root (parent of Replication/)
cd "$(dirname "$0")/.."

echo "============================================================"
echo "Replication Package: Roads, Revenue, and Rural Equity"
echo "============================================================"

# Step 1: Build regression panel from raw survey data
echo ""
echo "[Step 1/3] Building regression panel..."
python3 Replication/scripts/01_build_panel.py
echo "  -> data/regression_panel_final.csv"

# Step 2: Run all regressions and generate LaTeX tables
echo ""
echo "[Step 2/3] Running regressions..."
python3 Replication/scripts/02_run_regressions.py
echo "  -> Paper/tables/tab_main_result.tex"
echo "  -> Paper/tables/tab_policy_heterogeneity.tex"
echo "  -> Paper/tables/tab_twoway_cluster.tex"
echo "  -> Paper/tables/tab_interactions.tex"
echo "  -> Paper/tables/tab_likert_robustness.tex"

# Step 3: Generate all figures
echo ""
echo "[Step 3/3] Generating figures..."
python3 Replication/scripts/03_generate_figures.py
echo "  -> Paper/Figures/*.pdf"

echo ""
echo "============================================================"
echo "Replication complete."
echo "To compile the paper: cd Paper && xelatex main && bibtex main && xelatex main && xelatex main"
echo "============================================================"

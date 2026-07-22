"""
Run the 3-channel self-interest regressions for the paper.

Reads: data/regression_panel_final.csv (built by scripts/build_regression_panel.py)
Outputs: Paper/tables/tab_main_result.tex, Paper/tables/tab_policy_heterogeneity.tex

Rerun when data updates:
  python scripts/build_regression_panel.py
  python scripts/run_regressions.py
"""

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

# ── Load data ─────────────────────────────────────────────────────────
df = pd.read_csv('data/regression_panel_final.csv')
N_resp = df['ResponseId'].nunique()
print(f'Loaded: {len(df)} rows, {N_resp} respondents')

# ── Prepare variables ─────────────────────────────────────────────────
# Fill NaN in key variables
df['rural_census'] = df['rural_census'].fillna(0)
df['race_simple'] = df['race_simple'].fillna('Other')

df['female'] = (df['Q_D_2'] == 'Female').astype(int)
df['hispanic'] = (df['Q_D_7'] == 'Hispanic, Latino, or Spanish Origin').astype(int)
df['democrat'] = (df['Q_D_10'] == 'Democrat').astype(int)
df['republican'] = (df['Q_D_10'] == 'Republican').astype(int)
df['age_18_34'] = (df['age_grp'] == '18-34').astype(int)
df['age_35_54'] = (df['age_grp'] == '35-54').astype(int)
df['edu_bachelors_plus'] = df['edu_grp'].isin(["Bachelor's", 'Graduate']).astype(int)
df['race_black'] = (df['race_simple'] == 'Black').astype(int)
df['race_asian'] = (df['race_simple'] == 'Asian').astype(int)
df['race_aian'] = (df['race_simple'] == 'AI/AN').astype(int)
df['race_multi'] = (df['race_simple'] == 'Multiracial').astype(int)
df['race_other'] = (df['race_simple'] == 'Other').astype(int)

# Income group dummies (base: <$35k)
df['inc_35_75'] = (df['income_grp'] == '$35-75k').astype(int)
df['inc_75_150'] = (df['income_grp'] == '$75-150k').astype(int)
df['inc_150plus'] = (df['income_grp'] == '$150k+').astype(int)

CONTROLS = ('female + hispanic + democrat + republican + '
            'age_18_34 + age_35_54 + edu_bachelors_plus + '
            'race_black + race_asian + race_aian + race_multi + race_other + '
            'inc_35_75 + inc_75_150 + inc_150plus + rural_census + ev_owner')


def fmt(b, se, p):
    stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
    return f'{b:.3f}{stars}', f'({se:.3f})'


# ======================================================================
# Main specification: 3-channel BWS
# ======================================================================
print('\n=== Main Specification ===')

# Progressive control addition
formulas = [
    ('(1)', 'bws_score ~ socio_burden + rural_burden + ev_burden + C(policy_name)'),
    ('(2)', f'bws_score ~ socio_burden + rural_burden + ev_burden + C(policy_name) + '
            f'female + hispanic + democrat + republican'),
    ('(3)', f'bws_score ~ socio_burden + rural_burden + ev_burden + C(policy_name) + '
            f'female + hispanic + democrat + republican + '
            f'age_18_34 + age_35_54 + edu_bachelors_plus'),
    ('(4)', f'bws_score ~ socio_burden + rural_burden + ev_burden + C(policy_name) + '
            f'female + hispanic + democrat + republican + '
            f'age_18_34 + age_35_54 + edu_bachelors_plus + '
            f'race_black + race_asian + race_aian + race_multi + race_other'),
    ('(5)', f'bws_score ~ socio_burden + rural_burden + ev_burden + C(policy_name) + {CONTROLS}'),
]

results = {}
for col_name, formula in formulas:
    sub = df.dropna(subset=['socio_burden', 'rural_burden', 'ev_burden', 'bws_score'])
    m = smf.ols(formula, data=sub).fit(
        cov_type='cluster', cov_kwds={'groups': sub['ResponseId']})
    results[col_name] = m
    print(f'\n{col_name}:')
    for v in ['socio_burden', 'rural_burden', 'ev_burden']:
        b, se, p = m.params[v], m.bse[v], m.pvalues[v]
        stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f'  {v:15s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}')
    print(f'  N={m.nobs:.0f}, R²={m.rsquared:.4f}')

# ── Generate LaTeX table ──────────────────────────────────────────────
vars_display = [
    ('socio_burden', 'Income Burden'),
    ('rural_burden', 'Rural Burden'),
    ('ev_burden', 'EV Burden'),
]

cols = list(results.keys())
lines = []
lines.append('\\begin{tabular}{l' + 'c' * len(cols) + '}')
lines.append('\\toprule')
lines.append(' & ' + ' & '.join(cols) + ' \\\\')
lines.append('\\midrule')

for var, label in vars_display:
    coef_line = label
    se_line = ''
    for col in cols:
        m = results[col]
        b, se, p = m.params[var], m.bse[var], m.pvalues[var]
        c, s = fmt(b, se, p)
        coef_line += f' & {c}'
        se_line += f' & {s}'
    lines.append(coef_line + ' \\\\')
    lines.append(se_line + ' \\\\[0.3em]')

lines.append('\\midrule')
# Controls rows
ctrl_labels = [
    ('Demographics', ['(1)'], [False, True, True, True, True]),
    ('Education \\& Age', ['(1)', '(2)'], [False, False, True, True, True]),
    ('Race', ['(1)', '(2)', '(3)'], [False, False, False, True, True]),
    ('Income \\& Rural \\& EV', ['(1)', '(2)', '(3)', '(4)'], [False, False, False, False, True]),
]
for label, _, flags in ctrl_labels:
    row = label
    for f in flags:
        row += ' & Yes' if f else ' & No'
    lines.append(row + ' \\\\')

lines.append('Policy FE & ' + ' & '.join(['Yes'] * len(cols)) + ' \\\\')
lines.append('\\midrule')

# N and R²
n_row = '$N$'
r2_row = '$R^2$'
for col in cols:
    m = results[col]
    n_row += f' & {m.nobs:,.0f}'
    r2_row += f' & {m.rsquared:.3f}'
lines.append(n_row + ' \\\\')
lines.append(r2_row + ' \\\\')
lines.append('\\bottomrule')
lines.append('\\end{tabular}')

with open('Paper/tables/tab_main_result.tex', 'w') as f:
    f.write('\n'.join(lines))
print('\nSaved Paper/tables/tab_main_result.tex')


# ======================================================================
# Policy heterogeneity: subsample by category
# ======================================================================
print('\n=== Policy Heterogeneity ===')

CATEGORIES = {
    'Traditional': ['Fuel Tax Increase', 'Increased Reg. Fees',
                    'Infrastructure Bonds', 'Weight-Distance Tax'],
    'Green': ['Carbon Offset Fuel Tax', 'Emission-Based Reg. Fees', 'Green Bonds'],
    'EV-specific': ['Clean Car Tax Credit', 'EV Electricity Tax', 'EV Registration Fees'],
    'Other': ['Delivery Surcharge', 'Express Toll Lanes', 'Mileage-Based User Fee'],
}

het_results = {}
for cat, policies in CATEGORIES.items():
    sub = df[df['policy_name'].isin(policies)].dropna(
        subset=['socio_burden', 'rural_burden', 'ev_burden', 'bws_score'])
    formula = f'bws_score ~ socio_burden + rural_burden + ev_burden + C(policy_name) + {CONTROLS}'
    m = smf.ols(formula, data=sub).fit(
        cov_type='cluster', cov_kwds={'groups': sub['ResponseId']})
    het_results[cat] = m
    print(f'\n{cat} (N={m.nobs:.0f}):')
    for v in ['socio_burden', 'rural_burden', 'ev_burden']:
        if v in m.params:
            b, se, p = m.params[v], m.bse[v], m.pvalues[v]
            stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
            print(f'  {v:15s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}')
        else:
            print(f'  {v:15s}: dropped (zero variance)')

# ── Generate LaTeX table ──────────────────────────────────────────────
cats = list(het_results.keys())
lines = []
lines.append('\\begin{tabular}{l' + 'c' * len(cats) + '}')
lines.append('\\toprule')
lines.append(' & ' + ' & '.join(cats) + ' \\\\')
lines.append('\\midrule')

for var, label in vars_display:
    coef_line = label
    se_line = ''
    for cat in cats:
        m = het_results[cat]
        if var in m.params:
            b, se, p = m.params[var], m.bse[var], m.pvalues[var]
            c, s = fmt(b, se, p)
        else:
            c, s = 'N/A', ''
        coef_line += f' & {c}'
        se_line += f' & {s}'
    lines.append(coef_line + ' \\\\')
    lines.append(se_line + ' \\\\[0.3em]')

lines.append('\\midrule')
lines.append('Controls & ' + ' & '.join(['Yes'] * len(cats)) + ' \\\\')
lines.append('Policy FE & ' + ' & '.join(['Yes'] * len(cats)) + ' \\\\')
lines.append('\\midrule')

n_row = '$N$'
r2_row = '$R^2$'
for cat in cats:
    m = het_results[cat]
    n_row += f' & {m.nobs:,.0f}'
    r2_row += f' & {m.rsquared:.3f}'
lines.append(n_row + ' \\\\')
lines.append(r2_row + ' \\\\')
lines.append('\\bottomrule')
lines.append('\\end{tabular}')

with open('Paper/tables/tab_policy_heterogeneity.tex', 'w') as f:
    f.write('\n'.join(lines))
print('\nSaved Paper/tables/tab_policy_heterogeneity.tex')

# ======================================================================
# Two-way clustered SE robustness (respondent + policy)
# ======================================================================
print('\n=== Two-Way Clustering Robustness ===')

from scipy import stats as scipy_stats

sub = df.dropna(subset=['socio_burden', 'rural_burden', 'ev_burden', 'bws_score'])
formula = f'bws_score ~ socio_burden + rural_burden + ev_burden + C(policy_name) + {CONTROLS}'

# One-way: respondent
m_resp = smf.ols(formula, data=sub).fit(
    cov_type='cluster', cov_kwds={'groups': sub['ResponseId']})

# One-way: policy
m_pol = smf.ols(formula, data=sub).fit(
    cov_type='cluster', cov_kwds={'groups': sub['policy_name']})

# HC (no clustering)
m_hc = smf.ols(formula, data=sub).fit(cov_type='HC1')

# Two-way: V_twoway = V_resp + V_pol - V_HC
V_resp = m_resp.cov_params()
V_pol = m_pol.cov_params()
V_hc = m_hc.cov_params()
V_two = V_resp + V_pol - V_hc

# Conservative df = min(n_respondents, n_policies) - 1 = 13 - 1 = 12
df_conservative = 12

twoway_results = {}
for v in ['socio_burden', 'rural_burden', 'ev_burden']:
    b = m_resp.params[v]
    se_resp = m_resp.bse[v]
    se_two = np.sqrt(V_two.loc[v, v])
    t_two = b / se_two
    p_two = 2 * (1 - scipy_stats.t.cdf(abs(t_two), df=df_conservative))
    twoway_results[v] = {'b': b, 'se_resp': se_resp, 'se_two': se_two,
                          'p_resp': m_resp.pvalues[v], 'p_two': p_two}
    stars = '***' if p_two < 0.01 else '**' if p_two < 0.05 else '*' if p_two < 0.1 else ''
    print(f'  {v:15s}: b={b:+.4f}  SE_resp={se_resp:.4f} (p={m_resp.pvalues[v]:.4f})  '
          f'SE_2way={se_two:.4f} (p={p_two:.4f}) {stars}')

# Generate LaTeX table
lines = []
lines.append('\\begin{tabular}{lcc}')
lines.append('\\toprule')
lines.append(' & (1) Respondent & (2) Two-Way \\\\')
lines.append(' & Clustered SE & Clustered SE \\\\')
lines.append('\\midrule')

for var, label in vars_display:
    r = twoway_results[var]
    c1, s1 = fmt(r['b'], r['se_resp'], r['p_resp'])
    c2, s2 = fmt(r['b'], r['se_two'], r['p_two'])
    lines.append(f'{label} & {c1} & {c2} \\\\')
    lines.append(f' & {s1} & {s2} \\\\[0.3em]')

lines.append('\\midrule')
lines.append('Controls & Yes & Yes \\\\')
lines.append('Policy FE & Yes & Yes \\\\')
lines.append(f'$N$ & {m_resp.nobs:,.0f} & {m_resp.nobs:,.0f} \\\\')
lines.append(f'$R^2$ & {m_resp.rsquared:.3f} & {m_resp.rsquared:.3f} \\\\')
lines.append(f'Cluster level & Respondent & Respondent + Policy \\\\')
lines.append(f'Conservative $df$ & --- & {df_conservative} \\\\')
lines.append('\\bottomrule')
lines.append('\\end{tabular}')

with open('Paper/tables/tab_twoway_cluster.tex', 'w') as f:
    f.write('\n'.join(lines))
print('\nSaved Paper/tables/tab_twoway_cluster.tex')

# ======================================================================
# Awareness and party interaction regressions
# ======================================================================
print('\n=== Awareness & Party Interactions ===')

sub = df.dropna(subset=['socio_burden', 'rural_burden', 'ev_burden', 'bws_score'])

# Awareness interactions
sub['inc_x_aware'] = sub['socio_burden'] * sub['aware_tax_rates']
sub['rural_x_aware'] = sub['rural_burden'] * sub['aware_tax_rates']
sub['ev_x_aware'] = sub['ev_burden'] * sub['aware_tax_rates']

formula_aware = (f'bws_score ~ socio_burden + rural_burden + ev_burden + '
                 f'inc_x_aware + rural_x_aware + ev_x_aware + aware_tax_rates + '
                 f'C(policy_name) + {CONTROLS}')
m_aware = smf.ols(formula_aware, data=sub).fit(
    cov_type='cluster', cov_kwds={'groups': sub['ResponseId']})

print('Awareness interactions:')
for v in ['socio_burden', 'rural_burden', 'ev_burden',
          'inc_x_aware', 'rural_x_aware', 'ev_x_aware']:
    b, se, p = m_aware.params[v], m_aware.bse[v], m_aware.pvalues[v]
    stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
    print(f'  {v:20s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}')

# Party interactions (rural channel only)
sub['rural_x_dem'] = sub['rural_burden'] * sub['democrat']
sub['rural_x_rep'] = sub['rural_burden'] * sub['republican']

formula_party = (f'bws_score ~ socio_burden + rural_burden + ev_burden + '
                 f'rural_x_dem + rural_x_rep + '
                 f'C(policy_name) + {CONTROLS}')
m_party = smf.ols(formula_party, data=sub).fit(
    cov_type='cluster', cov_kwds={'groups': sub['ResponseId']})

print('\nParty interactions:')
for v in ['socio_burden', 'rural_burden', 'ev_burden',
          'rural_x_dem', 'rural_x_rep']:
    b, se, p = m_party.params[v], m_party.bse[v], m_party.pvalues[v]
    stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
    print(f'  {v:20s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}')

# Joint: awareness + party
formula_joint = (f'bws_score ~ socio_burden + rural_burden + ev_burden + '
                 f'rural_x_aware + rural_x_dem + aware_tax_rates + '
                 f'C(policy_name) + {CONTROLS}')
m_joint = smf.ols(formula_joint, data=sub).fit(
    cov_type='cluster', cov_kwds={'groups': sub['ResponseId']})

print('\nJoint (awareness + party):')
for v in ['socio_burden', 'rural_burden', 'ev_burden',
          'rural_x_aware', 'rural_x_dem']:
    if v in m_joint.params:
        b, se, p = m_joint.params[v], m_joint.bse[v], m_joint.pvalues[v]
        stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
        print(f'  {v:20s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}')

# Generate LaTeX table: 3 columns (awareness, party, joint)
interaction_models = [('Awareness', m_aware), ('Party', m_party), ('Joint', m_joint)]
int_vars = [
    ('socio_burden', 'Income Burden'),
    ('rural_burden', 'Rural Burden'),
    ('ev_burden', 'EV Burden'),
    ('inc_x_aware', 'Income $\\times$ Aware'),
    ('rural_x_aware', 'Rural $\\times$ Aware'),
    ('ev_x_aware', 'EV $\\times$ Aware'),
    ('rural_x_dem', 'Rural $\\times$ Democrat'),
    ('rural_x_rep', 'Rural $\\times$ Republican'),
]

lines = []
lines.append('\\begin{tabular}{lccc}')
lines.append('\\toprule')
lines.append(' & (1) Awareness & (2) Party & (3) Joint \\\\')
lines.append('\\midrule')
for var, label in int_vars:
    coef_line = label
    se_line = ''
    for col_name, m in interaction_models:
        if var in m.params:
            c, s = fmt(m.params[var], m.bse[var], m.pvalues[var])
        else:
            c, s = '', ''
        coef_line += f' & {c}'
        se_line += f' & {s}'
    lines.append(coef_line + ' \\\\')
    lines.append(se_line + ' \\\\[0.3em]')
lines.append('\\midrule')
lines.append('Controls & Yes & Yes & Yes \\\\')
lines.append('Policy FE & Yes & Yes & Yes \\\\')
lines.append('\\midrule')
n_row = '$N$'
r2_row = '$R^2$'
for _, m in interaction_models:
    n_row += f' & {m.nobs:,.0f}'
    r2_row += f' & {m.rsquared:.3f}'
lines.append(n_row + ' \\\\')
lines.append(r2_row + ' \\\\')
lines.append('\\bottomrule')
lines.append('\\end{tabular}')

with open('Paper/tables/tab_interactions.tex', 'w') as f:
    f.write('\n'.join(lines))
print('\nSaved Paper/tables/tab_interactions.tex')

# ======================================================================
# Likert robustness
# ======================================================================
print('\n=== Likert Robustness ===')

sub = df.dropna(subset=['socio_burden', 'rural_burden', 'ev_burden', 'likert'])
formula_likert = f'likert ~ socio_burden + rural_burden + ev_burden + C(policy_name) + {CONTROLS}'
m_likert = smf.ols(formula_likert, data=sub).fit(
    cov_type='cluster', cov_kwds={'groups': sub['ResponseId']})
for v in ['socio_burden', 'rural_burden', 'ev_burden']:
    b, se, p = m_likert.params[v], m_likert.bse[v], m_likert.pvalues[v]
    stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
    print(f'  {v:15s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}')

# Generate Likert vs BWS comparison table
m_bws = results['(5)']
lines = []
lines.append('\\begin{tabular}{lcc}')
lines.append('\\toprule')
lines.append(' & (1) BWS & (2) Likert \\\\')
lines.append('\\midrule')
for var, label in vars_display:
    c1, s1 = fmt(m_bws.params[var], m_bws.bse[var], m_bws.pvalues[var])
    c2, s2 = fmt(m_likert.params[var], m_likert.bse[var], m_likert.pvalues[var])
    lines.append(f'{label} & {c1} & {c2} \\\\')
    lines.append(f' & {s1} & {s2} \\\\[0.3em]')
lines.append('\\midrule')
lines.append('Controls & Yes & Yes \\\\')
lines.append('Policy FE & Yes & Yes \\\\')
lines.append(f'$N$ & {m_bws.nobs:,.0f} & {m_likert.nobs:,.0f} \\\\')
lines.append(f'$R^2$ & {m_bws.rsquared:.3f} & {m_likert.rsquared:.3f} \\\\')
lines.append('\\bottomrule')
lines.append('\\end{tabular}')
with open('Paper/tables/tab_likert_robustness.tex', 'w') as f:
    f.write('\n'.join(lines))
print('\nSaved Paper/tables/tab_likert_robustness.tex')

# ======================================================================
# Summary of key results
# ======================================================================
print('\n=== KEY RESULTS (full controls, col 5) ===')
m = results['(5)']
for v in ['socio_burden', 'rural_burden', 'ev_burden']:
    b, se, p = m.params[v], m.bse[v], m.pvalues[v]
    stars = '***' if p < 0.01 else '**' if p < 0.05 else '*' if p < 0.1 else ''
    print(f'  {v:15s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}')

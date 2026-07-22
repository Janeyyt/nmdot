"""
Generate all paper figures for:
  Roads, Revenue, and Rural Equity: Distributional Incidence and
  Public Acceptance of Transportation Funding Alternatives

Usage:
  python scripts/generate_paper_figures.py

Input:
  data/regression_panel_final.csv
  (rebuilt from survey data by: build_analysis_data.py -> build_incidence_scores.py)

Output (saved to Paper/Figures/):
  fig_demographics.pdf         : 9-panel sample demographics
  fig_bws_rankings.pdf         : BWS score bar chart (13 policies)
  fig_likert_distribution.pdf  : Diverging stacked bar chart of Likert responses
  fig_revenue_acceptance.pdf   : Revenue-acceptance frontier
  fig_bws_by_subgroup.pdf      : BWS differences by income, rural, EV status
  fig_burden_heatmap.pdf       : Distributional burden heatmap by income group

Pipeline order (rerun when survey data updates):
  1. python build_analysis_data.py       -> data/regression_panel_final.csv
  2. python build_incidence_scores.py    -> updates burden columns
  3. python estimate.py                  -> Paper/tables/tab_*.tex
  4. python scripts/generate_paper_figures.py  -> Paper/Figures/*.pdf
  5. cd Paper && xelatex main && bibtex main && xelatex main && xelatex main
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Patch

# ── Global style ──────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 9,
    'axes.titlesize': 11,
    'axes.labelsize': 10,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 8,
    'figure.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.1,
})

OUTDIR = 'Paper/Figures'

# ── Load and filter data ─────────────────────────────────────────────
df = pd.read_csv('data/regression_panel_final.csv')
resp = df.groupby('ResponseId').first()
N = len(resp)
print(f'Using {N} valid respondents ({len(df)} panel rows)')

# ── Constants ─────────────────────────────────────────────────────────
CAT_COLORS = {
    'EV-specific': '#2171B5',
    'Green': '#238B45',
    'Traditional': '#CB181D',
    'Other': '#6A51A3',
}

POLICY_CATS = {
    'Infrastructure Bonds': 'Traditional',
    'Weight-Distance Tax': 'Other',
    'Green Bonds': 'Green',
    'EV Electricity Tax': 'EV-specific',
    'Clean Car Tax Credit': 'Green',
    'EV Registration Fees': 'EV-specific',
    'Emission-Based Reg. Fees': 'Green',
    'Express Toll Lanes': 'Other',
    'Carbon Offset Fuel Tax': 'Green',
    'Delivery Surcharge': 'Other',
    'Fuel Tax Increase': 'Traditional',
    'Mileage-Based User Fee': 'Other',
    'Increased Reg. Fees': 'Traditional',
}

# 10-year NPV revenue projections ($M, 5% discount rate)
REVENUE_NPV = {
    'Fuel Tax Increase': 264,
    'Carbon Offset Fuel Tax': 228,
    'Mileage-Based User Fee': 3586,
    'Increased Reg. Fees': 398,
    'EV Registration Fees': 12,
    'EV Electricity Tax': 11,
    'Weight-Distance Tax': 198,
    'Emission-Based Reg. Fees': 41,
    'Express Toll Lanes': 70,
    'Delivery Surcharge': 31,
    'Clean Car Tax Credit': -688,
    'Infrastructure Bonds': 241,
    'Green Bonds': 241,
}


# ======================================================================
# Figure: Sample Demographics (9 panels)
# ======================================================================
def fig_demographics():
    fig = plt.figure(figsize=(7, 9.5))
    gs = GridSpec(3, 3, hspace=0.65, wspace=0.45)
    bar_color = '#4878A8'
    bar_kw = dict(color=bar_color, edgecolor='white', linewidth=0.3)

    def pct_bar(ax, series, order=None, horizontal=False):
        vc = series.value_counts()
        if order:
            vc = vc.reindex(order).dropna()
        pcts = vc / N * 100
        if horizontal:
            ax.barh(range(len(pcts)), pcts.values, **bar_kw)
            ax.set_yticks(range(len(pcts)))
            ax.set_yticklabels(pcts.index, fontsize=7.5)
            ax.set_xlabel('%', fontsize=8)
            for i, v in enumerate(pcts.values):
                ax.text(v + 0.8, i, f'{v:.0f}%', va='center', fontsize=7)
        else:
            ax.bar(range(len(pcts)), pcts.values, **bar_kw)
            ax.set_xticks(range(len(pcts)))
            ax.set_xticklabels(pcts.index, fontsize=7.5, rotation=35, ha='right')
            ax.set_ylabel('%', fontsize=8)
            for i, v in enumerate(pcts.values):
                ax.text(i, v + 0.8, f'{v:.0f}%', ha='center', fontsize=7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    ax = fig.add_subplot(gs[0, 0])
    pct_bar(ax, resp['Q_D_1'].replace({'75 years and over': '75+'}),
            ['18-24', '25-34', '35-44', '45-54', '55-64', '65-74', '75+'])
    ax.set_title('(a) Age', fontsize=10, loc='left', pad=8)

    ax = fig.add_subplot(gs[0, 1])
    pct_bar(ax, resp['Q_D_2'], ['Female', 'Male', 'Nonbinary'])
    ax.set_title('(b) Gender', fontsize=10, loc='left', pad=8)

    ax = fig.add_subplot(gs[0, 2])
    pct_bar(ax, resp['edu_grp'], ['HS or less', 'Some college', "Bachelor's", 'Graduate'])
    ax.set_title('(c) Education', fontsize=10, loc='left', pad=8)

    ax = fig.add_subplot(gs[1, 0])
    pct_bar(ax, resp['income_grp'], ['<$35k', '$35-75k', '$75-150k', '$150k+'])
    ax.set_title('(d) Household Income', fontsize=10, loc='left', pad=8)

    ax = fig.add_subplot(gs[1, 1])
    pct_bar(ax, resp['race_simple'],
            ['White', 'AI/AN', 'Multiracial', 'Other', 'Asian', 'Black'], horizontal=True)
    ax.set_title('(e) Race', fontsize=10, loc='left', pad=8)
    ax.invert_yaxis()

    ax = fig.add_subplot(gs[1, 2])
    eth = resp['Q_D_7'].replace({
        'Hispanic, Latino, or Spanish Origin': 'Hispanic',
        'Not Hispanic, Latino, or Spanish Origin': 'Not Hispanic',
        'Prefer not to answer': 'Prefer not\nto answer',
    })
    pct_bar(ax, eth, ['Hispanic', 'Not Hispanic', 'Prefer not\nto answer'])
    ax.set_title('(f) Ethnicity', fontsize=10, loc='left', pad=8)

    ax = fig.add_subplot(gs[2, 0])
    pct_bar(ax, resp['Q_D_10'].replace({'Prefer not to say': 'Prefer not\nto say'}),
            ['Democrat', 'Republican', 'Independent', 'Others', 'Prefer not\nto say'])
    ax.set_title('(g) Party', fontsize=10, loc='left', pad=8)

    ax = fig.add_subplot(gs[2, 1])
    ru = resp['rural_census'].map({0.0: 'Urban', 1.0: 'Rural'})
    pct_bar(ax, ru, ['Urban', 'Rural'])
    ax.set_title('(h) Geography', fontsize=10, loc='left', pad=8)

    ax = fig.add_subplot(gs[2, 2])
    ev = resp['Q_D_11'].replace({
        'I already own or lease an EV': 'Own EV',
        'Yes, within the next 5 years': '<5yr',
        'Yes, but not within the next 5 years': '>5yr',
        'I am unsure about my plans': 'Unsure',
        'No, I do not plan to own or lease an EV': 'No plans',
    })
    pct_bar(ax, ev, ['Own EV', '<5yr', '>5yr', 'Unsure', 'No plans'])
    ax.set_title('(i) EV Plans', fontsize=10, loc='left', pad=8)

    fig.savefig(f'{OUTDIR}/fig_demographics.pdf')
    plt.close(fig)
    print('Saved fig_demographics.pdf')


# ======================================================================
# Figure: BWS Score Bar Chart
# ======================================================================
def fig_bws_rankings():
    bws = df.groupby('policy_name')['bws_score'].mean().sort_values()
    colors = [CAT_COLORS[POLICY_CATS[p]] for p in bws.index]

    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.barh(range(len(bws)), bws.values, color=colors, edgecolor='white',
            linewidth=0.3, height=0.7)
    ax.set_yticks(range(len(bws)))
    ax.set_yticklabels(bws.index)
    ax.set_xlabel('Mean BWS Score')
    ax.axvline(0, color='black', linewidth=0.5)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for i, v in enumerate(bws.values):
        off = 0.05 if v >= 0 else -0.05
        ha = 'left' if v >= 0 else 'right'
        ax.text(v + off, i, f'{v:.2f}', va='center', ha=ha, fontsize=7.5, color='#333333')

    legend_elements = [Patch(facecolor=c, label=k) for k, c in CAT_COLORS.items()]
    ax.legend(handles=legend_elements, loc='lower right', framealpha=0.9, edgecolor='#cccccc')

    fig.savefig(f'{OUTDIR}/fig_bws_rankings.pdf')
    plt.close(fig)
    print('Saved fig_bws_rankings.pdf')


# ======================================================================
# Figure: Likert Diverging Stacked Bar Chart
# ======================================================================
def fig_likert_distribution():
    ct = pd.crosstab(df['policy_name'], df['likert'], normalize='index') * 100
    ct.columns = ['Strongly Oppose', 'Oppose', 'Neutral', 'Support', 'Strongly Support']
    mean_lik = df.groupby('policy_name')['likert'].mean().sort_values()
    policies = mean_lik.index.tolist()

    fig, ax = plt.subplots(figsize=(7, 4.5))
    likert_colors = ['#B2182B', '#EF8A62', '#D9D9D9', '#67A9CF', '#2166AC']
    labels = ['Strongly Oppose', 'Oppose', 'Neutral', 'Support', 'Strongly Support']

    for i, policy in enumerate(policies):
        row = ct.loc[policy]
        half_neutral = row['Neutral'] / 2
        left_start = -(row['Strongly Oppose'] + row['Oppose'] + half_neutral)
        cumulative = left_start
        for j, label in enumerate(labels):
            width = row[label]
            ax.barh(i, width, left=cumulative, color=likert_colors[j],
                    edgecolor='white', linewidth=0.3, height=0.7)
            cumulative += width

    ax.set_yticks(range(len(policies)))
    ax.set_yticklabels(policies)
    ax.axvline(0, color='black', linewidth=0.5)
    ax.set_xlabel('Percentage of Respondents')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    legend_elements = [Patch(facecolor=c, label=l) for c, l in zip(likert_colors, labels)]
    ax.legend(handles=legend_elements, loc='lower right', ncol=1,
              framealpha=0.9, edgecolor='#cccccc', fontsize=7)

    fig.savefig(f'{OUTDIR}/fig_likert_distribution.pdf')
    plt.close(fig)
    print('Saved fig_likert_distribution.pdf')


# ======================================================================
# Figure: Revenue-Acceptance Frontier
# ======================================================================
def fig_revenue_acceptance():
    bws_mean = df.groupby('policy_name')['bws_score'].mean()
    pols = list(REVENUE_NPV.keys())
    x = [REVENUE_NPV[p] for p in pols]
    y = [bws_mean[p] for p in pols]
    cols = [CAT_COLORS[POLICY_CATS[p]] for p in pols]

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(x, y, c=cols, s=80, edgecolors='white', linewidth=0.5, zorder=5)

    for i, p in enumerate(pols):
        xo, yo = 10, 5
        if p == 'Mileage-Based User Fee':
            ax.annotate(p, (x[i], y[i]), textcoords='offset points',
                        xytext=(-15, -12), fontsize=7, ha='right')
            continue
        if p == 'Clean Car Tax Credit':
            xo, yo = 10, -10
        elif p == 'Infrastructure Bonds':
            yo = 8
        elif p == 'Green Bonds':
            yo = -10
        elif p == 'EV Registration Fees':
            yo = -8
        elif p == 'Carbon Offset Fuel Tax':
            yo = -8
        ax.annotate(p, (x[i], y[i]), textcoords='offset points',
                    xytext=(xo, yo), fontsize=7)

    ax.axhline(0, color='grey', linewidth=0.5, linestyle='--', alpha=0.5)
    ax.axvline(0, color='grey', linewidth=0.5, linestyle='--', alpha=0.5)
    ax.set_xlabel('10-Year NPV of Revenue ($M, 5% discount rate)')
    ax.set_ylabel('Mean BWS Score (Public Acceptance)')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    legend_elements = [Patch(facecolor=c, label=k) for k, c in CAT_COLORS.items()]
    ax.legend(handles=legend_elements, loc='upper right', framealpha=0.9, edgecolor='#cccccc')

    fig.savefig(f'{OUTDIR}/fig_revenue_acceptance.pdf')
    plt.close(fig)
    print('Saved fig_revenue_acceptance.pdf')


# ======================================================================
# Figure: BWS by Subgroup (grouped bars)
# ======================================================================
def fig_bws_by_subgroup():
    import numpy as np
    policy_order = df.groupby('policy_name')['bws_score'].mean().sort_values(
        ascending=False).index.tolist()
    # Short labels for x-axis
    short = {
        'Infrastructure Bonds': 'Infra.\nBonds',
        'Weight-Distance Tax': 'Weight-\nDist.',
        'Green Bonds': 'Green\nBonds',
        'EV Electricity Tax': 'EV Elec.\nTax',
        'Clean Car Tax Credit': 'Clean Car\nCredit',
        'EV Registration Fees': 'EV Reg.\nFees',
        'Emission-Based Reg. Fees': 'Emis.\nReg.',
        'Express Toll Lanes': 'Toll\nLanes',
        'Carbon Offset Fuel Tax': 'Carbon\nFuel Tax',
        'Delivery Surcharge': 'Delivery\nSurch.',
        'Fuel Tax Increase': 'Fuel Tax\nIncrease',
        'Mileage-Based User Fee': 'Mileage\nFee',
        'Increased Reg. Fees': 'Inc. Reg.\nFees',
    }

    fig, axes = plt.subplots(3, 1, figsize=(8, 10))

    # Panel (a): By income group
    ax = axes[0]
    inc_groups = ['<$35k', '$35-75k', '$75-150k', '$150k+']
    inc_colors = ['#B2182B', '#EF8A62', '#67A9CF', '#2166AC']
    width = 0.2
    x = np.arange(len(policy_order))
    for j, (inc, color) in enumerate(zip(inc_groups, inc_colors)):
        mask = df['income_grp'] == inc
        bws = df[mask].groupby('policy_name')['bws_score'].mean().reindex(policy_order)
        ax.bar(x + (j - 1.5) * width, bws.values, width=width, color=color,
               edgecolor='white', linewidth=0.3, label=inc)
    ax.set_xticks(x)
    ax.set_xticklabels([short[p] for p in policy_order], fontsize=6.5)
    ax.axhline(0, color='black', linewidth=0.5)
    ax.set_ylabel('Mean BWS Score', fontsize=8)
    ax.set_title('(a) By Income Group', fontsize=10, loc='left', pad=6)
    ax.legend(fontsize=7, loc='upper right', framealpha=0.9, ncol=2)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Panel (b): By geography
    ax = axes[1]
    geo_groups = [('Urban', 0.0, '#67A9CF'), ('Rural', 1.0, '#B2182B')]
    width = 0.35
    for j, (label, val, color) in enumerate(geo_groups):
        mask = df['rural_census'] == val
        bws = df[mask].groupby('policy_name')['bws_score'].mean().reindex(policy_order)
        ax.bar(x + (j - 0.5) * width, bws.values, width=width, color=color,
               edgecolor='white', linewidth=0.3, label=label)
    ax.set_xticks(x)
    ax.set_xticklabels([short[p] for p in policy_order], fontsize=6.5)
    ax.axhline(0, color='black', linewidth=0.5)
    ax.set_ylabel('Mean BWS Score', fontsize=8)
    ax.set_title('(b) By Geography', fontsize=10, loc='left', pad=6)
    ax.legend(fontsize=7, loc='upper right', framealpha=0.9)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Panel (c): By EV status (3 groups)
    ax = axes[2]
    owners = resp[resp['ev_owner'] == 1].index
    intenders = resp[resp['Q_D_11'].isin([
        'Yes, within the next 5 years',
        'Yes, but not within the next 5 years'])].index
    intenders = intenders.difference(owners)
    no_ev = resp.index.difference(owners.union(intenders))

    ev_groups = [('Owner', owners, '#2166AC'),
                 ('Intender', intenders, '#67A9CF'),
                 ('No-EV', no_ev, '#D9D9D9')]
    width = 0.25
    for j, (label, ids, color) in enumerate(ev_groups):
        mask = df['ResponseId'].isin(ids)
        bws = df[mask].groupby('policy_name')['bws_score'].mean().reindex(policy_order)
        ax.bar(x + (j - 1) * width, bws.values, width=width, color=color,
               edgecolor='white', linewidth=0.3, label=label)
    ax.set_xticks(x)
    ax.set_xticklabels([short[p] for p in policy_order], fontsize=6.5)
    ax.axhline(0, color='black', linewidth=0.5)
    ax.set_ylabel('Mean BWS Score', fontsize=8)
    ax.set_title('(c) By EV Status', fontsize=10, loc='left', pad=6)
    ax.legend(fontsize=7, loc='upper right', framealpha=0.9)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    fig.savefig(f'{OUTDIR}/fig_bws_by_subgroup.pdf')
    plt.close(fig)
    print('Saved fig_bws_by_subgroup.pdf')


# ======================================================================
# Figure: Distributional Burden Heatmap
# ======================================================================
def fig_burden_heatmap():
    policies_ordered = df.groupby('policy_name')['bws_score'].mean().sort_values(
        ascending=False).index.tolist()
    inc_labels = ['<$35k', '$35-75k', '$75-150k', '$150k+']

    burden_matrix = []
    for p in policies_ordered:
        row = []
        for inc in inc_labels:
            mask = (df['policy_name'] == p) & (df['income_grp'] == inc)
            row.append(df.loc[mask, 'socio_burden'].mean())
        burden_matrix.append(row)

    burden_df = pd.DataFrame(burden_matrix, index=policies_ordered, columns=inc_labels)

    fig, ax = plt.subplots(figsize=(5, 5))
    im = ax.imshow(burden_df.values, cmap='RdBu_r', aspect='auto', vmin=-1, vmax=1)
    ax.set_xticks(range(len(inc_labels)))
    ax.set_xticklabels(inc_labels, fontsize=8)
    ax.set_yticks(range(len(policies_ordered)))
    ax.set_yticklabels(policies_ordered, fontsize=8)

    for i in range(len(policies_ordered)):
        for j in range(len(inc_labels)):
            val = burden_df.iloc[i, j]
            color = 'white' if abs(val) > 0.5 else 'black'
            ax.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=7, color=color)

    fig.colorbar(im, ax=ax, shrink=0.8, label='Income Burden Score')
    ax.set_xlabel('Income Group')

    fig.savefig(f'{OUTDIR}/fig_burden_heatmap.pdf')
    plt.close(fig)
    print('Saved fig_burden_heatmap.pdf')


# ── Run all ───────────────────────────────────────────────────────────
if __name__ == '__main__':
    import os
    os.makedirs(OUTDIR, exist_ok=True)

    fig_demographics()
    fig_bws_rankings()
    fig_likert_distribution()
    fig_revenue_acceptance()
    fig_bws_by_subgroup()
    fig_burden_heatmap()

    print(f'\nAll 6 figures saved to {OUTDIR}/ (N={N})')

# Strategy Memo

**Paper:** Who Should Pay for the Roads? How Distributional Burden Shapes Public Support for Transportation Funding Alternatives
**Date:** 2026-04-28
**Target:** Transportation Research Part A

---

## Research Question

Does the distributional burden of transportation funding policies predict public acceptance of those policies?

## Identification Strategy

### Design
Cross-sectional survey + microsimulation + OLS panel regression. Not causal — correlational by design.

### Estimand
Conditional correlation between computed distributional burden and stated policy support, within policy (absorbing average policy popularity via fixed effects).

### Estimating Equation

```
BWS_ij = α + β₁·IncomeBurden_ij + β₂·RuralBurden_ij + β₃·EVBurden_ij + δ_j + γ·X_i + ε_ij
```

- Unit of observation: respondent × policy (1,024 × 13 = 13,312)
- δ_j: policy fixed effects (13 policies)
- X_i: 17 demographic controls
- SE clustered at respondent level (1,024 clusters)

### What variation identifies the coefficients

Within each policy, respondents in different income/rural/EV groups face different burden scores. The coefficient captures whether respondents assigned higher burden for a given policy express lower support for that policy, relative to respondents assigned lower burden.

**Important:** Burden is a deterministic function of respondent demographics × policy identity. With both demographic controls and policy FE in the regression, the coefficient is identified from the *interaction* of demographics and policy-specific cost patterns — specifically, from the nonlinear normalization mapping.

## Burden Variable Construction

### Income (microsimulated)
- Source: NHTS 2022 Mountain Division (304 HH, 605 vehicles)
- For each household: compute annual $ cost → express as % of income → take medians within 4 income groups → normalize to [-1, +1]
- All 8 microsimulated policies are regressive

### Rural (microsimulated)
- Source: NHTS median cost for urban vs rural
- Binary: +1 if respondent's geographic group bears more, -1 if less, 0 if no differential
- 4 policies rural-higher, 2 urban-higher, 7 no differential

### EV (from survey + assumed costs)
- 3 groups: owner (n=61), intender (n=273), no-EV (n=690)
- Dollar costs from policy parameters (e.g., $100/yr EV reg fee)
- Normalized to [-1, +1] from raw costs
- **Key limitation:** Not microsimulated. NHTS has only 3 EVs.

## Key Results

| Channel | Coefficient | p-value | Two-way p |
|---------|-----------|---------|-----------|
| EV | −0.449 | <0.001 | 0.005 |
| Rural | −0.090 | 0.004 | 0.005 |
| Income | −0.134 | 0.009 | 0.269 |

All negative → self-interest predicts support. EV dominates.

## Threats to Validity

### Addressed
1. **Omitted policy characteristics:** Absorbed by policy FE
2. **Omitted demographics:** 17 controls; coefficient stable across progressive addition
3. **Alternative outcome:** Likert robustness confirms BWS pattern
4. **Clustering:** Two-way clustering (respondent + policy) with conservative df=12

### Acknowledged but not resolved
1. **Computed vs perceived burden:** We measure whether *computed* burden predicts support, not whether *perceived* burden does. The gap is the Douenne & Fabre (2022) insight.
2. **EV identity confound:** EV ownership correlates with environmentalism, tech enthusiasm. EV burden coefficient may partly capture identity, not just cost.
3. **NHTS proxy:** Mountain Division ≠ New Mexico. Income channel affected.
4. **No causal identification:** Survey is cross-sectional. No experimental or quasi-experimental variation in burden awareness.
5. **Policy framing:** Survey descriptions embed framing ("fairly distributing costs," "sustainable") that may affect responses independently of cost.

### Proposed future resolution
- Randomized information experiment: show respondents their personal cost before eliciting preferences
- NMDOT vehicle registration data: enable NM-specific microsimulation
- Panel survey: track same respondents as EV adoption grows

## Robustness Checks

| Check | Result |
|-------|--------|
| Progressive controls (5 columns) | EV stable (−0.453 → −0.449) |
| Likert outcome | All 3 channels significant |
| Two-way clustering (df=12) | EV and rural survive; income does not |
| Raw burden (natural units) | All 3 significant |
| Policy heterogeneity (4 subsamples) | EV significant in all categories |
| EV owner vs intender split | No-EV strongest; owners weaker; intenders no alignment |
| Awareness interactions | Not significant |
| Party interactions | Rural × Democrat marginally significant |

## Paper Scope Decision (pending coauthor input)

**Option A (current):** Burden estimation + support regression + revenue projections as three co-equal contributions.

**Option B (recommended by coauthors):** Burden-support regression as the empirical engine; revenue projections as a policy extension section (shorter, less emphasis).

Coauthors favor Option B. Revenue assumptions need validation from NMDOT partners.

## Journal Strategy

**Primary target:** Transportation Research Part A (TRA)
- Simulated peer review: domain referee 78/100 (minor revisions), methods referee 76/100 (minor revisions)
- Separate literature review section (done)
- Policy relevance emphasized
- BWS methodology standard in transportation research

**Backup:** National Tax Journal, Energy Policy

## Next Steps

1. Incorporate coauthor feedback on revenue assumptions
2. Decide paper scope (Option A vs B)
3. Explore NMDOT data for improved microsimulation
4. Address referee concerns (R² discussion, VIFs, EV identity test)
5. Submit to TRA

# Paper Outline: Distributional Incidence and Public Acceptance of Transportation Funding Policies

**Title:** Roads, Revenue, and Rural Equity: Distributional Incidence and Public Acceptance of Transportation Funding Alternatives

---

## Structure

### 1. Introduction (1200 words)

**Opening:** NM's transportation funding gap: gas tax unchanged since 1996, diesel since 2004, EV adoption eroding the fuel tax base. The $5.6B unfunded project backlog and the structural revenue erosion ($25M/yr) create urgency for reform.

**Question:** Which transportation funding policies can close the gap while maintaining public support? And do residents support policies aligned with their economic self-interest, or do other factors dominate?

**Preview of approach:** Survey of 996 NM residents evaluating 13 policies via BWS and Likert. We combine stated preferences with microsimulated distributional incidence (from NHTS 2022) to test whether personal cost burden predicts policy support.

**Key findings (preview):**
- Infrastructure Bonds and Weight-Distance Tax are most popular; Mileage Fee and Increased Reg Fees are least popular
- All high-revenue policies are regressive; all popular policies are progressive or neutral
- Respondents support policies that cost them more, not less (counter to self-interest)
- This pattern is concentrated in novel/unfamiliar policies (mileage fee, toll lanes, delivery surcharge)
- No partisan moderation; no awareness moderation

**Contribution:**
1. First paper to simultaneously measure distributional incidence and public acceptance across 13 transportation funding policies, bridging three literatures (Metcalf 2023, Agrawal & Nixon 2024, Douenne & Fabre 2022)
2. Revenue adequacy analysis with dynamic 10-year NPV projections accounting for EV fleet growth
3. Portfolio optimization under acceptance constraints, incorporating bond revenue interdependency
4. Policy heterogeneity finding: counter-self-interest is specific to novel/unfamiliar policies

**Roadmap:** Section 2 describes the survey and data. Section 3 constructs distributional incidence measures. Section 4 presents descriptive results on preferences, revenue, and the acceptance/revenue tradeoff. Section 5 describes the estimation strategy. Section 6 presents regression results. Section 7 discusses implications and limitations.

---

### 2. Survey Design and Data (1500 words)

**2.1 Survey instrument**
- Qualtrics, Jan to Apr 2026, NM residents 18+, IRB #2505200611
- 5 blocks: demographics, awareness, BWS (13 choice sets, BIBD), Likert (13 ratings), follow-up
- 13 policies with descriptions (Table 1)
- Cheap talk script before BWS
- Two attention checks (BWS + Likert)
- Policy categories: EV-specific (3), green-framed (3), traditional (4), other (3)

**2.2 Sample**
- N = 996 complete responses, 995 pass all quality checks
- Quota sampling on age, gender, children, race, ethnicity, income
- Gender and Hispanic quotas out of range (note as limitation)
- Census metro/nonmetro classification (USDA RUCC): 35.5% rural

**2.3 BWS score construction**
- BIBD: each policy in 4 of 13 sets, BWS score = best count minus worst count, range [-4, +4]

**2.4 External data**
- NHTS 2022 Mountain Division (N=605 vehicles, 304 HH) for microsimulation
- NM revenue data from NMDOT/Legislature/FHWA

**Tables/Figures:**
- Table 1: 13 policies with survey descriptions and categories
- Table 2: Sample demographics vs quota targets
- Figure 1: Demographics (9-panel bar chart)

---

### 3. Distributional Incidence Construction (2000 words)

**3.1 Dimensions and approach**
- Why income, rural/urban, EV: policy designs create differential burdens along these axes
- Microsimulation following Metcalf (2023) and Glaeser et al. (2023)

**3.2 Socioeconomic burden**
- NHTS Mountain Division, NM-like MSAs
- Medians (not means) due to outliers in low-income cell
- Policy cost formulas (Table 3)
- 8-cell results: median cost as % of income (Table 4)
- Linear rescaling to [-1, +1]

**3.3 EV burden**
- NHTS has only 3 EVs; cannot microsimulate
- Graduated exposure from survey Q_D_11 (5 levels)
- Direct scores for EV and non-EV endpoints per policy (Table 5)
- Interpolation formula

**3.4 Personal burden**
- Two channels enter regression separately (no composite)
- Justification: different scales, let data determine weights

**Tables/Figures:**
- Table 3: Policy cost formulas and assumptions
- Table 4: 8-cell microsimulated burden (median cost as % income)
- Table 5: EV burden scores by policy

---

### 4. Descriptive Results (2500 words)

**4.1 Policy preference rankings**
- BWS and Likert rankings (Table 6)
- Top 3: Infrastructure Bonds, Weight-Distance Tax, Green Bonds
- Bottom 3: Increased Reg Fees, Mileage Fee, Fuel Tax Increase
- BWS and Likert concordance

**4.2 Revenue projections**
- Dynamic 10-year NPV at 5% discount rate
- Declining fuel tax revenue, growing EV fee revenue, stable mileage/reg fee revenue
- Bond annualization (debt service from existing fees, net zero recurring revenue)

**4.3 Combined rankings**
- Acceptance vs revenue tradeoff
- Distributional direction (regressive/progressive/neutral)
- Popular policies generate least revenue; high-revenue policies are regressive and unpopular

**4.4 Funding gap and portfolio analysis**
- Structural gap: $25M/yr (inflation erosion + fuel revenue decline)
- $5.6B backlog as sensitivity parameter
- Bond interdependency: $300M capital but $24.1M/yr debt service from existing fees
- Policy portfolios under increasing revenue targets
- Weight-Distance Tax alone closes the structural gap with 59% support

**Tables/Figures:**
- Table 6: Policy preference rankings (BWS + Likert)
- Table 7: 10-year NPV revenue projections
- Table 8: Combined rankings (acceptance, revenue, distributional direction)
- Table 9: Portfolio analysis under increasing backlog investment
- Figure 2: Geographic distribution (ZCTA choropleth)
- Figure 3: BWS score bar chart
- Figure 4: Likert diverging stacked bar
- Figure 5: Revenue trajectory plot (declining vs growing)

---

### 5. Estimation Strategy (800 words)

**5.1 Self-interest test**
- Respondent x policy panel (996 x 13 = 12,948)
- Two burden channels with separate coefficients
- Policy FE, full demographic controls, clustered SE at respondent level
- Positive beta = counter to self-interest

**5.2 Heterogeneity**
- Awareness interaction (Q5: know tax rates)
- Policy category subsamples
- Party interaction

**5.3 Robustness**
- Likert outcome
- Control sensitivity
- Two-way clustering (CGM 2011)
- EV measure alternatives

**Equations:** Main specification, awareness interaction

---

### 6. Results (1500 words)

**6.1 Main result**
- Socioeconomic burden: +0.128 (p=0.004)
- EV burden: +0.082 (p=0.074)
- Both positive, counter to self-interest
- Stable across controls, consistent in Likert

**6.2 Awareness heterogeneity**
- No moderation (p=0.69 and p=0.80)
- Even informed respondents support policies against their interest

**6.3 Policy heterogeneity**
- Effect concentrated in "Other" policies (Toll Lanes, Delivery Surcharge, Mileage Fee): +0.288 (p=0.003)
- Traditional, EV-specific, green: not significant individually
- Interpretation: unfamiliarity with novel policies, not general absence of self-interest
- EV burden significant only for EV-specific policies (p=0.092)

**6.4 Robustness**
- Two-way clustering: socio p=0.030, EV p=0.055
- Control sensitivity: stable at 1% across all specs
- Graduated EV outperforms binary alternatives

**Tables/Figures:**
- Table 10: Main result with control sensitivity (5 columns)
- Table 11: Awareness and party heterogeneity
- Table 12: Policy category subsamples
- Figure 6: Coefficient plot by policy category

---

### 7. Discussion and Conclusion (1000 words)

**7.1 Why do respondents support policies against self-interest?**
- Novel/unfamiliar policies: respondents cannot calculate personal cost for mechanisms they have never experienced
- Contrast with Douenne & Fabre (2022): in their setting, biased beliefs about a familiar mechanism (carbon tax) drove opposition. In ours, unfamiliarity with novel mechanisms (mileage fee, toll lanes) prevents cost calculation entirely.
- Policy framing: "fairness" and "sustainability" language in descriptions may override cost considerations
- EV owners supporting EV fees: fairness motivation ("we should pay our share") consistent with Agrawal & Nixon (2024) finding that fairness framing increases mileage fee support

**7.2 Policy implications**
- Weight-Distance Tax is the "Goldilocks" policy: popular (59% support), generates adequate recurring revenue ($22M/yr), and targets commercial vehicles rather than individual drivers
- Infrastructure Bonds are popular but provide capital, not recurring revenue, and cannibalize future operating flexibility
- The $5.6B backlog cannot be addressed through popular policies alone
- Novel policies (mileage fees) may gain acceptance as they become more familiar (Oregon OReGO precedent)

**7.3 Limitations**
- Cross-sectional: correlation, not causation
- NHTS Mountain Division as proxy for NM (small cells, especially low-income rural)
- Graduated EV exposure is ad hoc
- Survey framing is not neutral
- No revealed preference data

**7.4 Future research**
- Randomized information experiment (show respondents their personal cost before BWS)
- Panel survey to track preference evolution as mileage fee pilots expand
- Linking to NM DMV registration data for vehicle-level incidence

---

## Tables and Figures Summary

| # | Type | Content | Source |
|---|------|---------|--------|
| T1 | Table | 13 policies with descriptions and categories | Survey DOCX |
| T2 | Table | Sample demographics vs quota targets | Survey data |
| T3 | Table | Policy cost formulas and assumptions | Section 3 |
| T4 | Table | 8-cell microsimulated burden | NHTS + survey |
| T5 | Table | EV burden scores by policy | Section 3 |
| T6 | Table | Policy preference rankings (BWS + Likert) | Survey data |
| T7 | Table | 10-year NPV revenue projections | Revenue model |
| T8 | Table | Combined rankings | Analysis |
| T9 | Table | Portfolio analysis | Analysis |
| T10 | Table | Main regression (control sensitivity) | tab_main_result.tex |
| T11 | Table | Awareness + party heterogeneity | tab_heterogeneity.tex |
| T12 | Table | Policy category subsamples | tab_policy_heterogeneity.tex |
| F1 | Figure | Demographics (9-panel) | fig_demographics.png |
| F2 | Figure | Geographic distribution | fig_response_map.png |
| F3 | Figure | BWS scores | fig_bws_scores.png |
| F4 | Figure | Likert diverging bar | fig_likert_diverging.png |
| F5 | Figure | Revenue trajectories | fig_revenue_trajectories.png |
| F6 | Figure | Coefficient plot by policy category | To be created |

---

## Target: Energy Policy or Transport Policy
## Length: ~8,000 words (excluding tables/figures)
## Co-authors: TBD

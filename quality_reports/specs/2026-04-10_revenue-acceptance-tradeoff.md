# Research Specification: Distributional Incidence vs. Public Acceptance of Transportation Funding Policies

**Status:** DRAFT — awaiting PI approval
**Date:** 2026-04-10
**PI:** Dr. Yuting Yang, UNM Economics

---

## Research Question

Do New Mexico residents support transportation funding policies that align with their economic self-interest? For each of 13 proposed policies, we characterize the distributional burden (who pays more) and compare it to revealed preferences (who supports it) across income, geography, vehicle type, and political affiliation.

## Motivation

Transportation funding reform requires policies that are both fiscally adequate and politically viable. A growing literature studies public preferences for funding mechanisms (Agrawal & Nixon 2020; Schweitzer & Taylor 2008), but few papers connect the *distributional incidence* of each policy to *who actually supports it*. This matters because:

1. **Self-interest vs. ideology:** Do low-income respondents oppose regressive policies, or do they not recognize regressivity?
2. **Geographic mismatch:** Rural residents drive more miles — do they oppose mileage-based fees accordingly?
3. **EV owner paradox:** EV fees only affect EV owners — do owners support them out of fairness, or oppose them out of self-interest?
4. **Revenue adequacy:** The most popular policies may not generate enough revenue. The least popular might be the most needed.

New Mexico is an ideal setting: gas tax unchanged since 1996, $5.6B unfunded project backlog, diverse population (48% Hispanic, large rural/tribal areas), and active legislative debate (HB145 in 2025 proposed fee increases + EV surcharge).

## Data

### Survey Data (in hand)
- 996 NM residents, BWS + Likert on 13 policies
- Income (8 categories), ZIP code (→ urban/rural density), EV ownership, political party, ethnicity, race, education, age
- All cleaned and coded in `data/analysis_panel.csv`

### NM Revenue Data (from NMDOT/FHWA/Legislature — collected)
| Parameter | Value | Source |
|-----------|-------|--------|
| State Road Fund total (FY2025) | $537.2M | NM Legislature |
| Gasoline tax revenue | $112.8M (21%) | NM Legislature |
| Diesel/special fuel tax revenue | $134.4M (25%) | NM Legislature |
| Weight-distance tax revenue | $108.3M (20%) | NM Legislature |
| Registration fee revenue | $88.6M (17%) | NM Legislature |
| Motor vehicle excise tax | $61.7M (11%) | NM Legislature |
| Gas tax rate | $0.17/gal (since 1996) | NM Tax & Revenue |
| Diesel rate | $0.21/gal (since 2004) | NM Tax & Revenue |
| Implied gasoline consumption | ~680M gal/yr | Derived ($6.8M per 1¢) |
| Total registered vehicles | 1,783,151 | NM MVD (2023) |
| Total VMT | 26.8B miles/yr | FHWA (2022) |
| Registered EVs | ~15,000 (BEV+PHEV) | LFC Policy Spotlight (2024) |
| EV share of new sales | 5.2% (2024) | LFC |
| Unfunded project backlog | $5.6B | NMDOT |
| HB145 proposed EV surcharge | $120/yr BEV, $60/yr PHEV | 2025 Session FIR |
| HB145 projected revenue | $69.9M (FY2027) | 2025 Session FIR |

### Distributional Inputs
- Vehicle fuel economy by income group (EPA/ACS linkage or published estimates)
- VMT by urban/rural from FHWA + respondent ZIP density
- EV ownership by income from survey (Q_D_4 × Q_D_11)

## Empirical Framework

### Step 1: Classify Distributional Burden of Each Policy

For each policy, score who bears disproportionate cost along 4 dimensions:

| Policy | Income burden | Rural burden | EV owner burden | Implementation notes |
|--------|-------------|-------------|----------------|---------------------|
| Fuel Tax Increase | Regressive (flat ¢/gal, lower-income drive less efficient vehicles) | Rural-heavy (more miles) | None (don't buy gas) | Simple — change rate |
| Carbon Offset Fuel Tax | Regressive (same as fuel tax) | Rural-heavy | None | Needs offset accounting |
| Increased Reg. Fees | Mildly regressive (flat fee) | Neutral | Neutral | Simple |
| Emission-Based Reg. Fees | Progressive (newer/cleaner = lower fee; older cars = higher) | May hit rural (older fleet) | Favorable (zero emission) | Need emissions lookup |
| EV Registration Fees | Progressive (EV owners are higher income) | Neutral | Direct cost | Simple — 30+ states do this |
| EV Electricity Tax | Progressive (same) | Neutral | Direct cost | Hard — metering problem |
| Weight-Distance Tax | Passed to consumers via shipping costs | Slightly rural (goods transport) | Neutral | Already exists in NM |
| Mileage-Based User Fee | Regressive for rural (more VMT) | Heavy rural burden | Replaces gas tax for EVs | Very hard — VMT tracking |
| Express Toll Lanes | Regressive (toll burden on commuters) | Low (toll lanes are urban) | Neutral | Capital-intensive |
| Delivery Surcharge | Mildly regressive (online shopping) | May benefit rural (fewer deliveries?) | Neutral | CO struggling with this |
| Infrastructure Bonds | Deferred — depends on repayment | Neutral | Neutral | Legislative authorization |
| Green Bonds | Deferred | Neutral | Neutral | Earmarking requirements |
| Clean Car Tax Credit | Progressive benefit (credit goes to buyers) | Low (EVs concentrated urban) | Benefit, not cost | Revenue cost, not gain |

### Step 2: Construct Incidence Scores

For each policy × demographic group, compute:
- **Expected cost score** (−1 to +1): −1 = group bears disproportionate cost, 0 = proportional, +1 = group benefits or is exempt
- Based on published incidence estimates + NM-specific parameters (VMT by ZIP density, fleet composition)

### Step 3: Estimate Acceptance by Group

From survey data, compute for each policy × group:
- Mean BWS score
- Likert support % (rating ≥ 4)
- Both already computed in heterogeneity analysis

### Step 4: Self-Interest Alignment Test

The core regression:

$$Support_{ijg} = \alpha + \beta \cdot CostBurden_{jg} + \gamma \cdot X_i + \delta_j + \varepsilon_{ijg}$$

where:
- $i$ = respondent, $j$ = policy, $g$ = demographic group
- $Support$ = BWS score or Likert rating
- $CostBurden_{jg}$ = how much policy $j$ costs group $g$
- $\beta > 0$ means self-interest: people oppose policies that cost them more
- $\beta \approx 0$ means ideology or information dominates self-interest

**Heterogeneous $\beta$ by group:** Is self-interest stronger for:
- Low-income vs. high-income? (cost salience)
- Aware vs. unaware? (information enables self-interest calculation)
- Democrats vs. Republicans? (ideology vs. pocketbook)

### Step 5: Revenue-Acceptance-Equity Frontier

Combine all three dimensions:

**Revenue estimates** (from NM data above):
| Policy | Estimated Annual Revenue | Method |
|--------|------------------------|--------|
| Fuel Tax +5¢ | $34M | $6.8M per 1¢ × 5 |
| Fuel Tax +10¢ | $68M | Same |
| Increased Reg. Fees +$25 | $44.6M | $25 × 1.783M vehicles |
| EV Registration $120/yr | $1.8M | $120 × 15,000 EVs |
| Mileage-Based 1.5¢/mi | $402M | $0.015 × 26.8B VMT |
| Weight-Distance +20% | $21.7M | 20% × $108.3M |
| Express Toll (benchmark) | $10-30M | Per-corridor estimates |
| Delivery Surcharge $0.28 | TBD | Need NM delivery volume |
| Infrastructure Bonds | $200-500M (one-time) | Based on NM bond capacity |

**Three-way plot:** Revenue (x) × Acceptance (y) × Equity (bubble size or color)

### Step 6: Optimal Portfolio

Find policy combinations that:
- Close a target funding gap (e.g., $100M/yr to offset inflation + EV erosion)
- Maintain majority support (Likert > 50% for each policy)
- Minimize regressivity (weighted equity score)

## Key Hypotheses

**H1 (Self-interest):** Respondents oppose policies that disproportionately cost their group ($\beta > 0$).

**H2 (Information moderation):** Self-interest alignment is stronger among respondents aware of current tax rates (Q5=Yes).

**H3 (Progressive acceptability):** Progressive policies (EV fees, emission-based fees) are more popular among low-income respondents than regressive policies (fuel tax, mileage fee), even controlling for ideology.

**H4 (Rural-urban divide):** Rural respondents disproportionately oppose mileage-based and fuel tax policies but support weight-distance and bond policies.

**H5 (Revenue-acceptance tradeoff):** The most revenue-productive policies (mileage fee, fuel tax) have the lowest acceptance; the most popular (bonds) generate the least sustainable revenue — creating a fundamental policy dilemma.

## Target Journals

1. **Energy Policy** — policy analysis with survey data, state-level, distributional focus
2. **Transport Policy** — transportation funding, public acceptance
3. **Transportation Research Part A** — policy + methodology
4. **Journal of Policy Analysis and Management** — distributional equity + political feasibility
5. **AEJ: Policy** — if self-interest test is cleanly identified

## What Makes This Publishable

The paper contributes a **framework** (distributional incidence × public acceptance × revenue), not just NM-specific results. Any state facing transportation funding reform can apply this approach to their own survey data and revenue parameters. The three-dimensional frontier visualization is novel and policy-actionable.

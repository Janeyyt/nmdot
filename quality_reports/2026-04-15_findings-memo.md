# Who Should Pay for the Roads? Distributional Burden and Public Support for Transportation Funding Alternatives

## Working Memo: Data, Methods & Findings

**Date:** 2026-04-15 (supersedes 2026-04-10 memo)
**Status:** Updated with corrected burden variables and 1,024-respondent sample
**Authors:** Yang, Seong, Morrison, Boakye, Kwon
**Target journal:** Transportation Research Part A

---

## 1. Data

### 1.1 Survey

- **Platform:** Qualtrics, administered January–April 2026
- **Population:** Current NM residents aged 18+
- **Total responses:** 1,030 finished
- **Valid sample:** 1,024 (valid NM ZIP + passed attention checks + not speeder)
- **Survey files:** `NMDOT project_April 15, 2026_10.53.csv` (text), `_10.52.csv` (values)

### 1.2 Sample Demographics

| Characteristic | Value |
|---------------|-------|
| Female | 62.7% |
| Hispanic | 34.0% |
| Rural (USDA RUCC) | 35.2% |
| EV owner | 6.0% (n=61) |
| EV intender | 26.7% (n=273) |
| No EV plans | 67.4% (n=690) |
| Income <$35k | 38.8% |
| Income $35-75k | 34.6% |
| Income $75-150k | 20.1% |
| Income $150k+ | 6.5% |
| Aware of current tax rates | 25% |
| Open to new funding methods | 91% |

### 1.3 The 13 Policies

| Category | Policy | Key Parameter |
|----------|--------|---------------|
| Traditional | Fuel Tax Increase | +5¢/gal |
| Traditional | Increased Registration Fees | +$25/vehicle |
| Traditional | Infrastructure Bonds | $300M, 20yr at 5% |
| Traditional | Weight-Distance Tax | +20% on $108.3M base |
| Green | Carbon Offset Fuel Tax | +5¢/gal, env. revenue |
| Green | Emission-Based Reg. Fees | (vehicle age − 9) × $5/yr |
| Green | Green Bonds | $250M, 20yr at 5% |
| EV-specific | Clean Car Tax Credit | $3,000 benefit |
| EV-specific | EV Electricity Tax | 2¢/kWh ($69/yr) |
| EV-specific | EV Registration Fees | $100/yr |
| Other | Delivery Surcharge | $0.28 × 25 deliveries |
| Other | Express Toll Lanes | $2/trip, I-25/I-40 ABQ |
| Other | Mileage-Based User Fee | 1.5¢/mile |

### 1.4 External Data

- **NHTS 2022 v2.1:** Mountain Division, filtered to NM-like MSAs. 304 households, 605 vehicles.
- **Revenue data:** NMDOT, NM Legislative Finance Committee, FHWA, EIA.
- **ZIP/rural classification:** uszips.csv + USDA RUCC (NM metro FIPS: 35001, 35043, 35061, 35057, 35013, 35049).

---

## 2. Distributional Burden Construction

### 2.1 Income Burden (microsimulated)

**Source:** NHTS Mountain Division

**Method:** For each household, compute annual $ cost → express as % of income → take medians within each of 4 income groups → normalize to [-1, +1] within each policy.

**Cost formulas:**
- Fuel/carbon tax: VMT / MPG × $0.05/gal. MPG from vehicle age (≤3yr: 30; 4-7: 27; 8-12: 24; 13+: 20)
- Mileage fee: VMT × $0.015/mi
- Registration fees: $25/vehicle (flat)
- Weight-distance tax: $50/HH pass-through
- Emission reg: (vehicle age − 9) × $5/yr
- Express toll: $2/trip × 250 days × 5% capture (urban only)
- Delivery: $0.28 × 25 deliveries = $7/yr
- Bonds, EV-specific: $0

**Medians used** (not means) because 5 low-income vehicles report >100k miles, inflating mean VMT from 3,000 to 20,771.

**Results (% of income):**

| Policy | <$35k | $35-75k | $75-150k | $150k+ |
|--------|-------|---------|----------|--------|
| Mileage fee | 0.556 | 0.273 | 0.160 | 0.120 |
| Weight-dist. | 0.222 | 0.091 | 0.044 | 0.025 |
| Emission reg. | 0.200 | 0.009 | 0.000 | 0.000 |
| Inc. reg. fees | 0.111 | 0.091 | 0.044 | 0.025 |
| Fuel tax | 0.083 | 0.042 | 0.021 | 0.016 |
| Toll lanes | 0.111 | 0.045 | 0.022 | 0.013 |
| Delivery | 0.031 | 0.013 | 0.006 | 0.004 |

All policies regressive. Normalized: <$35k always = +1, $150k+ always = -1.

### 2.2 Rural Burden (microsimulated)

**Source:** NHTS median cost for urban vs rural, pooled across income

| Policy | Urban ($/yr) | Rural ($/yr) | Direction |
|--------|-------------|-------------|-----------|
| Mileage fee | 91 | 110 | Rural +1 |
| Fuel/Carbon tax | 12 | 15 | Rural +1 |
| Emission reg. | 3 | 11 | Rural +1 |
| Express toll | 25 | 0 | Urban +1 |
| Delivery | 9 | 5 | Urban +1 |
| Reg. fees, WDT, bonds, EV | 0 | 0 | 0 |

### 2.3 EV Burden (from survey + policy parameters)

**Three groups:** Owner (n=61), Intender (n=273), No-EV (n=690)

**Dollar costs:**

| Policy | Owner | Intender | No-EV |
|--------|-------|----------|-------|
| EV Reg. Fees | $100 | $50 | $0 |
| EV Elec. Tax | $69 | $35 | $0 |
| Clean Car Credit | $0 | −$3,000 | $0 |
| Fuel Tax | $0 | $9 | $19 |
| Emission Reg. | $0 | $23 | $45 |

EV electricity tax: 12,000 mi/yr ÷ 3.5 mi/kWh × $0.02/kWh = $69/yr.
Intender = midpoint between owner and no-EV (eventual adoption).
Normalized to [-1, +1] from these dollar costs.

**Key limitation:** NHTS has only 3 EVs → EV costs assumed, not microsimulated.

### 2.4 What comes from data vs what's assumed

| From NHTS | Assumed |
|-----------|---------|
| VMT per vehicle | MPG from vehicle age |
| Number of vehicles | Toll capture rate (5%) |
| Vehicle age | Delivery frequency (25/yr) |
| Household income | WDT pass-through ($50/HH) |
| Urban/rural status | EV-specific dollar costs |

---

## 3. Revenue Projections

### 3.1 Key Assumptions

| Parameter | Value |
|-----------|-------|
| Discount rate | 5% real |
| Gas consumption 2025 | 680M gal/yr |
| EV fleet 2025 → 2035 | 15,000 → 127,000 (30%/yr logistic) |
| Fuel efficiency gain | 1%/yr |
| VMT growth | 0.5%/yr |
| Vehicle reg. growth | 0.5%/yr |
| Bond rate/term | 5% / 20yr |
| WDT base | $108.3M |
| Toll AADT | 364,000 (I-25 + I-40 ABQ) |

### 3.2 Results

| Policy | Yr 1 ($M) | Yr 10 ($M) | 10-yr NPV ($M) | Trend |
|--------|----------|-----------|----------------|-------|
| Mileage fee | 402 | 423 | 3,586 | Stable |
| Inc. reg. fees | 45 | 47 | 398 | Stable |
| Fuel tax | 34 | 28 | 276 | Declining |
| Carbon offset | 34 | 28 | 276 | Declining |
| Infra. bonds* | 24 | 24 | 210 | Stable |
| Weight-dist. | 22 | 24 | 198 | Growing |
| Green bonds* | 20 | 20 | 175 | Stable |
| Delivery | 15 | 20 | 149 | Growing |
| Toll lanes | 13 | 15 | 121 | Growing |
| EV reg. fees | 2 | 13 | 46 | Growing |
| EV elec. tax | 1 | 9 | 32 | Growing |
| Emission reg. | 0 | 0 | 0 | Rev-neutral |
| Clean car credit | −17 | −92 | −422 | Cost grows |

*Bond debt service from existing fees (no new recurring revenue)

---

## 4. Descriptive Results

### 4.1 Policy Rankings (BWS)

| Rank | Policy | BWS | Support % |
|------|--------|-----|-----------|
| 1 | Infrastructure Bonds | +1.18 | 56.8 |
| 2 | Weight-Distance Tax | +0.94 | 59.3 |
| 3 | Green Bonds | +0.92 | 54.5 |
| 4 | EV Electricity Tax | +0.84 | 57.0 |
| 5 | Clean Car Tax Credit | +0.70 | 48.8 |
| 6 | EV Registration Fees | +0.66 | 54.9 |
| 7 | Emission-Based Reg. Fees | −0.09 | 35.4 |
| 8 | Express Toll Lanes | −0.50 | 35.6 |
| 9 | Carbon Offset Fuel Tax | −0.54 | 25.4 |
| 10 | Delivery Surcharge | −0.57 | 26.8 |
| 11 | Fuel Tax Increase | −1.14 | 20.6 |
| 12 | Mileage-Based User Fee | −1.17 | 22.0 |
| 13 | Increased Reg. Fees | −1.24 | 19.3 |

### 4.2 Portfolio Analysis

| Target | N policies | Least popular BWS |
|--------|-----------|-------------------|
| $25M/yr (structural gap) | 2 (WDT + EV elec.) | +0.84 |
| $50M/yr | 5 | −0.54 |
| $100M/yr | 7 | −1.14 |
| $200M/yr (backlog) | 8 | −1.17 |

Structural gap manageable with popular policies. Project backlog requires unpopular policies.

---

## 5. Estimation

### 5.1 Specification

```
BWS_ij = α + β₁·IncomeBurden_ij + β₂·RuralBurden_ij + β₃·EVBurden_ij + δ_j + γ·X_i + ε_ij
```

- Panel: 1,024 × 13 = 13,312 observations
- δ_j: policy fixed effects
- X_i: 17 demographic controls (gender, ethnicity, race, age, education, income, party, rural, EV owner)
- SE clustered at respondent level
- Self-interest hypothesis: β_k < 0

---

## 6. Results

### 6.1 Main Specification (Full Controls)

| Channel | Coefficient | SE | p-value |
|---------|-----------|-----|---------|
| Income Burden | −0.134 | 0.051 | 0.009*** |
| Rural Burden | −0.090 | 0.031 | 0.004*** |
| EV Burden | −0.449 | 0.045 | <0.001*** |

**All three negative → self-interest predicts support.**
EV dominates: 2-unit swing → 0.90 BWS change (11% of scale).

### 6.2 Policy Heterogeneity

| Channel | Traditional | Green | EV-specific | Other |
|---------|------------|-------|-------------|-------|
| Income | −0.387*** | −0.135* | --- | 1.822 |
| Rural | −0.013 | −0.033 | --- | −0.089** |
| EV | −0.611*** | −0.510*** | −0.515*** | --- |

EV significant in ALL categories where it has variation.

### 6.3 EV Owner vs Intender

| Group | Net EV effect | N |
|-------|--------------|---|
| No-EV | −0.688 | 690 |
| Owner | −0.288 | 61 |
| Intender | +0.320 | 273 |

No-EV drives the channel. Owners weaker (fairness?). Intenders no self-interest alignment.

### 6.4 Robustness

| Check | Income | Rural | EV |
|-------|--------|-------|-----|
| Respondent clustered | −0.134*** | −0.090*** | −0.449*** |
| Two-way clustered (df=12) | −0.134 | −0.090*** | −0.449*** |
| Likert outcome | −0.082** | −0.040** | −0.371*** |
| Raw burden (natural units) | −1.40*** | −0.008* | −0.0001*** |

EV and rural robust to two-way clustering. Income is not.

### 6.5 Awareness & Party Interactions

Neither awareness nor party significantly moderates the burden channels. Rural × Democrat interaction is marginally significant (−0.124, p=0.044 in joint specification).

---

## 7. Key Findings

1. **Self-interest predicts policy support**, primarily through EV ownership
2. **Cost salience matters:** voters respond when they can easily identify whether a policy costs them
3. **EV owners show weaker self-interest than non-owners**, consistent with fairness motivation
4. **Popular policies generate little revenue;** high-revenue policies are unpopular
5. **Mileage fee eliminates the EV divide** but is currently unpopular due to unfamiliarity

---

## 8. Pipeline

All results reproducible from raw survey data:

```
python scripts/build_regression_panel.py    # survey → panel
python scripts/run_regressions.py           # panel → tables
python scripts/generate_paper_figures.py    # panel → figures
cd Paper && xelatex main && bibtex main && xelatex main && xelatex main
```

---

## 9. Open Questions for Coauthors

1. Are the revenue assumptions reasonable for NM?
2. Should revenue projections be core or policy extension?
3. Can NMDOT provide vehicle registration data to improve microsimulation?
4. What framing is most interesting for TRA?
5. Additional survey waves or experimental design?

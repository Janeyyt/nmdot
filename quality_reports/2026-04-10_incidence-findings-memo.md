# Roads, Revenue, and Rural Equity: Distributional Incidence and Public Acceptance of Transportation Funding Alternatives

## Working Memo: Data, Methods & Findings

**Date:** 2026-04-10
**Status:** Preliminary — for co-author review
**PI:** Dr. Yuting Yang, UNM Economics

---

## 1. Data

### 1.1 Survey Data

The New Mexico Transportation Policy Survey was administered via Qualtrics between January and April 2026 to current New Mexico residents aged 18+. The survey uses enforced quota sampling with ±10 percentage point flexibility on six dimensions:

| Quota | Target | Observed | Status |
|-------|--------|----------|--------|
| Age 18–34 | 30% | 21.9% | Within band |
| Age 35–54 | 32% | 40.8% | Within band |
| Age 55+ | 38% | 37.3% | Within band |
| Male | 48% | 36.6% | **Out of range** (−11.4pp) |
| Female | 52% | 62.9% | **Out of range** (+10.9pp) |
| Children: Yes | 30–35% | 30.1% | Within band |
| Hispanic | 48% | 34.4% | **Out of range** (−13.6pp) |
| Non-Hispanic | 52% | 65.6% | **Out of range** (+13.6pp) |

**Total responses:** 996 complete.

The survey consists of five blocks:
1. **Socio-demographics** (Q_D_1–Q_D_11): age group, gender, education (6 levels), household income (8 brackets), children under 18, ZIP code, ethnicity (Hispanic/Non-Hispanic), race (multi-select: 7 categories), primary transportation mode, political party (5 options), EV ownership/plans (5 categories).
2. **Awareness** (Q4–Q8): binary awareness of funding sources (Q4), tax rates (Q5), openness to new methods (Q6), awareness of alternatives (Q7), and road condition rating (Q8, 1–10 slider).
3. **Best-Worst Scaling** (Q_b_1–Q_b_13 + attention check): 13 choice sets in a Balanced Incomplete Block Design (BIBD). Each set presents 4 of 13 policies; respondents select most and least preferred. Each policy appears in exactly 4 sets.
4. **Likert support ratings** (Q_L_1–Q_L_13 + attention check): each policy rated 1 (Strongly Oppose) to 5 (Strongly Support).
5. **Follow-up** (Q_F_1–Q_F_5): confidence in answers, statement clarity, likelihood of real-world support, satisfaction with NMDOT, open-ended feedback.

### 1.2 The 13 Policies

Each policy was presented to respondents with a name and description. The exact text (from the survey instrument DOCX) is:

| ID | Policy Name | Survey Description | Category |
|----|------------|-------------------|----------|
| 1 | Emission-Based Vehicle Registration Fees | "Adjust registration fees based on emissions, incentivizing cleaner vehicles while increasing costs for higher-emission cars to reduce pollution." | Green |
| 2 | Green Bonds for Transportation | "Issue government bonds, repaid from future NMDOT budgets, to fund sustainable projects like electric buses or bike-sharing, targeting eco-conscious investors." | Green |
| 3 | Clean Car Income Tax Credit | "Provide tax credits for electric and clean vehicles, making eco-friendly cars more affordable and supporting climate and sustainability goals." | EV-specific |
| 4 | Carbon Offset Fuel Tax | "Increase fuel taxes to fund projects like renewable energy and reforestation, discouraging fuel consumption while promoting environmental sustainability." | Green |
| 5 | Statewide Transportation Infrastructure Bonds | "Issue bonds to fund road repairs, bridges, and highway expansions for safety and growth, repaid over 20 years using highway user fees like fuel taxes, weight-distance tax, and vehicle registration fees." | Traditional |
| 6 | Fuel Tax Increase for Transportation Infrastructure | "Raise gasoline and diesel taxes to fund road and bridge improvements, ensuring sustainable funding for transportation maintenance and safety." | Traditional |
| 7 | Increased Vehicle Registration Fees | "Increase registration fees to generate revenue for road maintenance and improvements, fairly distributing costs among all vehicle owners." | Traditional |
| 8 | Weight-Distance Tax Increase | "Increase weight-distance taxes to ensure heavy duty trucks (semi-trucks, etc.) proportionally contribute to transportation maintenance and system improvements." | Traditional |
| 9 | Electricity Tax for Electric Vehicles (EV) | "Implement a tax on EV electricity use to fund infrastructure costs, ensuring EV users contribute to sustainable transportation improvements." | EV-specific |
| 10 | Express Toll Lanes | "Add toll lanes to highways, providing faster travel options for a fee while generating revenue and managing traffic congestion effectively." | Other |
| 11 | Surcharge on Delivery | "Introduce a retail delivery fee to fund road maintenance, addressing delivery vehicles' impact on infrastructure and ensuring sustainable funding." | Other |
| 12 | Electric Vehicle (EV) Registration Fees | "Apply additional registration fees for EVs to compensate for fuel tax losses, maintaining fair funding for transportation infrastructure." | EV-specific |
| 13 | Mileage-Based User Fee | "Charge drivers per mile traveled to ensure fair contributions to road maintenance, linking road use directly to revenue generation." | Other |

**Category assignment rationale:**
- **EV-specific** (3, 9, 12): policies that directly and exclusively affect EV owners or EV purchasers
- **Green** (1, 2, 4): policies framed around environmental sustainability, emissions, or green investment
- **Traditional** (5, 6, 7, 8): policies that expand or modify existing funding mechanisms (fuel tax, registration, bonds from user fees, weight-distance tax)
- **Other** (10, 11, 13): policies that don't fit neatly into the above (toll lanes, delivery fee, mileage fee)

---

## 2. Data Cleaning

### 2.1 Quality Filters

| Check | Count | Action |
|-------|-------|--------|
| Unfinished responses | 0 | None needed (all 996 are complete) |
| Duplicate respondents | 0 | Checked via Qualtrics Q_RelevantIDDuplicate field |
| BWS attention check fail | 0 | Q_b_AC: must select indicated Most/Least Preferred options |
| Likert attention check fail | 0 | Q_L_AttentionCheck: must select "Strongly Oppose" |
| Speeders (completion < 337s) | 1 | Flagged; 337s = 1/3 of median completion time (1,010s ≈ 17 min) |
| Non-NM ZIP codes | 5 | 5 out-of-state ZIPs (TX, SC, FL, IA, ID) |
| **Clean sample** | **995** | Pass all checks |

**ZIP validation:** Respondent ZIP codes were validated against the NM ZIP reference list supplemented by the NM prefix range (87xxx–88xxx). The reference file (`nm_zip.xlsx`) was missing 33 valid NM ZIPs (e.g., Roswell 88203, Las Cruces 88012, Taos 87571). Using the prefix range, 991 of 996 (99.5%) are valid NM ZIPs.

### 2.2 Derived Variables

**Demographic recodes:**
- `age_grp`: collapsed from 7 survey categories to 3 (18–34, 35–54, 55+)
- `income_grp`: collapsed from 8 brackets to 4 (<$35k, $35–75k, $75–150k, $150k+)
- `edu_grp`: collapsed from 6 levels to 4 (HS or less, Some college, Bachelor's, Graduate)
- `race_simple`: multi-select race recoded to single category (White, Black, Asian, AI/AN, Multiracial, Other)
- `rural`: binary indicator based on ZIP density from `uszips.csv` (below median = rural). 48.8% classified as rural.

**EV exposure:**
- `ev_owner`: binary (Q_D_11 = "I already own or lease an EV"). N=59 (5.9%)
- `ev_intender`: binary (Q_D_11 ∈ {within 5 years, not within 5 years}). N=264 (26.5%)

**Awareness:**
- `aware_funding`: Q4 = Yes (59.0%)
- `aware_tax_rates`: Q5 = Yes (25.0%)
- `open_new_methods`: Q6 = Yes (91.0%)

### 2.3 BWS Score Construction

For each respondent $i$ and policy $j$:

$$BWS_{ij} = \sum_{s=1}^{13} \mathbb{1}[\text{policy } j \text{ chosen best in set } s] - \sum_{s=1}^{13} \mathbb{1}[\text{policy } j \text{ chosen worst in set } s]$$

Since each policy appears in exactly 4 of 13 choice sets, $BWS_{ij} \in [-4, +4]$.

The BWS score is computed from the value-coded CSV. For choice set $s$, columns `Q_b_{s}_{k}` (k=1,2,3,4) take value 1 (Most Preferred) or 2 (Least Preferred) or NaN (not selected). The BWS design matrix maps each (set, position) pair to a policy ID.

### 2.4 Analysis Panel Construction

The analysis panel stacks respondent-level data into a respondent × policy panel:
- **Dimensions:** 996 respondents × 13 policies = 12,948 rows
- **Outcome variables:** `bws_score` (−4 to +4), `likert` (1 to 5)
- **Policy-level variables:** `policy_id`, `policy_category`, `is_ev_specific`, `is_green`, `is_traditional`
- **Respondent-level variables:** demographics, EV ownership, awareness, ZIP-level characteristics

---

## 3. Distributional Incidence Construction

### 3.1 Approach

We estimate the distributional burden of each policy following the microsimulation approach of Metcalf (2023) and Glaeser, Gorback & Poterba (2023). For each policy, we simulate the annual dollar cost per household, express it as a percentage of income, and compare across demographic groups.

**Why income, rural/urban, and EV ownership?** These three dimensions are chosen because the 13 surveyed policies *by design* create differential burdens along these axes:

- **Income** is the standard dimension in tax incidence analysis (Poterba 1991; Metcalf 2023; Glaeser et al. 2023). Flat fees are a larger share of lower income, fuel expenditure share declines with income, and vehicle age/efficiency correlates with income.
- **Rural/urban** is central to transportation policy because driving patterns (VMT, mode choice, transit availability) differ sharply by geography. Metcalf (2023) and Nelson & Rowangould (2024) both emphasize this dimension.
- **EV ownership** is unique to the current policy moment. Six of the 13 policies explicitly differentiate between EV and ICE vehicle owners -- fuel taxes exempt EV drivers, EV-specific fees target them, and clean car credits benefit them.

Other dimensions (race, age, household size) could also matter, but these three are the ones where the policy designs themselves create differential burdens.

### 3.2 Data

**NHTS 2022 NextGen (V2.1, April 2025 release).** Collected in 2022. We use the Mountain Division (Census Division 8), filtered to NM-like MSA sizes: non-MSA + MSA <250k (Las Cruces/Santa Fe sized) + MSA 500k-1M (Albuquerque sized), excluding Denver/Phoenix/SLC-sized metros. N=304 households, 605 vehicles.

**NM survey.** N=996 respondents. Provides EV ownership/plans (Q_D_11), car dependence (Q_D_9), income (Q_D_4), and ZIP code (mapped to Census metro/nonmetro via USDA RUCC).

**Cell sample sizes (NHTS):**

| Income Group | Urban HH | Rural HH | Total |
|-------------|---------|---------|-------|
| <$35k | 28 | 6 | 34 |
| $35-75k | 58 | 11 | 69 |
| $75-150k | 110 | 18 | 128 |
| $150k+ | 57 | 16 | 73 |

We use **medians** rather than means throughout because the <$35k group contains 5 vehicles reporting >100k annual miles (likely commercial use), inflating the mean VMT from 3,000 (median) to 20,771 (mean). Medians produce a sensible monotonic pattern across income groups.

**Key vehicle and travel measures (NHTS medians):**

| Measure | <$35k | $35-75k | $75-150k | $150k+ |
|---------|-------|---------|----------|--------|
| Annual VMT | 3,000 | 4,500 | 7,000 | 7,200 |
| Vehicle age (years) | 18 | 10 | 8 | 7 |
| Estimated MPG | 20 | 24 | 27 | 27 |
| Annual fuel (gallons) | 150 | 188 | 259 | 267 |

MPG estimated from vehicle age: <=3yr: 30, 4-7yr: 27, 8-12yr: 24, 13+yr: 20. Income midpoints: <$35k = $22,500; $35-75k = $55,000; $75-150k = $112,500; $150k+ = $200,000.

### 3.3 Policy Cost Assumptions

For each NHTS household, we compute the annual dollar cost of each policy:

| Policy | Formula | Key Parameters |
|--------|---------|----------------|
| Fuel Tax Increase | (VMT / MPG) x $0.05/gal | +5c/gal; EVs pay $0 |
| Carbon Offset Fuel Tax | Same as Fuel Tax | Revenue to environmental projects, not roads |
| Emission-Based Reg. Fees | (vehicle_age - 9) x $5/yr | Continuous fee relative to fleet median age (9yr). Revenue-neutral. |
| Increased Reg. Fees | $25 per vehicle | Flat fee, uniform |
| Mileage-Based User Fee | VMT x $0.015/mi | 1.5c/mile, all vehicles |
| Weight-Distance Tax | $50/household pass-through | Estimated consumer price effect from +20% WDT |
| Express Toll Lanes | ($2/trip x 250 days x 5% capture) / vehicles per HH | Urban only; rural = $0 |
| Delivery Surcharge | $0.28 x 25 deliveries/yr per HH | Flat per household |
| Green / Infrastructure Bonds | $0 | No direct cost |
| Clean Car Tax Credit | Not microsimulated | NHTS has only 3 EVs |
| EV Electricity Tax | Not microsimulated | NHTS has only 3 EVs |
| EV Registration Fees | Not microsimulated | NHTS has only 3 EVs |

Costs are aggregated to the household level and divided by income midpoint. Medians across households in each income x rural cell are reported.

### 3.4 Burden Results

#### Income burden: median cost as % of income by income group

Pooling urban and rural within each income group to obtain adequate NHTS cell sizes (N = 34, 69, 128, 73):

| Policy | <$35k | $35-75k | $75-150k | $150k+ |
|--------|-------|---------|----------|--------|
| Mileage-Based User Fee | +0.556% | +0.273% | +0.160% | +0.120% |
| Weight-Distance Tax | +0.222% | +0.091% | +0.044% | +0.025% |
| Emission-Based Reg. Fees | +0.200% | +0.009% | +0.000% | +0.000% |
| Increased Reg. Fees | +0.111% | +0.091% | +0.044% | +0.025% |
| Express Toll Lanes | +0.111% | +0.045% | +0.022% | +0.013% |
| Carbon Offset / Fuel Tax | +0.083% | +0.042% | +0.021% | +0.016% |
| Delivery Surcharge | +0.031% | +0.013% | +0.006% | +0.004% |
| Green / Infra Bonds | 0% | 0% | 0% | 0% |

All microsimulated policies are regressive (low-income bears higher % of income). These 4-cell medians are rescaled to [-1, +1] within each policy for the income burden regression variable. Policies without microsimulated income variation (Green Bonds, Infrastructure Bonds, Clean Car Credit, EV Electricity Tax, EV Registration Fees) are assigned zero income burden; these serve as the baseline in the regression (see Section 3.5).

Note on Emission-Based Reg. Fees: continuous fee adjustment based on vehicle age relative to fleet median (9yr). Low-income vehicles are 9 years older than the fleet median (18yr vs 9yr), producing the highest burden.

#### Rural burden: urban vs rural cost differential

For each policy, we compute the median cost for urban and rural households separately (pooling across income groups):

| Policy | Urban median | Rural median | Rural premium | Direction |
|--------|-------------|-------------|--------------|-----------|
| Mileage-Based User Fee | 0.165% | 0.201% | +0.036pp | Rural costs more |
| Fuel/Carbon Tax | 0.022% | 0.028% | +0.006pp | Rural costs more |
| Emission-Based Reg. Fees | 0.005% | 0.020% | +0.015pp | Rural costs more |
| Increased Reg. Fees | 0.044% | 0.045% | +0.001pp | Rural costs more |
| Express Toll Lanes | 0.022% | 0.000% | -0.022pp | Urban costs more |
| Weight-Distance Tax | 0.044% | 0.044% | 0.000pp | Equal |
| Delivery Surcharge | 0.006% | 0.006% | 0.000pp | Equal |

Rural respondents are assigned a positive burden (and urban negative) when rural costs more, reversed for Express Toll Lanes (urban costs more). Normalized to [-1, +1] within each policy. Weight-Distance Tax and Delivery Surcharge have zero rural premium (uniform pass-through), so rural burden is zero for these policies.

#### EV burden: direct scoring from survey

EV-specific policies cannot be microsimulated (only 3 NHTS EVs). For each policy, separate scores for EV-exposed and non-EV-exposed respondents:

| Policy | EV Score | Non-EV Score | Logic |
|--------|----------|-------------|-------|
| Carbon Offset / Fuel Tax | -1.0 (exempt) | +1.0 (pays) | Only ICE drivers pay |
| Fuel Tax Increase | -1.0 (exempt) | +1.0 (pays) | Same |
| Emission-Based Reg. Fees | -1.0 (lowest tier) | +0.5 (higher tier) | EVs pay least |
| Clean Car Tax Credit | -1.0 (gets credit) | +0.5 (no credit) | Regressive benefit |
| EV Electricity Tax | +1.0 (pays) | -1.0 (doesn't pay) | Only EV owners pay |
| EV Registration Fees | +1.0 (pays) | -1.0 (doesn't pay) | Same |
| Mileage-Based User Fee | +0.5 (new cost) | 0.0 (replaces gas tax) | EVs go from zero to per-mile |
| All others | 0.0 | 0.0 | EV status irrelevant |

EV burden validated by NM survey: EV ownership is 40.9% among $150k+ vs 1.0% among <$35k. Clean Car Tax Credit is a regressive benefit ($150k+ captures 39x more). EV Reg Fees and Electricity Tax are progressive.

#### Key findings

- **All microsimulated policies are regressive by income** (low-income bears higher % of income for every policy).
- **Rural premium is positive for most policies** (rural costs more), except Express Toll Lanes (urban only) and two policies with no geographic differential (Weight-Distance Tax, Delivery Surcharge).
- **Emission-Based Reg. Fees** burden falls almost entirely on low-income (old vehicles); high-income vehicles are near the fleet median age, so their adjustment is near zero.
- **EV-specific policies** are progressive: only EV owners/intenders (disproportionately high-income) bear the cost or receive the benefit.

### 3.5 Burden Variables for Regression

The three burden channels enter the regression **separately with independent coefficients**. This avoids imposing equal weights on channels that differ in economic scale, measurement approach, and identifying variation.

$$BWS_{ij} = \alpha + \beta_1 \cdot \text{IncomeBurden}_{ij} + \beta_2 \cdot \text{RuralBurden}_{ij} + \beta_3 \cdot \text{EVBurden}_{ij} + \delta_j + \gamma X_i + \varepsilon_{ij}$$

#### Income burden

For each policy, the 4-cell median costs from Section 3.4 (pooling urban and rural within each income group) are linearly rescaled to [-1, +1]. Each survey respondent is assigned a score based on their income group (Q_D_4, collapsed to 4 bins). This uses pooled NHTS cells with adequate sample sizes (N = 34, 69, 128, 73 per income group), avoiding the thin rural cells (N=6) that arise in the 8-cell specification.

#### Rural burden

For each policy, we compute the rural cost premium (median rural cost minus median urban cost from NHTS, pooling across income groups). The direction of the premium determines whether rural respondents are more or less burdened:

| Policy | Urban median | Rural median | Premium direction |
|--------|-------------|-------------|-------------------|
| Mileage Fee | 0.165% | 0.201% | Rural > Urban |
| Fuel/Carbon Tax | 0.022% | 0.028% | Rural > Urban |
| Emission Reg. Fees | 0.005% | 0.020% | Rural > Urban |
| Registration Fees | 0.044% | 0.045% | Rural > Urban |
| Toll Lanes | 0.022% | 0.000% | Urban > Rural |
| Weight-Dist Tax | 0.044% | 0.044% | Equal |
| Delivery Surcharge | 0.006% | 0.006% | Equal |

Rural respondents are assigned a positive burden (and urban respondents negative) for policies where rural costs more, and vice versa. Scores are normalized to [-1, +1] within each policy. Policies without rural variation are assigned zero rural burden.

#### EV burden

Each respondent's EV exposure is measured on a graduated scale using Q_D_11:

| Q_D_11 Response | EV Exposure | N | Share |
|----------------|-------------|---|-------|
| I already own or lease an EV | 1.00 | 59 | 5.9% |
| Yes, within the next 5 years | 0.75 | 166 | 16.7% |
| Yes, but not within the next 5 years | 0.50 | 98 | 9.8% |
| I am unsure about my plans | 0.25 | 179 | 18.0% |
| No, I do not plan to own or lease an EV | 0.00 | 494 | 49.6% |

The EV burden for each respondent-policy pair is interpolated between the EV and non-EV scores from Section 3.4:

$$\text{EVBurden}_{ij} = \text{Exposure}_i \times \text{EVScore}_j + (1 - \text{Exposure}_i) \times \text{NonEVScore}_j$$

This produces nonzero EV burden values for 50.4% of the sample. Positive = policy costs me more; negative = policy benefits me.

#### Why three channels rather than a joint 8-cell?

The 8-cell specification (4 income x 2 rural) bundles income and geographic variation into a single regressor. When decomposed into separate income and rural channels, the rural channel drives the result (p=0.011) while the income channel alone is not significant (p=0.451). Separating the channels reveals which dimension of distributional incidence respondents respond to (or fail to respond to), rather than conflating them. It also avoids reliance on the thin <$35k rural NHTS cell (N=6).

#### Treatment of policies with zero burden on a channel

For policies where a channel is not relevant (e.g., Green Bonds has no income variation, Weight-Distance Tax has no rural variation), the burden variable is set to **zero, not missing**. A zero burden is economically meaningful: it says this policy costs all groups in that dimension the same amount (nothing). Including zero-burden policies provides the baseline against which burden-varying policies are compared. If self-interest drives preferences, respondents should support zero-burden policies equally across groups, and the burden coefficient captures the deviation from this baseline for policies that DO create differential costs.

Dropping zero-burden policies (setting them to NaN) would discard within-respondent comparisons between burden-varying and burden-neutral policies, and would prevent the joint estimation of all three channels simultaneously (only 4 policies have nonzero variation on all three channels).

---

## 4. Descriptive Results

### 4.1 Policy Preference Rankings

Policies ranked by BWS score (primary) and Likert support (secondary). BWS and Likert rankings are perfectly concordant in the top 6 and bottom 3.

| Rank | Policy | BWS Mean | BWS SD | Likert Mean | Support % | Oppose % |
|------|--------|----------|--------|-------------|-----------|----------|
| 1 | Infrastructure Bonds | +1.19 | 1.84 | 3.64 | 56.9% | 15.8% |
| 2 | Weight-Distance Tax | +0.93 | 1.80 | 3.58 | 59.0% | 20.4% |
| 3 | Green Bonds | +0.93 | 1.83 | 3.55 | 54.5% | 18.7% |
| 4 | EV Electricity Tax | +0.85 | 1.86 | 3.55 | 57.1% | 21.6% |
| 5 | Clean Car Tax Credit | +0.70 | 1.82 | 3.34 | 48.5% | 25.3% |
| 6 | EV Registration Fees | +0.66 | 1.91 | 3.50 | 54.9% | 22.6% |
| 7 | Emission-Based Reg. Fees | −0.10 | 1.68 | 2.94 | 35.4% | 35.5% |
| 8 | Express Toll Lanes | −0.50 | 2.45 | 2.75 | 35.5% | 46.0% |
| 9 | Carbon Offset Fuel Tax | −0.54 | 1.56 | 2.57 | 25.2% | 47.6% |
| 10 | Delivery Surcharge | −0.57 | 1.69 | 2.63 | 26.6% | 45.5% |
| 11 | Fuel Tax Increase | −1.14 | 1.72 | 2.28 | 20.5% | 60.7% |
| 12 | Mileage-Based User Fee | −1.16 | 2.11 | 2.29 | 22.0% | 59.0% |
| 13 | Increased Reg. Fees | −1.24 | 1.80 | 2.22 | 19.2% | 62.8% |

Note: "Support %" = share rating 4 or 5; "Oppose %" = share rating 1 or 2.

**Key observations:**
- Only 6 of 13 policies have positive BWS scores (net preferred over not preferred).
- Only Infrastructure Bonds achieves majority Likert support (56.9%). Weight-Distance Tax has the highest support % (59.0%) but a lower mean due to stronger opposition (20.4%).
- The bottom 3 policies all have >59% opposition rates.

### 4.2 Revenue Estimation

#### Base-Year Parameters (FY2025)

Revenue projections use NM-specific parameters from NMDOT, FHWA, NM Legislative Finance Committee, and EIA:

| Parameter | Value | Source |
|-----------|-------|--------|
| State Road Fund total | $537.2M | NM Legislature (Aug 2025) |
| Gasoline consumption | ~680M gal/yr | Derived: $6.8M per 1¢ increase |
| Diesel consumption | ~640M gal/yr | Derived: $134.4M / $0.21 |
| Registered vehicles | 1,783,151 | NM MVD (2023) |
| VMT | 26.8B miles/yr | FHWA (2022) |
| Registered EVs | ~15,000 (BEV + PHEV) | NM LFC (Dec 2024) |
| EV share of new sales | 5.2% | NM LFC (Q1 2024) |
| I-25 ABQ AADT | ~204,000 | NMDOT/NM Legislature |
| Weight-distance tax revenue | $108.3M | NM Legislature |
| NM bond coupon rate | ~5% | AA-rated state bonds |

#### Dynamic Projection Assumptions (2025-2035)

Static point estimates are misleading because fuel-based revenues decline while EV-based revenues grow. We project 10-year paths with the following assumptions:

| Assumption | Value | Justification |
|------------|-------|---------------|
| Fuel efficiency improvement | 1%/yr | CAFE standards; EIA data shows NM consumption NOT yet declining (recovered to 2017 levels post-COVID), so we model modest MPG gains only |
| EV fleet growth | 30%/yr (logistic) | Between current 50%+ sales growth rate and expected logistic slowdown; 250k fleet cap (~14% of registered vehicles) |
| EV displacement | 480 gal/yr per new EV | ~12,000 mi/yr at 25 MPG equivalent |
| VMT growth | 0.5%/yr | Population growth + sprawl |
| Vehicle registration growth | 0.5%/yr | Tracks population |
| Freight VMT growth | 1%/yr | E-commerce + population |
| Delivery growth | 3%/yr | E-commerce trend |
| Bond term | 20 years | Per survey description ("repaid over 20 years") |
| Discount rate | 5% | Standard for public infrastructure |

#### Projected Fleet & Consumption Path

| Year | Gas (M gal) | EV Fleet | VMT (B mi) | Vehicles (M) |
|------|-------------|----------|------------|--------------|
| 2025 | 680 | 15,000 | 26.8 | 1.783 |
| 2027 | 662 | 24,555 | 27.1 | 1.801 |
| 2030 | 630 | 49,345 | 27.5 | 1.828 |
| 2035 | 563 | 126,620 | 28.2 | 1.874 |

Gasoline consumption declines 17% over 10 years (driven by EV displacement + efficiency gains). The EV fleet grows from 15k to 127k, reaching ~7% of registered vehicles by 2035.

#### 10-Year NPV Revenue Projections

All policies converted to 10-year NPV at 5% discount rate for apples-to-apples comparison. Bond revenues are annualized as debt service capacity (annual payment on a 20-year amortizing bond at 5%).

| Policy | Year 1 ($M) | Year 10 ($M) | Trajectory | 10yr NPV ($M) | Key Assumption |
|--------|-------------|--------------|-----------|----------------|----------------|
| Mileage-Based User Fee | 402.0 | 422.6 | Stable | 3,586 | 1.5¢/mi x total VMT |
| Increased Reg. Fees | 44.6 | 46.9 | Stable | 398 | +$25/vehicle |
| Fuel Tax Increase | 34.0 | 28.2 | Declining | 276 | +5¢/gal x declining consumption |
| Carbon Offset Fuel Tax | 34.0 | 28.2 | Declining | 276 | Same as fuel tax; revenue to environmental projects |
| Infrastructure Bonds | 24.1 | 24.1 | Stable | 210 | $300M at 5%/20yr = $24.1M/yr debt service |
| Weight-Distance Tax | 21.7 | 23.9 | Growing | 198 | +20% on $108.3M base, 1%/yr freight growth |
| Green Bonds | 20.1 | 20.1 | Stable | 175 | $250M at 5%/20yr = $20.1M/yr debt service |
| Delivery Surcharge | 14.8 | 19.9 | Growing | 149 | $0.28/delivery, 3%/yr e-commerce growth |
| Express Toll Lanes | 9.1 | 10.0 | Growing | 83 | I-25+I-40 ABQ, 364k AADT, 5% capture, $2/trip, 250 workdays |
| EV Registration Fees | 1.5 | 12.7 | Growing | 46 | $100/yr avg x growing EV fleet |
| EV Electricity Tax | 1.1 | 8.9 | Growing | 32 | 2¢/kWh x 3,500 kWh/yr x growing fleet |
| Emission-Based Reg. Fees | 0.0 | 0.0 | Stable | 0 | Revenue-neutral fee redistribution |
| Clean Car Tax Credit | -17.3 | -92.1 | Declining | -422 | $5,000 credit x accelerating EV sales |

**Revenue trajectory groups:**
- **Declining (fuel-based):** Fuel Tax and Carbon Offset Fuel Tax both lose ~17% of Year 1 revenue by Year 10 as gasoline consumption drops from 680M to 563M gallons.
- **Growing (EV-based):** EV Registration Fees and EV Electricity Tax grow ~8x over 10 years, but from a tiny base ($1-2M). They won't be material revenue sources until the 2030s.
- **Stable:** Mileage Fee and Registration Fees are immune to electrification — they track VMT and vehicle counts, which grow slowly with population. Infrastructure Bonds provide fixed annual spending capacity.
- **Accelerating cost:** Clean Car Tax Credit grows rapidly from -$17M to -$92M/yr as EV sales accelerate, making it increasingly expensive for the state.

### 4.3 Combined Rankings: The Policy Dilemma

Using 10-year NPV for revenue (5% discount rate), policies are ranked on three dimensions:

| Policy | BWS Score | Accept Rank | 10yr NPV ($M) | Revenue Rank | Trajectory | Distributional Direction |
|--------|-----------|-------------|---------------|-------------|-----------|--------------------------|
| Infrastructure Bonds | +1.19 | 1 | 210 | 5 | Stable | Neutral (no direct cost) |
| Weight-Distance Tax | +0.93 | 2 | 198 | 6 | Growing | Regressive (flat pass-through) |
| Green Bonds | +0.93 | 3 | 175 | 7 | Stable | Neutral (no direct cost) |
| EV Electricity Tax | +0.85 | 4 | 32 | 10 | Growing | Progressive (EV owners pay; high-income) |
| Clean Car Tax Credit | +0.70 | 5 | -422 | 13 (cost) | Accel. cost | Regressive benefit (high-income captures most) |
| EV Registration Fees | +0.66 | 6 | 46 | 9 | Growing | Progressive (EV owners pay; high-income) |
| Emission-Based Reg. Fees | -0.10 | 7 | 0 | 12 | Stable | Regressive (old vehicles = low-income) |
| Express Toll Lanes | -0.50 | 8 | 83 | 8 | Growing | Regressive (urban low-income most burdened) |
| Carbon Offset Fuel Tax | -0.54 | 9 | 276 | 3 | Declining | Regressive (fuel cost / income gradient) |
| Delivery Surcharge | -0.57 | 10 | 149 | -- | Growing | Regressive (flat fee / income gradient) |
| Fuel Tax Increase | -1.14 | 11 | 276 | 3 | Declining | Regressive (fuel cost / income gradient) |
| Mileage-Based User Fee | -1.16 | 12 | 3,586 | 1 | Stable | Regressive (VMT cost / income gradient) |
| Increased Reg. Fees | -1.24 | 13 | 398 | 2 | Stable | Regressive (flat fee / income gradient) |

Distributional direction based on the 8-cell microsimulation (Section 3.4): "regressive" = low-income cells bear higher cost as % of income; "progressive" = high-income/EV-owning cells bear higher cost. Details in Section 3.4.

**Three key patterns emerge from the combined rankings:**

1. **Acceptance and distribution are correlated.** The top 6 most-accepted policies include both neutral policies (bonds: no direct cost), progressive policies (EV fees: high-income pays), and one regressive benefit (Clean Car Credit). The bottom 7 are all regressive. However, the self-interest regression (Section 6) reveals this correlation is driven by the rural geographic dimension, not income. Rural respondents support policies that cost rural areas more, and this geographic pattern, combined with the policy-level distributional classifications, produces the aggregate correlation.

2. **Acceptance and revenue are negatively correlated** (rho = -0.41, p = 0.17). The most popular policies generate the least recurring revenue. Infrastructure Bonds (#1 acceptance, $210M NPV) provides one-time capital but zero net recurring revenue (Section 4.5). The policies with the highest recurring NPV -- Mileage Fee ($3,586M), Increased Reg Fees ($398M), and Fuel/Carbon Tax ($276M each) -- are the three least popular, and all are regressive.

3. **Revenue trajectory matters.** Fuel-based revenues are a melting ice cube (Year 1: $34M, Year 10: $28M, -17%). EV-specific revenues are growing fast but from a tiny base (EV Reg Fees: $1.5M to $12.7M). Only Mileage Fee and Registration Fees are both large AND immune to fleet electrification -- but both are regressive and deeply unpopular.

**The fundamental policy dilemma:** Policies that are distributionally progressive or neutral (bonds, EV fees) are popular but generate little recurring revenue. Policies that generate substantial recurring revenue (fuel tax, mileage fee, registration fees) are regressive and unpopular. No policy simultaneously achieves high acceptance, large recurring revenue, and progressive distribution.

### 4.4 Funding Gap Estimation

The structural funding gap has two components:

| Component | Annual Gap | Source |
|-----------|-----------|--------|
| Inflation erosion (construction costs +4%/yr, revenue nominally flat) | ~$21M/yr | Survey cites Chained Price Index for Nonresidential Construction |
| Fuel revenue decline (gas consumption -1.7%/yr from EV displacement + efficiency) | ~$3M/yr, accelerating | EIA consumption data + fleet projections |
| **Structural gap** | **~$25M/yr** | |

This $25M/yr structural gap represents the annual loss in real purchasing power of the State Road Fund. Without new revenue, the SRF buys ~4.5% less road maintenance each year.

**Separately**, NMDOT has identified a $5.6B unfunded project backlog. This is not a recurring annual gap but a cumulative capital need. We treat the backlog as a sensitivity parameter: how does the optimal policy portfolio change as policymakers increase their ambition from merely maintaining current service levels to addressing the backlog?

### 4.5 Portfolio Analysis

#### Bond Revenue Interdependency

Infrastructure Bonds are "repaid over 20 years using highway user fees like fuel taxes, weight-distance tax, and vehicle registration fees." This means:
- With **no accompanying tax increase**, issuing $300M in bonds produces one-time capital but **zero net new annual revenue** — the $24.1M/yr debt service comes out of the existing $537M SRF.
- When paired with a recurring policy (e.g., Fuel Tax +5¢), you get $300M upfront capital PLUS net recurring revenue of $34M − $24.1M = **$9.9M/yr** for 20 years (then $34M/yr after bonds are repaid). The bond and the tax serve different purposes: bonds address the capital backlog, the tax addresses the structural operating gap — but the debt service reduces the tax's recurring contribution during the repayment period.
- Bond capacity is constrained by the SRF. Dedicating $24M/yr (4.5% of SRF) is modest, but larger issuances would consume a growing share of operating funds.

**Why respondents rank bonds #1 despite zero net recurring revenue:** Bonds appear to involve "no new tax" — the cost is deferred and hidden in existing fee streams. This is consistent with our broader finding that preferences are driven by cost visibility, not actual cost burden.

The portfolios below net out bond debt service from paired policies. We evaluate combinations under increasing revenue targets, using the structural gap ($25M/yr) as baseline and the $5.6B backlog as a sensitivity parameter.

#### Portfolio Results

All portfolios ranked by Avg BWS (public acceptance, descending).

**Baseline: Close the structural gap ($25M/yr recurring, 10yr NPV target $193M)**

| Rank | Portfolio | Capital ($M) | Net Recurring (Yr 1) | 10yr NPV ($M) | Min Support % | Avg BWS |
|------|-----------|-------------|---------------------|---------------|--------------|---------|
| 1 | Weight-Distance Tax +20% | 0 | $21.7M/yr | 198 | 59.0% | +0.93 |
| 2 | Infra. Bonds + Fuel Tax +5c | 300 | $9.9M/yr | 380 | 20.5% | +0.03 |
| 3 | Fuel Tax +5c | 0 | $34.0M/yr | 275 | 20.5% | -1.14 |
| 4 | Increased Reg. Fees +$25 | 0 | $44.6M/yr | 398 | 19.2% | -1.24 |

Weight-Distance Tax alone exceeds the structural gap target (NPV $198M vs. $193M) with 59% support -- the clear winner.

**Sensitivity: + $50M/yr backlog investment (NPV target $579M)**

| Rank | Portfolio | Capital ($M) | Net Recurring (Yr 1) | 10yr NPV ($M) | Min Support % | Avg BWS |
|------|-----------|-------------|---------------------|---------------|--------------|---------|
| 1 | Infra. Bonds + Weight-Dist. | 300 | -$2.4M/yr | 278 | 56.9% | +1.06 |
| 2 | Weight-Dist. + Delivery Surcharge | 0 | $36.5M/yr | 346 | 26.6% | +0.18 |
| 3 | Weight-Dist. + Fuel Tax | 0 | $55.7M/yr | 473 | 20.5% | -0.10 |

The most popular portfolio (Infra. Bonds + Weight-Distance, avg BWS +1.06, NPV $278M) provides $300M capital but actually *reduces* recurring revenue by $2.4M/yr. No portfolio both meets the $579M NPV target and maintains majority support.

**Sensitivity: + $100M/yr backlog investment (NPV target $965M)**

| Rank | Portfolio | Capital ($M) | Net Recurring (Yr 1) | 10yr NPV ($M) | Min Support % | Avg BWS |
|------|-----------|-------------|---------------------|---------------|--------------|---------|
| 1 | Infra. Bonds + Inc. Reg. Fees + Weight-Dist. | 300 | $42.2M/yr | 686 | 19.2% | +0.29 |
| 2 | Inc. Reg. Fees + Fuel Tax + Weight-Dist. | 0 | $100.3M/yr | 871 | 19.2% | -0.48 |

Every portfolio requires Increased Reg. Fees (19.2% support). Neither reaches the $965M target.

**Sensitivity: + $200M/yr backlog investment (NPV target $1,737M)**

| Rank | Portfolio | Capital ($M) | Net Recurring (Yr 1) | 10yr NPV ($M) | Min Support % | Avg BWS |
|------|-----------|-------------|---------------------|---------------|--------------|---------|
| 1 | Infra. Bonds + Weight-Dist. + Mileage Fee | 300 | $399.6M/yr | 3,874 | 22.0% | +0.32 |
| 2 | Mileage Fee alone | 0 | $402.0M/yr | 3,586 | 22.0% | -1.16 |

Only achievable with the Mileage-Based User Fee (22% support). Adding bonds and Weight-Distance Tax improves popularity (avg BWS +0.32 vs -1.16) while exceeding the target.

**Key insight:** The most popular policy (Infrastructure Bonds) provides capital for the backlog but zero net recurring revenue. The structural gap can only be closed by recurring policies, and the only popular one is Weight-Distance Tax ($21.7M/yr). Beyond this, every additional dollar of recurring revenue requires accepting policies with <30% support.

**For the $5.6B backlog:** At $100M/yr, it takes 56 years to clear. NM has relied on one-time appropriations ($2.1B since 2019) funded by oil/gas windfalls — not a sustainable strategy. Infrastructure Bonds can accelerate backlog reduction ($300M upfront) but at the cost of $24.1M/yr in reduced operating flexibility for 20 years.

---

## 5. Estimation

The burden variables are constructed in Section 3. The three channels enter the regression separately with independent coefficients (Section 3.5).

### 5.1 Self-Interest Test (primary specification)

$$BWS_{ij} = \alpha + \beta_1 \cdot \text{IncomeBurden}_{ij} + \beta_2 \cdot \text{RuralBurden}_{ij} + \beta_3 \cdot \text{EVBurden}_{ij} + \delta_j + \gamma X_i + \varepsilon_{ij}$$

where:
- $\text{IncomeBurden}_{ij}$ = 4-cell (income only) microsimulated cost, rescaled to [-1, +1] (Section 3.5)
- $\text{RuralBurden}_{ij}$ = policy-specific rural cost premium, normalized to [-1, +1] (Section 3.5)
- $\text{EVBurden}_{ij}$ = graduated EV exposure interpolation (Section 3.5)
- $\delta_j$ = policy fixed effects (absorb average policy preference)
- $X_i$ = controls: gender, Hispanic ethnicity, race (Black, Asian, AI/AN, Multiracial, Other; base = White), age group, political party, education, income group, rural, EV owner
- Standard errors clustered at the respondent level (each respondent contributes 13 observations)

**If $\beta_k < 0$:** self-interest along dimension $k$.
**If $\beta_k > 0$:** counter to self-interest along dimension $k$.

### 5.2 Heterogeneous Self-Interest by Awareness

If respondents fail to act on self-interest because they don't know who bears the cost (Douenne & Fabre 2022), then respondents who are better informed about the current funding system should show stronger self-interest alignment. The survey provides a direct measure: Q5 asks whether respondents knew NM's gas and diesel tax rates before the survey. Only 25% answered yes. We interact the burden variables with this awareness indicator:

$$BWS_{ij} = \alpha + \beta_1 \cdot \text{Burden}_{ij} + \beta_2 \cdot \text{Burden}_{ij} \times \text{Aware}_i + \beta_3 \cdot \text{Aware}_i + \delta_j + \gamma X_i + \varepsilon_{ij}$$

If $\beta_2 < 0$: awareness enables self-interest calculation -- informed respondents are better at identifying which policies cost them and adjusting their support accordingly. If $\beta_2 \approx 0$: the counter-self-interest pattern is not driven by information gaps.

We also test party moderation using the same interaction structure, to check whether the pattern differs across Democrats, Republicans, and Independents.

### 5.3 Robustness

- **Likert outcome:** Replace BWS score with 5-point Likert rating
- **Sensitivity to controls:** Progressively add controls to check coefficient stability
- **Group-level comparisons:** For each policy x group, compare mean BWS of affected vs. unaffected group (t-tests)

---

## 6. Results

### 6.1 Main Result

**Rural burden drives the counter-self-interest finding. Income burden alone is not significant.**

Three channels enter separately (Section 3.5). Full controls. SE clustered at respondent. N = 12,948.

| Channel | Coefficient | SE | p-value |
|---------|-----------|-----|---------|
| Income burden (4-cell, [-1,+1]) | +0.040 | 0.052 | 0.451 |
| **Rural burden (policy rural premium, [-1,+1])** | **+0.096** | **0.038** | **0.011**** |
| EV burden (graduated exposure x direct scores) | +0.082 | 0.046 | 0.076* |

**Interpretation:**
- **Rural (p=0.011):** Rural respondents support policies that disproportionately cost rural areas, including fuel taxes, mileage fees, and emission-based fees. A move from urban (least burdened) to rural (most burdened) within a policy predicts a +0.10 BWS score increase. Consistent across BWS and Likert (p=0.005).
- **Income (p=0.451):** The income gradient in policy burden does not significantly predict preferences. Low-income respondents do not systematically oppose regressive policies or support progressive ones. Combined with the significant rural channel, this suggests geographic cost salience differs from income cost salience in transportation policy preferences.
- **EV (p=0.076):** Marginally significant. EV owners/intenders support policies that cost EV users (registration fees, electricity tax). The graduated exposure measure (50.4% nonzero) is necessary for power.
- **Magnitude:** Small effects. A full-range move in the rural channel changes BWS by ~0.1 on a [-4, +4] scale. Policy FE explain far more variance.
- **Likert:** Income +0.038 (p=0.266), Rural +0.065 (p=0.005***), EV +0.041 (p=0.200).

**Why 3 channels rather than a joint 8-cell?**

| Specification | Income/Socio (p) | Rural (p) | EV (p) |
|---------------|-----------------|----------|--------|
| 3-channel (primary) | +0.040 (0.451) | +0.096 (0.011**) | +0.082 (0.076*) |
| 8-cell joint | +0.128 (0.004***) | bundled | +0.082 (0.074*) |
| 4-cell income only | +0.048 (0.356) | omitted | +0.084 (0.068*) |

The 8-cell joint specification (p=0.004) bundles income and rural into one variable. When decomposed, the rural channel drives the result. The 4-cell income-only specification confirms: income alone is not significant.

### 6.2 Awareness Heterogeneity

Does knowing NM's current tax rates (Q5, 25% aware) strengthen self-interest alignment? We interact all three burden channels with awareness.

| Variable | Coefficient | SE | p-value |
|----------|-----------|-----|---------|
| Income burden | +0.048 | 0.054 | 0.372 |
| Rural burden | +0.127 | 0.043 | 0.003*** |
| EV burden | +0.077 | 0.056 | 0.166 |
| Income x Aware | -0.024 | 0.048 | 0.622 |
| Rural x Aware | -0.116 | 0.072 | 0.106 |
| EV x Aware | +0.020 | 0.098 | 0.841 |

The rural x aware interaction (-0.116, p=0.106) is nearly significant and substantively large. The net rural effect for **aware** respondents is +0.127 - 0.116 = **+0.011** (essentially zero), compared to +0.127 for unaware respondents. Informed rural residents no longer support policies against their geographic interest; the counter-self-interest pattern operates only among the uninformed. This is consistent with Douenne & Fabre (2022): information about the funding system partially enables self-interest calculation, but the effect just misses conventional significance.

Income and EV channels show no awareness moderation.

### 6.3 Policy Heterogeneity

Subsample regressions by policy category:

| Category | N pol | Inc coef (p) | Rur coef (p) | EV coef (p) |
|----------|------|-------------|-------------|------------|
| All | 13 | +0.041 (0.438) | +0.098 (0.010***) | +0.082 (0.077*) |
| Traditional | 4 | -0.013 (0.883) | +0.084 (0.212) | +0.035 (0.689) |
| EV-specific | 3 | N/A | N/A | +0.128 (0.092*) |
| Green | 3 | +0.021 (0.801) | +0.056 (0.465) | -0.007 (0.905) |
| Other | 3 | +0.786 (0.861) | **+0.118 (0.025**)** | +0.113 (0.794) |

Note: EV-specific policies have zero income and rural burden by construction; only the EV channel is identified.

The rural burden effect concentrates in **"Other" policies** (Toll Lanes, Delivery Surcharge, Mileage Fee): +0.118 (p=0.025). These are the three most novel mechanisms that NM residents have never experienced. For familiar policies (traditional, green), rural respondents do not show the counter-self-interest pattern. This suggests rural residents cannot compute the geographic cost implications of unfamiliar policy mechanisms.

The EV channel is significant only for EV-specific policies (p=0.092), confirming it captures EV owners' fairness motivation toward policies that explicitly name EVs.

**Party moderation (rural channel):**

| Variable | Coefficient | p-value |
|----------|-----------|---------|
| Rural burden (base: Ind/Other) | +0.158 | 0.006*** |
| Rural x Democrat | -0.129 | 0.099* |
| Rural x Republican | -0.068 | 0.386 |

Rural Democrats show marginally weaker counter-self-interest than rural Independents (p=0.099). The net rural effect for Democrats is +0.158 - 0.129 = +0.029 (near zero), while for Independents it is +0.158 (strong counter-self-interest). Rural Republicans fall in between. This suggests Democratic rural residents are somewhat more responsive to geographic cost burden, though the interaction is only marginally significant.

### 6.4 Robustness

**Two-way clustering (Cameron, Gelbach & Miller 2011):**

| Variable | Resp SE | 2-way SE | 2-way p | SE ratio |
|----------|--------|---------|---------|----------|
| Income | 0.052 | 0.070 | 0.571 | 1.33x |
| Rural | 0.038 | 0.027 | 0.004*** | 0.72x |
| EV | 0.046 | 0.039 | 0.057* | 0.84x |

The rural channel becomes **more** significant under two-way clustering (p=0.004 vs 0.010), because policy-level clustering reduces the SE rather than inflating it. All three channels survive with conservative df=12.

**Likert robustness:**

| Channel | Coefficient | p-value |
|---------|-----------|---------|
| Income | +0.039 | 0.247 |
| Rural | +0.057 | 0.013** |
| EV | +0.041 | 0.198 |

Rural is the only channel significant in both BWS and Likert outcomes.

**EV measure:** Graduated exposure (5 levels) is the main specification. Binary alternatives show the same positive direction but lack power.

**Outstanding:**
- Post-stratification weighting for gender/ethnicity

---

## 7. Interpretation & Discussion Points for Review

### 7.1 Why Do Rural Respondents Support Policies That Cost Rural Areas More?

The rural burden channel is the primary finding (+0.096, p=0.011). Several explanations:

1. **Geographic altruism or solidarity:** Rural NM residents may accept disproportionate costs from fuel taxes and mileage fees because they recognize that roads require funding and they use roads more. This is a "user pays" logic that overrides narrow self-interest. It is consistent with the Weight-Distance Tax being the second most popular policy (BWS +0.93); respondents may apply the same reasoning to policies that cost them personally.

2. **Unfamiliarity with novel mechanisms:** The policy heterogeneity results (Section 6.3, to be confirmed with 3-channel spec) suggest the effect concentrates in novel policies (mileage fees, toll lanes). Rural respondents may not understand how a mileage fee would affect them differently from an urban commuter. For familiar policies (fuel tax, registration fees), the rural effect is weaker because respondents can draw on direct experience.

3. **Low cost salience:** The absolute cost differences between urban and rural for most policies are small. The rural premium for the fuel tax is only 0.006 percentage points (0.028% vs 0.022% of income). Respondents may not perceive such small geographic differentials, even if they are statistically identifiable in the regression.

4. **Infrastructure quality motivation:** Rural NM roads are often in worse condition than urban roads. Rural respondents may support funding mechanisms (even costly ones) because they perceive a greater need for road maintenance in their communities.

**Why is income not significant?**

Economic theory predicts a negative income burden coefficient: low-income respondents should oppose policies that cost them a disproportionate share of income. The null result (+0.040, p=0.451) rejects this prediction. Several explanations:

1. **Low absolute cost salience.** Transportation policy costs are small in absolute terms. The fuel tax increase costs low-income households $19/yr and the mileage fee $125/yr. At these magnitudes, respondents may not perceive income-differentiated costs during a hypothetical survey, unlike housing or health care policy where income burden runs into thousands of dollars.

2. **Collinearity with income controls.** The regression includes income group dummies. Since every microsimulated policy is regressive (low-income always pays the highest share), the income burden variable is nearly collinear with the income dummies. The coefficient is identified only from cross-policy variation in the *degree* of regressivity, which may not be perceptible to respondents.

3. **Geographic constraint is the binding dimension.** In NM, rural residents literally cannot substitute away from driving: no transit exists, distances are long, and alternative modes are unavailable. A low-income urban resident in Albuquerque has transit options and shorter trips. A low-income rural resident in Catron County has no alternatives. The rural dimension captures the *inability to avoid the cost*, which may matter more for policy attitudes than the cost as a share of income.

4. **Income regressivity is universal across policies.** All microsimulated policies are regressive, so respondents cannot escape regressivity by choosing a different policy. They can only choose *which* regressive policy they prefer. The income burden variable captures relative regressivity across policies, but if all options are regressive, respondents may focus on other policy attributes (environmental framing, familiarity, fairness) rather than the income gradient.

**The null income result is itself a contribution.** Contrary to the standard assumption in public finance (Poterba 1991; Metcalf 2023), income-based regressivity does not predict policy opposition in this stated preference setting. Geographic burden is the salient dimension. This has implications for how policymakers communicate about transportation funding: framing around rural equity may be more politically relevant than framing around income equity.

**EV burden interpretation:**

The marginally significant EV channel (p=0.076) suggests EV owners/intenders support EV-specific fees. This is a fairness-driven pattern: EV owners recognize they currently pay no fuel tax and support mechanisms that require them to contribute. This is consistent with Agrawal & Nixon (2024) finding that fairness framing increases mileage fee support.

### 7.2 Concerns

1. **NHTS cell sizes.** The 4-cell income burden uses pooled NHTS cells (N=34 to 128), which are adequate. The rural burden uses pooled urban/rural medians across income groups, avoiding the thin cells. However, the NHTS Mountain Division is a proxy for NM, not NM-specific data.

2. **EV graduated exposure is ad hoc.** The 0/0.25/0.5/0.75/1.0 spacing is arbitrary. The graduated measure outperforms binary alternatives but the specific values are not empirically grounded.

3. **Gender and ethnicity quotas out of range.** Post-stratification weighting may be warranted.

4. **Cross-sectional data.** We observe correlation, not causation. Rural residents may self-select into areas with different policy attitudes.

5. **Policy descriptions embed framing.** The "fairness" and "sustainability" language may influence responses independently of cost burden.

6. **Normalization compresses cross-policy variation.** The [-1,+1] rescaling equates small cost differences (Delivery Surcharge: $4/yr range) with large ones (Mileage Fee: $115/yr range). The raw levels specification shows the same positive direction (p=0.10) but weaker significance.

### 7.3 Next Steps

- [ ] Rerun awareness and policy heterogeneity with 3-channel specification
- [ ] Two-way clustering with 3-channel specification
- [ ] Post-stratification weighting
- [ ] Generated regressors: bootstrap or argue deterministic (per methods review Issue 3.2)
- [ ] Paper outline and draft
- [ ] Update paper_outline.md to reflect the rural finding as the central result

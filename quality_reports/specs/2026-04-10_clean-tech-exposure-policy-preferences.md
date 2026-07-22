# Research Specification: Clean Technology Exposure and Transportation Policy Preferences

**Status:** DRAFT — awaiting PI approval
**Date:** 2026-04-10
**PI:** Dr. Yuting Yang, UNM Economics

---

## Research Question

Does prior exposure to clean energy technologies — through personal adoption (EV ownership) or neighborhood-level availability (charging infrastructure, rooftop solar penetration) — shift public support for transportation funding policies?

## Motivation

As states consider alternatives to fuel-tax-based transportation funding, political feasibility depends on public acceptance. A growing literature shows that direct experience with technology shapes policy attitudes (e.g., Gillingham et al. 2021 on solar peer effects; Muehlegger & Rapson 2022 on EV subsidies). However, little is known about whether clean tech exposure affects preferences over *how roads should be funded* — a question with immediate policy relevance as EV adoption accelerates and fuel tax revenues decline.

**Why this matters for NM specifically:** New Mexico's gas tax hasn't been adjusted since 1996. As the vehicle fleet electrifies, the state needs new funding mechanisms. Understanding whether EV owners and solar adopters differ in their policy preferences — and *why* — can help design politically viable reforms.

## Hypotheses

1. **Experience hypothesis:** EV owners/leasers are more supportive of EV-specific policies (EV Registration Fees, EV Electricity Tax) because they understand the fairness argument (EV users should contribute to road maintenance).

2. **Exposure hypothesis:** Respondents in ZIPs with higher charging station density or solar penetration are more supportive of green-framed policies (Green Bonds, Clean Car Tax Credit, Carbon Offset Fuel Tax), even controlling for own EV ownership — suggesting neighborhood-level spillovers.

3. **Asymmetry hypothesis:** Clean tech exposure increases support for *incentive-based* policies (tax credits, bonds) more than *fee-based* policies (registration fees, fuel taxes), because experience with incentives creates favorable associations.

## Data

### Primary: NMDOT Survey (in hand)
- 996 NM residents, BWS + Likert on 13 policies
- Self-reported EV ownership/plans (Q_D_11): 5 categories
- ZIP code for geographic linking
- Demographics, political party, awareness

### External — MUST link:
| Dataset | Variable | Link Key | Access |
|---------|----------|----------|--------|
| AFDC Alt Fuel Station Locator | Charging station count, distance to nearest station, charger types (L2/DCFC), network | ZIP centroid → station lat/lon | Public API |
| LBNL Tracking the Sun | ZIP-level residential solar installation count, capacity, penetration rate | ZIP code | Public download |

### External — SHOULD link (if obtainable):
| Dataset | Variable | Link Key | Access |
|---------|----------|----------|--------|
| NM MVD EV registrations | ZIP-level EV registration count/share | ZIP code | FOIA/data request |
| ACS 5-year (2021) | Tract-level demographics: income, education, commute mode, housing | ZIP → tract crosswalk | Public |

### External — MAY link:
| Dataset | Variable | Link Key | Access |
|---------|----------|----------|--------|
| EIA Form 861 | Utility-level distributed generation, retail electricity rates | Utility territory | Public |
| NEVI funding allocations | Federal charging infrastructure investment by corridor | Geographic | Public |

## Empirical Strategy

### Stage 1: Construct exposure measures

**Self-reported (from survey):**
- `ev_owner`: binary (Q_D_11 = "I already own or lease an EV")
- `ev_intender`: binary (Q_D_11 ∈ {within 5 years, not within 5 years})
- `ev_any_interest`: binary (not "No" and not "unsure")

**Area-level (from external data, linked by ZIP):**
- `station_count_5mi`: # of EV charging stations within 5 miles of ZIP centroid
- `station_count_10mi`: # within 10 miles
- `dcfc_access`: binary, any DC fast charger within 10 miles
- `solar_penetration`: solar installations per 1,000 housing units in ZIP
- `ev_reg_share`: EV registrations as share of total registered vehicles in ZIP (if available)

**Combined index:**
- `clean_tech_index`: standardized composite of station density + solar penetration + EV ownership

### Stage 2: Estimate preference model

**Primary specification — respondent × policy panel OLS:**

Using individual-level BWS scores (already computed: best count − worst count, range −4 to +4), stack into a respondent × policy panel (996 × 13 = 12,948 obs). The regression is:

$$BWS_{ij} = \alpha_j + \gamma \cdot Exposure_i \times EVpolicy_j + \theta \cdot Exposure_i \times GreenPolicy_j + \delta X_i + \varepsilon_{ij}$$

where:
- $\alpha_j$ = policy fixed effects (absorb average policy preference)
- $Exposure_i$ = clean tech exposure (self-reported or area-level)
- $EVpolicy_j$, $GreenPolicy_j$ = indicators for policy category
- $X_i$ = demographics, political party, awareness controls
- Cluster standard errors at respondent level

The parameters of interest are $\gamma$ and $\theta$ — does clean tech exposure differentially boost support for EV-specific and green-framed policies relative to traditional ones?

**Why not conditional logit:** A co-author is working on the BWS choice model paper. This paper uses the *derived scores* as outcomes, avoiding methodological overlap while testing a distinct research question (exposure effects).

**Alternative specifications:**
- Ordered logit on Likert ratings (1-5) as robustness
- Policy-by-policy OLS to show which specific policies drive the category-level result
- Interact exposure with each policy dummy (13 $\gamma_j$'s) for full flexibility
- Quantile regression to check whether exposure shifts the distribution, not just the mean

### Stage 3: Address selection

**Challenge:** EV owners self-select — they're richer, more educated, more environmentally conscious. A naive comparison confounds exposure with pre-existing attitudes.

**Strategy:**
1. **Area-level variation as primary identification:** Use ZIP-level charging station density and solar penetration as *objective* exposure measures. Conditional on ZIP-level demographics (income, education, urbanity from ACS), remaining variation in station density reflects network planning decisions and geographic factors — not individual preferences.

2. **Self-reported as benchmark, area-level as robustness:** Show results first with survey-reported EV ownership (transparent, direct), then demonstrate robustness using area-level measures that are less subject to individual selection.

3. **Control for confounders explicitly:**
   - Income, education, age (standard SES controls)
   - Political party (strongest predictor of environmental attitudes)
   - Awareness questions Q4-Q7 (prior knowledge controls)
   - Road condition rating Q8 (dissatisfaction channel)

4. **Falsification tests:**
   - Clean tech exposure should NOT predict preferences for policies unrelated to clean tech (e.g., Weight-Distance Tax targets heavy trucks, no clean-tech nexus)
   - If exposure affects *all* policies equally, it's likely capturing omitted ideology, not technology-specific experience effects

5. **Sensitivity analysis:**
   - Oster (2019) bounds for coefficient stability
   - Altonji, Elder & Taber (2005) selection-on-observables test

## Policy categories for heterogeneous effects

Group the 13 policies by clean-tech relevance:

| Category | Policies | Expected exposure effect |
|----------|----------|------------------------|
| **EV-specific** | EV Registration Fees, EV Electricity Tax, Clean Car Tax Credit | Strong positive (direct experience) |
| **Green-framed** | Green Bonds, Carbon Offset Fuel Tax, Emission-Based Reg Fees | Moderate positive (environmental framing) |
| **Traditional** | Fuel Tax Increase, Increased Reg Fees, Infrastructure Bonds, Weight-Distance Tax | Weak or null (no clean-tech nexus) |
| **Other** | Express Toll Lanes, Delivery Surcharge, Mileage-Based User Fee | Ambiguous |

## Target Journals (ranked)

1. **JAERE** — environmental economics, clean tech adoption, stated preferences
2. **AEJ: Policy** — policy evaluation, transportation funding design
3. **Energy Policy** — energy/transport policy, survey methods
4. **Transportation Research Part A** — transport policy and behavioral analysis
5. **JEEM** — if environmental framing angle is strong

## Timeline

| Phase | Tasks | Weeks |
|-------|-------|-------|
| Data construction | Link AFDC, LBNL, ACS to survey by ZIP | 2 |
| Estimation | Conditional logit, mixed logit, robustness | 3 |
| Paper draft | Intro, data, strategy, results, conclusion | 3 |
| Internal review | Co-author feedback, revision | 2 |
| Submission | Target JAERE or AEJ:Policy | — |

## Open Questions

1. **CLEAR:** BWS conditional logit with exposure interactions is the core model
2. **CLEAR:** Self-reported + area-level exposure measures both needed
3. **ASSUMED:** ZIP centroid is adequate for distance-to-station calculations (vs. address-level)
4. **ASSUMED:** Conditional logit adequate as starting model; mixed logit for robustness
5. **BLOCKED:** NM MVD EV registration data — is a FOIA request feasible/timely?

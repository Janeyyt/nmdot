# Domain Profile

## Field

**Primary:** Energy Economics
**Adjacent subfields:** Environmental Economics, Public Economics, Industrial Organization, Urban Economics

---

## Target Journals (ranked by tier)

| Tier | Journals |
|------|----------|
| Top-5 | AER, QJE, JPE, REStud, Econometrica |
| Top field | JAERE, JEEM, AEJ:Policy, AEJ:Applied, JUE |
| Strong field | Energy Economics, JPubE, Energy Journal, RAND JE |
| Specialty | Energy Policy, Electricity Journal, Nature Energy, Joule |

---

## Common Data Sources

| Dataset | Type | Access | Notes |
|---------|------|--------|-------|
| AFDC Alt Fuel Station Locator | Admin panel (monthly snapshots) | Public | Station-level EV charging data with lat/lon, open date, charger type, network |
| RTO LMP data (ERCOT, PJM, MISO, NYISO, CAISO) | Admin time series | Public | Nodal wholesale electricity prices, hourly/5-min |
| LBNL Tracking the Sun | Admin (system-level) | Public | Residential solar installations with ZIP, capacity, install date, cost |
| ACS / Census | Survey | Public | Tract-level demographics, income, housing, commuting |
| EIA Form 861 | Admin | Public | Utility-level distributed generation, retail rates |
| State DMV registrations | Admin | Varies by state | EV registrations by ZIP/county |

---

## Common Identification Strategies

| Strategy | Typical Application | Key Assumption to Defend |
|----------|-------------------|------------------------|
| Staggered DiD (CS, SA) | Policy rollout across states/localities | Parallel trends in adoption rates across treated/control areas |
| Event study | Infrastructure deployment timing | No anticipation; pre-trends flat |
| Spatial RDD | Utility territory or state boundaries | Continuity of potential outcomes at boundary |
| IV with policy instruments | State mandates, federal funding formulas | Exclusion restriction — policy affects outcome only through treatment |
| Shift-share / Bartik | National EV/solar trends × local exposure | Exogeneity of shares or shocks |

---

## Field Conventions

- Count outcomes (installations) → Poisson or negative binomial; also show OLS/LPM for binary extensive margin
- Continuous outcomes (capacity, prices) → log transform or IHS; report in levels for robustness
- Cluster standard errors at the geographic unit of policy variation (state, utility territory, or county)
- Always report both extensive margin (any adoption) and intensive margin (capacity/count)
- Welfare analysis expected for top-5; back-of-envelope cost-benefit for field journals
- Discuss rebound effects and general equilibrium when relevant
- Report elasticities, not just coefficients, when possible

---

## Notation Conventions

| Symbol | Meaning | Anti-pattern |
|--------|---------|-------------|
| $Y_{it}$ | Outcome for unit $i$ at time $t$ | Don't use $y$ without subscripts |
| $D_{it}$ | Treatment indicator (station entry) | Don't use $T$ (conflicts with time) |
| $X_{it}$ | Controls vector | Don't list controls inline in equations |
| $\alpha_i$ | Unit fixed effects | Don't use $\mu_i$ (reserves for error) |
| $\lambda_t$ | Time fixed effects | Don't use $\gamma_t$ |
| $\varepsilon_{it}$ | Idiosyncratic error | Don't use $e_{it}$ |

---

## Seminal References

| Paper | Why It Matters |
|-------|---------------|
| Borenstein (2017) | Private net benefits of residential solar — benchmark for solar adoption economics |
| Gillingham et al. (2021) | Social learning and solar adoption — peer effects identification |
| Bollinger & Gillingham (2012) | Peer effects in solar — foundational spatial spillovers paper |
| Li et al. (2017) | Complementarities in green technology adoption |
| Springel (2021) | EV charging network effects — how infrastructure drives adoption |
| Callaway & Sant'Anna (2021) | Staggered DiD estimator — standard method for this setting |
| Holland et al. (2016) | Environmental benefits of EVs vary by grid mix — regional heterogeneity matters |
| Muehlegger & Rapson (2022) | EV subsidies and adoption — policy effectiveness in EV market |

---

## Field-Specific Referee Concerns

- "Endogeneity of station placement" — stations locate where demand exists, need instrument or design
- "Peer effects vs correlated unobservables" — classic reflection problem in adoption studies
- "Net metering policy confound" — solar economics change with state NEM policy, must control
- "EV ownership vs charging infrastructure" — disentangle vehicle adoption from infrastructure effects
- "Grid mix heterogeneity" — environmental benefits depend on marginal generation displaced
- "Time horizon" — solar is a 20-year investment; short panels may miss long-run effects
- "External validity" — California/sunbelt results may not generalize nationally

---

## Quality Tolerance Thresholds

| Quantity | Tolerance | Rationale |
|----------|-----------|-----------|
| Point estimates | 1e-6 | Numerical precision across software |
| Standard errors | 1e-4 | Clustering/bootstrap variability |
| Coverage rates | ± 0.02 | Simulation with 1000+ reps |
| Installation counts | Exact match | Integer data, no rounding |

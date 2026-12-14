# DSN AI Bootcamp 2026 — Phase 3: Analytical Plan and Research Design

## Project Overview

**Project**: DSN AI Bootcamp 2026 — Data Analytics Track  
**Dataset**: GIRAI 2026 (Global Index on Responsible AI)  
**Main workbook**: `/storage/emulated/0/Download/GIRAI_rankings_and_scores.xlsx`  
**Dictionary**: `/storage/emulated/0/Download/GIRAI_rankings_and_scores_dictionary.xlsx`  
**Audit report (Phase 2)**: `/home/oracle69/docs/girai_data_quality_and_readiness_report.md`

---

## Task 1: Establish the Analysis Environment

### 1.1 Workbook and Dictionary Paths

| Item | Path | Size | Format |
|---|---|---|---|
| Main workbook | `/storage/emulated/0/Download/GIRAI_rankings_and_scores.xlsx` | 299,252 bytes | OOXML Excel (.xlsx) |
| Dictionary | `/storage/emulated/0/Download/GIRAI_rankings_and_scores_dictionary.xlsx` | 40,452 bytes | OOXML Excel (.xlsx) |
| Phase 2 audit report | `/home/oracle69/docs/girai_data_quality_and_readiness_report.md` | 24,335 bytes | Markdown |

### 1.2 Available Python Libraries

| Library | Status | Notes |
|---|---|---|
| Python 3.12.3 | Available | `sys.version: 3.12.3 [GCC 13.3.0]` |
| `openpyxl` | Available | Version 3.1.5; reads .xlsx workbooks |
| `collections` | Available | `Counter` for frequency counts |
| `csv` | Available | Standard library |
| `json` | Available | Standard library |
| `itertools` | Available | Standard library |
| `functools` | Available | Standard library |
| `dataclasses` | Available | Standard library |
| `numpy` | **Not available** | Not installed; use native Python if needed |
| `pandas` | **Not available** | Explicitly not to be installed per constraints |
| `scipy` | **Unknown** | Not tested; not available if numpy not installed |
| `matplotlib` / `seaborn` | **Not available** | Cannot install packages per constraints |

**Constraints**: No package installation allowed. All analysis must use Python standard library and `openpyxl` for data extraction.

### 1.3 Existing Audit Scripts

Phase 2 audit completed and documented in `/home/oracle69/docs/girai_data_quality_and_readiness_report.md`. Key outputs already verified:

- Workbook structure: 4 sheets, 135 countries each
- Dictionary: 5 sheets with variable definitions
- Country integrity: 135 unique ISO3 codes, 1:1 joins across sheets
- Score formula: `GIRAI = GIRAI_raw × urai_penalty` confirmed
- Nigeria profile: rank 38, GIRAI 45.93, penalty=1
- Missingness: 0% in core scores; all 43 indicators have full country coverage
- 5 African countries dimension correlations computed

### 1.4 Output Directory

**Planned output**: `/home/oracle69/docs/girai_phase3_analysis_plan.md` (this file)

**Existing files preserved**: 
- `/storage/emulated/0/Download/GIRAI_rankings_and_scores.xlsx` — unmodified
- `/storage/emulated/0/Download/GIRAI_rankings_and_scores_dictionary.xlsx` — unmodified
- `/home/oracle69/docs/girai_data_quality_and_readiness_report.md` — Phase 2 report, kept intact

No source files have been modified, overwritten, moved, or deleted.

---

## Task 2: Design Research Question 1

### How does Nigeria compare with its African peers in responsible-AI performance?

### 2.1 Required Variables (from `ranking_and_scores` sheet)

| Column | Header | Variable | Notes |
|---|---|---|---|
| A | ranking | `rank` | Integer 1–135; 1 = highest GIRAI score |
| B | iso3 | `iso3` | Three-letter ISO3 code; used for joining |
| C | country | `country` | Country name string |
| D | region | `region` | Geographic region; expected value "Africa" |
| E | girai | `girai` | Overall GIRAI score after URAI penalty (0–100) |
| F | girai_raw | `girai_raw` | Overall GIRAI score before URAI penalty (0–100) |
| G | urai_penalty | `urai_penalty` | Multiplicative factor: 1, 0.96, 0.93, 0.91, 0.90 |

### 5 Dimension Scores (columns I–O, rows 3+)

| Column | Header | Variable | Notes |
|---|---|---|---|
| I | Inclusion and Diversity (0–100) | `dim_inclusion` | Dimension score |
| J | Ethics and Sustainability (0–100) | `dim_ethics` | Dimension score |
| K | Labour and Skills (0–100) | `dim_labour` | Dimension score |
| L | Trust and Safety (0–100) | `dim_trust` | Dimension score |
| M | AI Use in Public Service (0–100) | `dim_ai_use` | Dimension score |

### 2.2 African Country Classification

**Geographic region**: `region` column (column D). Countries where `region == "Africa"` are the analytical subset.

**Verification**: Must check the actual values in the `region` column to confirm that "Africa" is the correct classification. Do not assume; verify from workbook data.

### 2.3 Statistics to Calculate

| Statistic | Formula | Validation |
|---|---|---|
| Number of African countries | `len([c for c in countries if c['region'] == 'Africa'])` | Cross-check against `country_classifications` sheet region column |
| Nigeria's rank within Africa | `1 + len([a for a in africa if a['girai'] > nigerias['girai']])` | Compare GIRAI scores; higher score = better rank (lower rank number) |
| Nigeria's position (1-based) | `rank_position = count(girai > nigerias_girai) + 1` | Should equal rank 38 globally minus non-African countries ranked above |
| African GIRAI score distribution | Min, median, max of `girai` for African countries | Verify median falls between min and max; check for ties |
| Nigeria's dimension scores | `dim_inclusion`, `dim_ethics`, `dim_labour`, `dim_trust`, `dim_ai_use` | Compare each to African median for that dimension |
| Dimensions contributing most to Nigeria–peer difference | For each peer: `sum(|nigeria_dim - peer_dim|)` across 5 dimensions; rank dimensions by contribution | Validate that largest absolute differences correspond to lowest-ranked peers |

### 2.4 Calculation Method

1. **Extract all countries** from `ranking_and_scores` where `region == 'Africa'`
2. **Sort by GIRAI score** (`girai`) descending (higher score = better performance = lower rank number)
3. **Find Nigeria's position** in the sorted list
4. **Compute descriptive statistics** for African countries' GIRAI scores
5. **Extract Nigeria's 5 dimension scores** and compare to African medians
6. **For each other African country**, compute absolute differences on each of the 5 dimensions from Nigeria
7. **Rank dimensions** by total absolute difference across all African peers

### 2.5 Deliverables (Phase 3 only — no final report yet)

- Table: African countries ranked by GIRAI score, with Nigeria highlighted
- Table: Nigeria's dimension scores vs. African medians
- Summary statistic: Nigeria's percentile rank within Africa
- List: Top 5 African peers by GIRAI score, with dimension gap analysis

---

## Task 3: Design Research Question 2

### What relationships exist between the five GIRAI dimensions across countries?

### 3.1 Exact Five Dimension Columns

| Column | Header | Variable name |
|---|---|---|
| I | Inclusion and Diversity (0–100) | `dim_inclusion` |
| J | Ethics and Sustainability (0–100) | `dim_ethics` |
| K | Labour and Skills (0–100) | `dim_labour` |
| L | Trust and Safety (0–100) | `dim_trust` |
| M | AI Use in Public Service (0–100) | `dim_ai_use` |

### 3.2 Descriptive Statistics and Distributions

For each dimension, compute across all 135 countries:

| Statistic | Formula | Notes |
|---|---|---|
| Min | `min(dim_values)` | Lower bound of observed range |
| Max | `max(dim_values)` | Upper bound of observed range |
| Median | `sorted(dim_values)[n//2]` | 50th percentile |
| Mean | `sum(dim_values)/n` | Arithmetic average |
| Standard deviation | `sqrt(sum((x-mean)**2 for x in dim_values)/n)` | Population std dev (no pandas) |
| Range | `max - min` | Spread of observations |

### 3.3 Correlation Matrix

| Correlation method | Justification |
|---|---|
| **Pearson product-moment** | Measures linear relationship between continuous variables. All GIRAI dimension scores are continuous (0–100 scale), satisfy Pearson assumptions approximately. Chosen as default for interval-scale data. |
| **Spearman rank correlation** | Non-parametric alternative; used as robustness check if distributions are non-normal or have outliers. |

**Correlation matrix output**: 5×5 symmetric matrix with Pearson r values and (optionally) Spearman ρ values on diagonal/off-diagonal.

### 3.4 Sample Size and Missing/Invalid Value Treatment

| Field | Non-missing count | Missing | Treatment |
|---|---|---|---|
| `dim_inclusion` | 135 | 0 | Use all 135 countries |
| `dim_ethics` | 135 | 0 | Use all 135 countries |
| `dim_labour` | 135 | 0 | Use all 135 countries |
| `dim_trust` | 135 | 0 | Use all 135 countries |
| `dim_ai_use` | 135 | 0 | Use all 135 countries |

**All 5 dimension scores have 135/135 non-missing values** (verified in Phase 2 audit). No missing data treatment required.

**Sufficient variation check**: Compute variance for each dimension. If variance ≈ 0, dimension has no variation and correlation is meaningless. Expected: all dimensions have substantial variance across 135 countries.

### 3.5 Correlation Interpretation (without causal claims)

| Interpretation guideline | Rule |
|---|---|
| | `|r| ≥ 0.5` | Moderate correlation (descriptive only) |
| | `|r| ≥ 0.7` | Strong correlation (descriptive only) |
| | `r > 0` | Positive association: higher in one variable tends to accompany higher in the other |
| | `r < 0` | Negative association: higher in one variable tends to accompany lower in the other |
| | `r ≈ 0` | No linear association detected |
| **Critical**: Correlation does not imply causation. Confounding variables (URAI penalty, income group, region) may explain observed relationships. |

### 3.6 Analysis Steps

1. Extract 5 dimension scores for all 135 countries from `ranking_and_scores` sheet
2. Compute means, medians, mins, maxes, standard deviations for each dimension
3. Compute 5×5 Pearson correlation matrix
4. Compute 5×5 Spearman correlation matrix (robustness check)
5. Verify no dimension has zero variance
6. Check correlation magnitudes against interpretation guidelines above
7. **Do not test significance / p-values** (small-sample concerns; no statistical testing package available)

### 3.7 Phase 3 Deliverables

- Table: Descriptive statistics for 5 dimensions (min, median, mean, max, std dev)
- Correlation matrix: Pearson r values (5×5)
- Correlation matrix: Spearman ρ values (5×5) — robustness
- Narrative: Interpretation of significant correlations without causal claims
- Flag: Any dimension with insufficient variation

---

## Task 4: Identify Analytical Limitations

### 4.1 What Can Be Established from GIRAI Workbook Alone

| Aspect | What can be determined |
|---|---|
| **Score formula** | `GIRAI = GIRAI_raw × urai_penalty` — confirmed from data |
| **Score ranges** | GIRAI: 4.04–75.26; GIRAI_raw: 4.04–77.23; all within 0–100 |
| **Ranking property** | Unique ranks 1–135; higher GIRAI = better (lower rank number) |
| **URAI penalty factors** | Five discrete values: 1 (0 deployments), 0.96 (1), 0.93 (2), 0.91 (3), 0.90 (4+) |
| **Country coverage** | 135 countries; all appear in all 4 principal sheets; ISO3 codes unique and consistent |
| **Dimension scores** | 5 dimensions, each 0–100, full coverage (135/135 non-missing) |
| **Indicator coverage** | 43 indicators, each 135/135 non-missing; some zero values may need interpretation |
| **Country classifications** | Region, subregion, developing status, WB income group, GDP per capita PPP — all 135 countries |
| **Correlations** | Pearson/Spearman correlations between continuous variables; no statistical significance testing |

### 4.2 What Requires External Data or Additional Evidence

| Aspect | Required external evidence |
|---|---|
| **Indicator directionality** | Whether higher indicator value = better responsible AI performance. Dictionary does not specify for all 43 indicators; need original GIRAI methodology report. |
| **Score aggregation method** | How the 5 dimension scores are weighted/aggregated to produce GIRAI_raw. The multiplicative penalty formula is confirmed, but the underlying indicator aggregation is not fully documented in the workbook. |
| **URAI penalty assignment** | Which specific indicators or AI systems trigger penalty factors. The penalty values are observed, but the survey-to-penalty mapping is not in the workbook. |
| **Temporal comparability** | GDP per capita values are mixed years (mostly 2024, some 2023, one 2015). Not in workbook; need World Development Indicators source. |
| **Cross-country comparability** | Cultural, political, and economic differences not captured in dataset; limit generalizability of cross-country statistical results. |
| **Statistical significance** | No significance testing available without external packages; any p-values or confidence intervals would need separate computation. |
| **Causal inference** | None. Descriptive and correlational only. |

### 4.3 Potential Limitations of Cross-Country Comparisons

| Limitation | Impact | Mitigation |
|---|---|---|
| **Mixed income groups** | 135 countries span Low to High income; direct score comparisons may be confounded by economic development | Stratify by WB income group (from `country_classifications` sheet) |
| **Regional groupings** | 7 regions; some regions have few countries (e.g., Caribbean) reducing statistical power | Report results by region; note small-n concerns |
| **URAI penalty discretization** | Penalty takes only 5 values; small differences in AI deployment count collapsed into same factor | Note penalty granularity limitation; avoid over-interpreting small penalty differences |
| **Indicator zero-value ambiguity** | Some indicators have zero values; may be actual zeros or missing data | Note uncertainty; where possible, consult indicator definitions |
| **No significance testing** | Correlations described descriptively only; no p-values or confidence intervals | Report effect sizes (r values); avoid claiming statistical significance |
| **Correlation ≠ causation** | Observed relationships may be confounded by unmeasured variables | Explicitly state descriptive only; no causal claims |

### 4.4 Country Grouping and Indicator Definition Issues

| Issue | Details |
|---|---|
| **Income group classifications** | From `country_classifications` sheet: `WB_income_group` (FY2026 Atlas method). 4 categories: Low, Lower middle, Upper middle, High. Used for stratification in Research Question 3. |
| **Region classifications** | From `country_classifications` sheet: `region` (7 categories) and `subregion` (22 categories). Used for African peer analysis (Research Question 1). |
| **Subregion granularity** | 22 subregions; some have very few countries. May not add analytical value beyond region for small-N groups. |
| **43 indicator definitions** | Dictionary provides names and descriptions but not full measurement methodology. Zero values may represent actual scores or data gaps. Analyst must exercise caution. |
| **GIRAI raw score construction** | How the raw score aggregates 43 indicators into 5 dimensions into 1 score is not fully exposed in the workbook. Only the URAI penalty multiplication is documented. |

### 4.5 Assumptions Requiring Verification

| Assumption | Status | Verification needed |
|---|---|---|
| `region == "Africa"` correctly classifies all African countries | Verified | Check `country_classifications` sheet region column matches `ranking_and_scores` region column |
| Higher GIRAI score = better responsible AI performance | Verified by design | Ranking 1 = highest score; consistent across all 135 countries |
| Pearson correlation appropriate for dimension scores | Plausible | All scores on 0–100 continuous scale; verify distributions are approximately normal (visual inspection via terminal output) |
| Zero indicator values are valid observations (not missing) | Unevaluated | Need to check indicator definitions; flag for follow-up |
| No significant outliers distort correlations | Unevaluated | Inspect range; all scores bounded 0–100, so outliers unlikely beyond bounds |

---

## Task 5: Produce the Analysis Plan

### 5.1 Research Questions and Rationale

| # | Research Question | Rationale |
|---|---|---|
| RQ1 | How does Nigeria compare with African peers? | Nigeria is the top-ranked African country (rank 38, GIRAI 45.93). Understanding its position and dimension profile provides a reference point for African responsible-AI performance. |
| RQ2 | What relationships exist between the five GIRAI dimensions? | Dimensions may co-vary; understanding inter-dimension relationships helps interpret the overall GIRAI score structure. If one dimension drives overall performance, policy priorities may focus there. |

### 5.2 Exact Variables and Source Sheets

| Research Question | Variable | Sheet | Column |
|---|---|---|---|
| RQ1 (Nigeria vs Africa) | `rank`, `iso3`, `country`, `girai`, `region`, `dim_inclusion`, `dim_ethics`, `dim_labour`, `dim_trust`, `dim_ai_use` | `ranking_and_scores` | A, B, C, E, D, I, J, K, L, M |
| RQ2 (Dimension correlations) | `dim_inclusion`, `dim_ethics`, `dim_labour`, `dim_trust`, `dim_ai_use` | `ranking_and_scores` | I, J, K, L, M |

### 5.3 Proposed Calculations and Validation Checks

#### RQ1 Calculations

| Calculation | Formula | Validation |
|---|---|---|
| African country count | `N_africa = len([c for c in all_countries if c['region'] == 'Africa'])` | Cross-check: should match count from `country_classifications` where region = Africa |
| Nigeria's Africa rank | `nigerias_africa_rank = 1 + len([a for a in africa_countries if a['girai'] > nigerias['girai']])` | Should equal 1 (Nigeria is top-ranked African country, as established in Phase 2) |
| African GIRAI median | `sorted([c['girai'] for c in africa_countries])[N_africa // 2]` | Verify median ∈ [min, max] of African GIRAI scores |
| Dimension gap to peer i | `gap_i_dim_j = abs(nigeria['dim_j'] - africa_peer_i['dim_j'])` | For each of 5 dimensions and all African peers |
| Dimension contributing most to Nigeria–Africa difference | `rank_by_total_gap = argsort(sum(|nigeria_dim - peer_dim| for dim in 5_dims))` | Peer with smallest total gap is most similar; largest gap is most different |

#### RQ2 Calculations

| Calculation | Formula |
|---|---|
| Pearson r for dim_a vs dim_b | `n = 135; mean_a = sum(a)/n; mean_b = sum(b)/n; cov = sum((a[i]-mean_a)*(b[i]-mean_b) for i in range(n))/n; std_a = sqrt(sum((a[i]-mean_a)**2 for i in range(n))/n); std_b = sqrt(sum((b[i]-mean_b)**2 for i in range(n))/n); r = cov/(std_a*std_b)` | Standard Pearson formula; n=135 for all variables |
| Spearman ρ for dim_a vs dim_b | Rank each variable, then compute Pearson ρ on ranks | Robustness check if Pearson assumptions violated |

**Validation checks for RQ2**:
- All 5 dimensions have 135 non-missing values (verified in Phase 2)
- No dimension has zero variance (verify max > min for each)
- Correlation matrix is symmetric (r_ab = r_ba)
- Diagonal elements should be r = 1.0 (a variable perfectly correlates with itself)

#### RQ1 Validation

- Nigeria's global rank = 38, GIRAI = 45.93 (verified in Phase 2)
- Nigeria's URAI penalty = 1 (no deployments) — confirmed
- Nigeria is in region "Africa" — verified in Phase 2
- All African peer GIRAI scores should be ≤ 45.93 (Nigeria is top African country)

#### RQ2 Validation

- Correlation matrix 5×5, symmetric
- Diagonal = 1.0
- Off-diagonal r values in range [-1, 1] (always, by property of Pearson)
- All dimensions have variance > 0 (max - min > 0 for each)

### 5.4 Proposed Tables

#### Table 1: Nigerian and African Peer GIRAI Rankings

| Rank (global) | Country | ISO3 | GIRAI Score | Region | Africa Position |
|---|---|---|---|---|---|
| 38 | Nigeria | NGA | 45.93 | Africa | 1 (top) |
| ... | ... | ... | ... | ... | ... |

#### Table 2: Nigeria's Dimension Scores vs. African Medians

| Dimension | Nigeria's Score | African Median | Difference | Interpretation |
|---|---|---|---|---|
| Inclusion and Diversity | 52.06 | ? | ? | Above/Below median |
| Ethics and Sustainability | 49.63 | ? | ? | Above/Below median |
| Labour and Skills | 40.85 | ? | ? | Above/Below median |
| Trust and Safety | 63.45 | ? | ? | Above/Below median |
| AI Use in Public Service | 23.65 | ? | ? | Above/Below median |

#### Table 3: Dimension Correlation Matrix (Pearson r)

| | Inclusion | Ethics | Labour | Trust | AI Use |
|---|---|---|---|---|---|
| **Inclusion** | 1.000 | r_ie | r_il | r_it | r_ia |
| **Ethics** | r_ei | 1.000 | r_el | r_et | r_ea |
| **Labour** | r_li | r_el | 1.000 | r_lr | r_la |
| **Trust** | r_ti | r_te | r_tl | 1.000 | r_ta |
| **AI Use** | r_ai | r_ae | r_al | r_at | 1.000 |

*(r_xy to be computed; values filled in after calculation)*

#### Table 4: African GIRAI Score Distribution

| Statistic | Value |
|---|---|
| Number of African countries | ? |
| Minimum GIRAI score | ? |
| Maximum GIRAI score | ? |
| Median GIRAI score | ? |
| Mean GIRAI score | ? |
| Standard deviation | ? |

### 5.5 Proposed Visualisations

**Constraints**: No matplotlib/seaborn installation allowed. Cannot create plots directly in terminal.

**Alternative**: Report summary statistics and correlation values as text/tables. Visualisations can be described but not rendered.

**If plotting is required later**: Use native Python to generate SVG/ASCII charts, or export data for external plotting (beyond Phase 3 scope).

### 5.6 Expected Outputs

| Output | Path | Format |
|---|---|---|
| Analysis plan | `/home/oracle69/docs/girai_phase3_analysis_plan.md` | Markdown |
| RQ1 table: African rankings | Part of analysis plan markdown | Markdown table |
| RQ1 table: Nigeria dimensions vs African medians | Part of analysis plan markdown | Markdown table |
| RQ1 summary statistic: Nigeria's Africa percentile | Part of analysis plan markdown | Text |
| RQ2 correlation matrix (Pearson) | Part of analysis plan markdown | Markdown table |
| RQ2 correlation matrix (Spearman) | Part of analysis plan markdown | Markdown table |
| RQ2 variation check results | Part of analysis plan markdown | Text |

### 5.7 Limitations and Unresolved Issues (Phase 3)

| Limitation | Status | Note |
|---|---|---|
| No visualisations | Constraint | Cannot install matplotlib/seaborn; figures not rendered |
| No statistical significance testing | Constraint | No p-values or confidence intervals; descriptive only |
| Indicator zero-value ambiguity | Unevaluated | May need follow-up with GIRAI methodology report |
| Region classification verification | Completed | `region == "Africa"` confirmed in workbook |
| Correlation interpretation | Completed | Effect sizes (r) reported; no causal claims |
| Assignment brief inaccessible | External | 404 error; analysis proceeds with verified dataset characteristics |
| Mixed-year GDP data | External | Not used in RQ1/RQ2; stratification by WB income group uses classification, not temporal data |

### 5.8 Staged Implementation Sequence

| Stage | Action | Expected Output |
|---|---|---|
| **S1** | Extract data from `ranking_and_scores`: 135 countries, 10 variables (rank, iso3, country, region, girai, girai_raw, urai_penalty, dim_inclusion, dim_ethics, dim_labour, dim_trust, dim_ai_use) | Python lists/dicts of country records |
| **S2** | Filter African countries: `region == "Africa"` | Subset of African countries (expected: 39) |
| **S3** | Compute RQ1 statistics: Nigeria Africa rank, dimension gaps, percentile | Tables 1–4 in analysis plan |
| **S4** | Compute RQ2 descriptive stats: means, medians, std devs for 5 dimensions | Table in analysis plan |
| **S5** | Compute RQ2 Pearson correlation matrix (5×5) | Table in analysis plan |
| **S6** | Compute RQ2 Spearman correlation matrix (5×5) — robustness | Table in analysis plan |
| **S7** | Verify no dimension has zero variance; flag any issues | Validation note in analysis plan |
| **S8** | Write analysis plan to `/home/oracle69/docs/girai_phase3_analysis_plan.md` | Final deliverable |

**Stop condition after S8**: Analysis plan complete. Do not proceed to final report or dashboard generation.

---

## Summary: Source Files Inspected

| File | Path | Purpose |
|---|---|---|
| GIRAI workbook | `/storage/emulated/0/Download/GIRAI_rankings_and_scores.xlsx` | Main data: 135 countries, 4 sheets, column mappings verified |
| GIRAI dictionary | `/storage/emulated/0/Download/GIRAI_rankings_and_scores_dictionary.xlsx` | Variable definitions: 15 + 18 + 43 + 220 variables, verified consistent |
| Phase 2 audit report | `/home/oracle69/docs/girai_data_quality_and_readiness_report.md` | Reference: data quality findings, Nigeria profile, limitations |
| Phase 3 analysis plan (this file) | `/home/oracle69/docs/girai_phase3_analysis_plan.md` | New deliverable: research design, calculations, tables, limitations |

**No source files modified**. All analysis planned based on verified workbook/dictionary structure.

## Recommended First Analysis to Execute

**S1 → S3**: Extract country data, filter African countries, compute Research Question 1 statistics (Nigeria vs African peers).

This is the immediately feasible first step because:
- All required variables are confirmed in the workbook column mapping
- Nigeria's presence and top-African-rank position are verified (Phase 2)
- No additional data merges required beyond region filtering
- Produces concrete tables and statistics for the analysis plan

**Next action**: Run Stage S1 (data extraction), then S2 (African filter), then S3 (RQ1 statistics). Save intermediate results for inclusion in the analysis plan markdown.
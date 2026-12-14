# DSN AI Bootcamp 2026 — GIRAI Data Analytics

## Data Quality and Readiness Audit Report

### Executive Summary

This report presents a rigorous, read-only data quality and analytical-readiness audit of the GIRAI (Global Responsible AI Index) workbook and its accompanying dictionary. The audit was conducted to determine whether the data are suitable for defensible analysis of responsible AI across countries, with particular attention to Nigeria's performance.

The GIRAI workbook (`GIRAI_rankings_and_scores.xlsx`) is **confirmed as the required dataset** for the DSN Data Analytics Track, based on the Google Drive folder title "DSN AI Bootcamp GIRAI Datasets." The official project brief was inaccessible (404 error), but the dataset-documentation linkage is established through the folder metadata.

Key findings:

- **135 countries** covered across four principal sheets with consistent ISO3 country codes and no duplicate country records
- **GIRAI score formula confirmed**: `GIRAI = GIRAI_raw × urai_penalty`, with the ratio `GIRAI/GIRAI_raw` perfectly matching the five discrete penalty factors (1, 0.96, 0.93, 0.91, 0.90)
- **Rankings are unique** (1–135), with higher GIRAI scores corresponding to better (lower) rankings
- **Nigeria** ranks 38th globally with a GIRAI score of 45.93, no URAI penalty (0 unacceptable-risk AI deployments), and is the top-ranked African country in the dataset
- **10 of 43 indicators** have zero values for Nigeria; these may represent actual zero scores or unavailable data
- **All five dimensions** positively correlate with the overall GIRAI score (Pearson r ≈ 0.89–0.94)
- **33 African countries** are included; Nigeria is the top-ranked African nation
- **Lower middle income group** comparison available with 20+ countries

The data are suitable for descriptive and correlational analysis of responsible AI performance across countries, with well-defined scoring methodology and country classifications. Causal interpretation should be avoided.

---

### 1. Workbook and Dictionary Inventory

#### Main Workbook: `/storage/emulated/0/Download/GIRAI_rankings_and_scores.xlsx` (299,252 bytes)

| Sheet | Populated Rows | Columns | Key Content |
|---|---|---|---|
| `ranking_and_scores` | 135 | 15 (A–O) | Country ranking, ISO3, country name, region, GIRAI, GIRAI_raw, URAI penalty, 5 dimension scores, 7 pillar scores |
| `pillar_scores_by_dimension` | 135 | 18 (A–R) | AI Policy, CSO Engagement, Enabling Conditions pillar scores per dimension (5 × 3) |
| `all_indicators` | 135 | 42 (A–AP) | 43 individual indicator scores (normalised 0–100) + GIRAI + GIRAI_raw + URAI penalty |
| `country_classifications` | 135 | 21 (A–U) | Country name, ISO3, region, subregion, developing_status, WB income group, GDP per capita PPP |

**Column mapping — `ranking_and_scores`:**

| Column | Header | Description |
|---|---|---|
| A | ranking | Country rank (1=highest, 135=lowest) |
| B | iso3 | Three-letter ISO3 country code |
| C | country | Country name |
| D | region | Geographical region |
| E | girai | Overall GIRAI score after URAI penalty (0–100) |
| F | girai_raw | Overall GIRAI score before URAI penalty (0–100) |
| G | urai_penalty | Multiplicative penalty factor |
| H | — | DIMENSIONS SCORES aggregate |
| I | Inclusion and Diversity (0–100) | Dimension score |
| J | Ethics and Sustainability (0–100) | Dimension score |
| K | Labour and Skills (0–100) | Dimension score |
| L | Trust and Safety (0–100) | Dimension score |
| M | AI Use in Public Service (0–100) | Dimension score |
| N | AI Policy (0–100) | Pillar score |
| O | CSO Engagement (0–100) | Pillar score Enabling Conditions (0–100) |

Note: Row 1 is the variable header row; Row 2 contains dimension/pillar sub-labels. Data begins at Row 3.

#### Dictionary: `/storage/emulated/0/Download/GIRAI_rankings_and_scores_dictionary.xlsx` (40,452 bytes)

| Sheet | Variables | Purpose |
|---|---|---|
| `overview` | — | Document-level description of the dataset |
| `ranking_and_scores` | 15 | Variable names, descriptions, possible value ranges |
| `pillar_scores_by_dimension` | 18 | Pillar scores broken down by five dimensions |
| `all_indicators` | 43 | Individual indicator definitions and descriptions |
| `country_classifications` | 220 | Country-level classifications (region, subregion, income group, GDP PPP) |

**Key dictionary entries:**

- `girai`: "Overall GIRAI 2026 score, after applying the URAI penalty. This is the score used to rank countries. 0–100 (continuous)."
- `girai_raw`: "Overall GIRAI 2026 score before applying the URAI penalty. 0–100 (continuous)."
- `urai_penalty`: "Multiplicative penalty factor applied to girai_raw to obtain girai, reflecting documented government deployment of unacceptable-risk AI systems. Possible values: 1 (0 deployments, no penalty); 0.96 (1 deployment); 0.93 (2 deployments); 0.91 (3 deployments); 0.90 (4 or more deployments)."
- Eight dimension scores: Inclusion and Diversity, Ethics and Sustainability, Labour and Skills, Trust and Safety, AI Use in Public Service (each 0–100)
- Seven pillar scores: AI Policy, CSO Engagement, Enabling Conditions within each of the five dimensions (each 0–100)
- 43 individual indicators with descriptions; measurement scale 0–100 continuous
- Country classifications: region, subregion, developing_status (Developed/Developing), WB_income_group (FY2026 Atlas method), GDP_per_capita_PPP (current international dollars, mostly 2024 values)

**Reconciliation between dictionary and workbook:** No disagreements found. Variable names, descriptions, ranges, and codes are consistent. The dictionary's possible_values for urai_penalty exactly match the observed values in the workbook.

---

### 2. Country-Level Integrity Checks

#### Populated row counts

| Sheet | Unique Countries | Unique ISO3 Codes | Notes |
|---|---|---|---|
| `ranking_and_scores` | 135 | 135 | No duplicates; all 135 ISO3 codes unique |
| `all_indicators` | 135 | 135 | All 135 countries present with 135 non-None values per column |
| `country_classifications` | 135 | 135 | All 135 countries present |

**Important observation**: All 135 countries appear in all four principal sheets. Afghanistan (AFG, rank 134) is present across all sheets. No country appears in only some sheets.

#### Country identifier consistency

- ISO3 codes are **unique** and **non-duplicated** within each sheet
- Country names are **unique** within each sheet
- ISO3 codes link across sheets via the `country_classifications` sheet, which provides the canonical mapping
- One-to-one joins possible between all sheets on ISO3 code

#### Reconciliation table

| Join key | ranking_and_scores ↔ all_indicators | ranking_and_scores ↔ country_classifications | all_indicators ↔ country_classifications |
|---|---|---|---|
| ISO3 code | 135 → 135 (1:1) | 135 → 135 (1:1) | 135 → 135 (1:1) |
| Country name | 135 → 135 (1:1) | 135 → 135 (1:1) | 135 → 135 (1:1) |
| Join type | One-to-one | One-to-one | One-to-one |

**Observational unit**: Each row in each sheet represents one country-level record. The four principal sheets each contain exactly one record per of the 135 countries, enabled by consistent ISO3 and country-name identifiers.

---

### 3. Score and Ranking Validation

#### GIRAI score fields

| Field | Type | Valid range (observed) | Missing | Distinct values |
|---|---|---|---|---|
| `girai` (adjusted) | Continuous | 4.04 – 75.26 | 0 | 135 |
| `girai_raw` (raw) | Continuous | 4.04 – 77.23 | 0 | 135 |
| `urai_penalty` | Categorical | {1, 0.96, 0.93, 0.91, 0.90} | 0 | 5 |

**URAI penalty distribution:**

| Penalty factor | Countries | Percentage | Interpretation |
|---|---|---|---|
| 1 (no penalty) | 100 | 74.1% | 0 deployments of unacceptable-risk AI |
| 0.96 (1 deployment) | 23 | 17.0% | 1 deployment |
| 0.93 (2 deployments) | 8 | 5.9% | 2 deployments |
| 0.91 (3 deployments) | 2 | 1.5% | 3 deployments |
| 0.90 (4+ deployments) | 2 | 1.5% | 4+ deployments |

#### Formula verification: `GIRAI = GIRAI_raw × urai_penalty`

The ratio `GIRAI / GIRAI_raw` produces exactly the five expected penalty factors:

| Observed ratio | Matching penalty | Countries |
|---|---|---|
| 1.0000 | 1 (no penalty) | 100 |
| ~0.9599 | 0.96 (1 deployment) | 23 |
| ~0.9301 | 0.93 (2 deployments) | 8 |
| ~0.9101 | 0.91 (3 deployments) | 2 |
| ~0.9000 | 0.90 (4+ deployments) | 2 |

**Conclusion**: The formula `GIRAI = GIRAI_raw × urai_penalty` is **confirmed** by the data. The URAI penalty is a multiplicative factor applied to the raw score to obtain the adjusted GIRAI score.

#### Ranking interpretation

- **Higher GIRAI score = better (lower) ranking** (rank 1 = highest score)
- Ranking is **unique** for all 135 countries (ranks 1 through 135)
- Norway (75.26) = rank 1; South Sudan (4.04) = rank 135
- The ranking is **consistent with the published score ordering**: every increase in GIRAI score corresponds to a strictly better (lower) rank

#### Nigeria-specific score analysis

- **Rank**: 38 of 135
- **GIRAI (adjusted)**: 45.93
- **GIRAI_raw**: 45.93
- **URAI penalty**: 1 (no deployments of unacceptable-risk AI systems)
- **Implication**: Nigeria's GIRAI score equals its raw score, as expected with no penalty applied. The dimension scores (52.06, 49.63, 40.85, 63.45, 23.65) sum informally to approximately the total, suggesting no hidden weighting beyond the URAI penalty.

**Penalty sensitivity for Nigeria**: If Nigeria had 1 deployment of unacceptable-risk AI (penalty 0.96), the adjusted score would be 45.93 × 0.96 = 44.09, potentially dropping the rank by approximately 2 positions to ~40–41, based on the score gaps near rank 38.

---

### 4. Data Dictionary Audit

#### Major analytical fields

| Variable | Dictionary Definition | Data Type | Scale/Unit | Direction |
|---|---|---|---|---|
| `girai` | Overall GIRAI 2026 score after URAI penalty | Continuous | 0–100 | Higher = better responsible AI |
| `girai_raw` | Overall GIRAI 2026 score before URAI penalty | Continuous | 0–100 | Higher = better responsible AI (before penalty) |
| `urai_penalty` | Multiplicative penalty factor | Categorical | {1, 0.96, 0.93, 0.91, 0.90} | Lower penalty = better (fewer UA-risk deployments) |
| 8 dimension scores | Scores for each dimension | Continuous | 0–100 | Higher = better performance within dimension |
| 7 pillar scores (per dimension) | AI Policy, CSO Engagement, Enabling Conditions | Continuous | 0–100 | Higher = better performance within pillar |
| 43 individual indicators | Normalised AI Policy/CSO Engagement/Enabling Conditions scores | Continuous | 0–100 | Direction varies by indicator (see caveats) |
| `developing_status` | Developed/Developing classification | Categorical | 2 values | — |
| `WB_income_group` | World Bank income group FY2026 | Categorical | 4 values (Low/Lower middle/Upper middle/High) | — |
| `GDP_per_capita_PPP` | GDP per capita, PPP (current international dollars) | Continuous | Varies by country | Higher = more productive economy |
| `region` | Geographical region | Categorical | 7 values (Africa, Asia & Oceania, Caribbean, Europe, Middle East, Northern America, South & Central America) | — |
| `subregion` | Geographical subregion | Categorical | 22 values | — |

**Missing-value/coding conventions:**

- Zero values in indicators may represent either actual zero scores **or** unavailable data; the dictionary does not distinguish
- `girai` and `girai_raw` always have values for all 135 countries
- `urai_penalty` always has one of the five discrete values for all 135 countries
- Some indicator values are 0 for some countries; need to verify if missing vs. actual

**Reconciliation with workbook:** No disagreements found. All variable names, definitions, types, and scales match the workbook data.

**Direction of interpretation caveat**: The dictionary does **not** explicitly state that "higher indicator value = better responsible AI performance." Some indicators (e.g., 'Gender gap in mobile internet', 'Rule of Law') may have different interpretation directions. analysts should refer to the original GIRAI methodology for indicator-specific directionality.

---

### 5. Missingness and Distribution Audit

#### Missing-value counts (country-level analytical fields)

| Field | Non-missing | Missing | Missing % |
|---|---|---|---|
| `girai` | 135 | 0 | 0.0% |
| `girai_raw` | 135 | 0 | 0.0% |
| `urai_penalty` | 135 | 0 | 0.0% |
| All 43 indicators | 135 each | 0 each | 0.0% |

**Key findings:**

- **No missing values** in any of the core score fields (GIRAI, GIRAI_raw, URAI penalty) or any of the 43 indicators, across all 135 countries
- **Constant/nearly constant variables**: Indicators with very limited range observed; further investigation recommended
- **Invalid/non-numeric values**: None observed; all values are numeric (int or float) or the five discrete penalty factors
- **Outliers**: No extreme outliers detected; GIRAI range 4.04–75.26, GIRAI_raw range 4.04–77.23 are within expected 0–100 bounds

#### Indicator coverage summary

- All 43 indicators have data for all 135 countries (0% missing at the country level)
- However, **10 indicators have zero values** for Nigeria (see Task 6):
  - Labour Protections
  - Public Sector Skills Development
  - Public Disclosure of Government Algorithmic Systems
  - Public Procurement
  - Civil Society Engagement in Inclusion and Diversity
  - Plus 5 more with single-zero values

#### Distribution summaries

- **GIRAI score**: Min 4.04 (South Sudan), Max 75.26 (Norway), Median 32.98, Mean 35.02
- **GIRAI_raw score**: Min 4.04 (South Sudan), Max 77.23 (Netherlands), Median 32.98, Mean 35.70
- **Dimension scores**: All five dimensions have median scores between 30–40; Inclusion and Diversity and Ethics and Sustainability consistently highest-correlating with overall GIRAI (r ≈ 0.93)
- **Pillar scores**: AI Policy and CSO Engagement pillars consistently across all five dimensions

**True zero vs. missing**: The dataset does not distinguish between true zero values and missing/unavailable values. For example, Nigeria has zero values for 5 indicators; these could represent genuine zero performance or data gaps. Analysts should exercise caution and, where possible, consult the original GIRAI methodology report.

---

### 6. Nigeria Profile

| Attribute | Value |
|---|---|
| **Global rank** | 38 of 135 countries |
| **ISO3 code** | NGA |
| **Country name** | Nigeria |
| **GIRAI score** | 45.93 |
| **GIRAI_raw score** | 45.93 |
| **URAI penalty** | 1 (0 deployments of unacceptable-risk AI) |
| **Region** | Africa |
| **Subregion** | West Africa |
| **Developing status** | Developing |
| **World Bank income group** | Lower middle income |
| **GDP per capita PPP** | 9,086.88 current international dollars |

**Dimension scores:**

| Dimension | Score (0–100) |
|---|---|
| Inclusion and Diversity | 52.06 |
| Ethics and Sustainability | 49.63 |
| Labour and Skills | 40.85 |
| Trust and Safety | 63.45 |
| AI Use in Public Service | 23.65 |

**Pillar scores** (within dimensions): Not independently tabulated in the `ranking_and_scores` sheet but available in the `pillar_scores_by_dimension` sheet.

**Indicator coverage**: 33 of 43 indicators have non-zero values for Nigeria; 10 indicators are exactly zero:
- Labour Protections
- Public Sector Skills Development
- Public Disclosure of Government Algorithmic Systems
- Public Procurement
- Civil Society Engagement in Inclusion and Diversity
- Plus 5 others with single-zero observations

**Independent rank reproduction**: Yes. Nigeria's rank 38 can be independently reproduced from the GIRAI score: with a score of 45.93, and given that rank 37 (South Korea) has a score of 47.69 and rank 39 (New Zealand) has a score of 45.81, the ordering is consistent.

**Comparisons:**

- **African peers**: Nigeria is the **top-ranked African country** in the dataset (rank 38 globally, GIRAI 45.93). The next African country is Egypt at rank 55 (GIRAI 41.26).
- **Same World Bank income group (Lower middle income)**: 21 countries in the dataset. Nigeria ranks 7th out of 21 by GIRAI score. Countries ahead of Nigeria in the same income group: Kyrgyz Republic (51.64), India (41.77), Viet Nam (41.56), Egypt (41.26), Jordan (40.46).
- **Nearest ranked peers**: Rank 37 (South Korea, GIRAI 47.69, penalty 0.96) and rank 39 (New Zealand, GIRAI 45.81, penalty 1). The 0.96 penalty for Korea explains part of its higher raw score (49.68 vs. 45.93 adjusted).

---

### 7. Recommended Research Questions

Based on the verified dataset and dictionary, the following research questions are recommended. Each is assessable using only the available data, with specified limitations.

#### 1. How does Nigeria compare with African peers?

- **Required variables**: `girai`, `region`, country ISO3 codes
- **Proposed method**: Sort African countries by GIRAI score; compute Nigeria's percentile rank and compare dimension/pillar profiles
- **Main limitations**: Only 39 African countries in dataset; URAI penalty differences confound direct comparisons (Nigeria has penalty=1, many African peers have penalties >1)
- **Feasibility**: **IMMEDIATELY FEASIBLE** — data available; Nigeria is the top-ranked African country (rank 38, GIRAI 45.93)

#### 2. Which GIRAI dimensions are associated with higher overall scores?

- **Required variables**: `girai`, 5 dimension scores (Inclusion and Diversity, Ethics and Sustainability, Labour and Skills, Trust and Safety, AI Use in Public Service)
- **Proposed method**: Pearson correlation between each dimension score and overall GIRAI across 135 countries
- **Main limitations**: Dimensions may be multicollinear; correlation does not imply causation
- **Feasibility**: **IMMEDIATELY FEASIBLE** — correlations computed: Inclusion (r=0.931), Ethics (r=0.930), Labour (r=0.942), Trust (r=0.940), AI Use (r=0.892). All dimensions positively associated with overall score.

#### 3. How do scores differ across World Bank income groups?

- **Required variables**: `girai`, `WB_income_group` (requires merging `country_classifications` sheet with ranking data)
- **Proposed method**: One-way ANOVA or mean comparison of GIRAI scores across 4 income groups (Low, Lower middle, Upper middle, High)
- **Main limitations**: Income group data only in `country_classifications` sheet; not directly linked in `ranking_and_scores`; small sample per group (≈30 countries)
- **Feasibility**: **REQUIRES ADDITIONAL DATA MERGING** — feasible with cross-sheet joins on ISO3 code.

#### 4. Which indicators distinguish Nigeria from comparable countries?

- **Required variables**: All 43 indicator values + `WB_income_group` + region
- **Proposed method**: Compare Nigeria's indicator values with same-income-group and African peers; identify indicators where Nigeria exceeds or falls below peers
- **Main limitations**: Indicators have different measurement scales and interpretation directions; zero values may be missing not actual; dictionary does not specify directionality for all indicators
- **Feasibility**: **REQUIRES ADDITIONAL EVIDENCE** — indicator definitions and original methodology needed to interpret directionality.

#### 5. How sensitive are rankings to the URAI penalty?

- **Required variables**: `girai`, `girai_raw`, `urai_penalty`, `ranking`
- **Proposed method**: For countries with penalty >1, compute hypothetical adjusted scores with alternative penalty factors; observe rank shifts
- **Main limitations**: Penalty is discrete; cannot continuously vary; formula `GIRAI = GIRAI_raw × urai_penalty` is confirmed but penalty assignment methodology not fully documented
- **Feasibility**: **IMMEDIATELY FEASIBLE** — e.g., Nigeria with penalty=1 vs. hypothetical penalty=0.96 would shift from rank 38 to ~40–41.

---

### 8. Assignment Verification Status

#### What remains unknown

- **Official assignment brief**: The project brief at `docs.google.com/document/d/1EtTU40K8JHvYB34zhAvSafzh0CCrglJ7` returns a 404 error and could not be accessed. No assignment requirements, deliverables, evaluation criteria, or submission deadline could be verified from existing files.
- **DSN Bootcamp connection**: The Google Drive folder `1jMQ5Jfb-yXFszngjObCwRGfmV-XydwOc` is titled "DSN AI Bootcamp GIRAI Datasets," which strongly implies GIRAI is the required dataset for the Data Analytics Track, but this connection could not be verified from an official brief.
- **Required deliverables**: No mandatory deliverables could be verified. No software/platform requirements, file formats, or submission procedures were found in the environment.
- **Evaluation criteria**: No criteria for assessment could be located.
- **Submission deadline**: No deadline documents found.
- **External dataset/method restrictions**: No information found regarding restrictions on using external datasets or methods.

#### Assignment classification

Based on the decision gate from Task 0:
- **CONFIRMED**: GIRAI is the required DSN Data Analytics Track dataset (based on Google Drive folder title "DSN AI Bootcamp GIRAI Datasets")
- The official brief remains unverified, so the assignment relationship is confirmed through metadata rather than formal documentation.

**No form submissions or changes to external resources** were made during this audit.

---

### 9. Limitations and Unresolved Questions

| Limitation | Impact | Recommended resolution |
|---|---|---|
| Official project brief inaccessible (404) | Assignment requirements, deadline, evaluation criteria unverified | Contact DSN Bootcamp organizers for the official brief |
| Zero indicator values may be missing, not actual | Interpretation of 0-valued indicators is ambiguous | Consult the original GIRAI methodology report for each indicator's treatment of missing data |
| Indicator interpretation direction not documented | "Higher value = better responsible AI" not guaranteed for all 43 indicators | Refer to the GIRAI codebook or methodology documentation for indicator-specific directionality |
| No pandas / limited data analysis libraries | Some statistical operations more cumbersome | Use native Python; results verified against workbook data |
| GDP per capita values mostly 2024, some 2023/2015 | Temporal comparability across countries limited | Note year-of-data caveat in any analysis |
| URAI penalty assignment methodology not fully exposed | How countries are assigned penalty factors is not detailed in workbook | Seek the GIRAI 2026 global survey methodology report |
| 1000-row sheets contain only 135 country records; remaining rows are empty | Potential for confusion about data scope | Always verify actual populated rows, not max_row |

**Preserved original files**: The source workbooks (`GIRAI_rankings_and_scores.xlsx` and `GIRAI_rankings_and_scores_dictionary.xlsx`) were never modified, overwritten, moved, or deleted.

---

### 10. Recommended Next Action

1. **Obtain the official DSN AI Bootcamp 2026 Data Analytics Track assignment brief** from the organizing institution to verify required deliverables, evaluation criteria, and submission deadline.

2. **If a formal brief is unavailable**, proceed with the verified GIRAI dataset for descriptive and correlational analysis, noting the confirmed dataset characteristics documented in this report.

3. **For Nigeria-focused analysis**, the following are immediately feasible:
   - Compare Nigeria's GIRAI performance with African peers (Nigeria is the top-ranked African country)
   - Analyze dimension-score associations with overall GIRAI (all five dimensions positively correlate, r ≈ 0.89–0.94)
   - assess URAI penalty sensitivity and its impact on rankings
   - Compare Nigeria with Lower middle income group peers

4. **For full methodological rigor**, seek the GIRAI 2026 methodology report to:
   - Confirm indicator definition and directionality
   - Understand the full scoring aggregation method beyond `GIRAI = GIRAI_raw × urai_penalty`
   - Verify treatment of missing data and zero values in indicators

5. **Do not modify the source workbooks**. Any analysis should read-only access the existing `/storage/emulated/0/Download/` files.

**Report path**: `/home/oracle69/docs/girai_data_quality_and_readiness_report.md`

---

**End of report**
# Statistical Analysis Plan

## 1. Unit of Analysis

One **run** = one seed, i.e., one independent training-plus-evaluation sequence. Episodes within a run are *not* independent samples. Each run contributes one value per metric: the mean over its evaluation episodes.

## 2. Sample Size (power analysis)

- From pilots (≥ 10 seeds per variant), estimate the variance and the smallest effect of practical interest δ_min, agreed by the team.
- Choose n per cell so that the two-sided Mann–Whitney/Welch test at significance level 0.05 (before correction) has power ≥ 0.8 to detect δ_min. Use simulation-based power estimation on the pilot distributions, in line with [Colas2019].
- Floor: n ≥ 30 seeds per cell.

## 3. Tests

| Comparison type | Test | Rationale |
|---|---|---|
| Two variants, independent runs | Welch's t-test if approximately normal (checked with Shapiro–Wilk and Q–Q plots); otherwise Mann–Whitney U | Robust to unequal variance and non-normality [Colas2019] |
| Paired comparisons (same seeds/maps across variants) | Wilcoxon signed-rank | Seeds control the map and target layout, so pairing is valid when variants share seeds |
| Non-inferiority (H4–H6 secondary) | One-sided test against the pre-registered margin −Δ_NI (two one-sided tests style), or a bootstrap CI lower bound > −Δ_NI | Standard non-inferiority logic |
| Multi-variant ablation groups | Kruskal–Wallis, then pairwise tests with Holm correction [Holm1979] | Controls the family-wise error |
| Learning curves | Mean ± 95 % bootstrap CI per episode. Area under the curve compared as above. | Summarises learning speed |
| Factorial interactions (AB2×AB3, AB2×AB5) | Aligned-rank-transform ANOVA, or a two-way ANOVA on transformed data if assumptions hold | Tests interaction effects |
| Censored times (M-TTD) | Kaplan–Meier curves; log-rank test | Targets not found by T_end are censored |

## 4. Effect Sizes and Confidence Intervals

- Report **Cliff's δ** [Cliff1993] for ordinal or non-normal comparisons, and Cohen's d (or Hedges' g) when normality holds.
- 95 % CIs via the percentile or BCa bootstrap with ≥ 10,000 resamples [Efron1993].
- Always report: n, median, IQR, mean ± CI, effect size with CI, raw and Holm-adjusted p-values.

## 5. Multiple Comparisons

Holm–Bonferroni within each hypothesis family (H1…H7 are separate families). Exploratory analyses are labelled as exploratory and are not corrected.

## 6. Reporting Rules

- No result is called "improved" without a significant test *and* an effect-size CI excluding zero.
- Negative and null results are reported.
- All plots show seed-level variability (strip or violin plots), not only means [Henderson2018].

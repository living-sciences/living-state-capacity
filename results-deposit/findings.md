# Deposit-grounded results: the openICPSR 113314 branch

**Date:** 2026-12-01. **Scope:** everything the prior studies pre-registered as
"awaiting the deposit" — the actual replication of the printed AER Tables 1–2, the TRUE
paper-era standardized war anchors, the twelve-cell stars question, footnote 17, and the
deposit-grounded reconstruction-degradation number.

**Input:** `deposit/unpacked/AER.dta` (openICPSR 113314 V1, obtained by the human
operator through the registration gate; 37,778 bytes, sha256
`1a12c32ace55dcc9b3c6212882534e343a18670b88826b9425a51cb00eaf191d`), with the deposit's
`Readme_BesleyandPersson.pdf` supplying the authors' own Stata commands
(`reg <outcome> $politics75 $legal, robust`; `politics75 = avg_war75 avg_dem75
avg_demparl75`; `legal = l_eng l_soc l_ger l_sca`, French base). Printed cells re-read
2026-12-01 from the published AER tables (pp. 1237–1238; LSE Research Online open-access
copy of the publisher-typeset article, `deposit/paper-fetch/aer2009.pdf`), matching the
transcriptions in `briefing.md` and `results/anchors_printed.json` cell-for-cell.
Estimator: OLS, HC1 ("robust") SEs, t(N−k) p-values, Stata-style drop of
within-sample-constant dummies (bites only in Table 1 col 1: `l_soc`, printed as a dash
there for the same reason). Script: `compute_deposit.py`; per-cell files
`regressions_table1.csv`, `regressions_table2.csv`; machine summary `summary.json`.
The dataset: N = 212 countries (iso3), 23 variables, all outcomes pre-scaled to [0,1]
exactly as the ReadMe documents.

## 1. The replication (the one that was never run) — Tables 1–2 reproduce

Every regression reproduces the printed table at the structural level: **all 8 column Ns
exact** (93 / 122 / 120 / 115; 103 ×4) and **all 8 R² within half a unit of the last
printed digit** (7/8 exact at 3 dp; Table 2 col 3 computes 0.6006 vs printed 0.600).
Of the **56 printed body cells** (8 columns × 7 regressors, counting the col-1 dash):

| Class | Cells | Which |
|---|---|---|
| Exact at printed precision (coef, SE, stars) | **35** | 34 numeric + the T1c1 Socialist dash |
| Within one unit in the last printed digit, stars correct | **4** | T1c1 l_eng coef (−0.0085 vs −0.009), T1c2 l_soc coef (0.0975 vs 0.098), T2c1 war coef (0.7615 vs 0.762), T2c1 l_soc SE (0.0569 vs 0.058) |
| **Misprint in the printed table, demonstrated by the deposit** (the companion statistics match exactly, pinning the cell to the same regression) | **15** | see §3 and the list below |
| Divergent, unexplained by a single-element misprint (insignificant under both readings; no conclusion affected) | **2** | T1c3 democracy: printed −0.044 (0.078) vs true −0.102 (0.129); T2c2 English LO: printed −0.012 (0.061) vs true −0.053 (0.056) |

So **39/56 cells reproduce at printed precision (±1 ulp), 15/56 are deposit-demonstrated
misprints, 2/56 diverge mildly** — and **zero** of the paper's sign/significance
conclusions change: the war row reproduces in all 8 columns (significant in 7, and the
paper's own text already says war "does not seem to matter" in the one insignificant
column, investor protection), the legal-origin pattern reproduces, and the
democracy/parliamentary rows reproduce. This is a **successful replication of the
paper's published analysis on the authors' own data**, with a typesetting-error overlay
(§3) that the deposit now fully resolves.

Misprints outside the pre-registered twelve (newly found; printed cell → true):

| Cell | Printed | True (deposit) | Misprinted element |
|---|---|---|---|
| T1 c2 war SE | 0.647 (0.191)** | 0.647 (0.267)** | SE — printed 0.191 is the NBER-WP war SE; the true SE 0.267 appears one row down |
| T1 c2 democracy SE | 0.110 (0.267) | 0.110 (0.114) | SE — carries the war row's true SE |
| T1 c3 war | 0.029 (0.209) | 0.285 (0.209) | coef (garbled; still insignificant, p = 0.175, so the text's "war does not seem to matter" for investor protection stands) |
| T2 c2 democracy | −0.078 (0.100) | **+0.078** (0.100) | sign |

(The twelve pre-registered cells, incl. T1c1 democracy 0.953→0.095, are in §3; together
these make the 15 misprinted cells. The SE-misprint rows T1c2 war / T1c2 democracy
overlap the twelve only through row 2.)

## 2. The TRUE paper-era war anchors vs the two reconstructions (`anchors_true.csv`)

Standardized betas computed with the repo's exact convention
(`std_beta = coef·sd(x)/sd(y)`, ddof = 0, estimation sample — `estimate.py
anchor_std()` / `results-fix/compute_anchors_x1.py`), on the paper's own data, spec and
samples:

war (`avg_war75`) std beta per column: T1c1 0.290, T1c2 0.192, T1c3 0.086 (ns),
T1c4 0.254, T2c1 0.298, T2c2 0.228, T2c3 0.224, T2c4 0.237.
**Median over all 8 paper outcomes: 0.233 (7/8 significant at 5%).**
Over the 6-outcome set comparable to the reconstruction anchors (Y1↔T1c1 private
credit, Y5↔T1c4 ICRG property-rights protection, Y7–Y10↔T2c1–c4): **median 0.246
(6/6 significant)**.

| Mapped outcome | TRUE (deposit) | X0-era recon (`results/anchors.csv`) | X1-era recon (`results-fix/anchors_x1.csv`) | closer |
|---|---|---|---|---|
| Y1 private credit | 0.290 | 0.108 | 0.309 | X1 |
| Y5 property rights (ICRG↔V-Dem) | 0.254 | 0.045 | 0.212 | X1 |
| Y7 1−trade tax share | 0.298 | 0.234 | 0.312 | X1 |
| Y8 1−(trade+indirect) | 0.228 | 0.244 | 0.304 | X0 |
| Y9 income tax/GDP | 0.224 | 0.207 | 0.209 | X1 (barely) |
| Y10 tax/GDP | 0.237 | 0.182 | 0.241 | X1 |
| **median** | **0.246** | **0.194** (−0.052) | **0.272** (+0.027) | **X1** |

**The X1-era reconstruction (0.272) was the closer of the two** (closer in 5 of 6
outcomes; median absolute per-outcome error 0.017 vs 0.060 for X0), but it overshot the
truth, while the X0-era anchor (0.194) undershot it.

### The deposit-grounded like-for-like verdict (era → now)

True paper-era anchor **0.233–0.246** vs modern (2000–2024) medians from the scorecard:
**X1-now 0.237** (8/8 significant), X0-now 0.190 (3/8). The deposit's own war variable
is effectively the X1 series (r = 0.99 with `avg_war00`, §5), so X1-now is the
like-for-like partner:

**Verdict: "persists, essentially unchanged."** 0.246 → 0.237 is −4%; against the
all-8 median (0.233 → 0.237) it is +2%. On the authors' own data, the between-region
war correlation is neither "larger now" (the withdrawn page claim) nor meaningfully
"smaller now" (the results-fix reading "about 13% smaller", 0.272 → 0.237, which
inherited the X1-era reconstruction's overshoot). Significance strengthens slightly
(7/8 then, 8/8 now). The within-region weakening (fn 20) is untouched by the deposit.
Residual caveat: the era side now rests on the paper's own instruments (ICRG,
Baunsgaard–Keen taxes, DB ranks) while the modern side uses their successors
(WGI/V-Dem/GRD/GFDD); instrument succession, not reconstruction, is now the only
non-like-for-like element left.

## 3. The twelve-cell question — fully adjudicated (`twelve_cells.csv`)

All twelve pre-registered suspect cells are resolved; **none is a replication failure —
every one is a typesetting error**, and in each the deposit identifies exactly which
element was misprinted (the companion statistics match the printed values exactly):

| # | Cell | Printed | TRUE (deposit) | Misprinted element |
|---|---|---|---|---|
| 1 | T1c1 democracy | 0.953 (0.059) none | 0.095 (0.059), p=.11, none | coef (decimal shift); printed stars were RIGHT |
| 2 | T1c2 war | 0.647 (0.191) ** | 0.647 (0.267), p=.017, ** | SE; printed ** was RIGHT |
| 3 | T1c4 Socialist | 0.010 (0.035) *** | 0.096 (0.035), p=.007, *** | coef (decimal shift); printed *** was RIGHT |
| 4 | T2c1 democracy | 0.143 (0.077) none | 0.143 (0.077), p=.066, * | stars (missing *) |
| 5 | T2c2 war | 0.598 (0.241) *** | 0.598 (0.241), p=.015, ** | stars |
| 6 | T2c2 German | 0.196 (0.090) *** | 0.196 (0.090), p=.032, ** | stars |
| 7 | T2c2 Scandinavian | 0.068 (0.084) ** | 0.068 (0.084), p=.42, none | stars (coef 0.068 was RIGHT, contra the WP-based hunch) |
| 8 | T2c3 German | 0.171 (0.010) * | 0.170 (0.100), p=.090, * | SE (decimal shift); printed * was RIGHT |
| 9 | T2c3 Socialist | −0.109 (0.065) *** | −0.109 (0.024), p<.0001, *** | SE; printed *** was RIGHT |
| 10 | T2c3 Scandinavian | 0.258 (0.134) ** | 0.258 (0.134), p=.056, * | stars |
| 11 | T2c4 German | 0.010 (0.083) *** | 0.100 (0.083), p=.23, none | coef (decimal shift) AND stars |
| 12 | T2c4 Socialist | −0.119 (0.031) none | −0.119 (0.031), p=.0002, *** | stars (missing ***); SE 0.031 was RIGHT, contra the WP-based hunch |

Patterns the deposit reveals: (i) the printed **stars are correct in exactly the 5 cells
whose coef or SE was misprinted** (#1, 2, 3, 8, 9) and wrong in the 7 cells whose
numbers were right — one bad element per cell, with one exception; (ii) that exception,
rows 11–12, confirms the briefing's "stars shifted by one row" hypothesis: swapping the
German and Socialist stars in T2c4 makes both rows' stars correct, leaving only the
German coef decimal shift; (iii) "0.010" appears twice as a decimal-shift of ~0.100
(T2c3 SE, T2c4 coef), and 0.953/0.010 (T1) are decimal shifts of 0.095/0.096; (iv) the
pre-registered merited-stars arithmetic was right in 7/12 cells and wrong in 5 —
exactly the 5 where the coef or SE itself was the misprint, which is why the run was
right to refuse adjudication from arithmetic alone.

## 4. Footnote 17 — 0.73 is a misprint (`footnote17.md`)

`avg_war75` over its 180 non-missing countries: **mean 0.0302, sd 0.0742** (regression
samples: means 0.036–0.042, sds 0.086–0.096). The printed "mean 0.03, standard
deviation 0.73" (p. 1236 fn 17, repeated verbatim in the WP) misprints the sd by one
decimal order; the suspected "0.073" is confirmed in substance (true 0.074). The mean
is printed correctly.

## 5. Reconstruction degradation, deposit-grounded (`summary.json`)

iso3 merge of the deposit with `results/frame_update.csv` (203 countries matched):

| Pair | Pearson | Spearman | n |
|---|---|---|---|
| deposit `avg_war75` vs authors' 2021 Pillars `avg_war00` (X1) | **0.990** | 0.957 | 174 |
| deposit `avg_war75` vs rebuilt `war_x0` (X0) | **0.602** | 0.838 | 143 |
| rebuilt `war_x0` vs `avg_war00` (the previously reported 0.61) | 0.610 | 0.806 | 143 |

The authors' 2021 series is near-identical to the deposit's war variable (the 1976–2000
window extension barely moves country shares), so **designating X1 as the headline
series is vindicated by the deposit**, and the degradation sits entirely in the in-study
X0 rebuild (r ≈ 0.60 with the authors' actual variable; rank correlation 0.84 says the
ordering survived better than the levels, consistent with the known
window/independence-year coding differences).

## Key numbers and their files

| Number | Meaning | File |
|---|---|---|
| 39/56 ±1 ulp; 15 misprints; 2 divergent; N 8/8; R² 8/8 | printed-cell replication verdict | `regressions_table1.csv`, `regressions_table2.csv`, `summary.json` |
| 0.2327 (7/8 sig), 0.2455 (6/6 sig) | TRUE paper-era median std war beta (all-8 / 6-map) | `anchors_true.csv`, `summary.json` |
| X1-era 0.272 closer than X0-era 0.194 (5/6 outcomes) | reconstruction accuracy | `anchors_true.csv` vs `results-fix/war_like_for_like.csv` |
| 0.246 → 0.237 (−4%) / 0.233 → 0.237 (+2%) | era→now like-for-like, deposit-grounded: **persists, no material change** | `anchors_true.csv` + `results/table1_update.csv`, `table2_update.csv` |
| 12/12 resolved, all misprints (stars ×7, coef ×3, SE ×3; one cell two elements) | twelve-cell question | `twelve_cells.csv` |
| mean 0.0302, sd 0.0742 | footnote 17: "0.73" is a decimal misprint | `footnote17.md` |
| 0.990 / 0.602 | avg_war75 vs X1 / vs rebuilt X0 | `summary.json` |

Computed on the dev box (seconds of CPU; 8 OLS fits on ≤122 rows) with python 3.x,
pandas, statsmodels (HC1, use_t); script `results-deposit/compute_deposit.py`.

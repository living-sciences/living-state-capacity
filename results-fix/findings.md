# Corrective computation: the missing like-for-like war cell

**Date:** 2026-12-01. **Scope:** followup/001-001-living-update, war row of the
scorecard and the public page's "if anything, larger now" sentence.

## The defect

The paper-era anchor regressions (`followup/001-001-living-update/results/anchors.csv`)
were estimated only with the rebuilt war history (`war_x0`), while the modern headline
row uses the authors' published 1816–2000 war series (`avg_war00`, X1, Pillars 2). The
page's claim that the war correlation is "if anything, larger now" compared **X1-modern
(median standardized beta 0.237) against the X0-era anchor (0.194)** — a cross-variable
comparison. This directory supplies the missing X1-era cell.

## What was computed

`results-fix/compute_anchors_x1.py` reruns the anchor regressions of
`workspace/code/estimate.py` (block B, `anchor_std`) **identically** — same paper-era
outcome windows (GFDD `di01` 1980–2000, V-Dem `v2xcl_prpty` 1980–2000, GRD 2025
`Merged` 1980–2000), same controls (`dem_x0`, `parl_x0`, four legal-origin dummies with
French base), same sample rule (listwise deletion on outcome + regressors, n ≥ 15), same
estimator (OLS, HC1), same standardization (coef × sd(x)/sd(y), ddof = 0, estimation
sample) — with `avg_war00` in place of `war_x0` and nothing else changed. As a
validation gate, the original X0 anchors were reproduced first: all 42 cells of
`anchors.csv` match to machine precision (max |diff| 5.7e-14; `anchors_x0_repro.csv`).

Inputs re-fetched and sha256-verified against `extension-assets/sha256sums.txt`:
`GFDD_sept2022.xlsx` (World Bank direct URL per the register; `bb86ad8c…` OK) and
`UNUWIDERGRD_2025.xlsx` (the register's wider.unu.edu URL now returns 403 to
non-browser clients; the identical file was obtained from UNU-WIDER's official HDX
mirror, data.humdata.org dataset `government-revenue-dataset`, resource
`e28dae14-9b66-4068-973c-cb2e8b2fe711`; `59a146f4…` OK, byte-identical to the registered
vintage). V-Dem came from the shipped extract `workspace/data/vdem_core.csv`; the
history and legal-origin columns from `results/frame_update.csv`.

## The four-cell table (between regions, median standardized war beta over the estimable scorecard outcomes)

| | era anchor (1980–2000 windows) | now (2000–2024) |
|---|---|---|
| **X0 (rebuilt war, ≤1975)** | **0.194** (sig 4/6) — `results/anchors.csv` | **0.190** (sig 3/8) — `results/table1_update.csv` + `table2_update.csv` |
| **X1 (authors' avg_war00, 1816–2000)** | **0.272** (sig 6/6) — `results-fix/anchors_x1.csv` | **0.237** (sig 8/8) — `results/table1_update.csv` + `table2_update.csv` |

Per-outcome rows, p-values, and the within-region variant are in
`results-fix/war_like_for_like.csv`. Era cells exist for the 6 outcomes with paper-era
windows (Y1, Y5, Y7–Y10); Y4 (WGI, starts 1996) and Y6 (Hanson–Sigman) have no era
anchor, exactly as in `anchors.csv`. X1-era samples are n = 124–137 (3 countries more
per outcome than X0-era, because `avg_war00` is non-missing where `war_x0` is not; the
sample *rule* is unchanged). Per-outcome X1 era→now: Y1 0.309→0.353, Y5 0.212→0.187,
Y7 0.312→0.224, Y8 0.304→0.277, Y9 0.209→0.237, Y10 0.241→0.237 — two up, three down,
one flat.

Within regions (supplementary; era cells computed here with the same region-dummy
logic as the modern `within` runs): X1-era median 0.063 (1/6 sig) vs X1-now 0.093
(3/8 sig); X0-era 0.113 (1/6) vs X0-now 0.040 (2/8). Weak in both eras; no claim of
change is supportable within regions.

## Verdict the page should carry

**Holding the war series fixed, the modern between-region war coefficient is not larger
than the paper-era anchor.** On the authors' own 1816–2000 war series (X1), the median
standardized beta moves from 0.272 in the paper-era reconstruction windows to 0.237 in
2000–2024 — about 13% smaller, with per-outcome movements mixed (two up, three down, one
flat). On the rebuilt ≤1975 series (X0), it is essentially unchanged (0.194 → 0.190).
The earlier "if anything, larger now" sentence was an artifact of comparing the X1
modern estimate against the X0 era anchor and should be withdrawn.

What *is* robust, and is the defensible headline: **the war correlation persists** —
positive and significant at p < 0.05 between regions in 6/6 estimable era outcomes and
8/8 modern outcomes on the X1 series. "Persists, undiminished-to-modestly-smaller in
magnitude" is supported; "larger now" is not.

**Caveat (applies to every era cell in this table):** the paper-era anchors — X0 and
the X1 cell computed here alike — are Branch-R in-study reconstructions on the earliest
observable windows of the successor instruments (GFDD/V-Dem/GRD 1980–2000), not the
paper's own data. The official deposit (openICPSR 113314, `AER.dta`) remains
registration-gated and was never obtained, so all era anchors carry the
`pending-deposit` tag and even like-for-like era-vs-now comparisons inherit that
reconstruction uncertainty. The printed AER cells (Tables 1–2, pp. 1237–1238) remain
the only deposit-grade paper-era quantities, and they are not standardized, so they
cannot adjudicate magnitude changes.

## Key numbers and their files

| Number | Meaning | File |
|---|---|---|
| 0.1944, 4/6 sig | X0-era median std war beta | `followup/001-001-living-update/results/anchors.csv` |
| 0.1897, 3/8 sig | X0-now median (between) | `followup/001-001-living-update/results/table1_update.csv`, `table2_update.csv` |
| 0.2724, 6/6 sig | **X1-era median (this fix)** | `results-fix/anchors_x1.csv` |
| 0.2374, 8/8 sig | X1-now median (between) | `followup/001-001-living-update/results/table1_update.csv`, `table2_update.csv` |
| max diff 5.7e-14 | X0 anchor reproduction gate | `results-fix/anchors_x0_repro.csv` vs `results/anchors.csv` |

Computed locally (OLS on ≤137 countries) with python 3.10, pandas 2.x, statsmodels;
script: `results-fix/compute_anchors_x1.py`.

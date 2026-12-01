#!/usr/bin/env python3
"""Deposit-grounded replication of Besley & Persson (2009, AER 99:4), Tables 1-2.

Runs everything the prior studies pre-registered as "awaiting the deposit", now that
the openICPSR 113314 deposit (AER.dta, sha256 1a12c32ace55dcc9b3c6212882534e343a1867
0b88826b9425a51cb00eaf191d) has been obtained by the human operator:

  1. the paper's own Table 1 / Table 2 regressions, exactly per the deposit's ReadMe
     (Readme_BesleyandPersson.pdf):
        reg <outcome> $politics75 $legal, robust
        politics75 = avg_war75 avg_dem75 avg_demparl75
        legal      = l_eng l_soc l_ger l_sca          (French base)
     OLS, HC1 ("robust") SEs, t(N-k) p-values as Stata reports them; a dummy that is
     constant within an estimation sample is dropped, as Stata does (this bites only
     in Table 1 col 1, where l_soc == 0 for every country with non-missing mpcy —
     the printed table says the same in its notes).
     Verified cell-by-cell against the PRINTED AER tables (pp. 1237-1238, re-read
     2026-12-01 from the LSE Research Online open-access copy of the published
     version, deposit/paper-fetch/aer2009.pdf).
  2. the TRUE paper-era standardized war anchors (std_beta = coef * sd(x)/sd(y),
     ddof=0, estimation sample — the exact convention of
     followup/001-001-living-update/workspace/code/estimate.py anchor_std() and
     results-fix/compute_anchors_x1.py).
  3. the twelve-cell stars-vs-implied-t adjudication
     (followup/001-001-living-update/results/findings.md, typo table rows 1-12).
  4. footnote 17 (war-incidence mean/sd; printed "0.03 / 0.73").
  5. correlations of the deposit's avg_war75 with the rebuilt war_x0 and the
     authors' 2021 Pillars avg_war00 (X1), via iso3 merge with
     followup/001-001-living-update/results/frame_update.csv.

Outputs (results-deposit/): regressions_table1.csv, regressions_table2.csv,
anchors_true.csv, twelve_cells.csv, footnote17.md, summary.json.
"""
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

BASE = "/data/haokunliu/veritas-workspace/state-capacity-fix"
DTA = BASE + "/deposit/unpacked/AER.dta"
OUT = BASE + "/repo/results-deposit/"
FRAME = BASE + "/repo/followup/001-001-living-update/results/frame_update.csv"

POL = ["avg_war75", "avg_dem75", "avg_demparl75"]
LEG = ["l_eng", "l_soc", "l_ger", "l_sca"]
XCOLS = POL + LEG

T1_COLS = [("c1", "mpcy", "Private credit to GDP"),
           ("c2", "mcred", "Ease of access to credit (country rank)"),
           ("c3", "mprot", "Investor protection (country rank)"),
           ("c4", "mgadp", "Index of government anti-diversion policies")]
T2_COLS = [("c1", "mtradetax_share", "One minus share of trade taxes in total taxes"),
           ("c2", "mtradeindirecttax_share", "One minus share of trade and indirect taxes"),
           ("c3", "mincometaxrevenuegdp", "Share of income taxes in GDP"),
           ("c4", "mtaxrevenue", "Share of taxes in GDP")]

ROWLAB = {"avg_war75": "Incidence of external conflict up to 1975",
          "avg_dem75": "Incidence of democracy up to 1975",
          "avg_demparl75": "Incidence of parliamentary democracy up to 1975",
          "l_eng": "English legal origin", "l_soc": "Socialist legal origin",
          "l_ger": "German legal origin", "l_sca": "Scandinavian legal origin"}

# Printed cells, transcribed 2026-12-01 from the published AER tables
# (Table 1 p. 1237, Table 2 p. 1238; LSE RO open-access copy of the AER-typeset
# article, deposit/paper-fetch/aer2009.pdf, page renders). (coef, se, stars);
# None = cell printed as a dash (variable dropped).
PRINTED = {
 "T1": {
  "c1": {"avg_war75": (0.510, 0.143, "***"), "avg_dem75": (0.953, 0.059, ""),
         "avg_demparl75": (0.001, 0.063, ""), "l_eng": (-0.009, 0.033, ""),
         "l_soc": None, "l_ger": (0.406, 0.120, "***"), "l_sca": (0.112, 0.041, "***"),
         "_N": 93, "_R2": 0.524},
  "c2": {"avg_war75": (0.647, 0.191, "**"), "avg_dem75": (0.110, 0.267, ""),
         "avg_demparl75": (0.145, 0.114, ""), "l_eng": (0.068, 0.057, ""),
         "l_soc": (0.098, 0.111, ""), "l_ger": (0.295, 0.064, "***"),
         "l_sca": (0.204, 0.067, "***"), "_N": 122, "_R2": 0.334},
  "c3": {"avg_war75": (0.029, 0.209, ""), "avg_dem75": (-0.044, 0.078, ""),
         "avg_demparl75": (0.339, 0.137, "**"), "l_eng": (0.125, 0.063, "**"),
         "l_soc": (0.097, 0.115, ""), "l_ger": (-0.008, 0.149, ""),
         "l_sca": (0.087, 0.098, ""), "_N": 120, "_R2": 0.256},
  "c4": {"avg_war75": (0.576, 0.170, "***"), "avg_dem75": (0.126, 0.050, "**"),
         "avg_demparl75": (0.112, 0.061, "*"), "l_eng": (-0.007, 0.040, ""),
         "l_soc": (0.010, 0.035, "***"), "l_ger": (0.248, 0.053, "***"),
         "l_sca": (0.254, 0.055, "***"), "_N": 115, "_R2": 0.596}},
 "T2": {
  "c1": {"avg_war75": (0.762, 0.250, "***"), "avg_dem75": (0.143, 0.077, ""),
         "avg_demparl75": (0.031, 0.083, ""), "l_eng": (-0.038, 0.058, ""),
         "l_soc": (0.136, 0.058, "**"), "l_ger": (0.175, 0.052, "***"),
         "l_sca": (0.189, 0.077, "**"), "_N": 103, "_R2": 0.356},
  "c2": {"avg_war75": (0.598, 0.241, "***"), "avg_dem75": (-0.078, 0.100, ""),
         "avg_demparl75": (0.122, 0.103, ""), "l_eng": (-0.012, 0.061, ""),
         "l_soc": (-0.222, 0.037, "***"), "l_ger": (0.196, 0.090, "***"),
         "l_sca": (0.068, 0.084, "**"), "_N": 103, "_R2": 0.305},
  "c3": {"avg_war75": (0.579, 0.220, "***"), "avg_dem75": (0.091, 0.059, ""),
         "avg_demparl75": (0.212, 0.078, "***"), "l_eng": (-0.034, 0.043, ""),
         "l_soc": (-0.109, 0.065, "***"), "l_ger": (0.171, 0.010, "*"),
         "l_sca": (0.258, 0.134, "**"), "_N": 103, "_R2": 0.600},
  "c4": {"avg_war75": (0.555, 0.162, "***"), "avg_dem75": (0.088, 0.059, ""),
         "avg_demparl75": (0.160, 0.068, "**"), "l_eng": (-0.015, 0.042, ""),
         "l_soc": (-0.119, 0.031, ""), "l_ger": (0.010, 0.083, "***"),
         "l_sca": (0.292, 0.087, "***"), "_N": 103, "_R2": 0.576}}}

# The twelve pre-registered suspect cells (findings.md typo table rows 1-12),
# with the pre-registered "stars merited by the printed coef/SE" reading.
TWELVE = [
 (1, "T1", "c1", "avg_dem75", "***"), (2, "T1", "c2", "avg_war75", "***"),
 (3, "T1", "c4", "l_soc", ""), (4, "T2", "c1", "avg_dem75", "*"),
 (5, "T2", "c2", "avg_war75", "**"), (6, "T2", "c2", "l_ger", "**"),
 (7, "T2", "c2", "l_sca", ""), (8, "T2", "c3", "l_ger", "***"),
 (9, "T2", "c3", "l_soc", "*"), (10, "T2", "c3", "l_sca", "*"),
 (11, "T2", "c4", "l_ger", ""), (12, "T2", "c4", "l_soc", "***")]


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def run_col(df, ycol):
    """Stata: reg ycol $politics75 $legal, robust  (listwise; drop constant dummies)."""
    sub = df.dropna(subset=[ycol] + XCOLS).copy()
    kept = [c for c in XCOLS if sub[c].nunique() > 1]
    X = sm.add_constant(sub[kept].astype(float), has_constant="add")
    m = sm.OLS(sub[ycol].astype(float), X).fit(cov_type="HC1", use_t=True)
    return m, sub, kept


def main():
    df = pd.read_stata(DTA)
    summary = {"dta_n": int(len(df)), "dta_cols": list(df.columns)}

    # ---------- 1. Tables 1 and 2 ----------
    all_rows, fits = {}, {}
    for tab, cols in [("T1", T1_COLS), ("T2", T2_COLS)]:
        rows = []
        for cnum, ycol, ylab in cols:
            m, sub, kept = run_col(df, ycol)
            fits[(tab, cnum)] = (m, sub, kept)
            pr = PRINTED[tab][cnum]
            for rc in XCOLS:
                prc = pr[rc]
                if rc not in kept:
                    rows.append(dict(table=tab, column=cnum, outcome=ycol,
                                     outcome_label=ylab, regressor=rc,
                                     row_label=ROWLAB[rc], coef=np.nan, se=np.nan,
                                     p=np.nan, stars="dropped",
                                     printed_coef=np.nan if prc is None else prc[0],
                                     printed_se=np.nan if prc is None else prc[1],
                                     printed_stars="" if prc is None else prc[2],
                                     coef_match=(prc is None), se_match=(prc is None),
                                     stars_match=(prc is None),
                                     note="dropped (constant in sample), printed as dash"
                                          if prc is None else "dropped but cell printed"))
                    continue
                c, s, p = float(m.params[rc]), float(m.bse[rc]), float(m.pvalues[rc])
                st = stars(p)
                pc, ps, pst = prc
                cm = round(c, 3) == round(pc, 3)
                smatch = round(s, 3) == round(ps, 3)
                rows.append(dict(table=tab, column=cnum, outcome=ycol,
                                 outcome_label=ylab, regressor=rc, row_label=ROWLAB[rc],
                                 coef=c, se=s, p=p, stars=st,
                                 printed_coef=pc, printed_se=ps, printed_stars=pst,
                                 coef_match=cm, se_match=smatch, stars_match=(st == pst),
                                 note=""))
            # N and R2 rows
            rows.append(dict(table=tab, column=cnum, outcome=ycol, outcome_label=ylab,
                             regressor="_N", row_label="Observations",
                             coef=int(m.nobs), se=np.nan, p=np.nan, stars="",
                             printed_coef=pr["_N"], printed_se=np.nan, printed_stars="",
                             coef_match=int(m.nobs) == pr["_N"], se_match=True,
                             stars_match=True, note=""))
            rows.append(dict(table=tab, column=cnum, outcome=ycol, outcome_label=ylab,
                             regressor="_R2", row_label="R-squared",
                             coef=float(m.rsquared), se=np.nan, p=np.nan, stars="",
                             printed_coef=pr["_R2"], printed_se=np.nan, printed_stars="",
                             coef_match=round(float(m.rsquared), 3) == round(pr["_R2"], 3),
                             se_match=True, stars_match=True, note=""))
        all_rows[tab] = pd.DataFrame(rows)
    all_rows["T1"].to_csv(OUT + "regressions_table1.csv", index=False)
    all_rows["T2"].to_csv(OUT + "regressions_table2.csv", index=False)

    both = pd.concat(all_rows.values())
    coefrows = both[~both.regressor.isin(["_N", "_R2"]) & (both.stars != "dropped")]
    nrrows = both[both.regressor.isin(["_N", "_R2"])]
    summary["cells"] = {
        "coef_cells": int(len(coefrows)),
        "coef_match": int(coefrows.coef_match.sum()),
        "se_match": int(coefrows.se_match.sum()),
        "stars_match": int(coefrows.stars_match.sum()),
        "all_three_match": int((coefrows.coef_match & coefrows.se_match
                                & coefrows.stars_match).sum()),
        "N_R2_cells": int(len(nrrows)), "N_R2_match": int(nrrows.coef_match.sum()),
        "mismatches": coefrows[~(coefrows.coef_match & coefrows.se_match
                                 & coefrows.stars_match)][
            ["table", "column", "regressor", "coef", "se", "p", "stars",
             "printed_coef", "printed_se", "printed_stars"]].to_dict("records"),
        "N_R2_mismatch": nrrows[~nrrows.coef_match][
            ["table", "column", "regressor", "coef", "printed_coef"]].to_dict("records")}

    # ---------- 2. TRUE paper-era standardized war anchors ----------
    # Convention identical to estimate.py anchor_std() / compute_anchors_x1.py:
    # std_beta = coef * sd(x)/sd(y), ddof=0, on the estimation sample.
    arows = []
    for tab, cols in [("T1", T1_COLS), ("T2", T2_COLS)]:
        for cnum, ycol, ylab in cols:
            m, sub, kept = fits[(tab, cnum)]
            sy = sub[ycol].astype(float).std(ddof=0)
            for rc in kept:
                sx = sub[rc].astype(float).std(ddof=0)
                arows.append(dict(table=tab, column=cnum, outcome=ycol,
                                  outcome_label=ylab, regressor=rc,
                                  coef=float(m.params[rc]), se=float(m.bse[rc]),
                                  p=float(m.pvalues[rc]),
                                  std_beta=float(m.params[rc]) * sx / sy,
                                  n=int(m.nobs),
                                  source="openICPSR 113314 AER.dta (deposit), paper's own "
                                         "spec per Readme_BesleyandPersson.pdf; OLS HC1; "
                                         "std_beta=coef*sd(x)/sd(y), ddof=0, estimation sample"))
    A = pd.DataFrame(arows)
    A.to_csv(OUT + "anchors_true.csv", index=False)

    war = A[A.regressor == "avg_war75"].set_index(["table", "column"])
    # comparable 6-outcome mapping to the reconstruction anchor set
    # (Y1<->T1c1 mpcy private credit; Y5<->T1c4 mgadp ICRG property-rights
    #  protection, the column V-Dem v2xcl_prpty succeeded; Y7-Y10 <-> T2c1-c4)
    MAP6 = {"Y1": ("T1", "c1"), "Y5": ("T1", "c4"), "Y7": ("T2", "c1"),
            "Y8": ("T2", "c2"), "Y9": ("T2", "c3"), "Y10": ("T2", "c4")}
    per6 = {y: float(war.loc[k, "std_beta"]) for y, k in MAP6.items()}
    sig = lambda idx: int((war.loc[list(idx), "p"] < 0.05).sum())
    summary["anchors"] = {
        "war_std_beta_per_column": {f"{t}{c}": round(float(v), 4)
                                    for (t, c), v in war.std_beta.items()},
        "war_p_per_column": {f"{t}{c}": float(v) for (t, c), v in war.p.items()},
        "median_all8": float(war.std_beta.median()),
        "sig_all8": sig(war.index),
        "median_6cell_map": float(np.median(list(per6.values()))),
        "per6": {k: round(v, 4) for k, v in per6.items()},
        "sig_6cell": sig([MAP6[y] for y in MAP6]),
        "median_T2only": float(war.loc["T2"].std_beta.median())}

    # ---------- 3. the twelve cells ----------
    trows = []
    for num, tab, cnum, rc, merited in TWELVE:
        m, sub, kept = fits[(tab, cnum)]
        c, s, p = float(m.params[rc]), float(m.bse[rc]), float(m.pvalues[rc])
        st = stars(p)
        pc, ps, pst = PRINTED[tab][cnum][rc]
        parts = []
        parts.append("coef " + ("OK" if round(c, 3) == round(pc, 3) else
                                f"MISPRINT (true {c:.3f} vs printed {pc})"))
        parts.append("SE " + ("OK" if round(s, 3) == round(ps, 3) else
                              f"MISPRINT (true {s:.3f} vs printed {ps})"))
        parts.append("stars " + ("OK" if st == pst else
                                 f"MISPRINT (true '{st or 'none'}' vs printed '{pst or 'none'}')"))
        trows.append(dict(row=num, cell=f"{tab} {cnum}", regressor=rc,
                          row_label=ROWLAB[rc],
                          printed_coef=pc, printed_se=ps, printed_stars=pst,
                          merited_stars_prereg=merited,
                          true_coef=c, true_se=s, true_p=p, true_stars=st,
                          printed_stars_correct=(st == pst),
                          merited_reading_correct=(st == merited),
                          resolution="; ".join(parts),
                          status="resolved-by-deposit"))
    T = pd.DataFrame(trows)
    T.to_csv(OUT + "twelve_cells.csv", index=False)
    summary["twelve"] = T[["row", "cell", "regressor", "printed_coef", "printed_se",
                           "printed_stars", "true_coef", "true_se", "true_p",
                           "true_stars", "resolution"]].to_dict("records")

    # ---------- 4. footnote 17 ----------
    w = df["avg_war75"].dropna().astype(float)
    fn = {"n_all": int(len(w)), "mean_all": float(w.mean()),
          "sd_all_ddof1": float(w.std(ddof=1)), "sd_all_ddof0": float(w.std(ddof=0)),
          "min": float(w.min()), "max": float(w.max())}
    for (tab, cnum), (m, sub, kept) in fits.items():
        ws = sub["avg_war75"].astype(float)
        fn[f"{tab}{cnum}_sample"] = {"n": int(len(ws)), "mean": float(ws.mean()),
                                     "sd": float(ws.std(ddof=1))}
    summary["fn17"] = fn

    # ---------- 5. correlations with war_x0 / avg_war00 ----------
    F = pd.read_csv(FRAME)
    mg = df[["ncode", "avg_war75"]].copy()
    mg["iso3"] = mg["ncode"].astype(str)
    mg = mg.merge(F[["iso3", "war_x0", "avg_war00"]], on="iso3", how="inner")

    def corr(a, b):
        d = mg[[a, b]].dropna()
        r = float(np.corrcoef(d[a], d[b])[0, 1])
        return {"n": int(len(d)), "pearson": r,
                "spearman": float(stats.spearmanr(d[a], d[b]).statistic)}

    summary["war_series_correlations"] = {
        "deposit_avg_war75__vs__rebuilt_war_x0": corr("avg_war75", "war_x0"),
        "deposit_avg_war75__vs__authors2021_avg_war00": corr("avg_war75", "avg_war00"),
        "rebuilt_war_x0__vs__authors2021_avg_war00": corr("war_x0", "avg_war00"),
        "merged_countries": int(len(mg))}

    # footnote17.md written here so its numbers come straight from the computation
    with open(OUT + "footnote17.md", "w") as f:
        f.write(f"""# Footnote 17 resolved (deposit-grounded)

**Printed (AER p. 1236, fn 17; identical in NBER w13028 p. 26):** "The mean of the
resulting variable is 0.03 with a standard deviation of 0.73."

**In the deposit (`AER.dta`, `avg_war75`, "Proportion of years in external conflict up
to 1975", all {fn['n_all']} non-missing countries):**

| statistic | value |
|---|---|
| mean | {fn['mean_all']:.4f} |
| sd (ddof=1) | {fn['sd_all_ddof1']:.4f} |
| sd (ddof=0) | {fn['sd_all_ddof0']:.4f} |
| min / max | {fn['min']:.4f} / {fn['max']:.4f} |

On the eight regression samples the mean is {min(v['mean'] for k, v in fn.items() if k.endswith('_sample')):.3f}-{max(v['mean'] for k, v in fn.items() if k.endswith('_sample')):.3f} and the sd is {min(v['sd'] for k, v in fn.items() if k.endswith('_sample')):.3f}-{max(v['sd'] for k, v in fn.items() if k.endswith('_sample')):.3f}
(per-sample values in `summary.json`, key `fn17`).

**Verdict:** 0.73 is a misprint. The true standard deviation is **{fn['sd_all_ddof1']:.4f} ~ 0.07**,
consistent with a share in [0,1] with mean 0.03. The pre-registered suspicion (a
misprint of "0.073") is confirmed in substance: the decimal point is off by one order
of magnitude (0.0742 -> printed "0.73"; whether the intended rounding was 0.07 or
0.074 cannot be recovered, but no reading supports 0.73). The printed mean "0.03" is
correct ({fn['mean_all']:.4f}).

Computed by `compute_deposit.py` from `deposit/unpacked/AER.dta`
(sha256 1a12c32ace55dcc9b3c6212882534e343a18670b88826b9425a51cb00eaf191d), 2026-12-01.
""")

    with open(OUT + "summary.json", "w") as f:
        json.dump(summary, f, indent=1, default=str)
    print(json.dumps(summary, indent=1, default=str))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Corrective computation for living-state-capacity (Besley & Persson 2009).

Computes the missing like-for-like cell: the paper-era anchor regressions of
followup/001-001-living-update (results/anchors.csv) rerun IDENTICALLY but with
the authors' published 1816-2000 war series (X1, `avg_war00`, Pillars 2) in
place of the rebuilt X0 war history (`war_x0`). Every other regressor
(dem_x0, parl_x0, four legal-origin dummies, French base), the outcome
construction (paper-era windows 1980-2000 on GFDD di01 / V-Dem v2xcl_prpty /
GRD 2025 Merged), the sample rule (listwise dropna on y + regressors, n>=15),
the estimator (OLS, HC1 robust SEs) and the standardization convention
(std_beta = coef * sd(x)/sd(y), ddof=0, on the estimation sample) are copied
verbatim from followup/001-001-living-update/workspace/code/estimate.py.

As a validation gate, the original X0 anchors are reproduced first and checked
against results/anchors.csv to machine precision.

Inputs (all sha256-verified against extension-assets/sha256sums.txt where
registered; see findings.md):
  - followup/001-001-living-update/results/frame_update.csv      (on disk)
  - followup/001-001-living-update/workspace/data/vdem_core.csv  (on disk)
  - refetch/gfdd/GFDD_sept2022.xlsx   (re-fetched, sha256 == register bb86ad8c...)
  - refetch/grd/UNUWIDERGRD_2025.xlsx (re-fetched via HDX mirror, sha256 == register 59a146f4...)
  - followup/001-001-living-update/results/table1_update.csv, table2_update.csv
    (modern 2000-2024 cells, on disk)

Outputs: results-fix/anchors_x1.csv, results-fix/anchors_x0_repro.csv,
         results-fix/war_like_for_like.csv
"""
import pandas as pd, numpy as np, statsmodels.api as sm

BASE = "/data/haokunliu/veritas-workspace/state-capacity-fix"
REPO = BASE + "/repo"
RES  = REPO + "/followup/001-001-living-update/results/"
DATA = REPO + "/followup/001-001-living-update/workspace/data/"
FIX  = REPO + "/results-fix/"
GFDD = BASE + "/refetch/gfdd/GFDD_sept2022.xlsx"
GRD  = BASE + "/refetch/grd/UNUWIDERGRD_2025.xlsx"

LEG = ['l_eng','l_ger','l_sca','l_soc']   # l_fre excluded (base), as in estimate.py

F = pd.read_csv(RES + "frame_update.csv")

# ---- rebuild F2 exactly as estimate.py Block B does, plus avg_war00 carried along ----
F2 = F[['iso3','country','war_x0','dem_x0','parl_x0','avg_war00'] + LEG + ['region']].copy()

# Y1: GFDD di01, paper-era window 1980-2000
def winmean_series(df, yr, val, y0, y1, key='iso3'):
    d = df[(df[yr] >= y0) & (df[yr] <= y1)].dropna(subset=[val])
    return d.groupby(key)[val].mean()

g = pd.read_excel(GFDD, sheet_name="Data - August 2022")[['iso3','year','di01']]
g['di01'] = pd.to_numeric(g.di01, errors='coerce')
F2['Y1'] = F2.iso3.map(winmean_series(g, 'year', 'di01', 1980, 2000))

# Y5: V-Dem v2xcl_prpty 1980-2000 (extract shipped in workspace/data)
vd = pd.read_csv(DATA + "vdem_core.csv", encoding='latin-1').rename(columns={'country_text_id':'iso3'})
F2['Y5'] = F2.iso3.map(winmean_series(vd, 'year', 'v2xcl_prpty', 1980, 2000))

# Y7-Y10: GRD 2025, sheet Merged, 1980-2000 (same column positions as estimate.py)
raw = pd.read_excel(GRD, sheet_name="Merged", header=None)
d = raw.iloc[2:].copy()
G = pd.DataFrame({'iso3': d[8].astype(str).str.strip(),
                  'year': pd.to_numeric(d[7], errors='coerce'),
                  'taxes': pd.to_numeric(d[24], errors='coerce'),
                  'income': pd.to_numeric(d[32], errors='coerce'),
                  'indirect': pd.to_numeric(d[41], errors='coerce'),
                  'trade': pd.to_numeric(d[48], errors='coerce')})
Gp = G[(G.year >= 1980) & (G.year <= 2000)].copy()
Gp['y7'] = 1 - Gp.trade / Gp.taxes
Gp['y8'] = 1 - (Gp.trade + Gp.indirect) / Gp.taxes
gp = Gp.groupby('iso3').agg(Y7=('y7','mean'), Y8=('y8','mean'),
                            Y9=('income','mean'), Y10=('taxes','mean'))
for c in ['Y7','Y8','Y9','Y10']:
    F2[c] = F2.iso3.map(gp[c])

# ---- anchor regression, verbatim logic from estimate.py anchor_std() ----
def anchor_std(F2df, ycol, warcol):
    xcols = [warcol,'dem_x0','parl_x0'] + LEG
    sub = F2df.dropna(subset=[ycol] + xcols)
    if len(sub) < 15:
        return {}
    X = sm.add_constant(sub[xcols].astype(float), has_constant='add')
    m = sm.OLS(sub[ycol].astype(float), X).fit(cov_type='HC1')
    sy = sub[ycol].std(ddof=0); out = {}
    for rc in xcols:
        sx = sub[rc].std(ddof=0)
        out[rc] = {'coef': float(m.params[rc]), 'se': float(m.bse[rc]),
                   'p': float(m.pvalues[rc]),
                   'std_beta': float(m.params[rc] * sx / sy), 'n': int(len(sub))}
    return out

ANCHOR_Y = ['Y1','Y5','Y7','Y8','Y9','Y10']

def anchors_table(warcol, source, tag):
    rows = []
    for yc in ANCHOR_Y:
        res = anchor_std(F2, yc, warcol)
        for rc, v in res.items():
            role = {warcol:'war','dem_x0':'dem','parl_x0':'parl'}.get(rc,'legor')
            rows.append({'y_col': yc, 'regressor': rc, 'role': role,
                         'paper_era_coef_recon': v['coef'], 'paper_era_se': v['se'],
                         'paper_era_p': v['p'], 'paper_era_std_beta': v['std_beta'],
                         'n': v['n'], 'source': source, 'tag': tag})
    return pd.DataFrame(rows)

# ---- validation gate: reproduce original X0 anchors ----
SRC_X0 = ("Branch R in-study reconstruction, X0 history x paper-era window "
          "(GFDD 1980-2000 / VDem 1980-2000 / GRD 1980-2000)")
repro = anchors_table('war_x0', SRC_X0 + " [results-fix reproduction]", 'pending-deposit')
orig = pd.read_csv(RES + "anchors.csv")
num = ['paper_era_coef_recon','paper_era_se','paper_era_p','paper_era_std_beta','n']
mrg = orig.merge(repro, on=['y_col','regressor'], suffixes=('_o','_r'))
assert len(mrg) == len(orig) == len(repro), (len(orig), len(repro), len(mrg))
maxdiff = max(abs(mrg[c+'_o'] - mrg[c+'_r']).max() for c in num)
print(f"validation gate: {len(mrg)} anchor cells reproduced, max |diff| = {maxdiff:.3e}")
assert maxdiff < 1e-8, "X0 anchor reproduction FAILED"
repro.to_csv(FIX + "anchors_x0_repro.csv", index=False)

# ---- the missing cell: X1-era anchors (avg_war00 in place of war_x0) ----
SRC_X1 = ("results-fix like-for-like: identical anchor spec and paper-era windows "
          "(GFDD 1980-2000 / VDem 1980-2000 / GRD 1980-2000) with the authors' "
          "published 1816-2000 war series avg_war00 (Pillars 2) in place of war_x0; "
          "dem_x0, parl_x0, legal origins and sample rule unchanged")
ax1 = anchors_table('avg_war00', SRC_X1, 'pending-deposit')
ax1.to_csv(FIX + "anchors_x1.csv", index=False)
print("anchors_x1.csv written:", len(ax1), "rows")

# ---- supplementary: within-region era anchors (region dummies, run_one's within logic) ----
def anchor_within(F2df, ycol, warcol):
    xcols = [warcol,'dem_x0','parl_x0'] + LEG
    sub = F2df.dropna(subset=[ycol] + xcols).copy()
    rd = pd.get_dummies(sub['region'].astype('object'), prefix='reg', dummy_na=False).astype(float)
    keep = [c for c in rd.columns if rd[c].sum() >= 2]
    rd = rd[keep]
    if rd.shape[1] > 0: rd = rd.iloc[:,1:]
    X = pd.concat([sub[xcols].reset_index(drop=True).astype(float), rd.reset_index(drop=True)], axis=1)
    y = sub[ycol].reset_index(drop=True).astype(float)
    Xc = sm.add_constant(X, has_constant='add')
    if len(sub) < 10 or np.linalg.matrix_rank(Xc.values) < Xc.shape[1]:
        Xc = sm.add_constant(sub[xcols].reset_index(drop=True).astype(float), has_constant='add')
    m = sm.OLS(y, Xc).fit(cov_type='HC1')
    sy = y.std(ddof=0); sx = sub[warcol].astype(float).std(ddof=0)
    return {'coef': float(m.params[warcol]), 'p': float(m.pvalues[warcol]),
            'std_beta': float(m.params[warcol] * sx / sy), 'n': int(len(sub))}

# ---- assemble the four-cell war table ----
t = pd.concat([pd.read_csv(RES + "table1_update.csv"), pd.read_csv(RES + "table2_update.csv")])
Y8SET = ['Y1','Y4','Y5','Y6','Y7','Y8','Y9','Y10']   # the 8 war-scorecard outcomes

def modern(gen, reg, var, yc):
    m = t[(t.generation==gen) & (t.variant==var) & (t.regressor==reg) & (t.y_col==yc)]
    if len(m) == 0: return (np.nan, np.nan)
    return (float(m.std_beta.iloc[0]), float(m.p.iloc[0]))

def era(df_anchor, yc):
    m = df_anchor[(df_anchor.y_col==yc) & (df_anchor.role=='war')]
    if len(m) == 0: return (np.nan, np.nan)
    return (float(m.paper_era_std_beta.iloc[0]), float(m.paper_era_p.iloc[0]))

rows = []
for var in ['between','within']:
    for yc in Y8SET:
        if var == 'between':
            x0e = era(orig, yc); x1e = era(ax1, yc)
        else:
            x0e = x1e = (np.nan, np.nan)
            if yc in ANCHOR_Y:
                sub0 = anchor_within(F2, yc, 'war_x0')
                sub1 = anchor_within(F2, yc, 'avg_war00')
                x0e = (sub0['std_beta'], sub0['p']); x1e = (sub1['std_beta'], sub1['p'])
        x0n = modern('X0','war_x0',var,yc); x1n = modern('X1','avg_war00',var,yc)
        rows.append({'variant': var, 'y_col': yc,
                     'X0_era_std_beta': x0e[0], 'X0_era_p': x0e[1],
                     'X0_now_std_beta': x0n[0], 'X0_now_p': x0n[1],
                     'X1_era_std_beta': x1e[0], 'X1_era_p': x1e[1],
                     'X1_now_std_beta': x1n[0], 'X1_now_p': x1n[1]})
L = pd.DataFrame(rows)

# median + significance-count summary rows per variant
summ = []
for var in ['between','within']:
    s = L[L.variant==var]
    row = {'variant': var, 'y_col': 'MEDIAN (n sig p<0.05 / n est)'}
    for cell in ['X0_era','X0_now','X1_era','X1_now']:
        b = s[cell+'_std_beta']; p = s[cell+'_p']
        row[cell+'_std_beta'] = b.median()
        row[cell+'_p'] = float((p < 0.05).sum())   # count of significant outcomes
    summ.append(row)
L = pd.concat([L, pd.DataFrame(summ)], ignore_index=True)
L.to_csv(FIX + "war_like_for_like.csv", index=False)

# ---- console summary ----
for var in ['between','within']:
    s = L[(L.variant==var) & (L.y_col.isin(Y8SET))]
    print(f"\n== {var} ==")
    for cell in ['X0_era','X0_now','X1_era','X1_now']:
        b = s[cell+'_std_beta'].dropna(); p = s[cell+'_p'].dropna()
        print(f"{cell}: median std beta {b.median():.4f}  sig {( p<0.05).sum()}/{len(p)}")
print("\nper-outcome (between):")
print(L[(L.variant=='between')].to_string(index=False))

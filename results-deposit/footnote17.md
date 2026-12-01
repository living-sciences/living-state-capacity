# Footnote 17 resolved (deposit-grounded)

**Printed (AER p. 1236, fn 17; identical in NBER w13028 p. 26):** "The mean of the
resulting variable is 0.03 with a standard deviation of 0.73."

**In the deposit (`AER.dta`, `avg_war75`, "Proportion of years in external conflict up
to 1975", all 180 non-missing countries):**

| statistic | value |
|---|---|
| mean | 0.0302 |
| sd (ddof=1) | 0.0742 |
| sd (ddof=0) | 0.0740 |
| min / max | 0.0000 / 0.6187 |

On the eight regression samples the mean is 0.036-0.042 and the sd is 0.086-0.096
(per-sample values in `summary.json`, key `fn17`).

**Verdict:** 0.73 is a misprint. The true standard deviation is **0.0742 ~ 0.07**,
consistent with a share in [0,1] with mean 0.03. The pre-registered suspicion (a
misprint of "0.073") is confirmed in substance: the decimal point is off by one order
of magnitude (0.0742 -> printed "0.73"; whether the intended rounding was 0.07 or
0.074 cannot be recovered, but no reading supports 0.73). The printed mean "0.03" is
correct (0.0302).

Computed by `compute_deposit.py` from `deposit/unpacked/AER.dta`
(sha256 1a12c32ace55dcc9b3c6212882534e343a18670b88826b9425a51cb00eaf191d), 2026-12-01.

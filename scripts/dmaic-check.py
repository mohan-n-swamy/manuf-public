#!/usr/bin/env python3
"""DMAIC & Statistical Proof Gate (`dmaic-check.py`) — pure Python stdlib ONLY.

Subcommands:
  compare      Two-sample (or --paired) comparison: Welch/paired t, MWU/Wilcoxon, bootstrap 95% CI, P90 CI, counter, phi.
  proportions  2x2 proportions: lgamma Fisher exact test, risk diff, Wilson + Newcombe-Wilson + fast bootstrap CIs.
  power        Exact two-sample equal-variance t-distribution sample size per group (normal approx for df > 200).
  spc          XmR individuals & moving range limits (frozen --baseline-n, median/MMR robust limits), I vs mR verdicts.

Note for negative values on CLI: pass `--values=-1,2,3` or `--pre=-1,0,2` (equals form).
Exit codes:
  0  command succeeded (or --self-test passed)
  2  invalid CLI usage or malformed input
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

MIN_BASELINE_N = 20
SPC_I_FACTOR = 2.660
SPC_MR_D4 = 3.267
ROBUST_D2_MEDIAN = 0.954


def _r(x: float | None, digits: int = 10) -> float | None:
    if x is None:
        return None
    val = round(x, digits)
    return 0.0 if val == 0.0 else val


def _autocorr_threshold(n: int) -> float:
    return max(0.2, 1.96 / math.sqrt(max(1, n)))


def _norm_cdf(z: float) -> float:
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def _norm_sf_two_sided(z: float) -> float:
    return min(1.0, max(0.0, math.erfc(abs(z) / math.sqrt(2.0))))


def _norm_ppf(p: float) -> float:
    """Acklam's rational approximation to inverse standard normal CDF (error < 1.15e-9)."""
    if not (0.0 < p < 1.0):
        raise ValueError(f"probability must be in (0, 1), got {p}")
    a = (
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    )
    b = (
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    )
    c = (
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    )
    d = (
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    )
    plow = 0.02425
    phigh = 1.0 - plow
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    if p <= phigh:
        q = p - 0.5
        r = q * q
        return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
            ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0
        )
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
        (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
    )


def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_two_sided_p(t_stat: float, df: float) -> float:
    if df <= 0.0 or not math.isfinite(t_stat):
        return 1.0
    x = df / (df + t_stat * t_stat)
    return min(1.0, max(0.0, _betainc(0.5 * df, 0.5, x)))


def student_t_ppf(p_two_sided_tail: float, df: float) -> float:
    lo, hi = 0.0, 100.0
    while student_t_two_sided_p(hi, df) > p_two_sided_tail:
        hi *= 2.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if student_t_two_sided_p(mid, df) > p_two_sided_tail:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def noncentral_t_two_sided_power(ncp: float, df: int, t_crit: float) -> float:
    if df <= 0:
        return 0.0
    if df > 200:
        # Exact normal asymptotic limit for large df (instant, <1e-3 error at df>200)
        return min(1.0, max(0.0, (1.0 - _norm_cdf(t_crit - ncp)) + _norm_cdf(-t_crit - ncp)))
    k = 0.5 * df
    log_norm = -k * math.log(2.0) - math.lgamma(k)
    sd_u = math.sqrt(2.0 / float(df))
    u_lo = math.log(df) - 9.0 * sd_u - 4.0
    u_hi = math.log(df) + 7.0 * sd_u + 2.0
    steps = 160
    h = (u_hi - u_lo) / steps
    total = 0.0
    for i in range(steps):
        u = u_lo + (i + 0.5) * h
        v = math.exp(u)
        log_w = log_norm + k * u - 0.5 * v
        if log_w < -700.0:
            continue
        w = math.exp(log_w)
        s = t_crit * math.sqrt(v / df)
        p_rej = (1.0 - _norm_cdf(s - ncp)) + _norm_cdf(-s - ncp)
        total += w * p_rej
    return min(1.0, max(0.0, total * h))


def _ensure_finite(val: Any, label: str = "value") -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"non-numeric {label}: {val!r}")
    f = float(val)
    if not math.isfinite(f):
        raise ValueError(f"non-finite {label}: {val!r}")
    return f


def _parse_floats(raw: str, label: str = "values") -> list[float]:
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    if not parts:
        raise ValueError(f"empty numeric list for {label}")
    out = []
    for p in parts:
        try:
            f = float(p)
        except ValueError as e:
            raise ValueError(f"invalid number {p!r} in {label}") from e
        if not math.isfinite(f):
            raise ValueError(f"non-finite number {p!r} in {label}")
        out.append(f)
    return out


def _validate_json_floats(seq: Any, label: str) -> list[float]:
    if not isinstance(seq, list) or not seq:
        raise ValueError(f"{label} must be a non-empty JSON array")
    return [_ensure_finite(x, label) for x in seq]


def _resolve_git_head(hint: Path | None = None) -> str | None:
    cwd = hint if hint and hint.is_dir() else (hint.parent if hint else Path.cwd())
    p = subprocess.run(
        ["git", "-C", str(cwd), "rev-parse", "--verify", "HEAD^{commit}"],
        capture_output=True,
        text=True,
        check=False,
    )
    sha = p.stdout.strip() if p.returncode == 0 else ""
    return sha if len(sha) == 40 and all(c in "0123456789abcdef" for c in sha) else None


def _hash_payload(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def percentile(values: list[float], q: float) -> float:
    s = sorted(values)
    if len(s) == 1:
        return float(s[0])
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(s[lo])
    return float(s[lo] + (pos - lo) * (s[hi] - s[lo]))


def sample_sd(values: list[float]) -> float:
    return statistics.stdev(values) if len(values) >= 2 else 0.0


def lag1_autocorr(values: list[float]) -> float | None:
    if len(values) < 4:
        return None
    mu = statistics.fmean(values)
    denom = sum((x - mu) ** 2 for x in values)
    if denom == 0.0:
        return 0.0
    num = sum((values[i] - mu) * (values[i + 1] - mu) for i in range(len(values) - 1))
    return num / denom


def summarize_series(values: list[float]) -> dict[str, Any]:
    phi = lag1_autocorr(values)
    n = len(values)
    thresh = _autocorr_threshold(n)
    return {
        "n": n,
        "mean": _r(statistics.fmean(values)),
        "median": _r(statistics.median(values)),
        "p90": _r(percentile(values, 0.90)),
        "sd": _r(sample_sd(values)),
        "lag1_phi": _r(phi),
        "autocorr_threshold": _r(thresh),
        "_mean": statistics.fmean(values),
        "_median": statistics.median(values),
        "_p90": percentile(values, 0.90),
        "_phi": phi,
    }


def welch_t_test(pre: list[float], post: list[float]) -> dict[str, Any]:
    n1, n2 = len(pre), len(post)
    m1, m2 = statistics.fmean(pre), statistics.fmean(post)
    v1 = statistics.variance(pre) if n1 >= 2 else 0.0
    v2 = statistics.variance(post) if n2 >= 2 else 0.0
    se1 = v1 / n1
    se2 = v2 / n2
    se_sum = se1 + se2
    if se_sum == 0.0:
        return {"t": None, "df": float(n1 + n2 - 2), "p": None, "zero_variance": True}
    t_stat = (m2 - m1) / math.sqrt(se_sum)
    denom = (se1 * se1) / (n1 - 1) + (se2 * se2) / (n2 - 1)
    df = (se_sum * se_sum) / denom if denom > 0.0 else float(n1 + n2 - 2)
    return {"t": t_stat, "df": df, "p": student_t_two_sided_p(t_stat, df), "zero_variance": False}


def paired_t_test(diffs: list[float]) -> dict[str, Any]:
    n = len(diffs)
    m = statistics.fmean(diffs)
    sd = sample_sd(diffs)
    if sd == 0.0:
        return {"mean_diff": m, "t": None, "df": n - 1, "p": None, "zero_variance": True}
    t_stat = m / (sd / math.sqrt(n))
    return {"mean_diff": m, "t": t_stat, "df": n - 1, "p": student_t_two_sided_p(t_stat, float(n - 1)), "zero_variance": False}


def wilcoxon_signed_rank(diffs: list[float]) -> dict[str, Any]:
    nz = [d for d in diffs if d != 0.0]
    n = len(nz)
    if n == 0:
        return {"w_plus": 0.0, "w_minus": 0.0, "n_nonzero": 0, "z": 0.0, "p": 1.0}
    ranked = sorted(((abs(d), 1 if d > 0 else -1) for d in nz), key=lambda x: x[0])
    w_plus = 0.0
    w_minus = 0.0
    tie_sum = 0.0
    i = 0
    while i < n:
        j = i + 1
        while j < n and ranked[j][0] == ranked[i][0]:
            j += 1
        cnt = j - i
        avg_rank = 0.5 * ((i + 1) + j)
        for k in range(i, j):
            if ranked[k][1] > 0:
                w_plus += avg_rank
            else:
                w_minus += avg_rank
        if cnt > 1:
            tie_sum += float(cnt**3 - cnt)
        i = j
    mu = n * (n + 1) / 4.0
    var = (n * (n + 1) * (2 * n + 1)) / 24.0 - tie_sum / 48.0
    if var <= 0.0:
        return {"w_plus": w_plus, "w_minus": w_minus, "n_nonzero": n, "z": 0.0, "p": 1.0}
    sd_w = math.sqrt(var)
    diff = w_plus - mu
    cc = math.copysign(max(0.0, abs(diff) - 0.5), diff) if diff != 0.0 else 0.0
    z = cc / sd_w
    return {"w_plus": w_plus, "w_minus": w_minus, "n_nonzero": n, "z": z, "p": _norm_sf_two_sided(z)}


def mann_whitney_u(pre: list[float], post: list[float]) -> dict[str, Any]:
    n1, n2 = len(pre), len(post)
    combined = [(x, 0) for x in pre] + [(x, 1) for x in post]
    combined.sort(key=lambda item: item[0])
    n = n1 + n2
    tie_sum = 0.0
    rank_sum_post = 0.0
    i = 0
    while i < n:
        j = i + 1
        while j < n and combined[j][0] == combined[i][0]:
            j += 1
        count = j - i
        avg_rank = 0.5 * ((i + 1) + j)
        for k in range(i, j):
            if combined[k][1] == 1:
                rank_sum_post += avg_rank
        if count > 1:
            tie_sum += float(count**3 - count)
        i = j
    u_post = rank_sum_post - n2 * (n2 + 1) / 2.0
    u_pre = n1 * n2 - u_post
    u_min = min(u_pre, u_post)
    mu_u = n1 * n2 / 2.0
    tie_term = tie_sum / (n * (n - 1)) if n > 1 else 0.0
    var_u = (n1 * n2 / 12.0) * ((n + 1.0) - tie_term)
    if var_u <= 0.0:
        return {"u": u_min, "u_post": u_post, "z": 0.0, "p": 1.0}
    sd_u = math.sqrt(var_u)
    diff = u_post - mu_u
    cc = math.copysign(max(0.0, abs(diff) - 0.5), diff) if diff != 0.0 else 0.0
    z = cc / sd_u
    return {"u": u_min, "u_post": u_post, "z": z, "p": _norm_sf_two_sided(z)}


def bootstrap_diff_ci(
    pre: list[float], post: list[float], *, paired: bool = False, n_boot: int = 2000, seed: int = 42
) -> dict[str, list[float]]:
    """Return UNROUNDED 95% bootstrap CIs for mean, median, and P90 differences."""
    rng = random.Random(seed)
    n1, n2 = len(pre), len(post)
    mean_diffs = []
    med_diffs = []
    p90_diffs = []
    if paired and n1 == n2:
        diffs = [b - a for a, b in zip(pre, post)]
        for _ in range(n_boot):
            idx = [rng.randrange(n1) for _ in range(n1)]
            d_samp = [diffs[k] for k in idx]
            s1 = [pre[k] for k in idx]
            s2 = [post[k] for k in idx]
            mean_diffs.append(statistics.fmean(d_samp))
            med_diffs.append(statistics.median(d_samp))
            p90_diffs.append(percentile(s2, 0.90) - percentile(s1, 0.90))
    else:
        for _ in range(n_boot):
            s1 = [pre[rng.randrange(n1)] for _ in range(n1)]
            s2 = [post[rng.randrange(n2)] for _ in range(n2)]
            mean_diffs.append(statistics.fmean(s2) - statistics.fmean(s1))
            med_diffs.append(statistics.median(s2) - statistics.median(s1))
            p90_diffs.append(percentile(s2, 0.90) - percentile(s1, 0.90))
    return {
        "mean_diff_ci95": [percentile(mean_diffs, 0.025), percentile(mean_diffs, 0.975)],
        "median_diff_ci95": [percentile(med_diffs, 0.025), percentile(med_diffs, 0.975)],
        "p90_diff_ci95": [percentile(p90_diffs, 0.025), percentile(p90_diffs, 0.975)],
    }


def fishers_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Fast O(n) exact two-sided Fisher test via math.lgamma + relative tolerance 1e-7."""
    r1 = a + b
    c1 = a + c
    n = r1 + c + d
    if n == 0:
        return 1.0
    lg = math.lgamma
    const_log = lg(r1 + 1) + lg(n - r1 + 1) + lg(c1 + 1) + lg(n - c1 + 1) - lg(n + 1)
    log_p_obs = const_log - (lg(a + 1) + lg(r1 - a + 1) + lg(c1 - a + 1) + lg(n - r1 - c1 + a + 1))
    thresh = log_p_obs + math.log(1.0 + 1e-7)
    lo = max(0, r1 + c1 - n)
    hi = min(r1, c1)
    p_val = 0.0
    for k in range(lo, hi + 1):
        log_pk = const_log - (lg(k + 1) + lg(r1 - k + 1) + lg(c1 - k + 1) + lg(n - r1 - c1 + k + 1))
        if log_pk <= thresh:
            p_val += math.exp(log_pk)
    return min(1.0, max(0.0, p_val))


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)
    return (max(0.0, center - half), min(1.0, center + half))


def _binom_sample(rng: random.Random, n: int, p: float) -> int:
    if hasattr(rng, "binomialvariate"):
        return rng.binomialvariate(n, p)
    return sum(1 for _ in range(n) if rng.random() < p)


def _direction_eval(diff: float, ci: list[float], p90_ci: list[float], better: str) -> tuple[bool, bool, bool]:
    lo, hi = ci
    p90_lo, p90_hi = p90_ci
    if better == "lower":
        return (diff < 0.0 and hi < 0.0), (diff > 0.0 and lo > 0.0), (p90_lo > 0.0)
    return (diff > 0.0 and lo > 0.0), (diff < 0.0 and hi < 0.0), (p90_hi < 0.0)


def _single_compare(
    pre: list[float], post: list[float], *, better: str, paired: bool, alpha: float, n_boot: int, seed: int
) -> dict[str, Any]:
    pre_sum = summarize_series(pre)
    post_sum = summarize_series(post)
    mean_diff = post_sum["_mean"] - pre_sum["_mean"]
    median_diff = post_sum["_median"] - pre_sum["_median"]
    p90_diff = post_sum["_p90"] - pre_sum["_p90"]

    welch = welch_t_test(pre, post)
    boot = bootstrap_diff_ci(pre, post, paired=paired, n_boot=n_boot, seed=seed)
    ci_95 = boot["mean_diff_ci95"]
    p90_ci_95 = boot["p90_diff_ci95"]

    if paired:
        diffs = [b - a for a, b in zip(pre, post)]
        t_res = paired_t_test(diffs)
        np_res = wilcoxon_signed_rank(diffs)
        zero_variance = bool(t_res["zero_variance"])
        phi_diff = lag1_autocorr(diffs)
        autocorr_warn = phi_diff is not None and abs(phi_diff) > _autocorr_threshold(len(diffs))
        stat_clear = (not zero_variance) and (t_res["p"] < alpha) and (np_res["p"] < alpha)
    else:
        t_res = welch
        np_res = mann_whitney_u(pre, post)
        zero_variance = bool(welch["zero_variance"])
        phi_diff = None
        autocorr_warn = any(
            s["_phi"] is not None and abs(s["_phi"]) > _autocorr_threshold(s["n"])
            for s in (pre_sum, post_sum)
        )
        stat_clear = (not zero_variance) and (welch["p"] < alpha) and (np_res["p"] < alpha)

    improved_dir, regressed_dir, p90_regressed = _direction_eval(mean_diff, ci_95, p90_ci_95, better)
    p90_worse = (p90_diff > 0.0) if better == "lower" else (p90_diff < 0.0)
    p90_inconclusive = bool(p90_worse and not p90_regressed)
    return {
        "pre_sum": {k: v for k, v in pre_sum.items() if not k.startswith("_")},
        "post_sum": {k: v for k, v in post_sum.items() if not k.startswith("_")},
        "mean_diff": mean_diff,
        "median_diff": median_diff,
        "p90_diff": p90_diff,
        "ci_95": ci_95,
        "median_ci95": boot["median_diff_ci95"],
        "p90_ci95": p90_ci_95,
        "welch": welch,
        "t_res": t_res,
        "np_res": np_res,
        "phi_diff": phi_diff,
        "zero_variance": zero_variance,
        "autocorr_warn": autocorr_warn,
        "stat_clear": stat_clear,
        "improved_dir": improved_dir,
        "regressed_dir": regressed_dir,
        "p90_regressed": p90_regressed,
        "p90_inconclusive": p90_inconclusive,
    }


def run_compare(
    pre: list[float],
    post: list[float],
    *,
    better: str,
    paired: bool = False,
    alpha: float = 0.05,
    n_boot: int = 2000,
    seed: int = 42,
    counter_pre: list[float] | None = None,
    counter_post: list[float] | None = None,
    counter_better: str | None = None,
    git_hint: Path | None = None,
) -> dict[str, Any]:
    if better not in ("lower", "higher"):
        raise ValueError("compare requires --better lower|higher")
    if not (0.0 < alpha < 0.5):
        raise ValueError("alpha must satisfy 0 < alpha < 0.5")
    if n_boot < 100:
        raise ValueError("n-boot must be >= 100")
    if len(pre) < 2 or len(post) < 2:
        raise ValueError("compare requires >= 2 values in both pre and post")
    if paired and len(pre) != len(post):
        raise ValueError("--paired requires equal pre and post lengths")

    has_counter = any(x is not None for x in (counter_pre, counter_post, counter_better))
    if has_counter:
        if counter_pre is None or counter_post is None or counter_better not in ("lower", "higher"):
            raise ValueError("counter-metric requires --counter-pre, --counter-post, and --counter-better lower|higher")
        if len(counter_pre) < 2 or len(counter_post) < 2:
            raise ValueError("counter-metric requires >= 2 values in both counter-pre and counter-post")
        if paired and len(counter_pre) != len(counter_post):
            raise ValueError("--paired requires equal counter-pre and counter-post lengths")

    pri = _single_compare(pre, post, better=better, paired=paired, alpha=alpha, n_boot=n_boot, seed=seed)

    flags: list[str] = []
    if len(pre) < MIN_BASELINE_N or len(post) < MIN_BASELINE_N:
        flags.append("INSUFFICIENT_BASELINE")
    if has_counter and counter_pre is not None and counter_post is not None:
        if len(counter_pre) < MIN_BASELINE_N or len(counter_post) < MIN_BASELINE_N:
            if "INSUFFICIENT_BASELINE" not in flags:
                flags.append("INSUFFICIENT_BASELINE")
    if pri["autocorr_warn"]:
        flags.append("AUTOCORR_WARN")
    if pri["zero_variance"]:
        flags.append("ZERO_VARIANCE")
    if pri["p90_regressed"]:
        flags.append("P90_REGRESSED")
    elif pri["p90_inconclusive"]:
        flags.append("P90_INCONCLUSIVE")

    counter_out: dict[str, Any] | None = None
    counter_regressed = False
    counter_p90_inconclusive = False
    if has_counter and counter_pre is not None and counter_post is not None and counter_better is not None:
        ctr = _single_compare(
            counter_pre, counter_post, better=counter_better, paired=paired, alpha=alpha, n_boot=n_boot, seed=seed
        )
        # Noise-aware: regressed ONLY when CI strictly excludes 0 in worse direction (mean+stat OR P90 CI)
        counter_regressed = bool((ctr["stat_clear"] and ctr["regressed_dir"]) or ctr["p90_regressed"])
        counter_p90_inconclusive = bool(ctr["p90_inconclusive"] and not counter_regressed)
        if counter_regressed:
            flags.append("COUNTER_REGRESSED")
        elif counter_p90_inconclusive:
            flags.append("COUNTER_P90_INCONCLUSIVE")
        counter_out = {
            "better": counter_better,
            "n_pre": len(counter_pre),
            "n_post": len(counter_post),
            "mean_diff": _r(ctr["mean_diff"]),
            "p90_diff": _r(ctr["p90_diff"]),
            "ci_95": [_r(ctr["ci_95"][0]), _r(ctr["ci_95"][1])],
            "p90_ci_95": [_r(ctr["p90_ci95"][0]), _r(ctr["p90_ci95"][1])],
            "p": _r(ctr["t_res"]["p"]),
            "regressed": counter_regressed,
            "p90_inconclusive": counter_p90_inconclusive,
        }

    # All verdict decisions use UNROUNDED floats above
    if "INSUFFICIENT_BASELINE" in flags:
        verdict = "INSUFFICIENT_BASELINE"
    elif pri["zero_variance"]:
        verdict = "NO_CLEAR_SHIFT"
    elif counter_regressed:
        verdict = "REGRESSED"
    elif pri["stat_clear"] and pri["regressed_dir"]:
        verdict = "REGRESSED"
    elif pri["stat_clear"] and pri["improved_dir"]:
        verdict = "MEAN_P90_CONFLICT" if pri["p90_regressed"] else "IMPROVED"
    else:
        verdict = "NO_CLEAR_SHIFT"

    data_sha = _hash_payload({
        "command": "compare",
        "better": better,
        "paired": paired,
        "pre": pre,
        "post": post,
        "counter_pre": counter_pre,
        "counter_post": counter_post,
        "counter_better": counter_better,
    })

    tests_dict: dict[str, Any] = {
        "welch_t": {
            "t": _r(pri["welch"]["t"]),
            "df": _r(pri["welch"]["df"], 4),
            "p": _r(pri["welch"]["p"]),
        },
    }
    if paired:
        tests_dict["paired_t"] = {
            "mean_diff": _r(pri["t_res"]["mean_diff"]),
            "t": _r(pri["t_res"]["t"]),
            "df": pri["t_res"]["df"],
            "p": _r(pri["t_res"]["p"]),
        }
        tests_dict["wilcoxon_signed_rank"] = {
            "w_plus": _r(pri["np_res"]["w_plus"], 4),
            "w_minus": _r(pri["np_res"]["w_minus"], 4),
            "n_nonzero": pri["np_res"]["n_nonzero"],
            "z": _r(pri["np_res"]["z"]),
            "p": _r(pri["np_res"]["p"]),
        }
        tests_dict["diff_lag1_phi"] = _r(pri["phi_diff"])
    else:
        tests_dict["mann_whitney_u"] = {
            "u": _r(pri["np_res"]["u"], 4),
            "z": _r(pri["np_res"]["z"]),
            "p": _r(pri["np_res"]["p"]),
        }

    out: dict[str, Any] = {
        "command": "compare",
        "better": better,
        "verdict": verdict,
        "alpha": alpha,
        "n_pre": len(pre),
        "n_post": len(post),
        "ci_95": [_r(pri["ci_95"][0]), _r(pri["ci_95"][1])],
        "data_sha256": data_sha,
        "commit": _resolve_git_head(git_hint),
        "p90_regressed": pri["p90_regressed"],
        "p90_inconclusive": pri["p90_inconclusive"],
        "counter_p90_inconclusive": counter_p90_inconclusive,
        "zero_variance": pri["zero_variance"],
        "autocorr_warn": pri["autocorr_warn"],
        "paired": paired,
        "pre": pri["pre_sum"],
        "post": pri["post_sum"],
        "diff": {
            "mean": _r(pri["mean_diff"]),
            "median": _r(pri["median_diff"]),
            "p90": _r(pri["p90_diff"]),
            "mean_ci95": [_r(pri["ci_95"][0]), _r(pri["ci_95"][1])],
            "median_ci95": [_r(pri["median_ci95"][0]), _r(pri["median_ci95"][1])],
            "p90_ci95": [_r(pri["p90_ci95"][0]), _r(pri["p90_ci95"][1])],
        },
        "tests": tests_dict,
        "flags": flags,
        "asa_note": "p-value is never standalone proof; evaluate practical effect size, 95% CI, P90 CI, counter-metric, and baseline stability.",
    }
    if counter_out is not None:
        out["counter"] = counter_out
    return out


def run_proportions(
    pre_bad: int,
    pre_n: int,
    post_bad: int,
    post_n: int,
    *,
    better: str,
    alpha: float = 0.05,
    n_boot: int = 2000,
    seed: int = 42,
    git_hint: Path | None = None,
) -> dict[str, Any]:
    if better not in ("lower", "higher"):
        raise ValueError("proportions requires --better lower|higher")
    if not (0.0 < alpha < 0.5):
        raise ValueError("alpha must satisfy 0 < alpha < 0.5")
    if n_boot < 100:
        raise ValueError("n-boot must be >= 100")
    if pre_n <= 0 or post_n <= 0 or not (0 <= pre_bad <= pre_n) or not (0 <= post_bad <= post_n):
        raise ValueError("proportions require 0 <= bad <= n and n > 0")

    p_pre = pre_bad / pre_n
    p_post = post_bad / post_n
    risk_diff = p_post - p_pre

    w_pre = wilson_ci(pre_bad, pre_n)
    w_post = wilson_ci(post_bad, post_n)
    nw_lo = risk_diff - math.sqrt((p_post - w_post[0]) ** 2 + (w_pre[1] - p_pre) ** 2)
    nw_hi = risk_diff + math.sqrt((w_post[1] - p_post) ** 2 + (p_pre - w_pre[0]) ** 2)

    rng = random.Random(seed)
    boot_diffs = [(_binom_sample(rng, post_n, p_post) / post_n) - (_binom_sample(rng, pre_n, p_pre) / pre_n) for _ in range(n_boot)]

    p_fisher = fishers_exact_two_sided(pre_bad, pre_n - pre_bad, post_bad, post_n - post_bad)
    zero_variance = (pre_bad == 0 and post_bad == 0) or (pre_bad == pre_n and post_bad == post_n)

    flags: list[str] = []
    if pre_n < MIN_BASELINE_N or post_n < MIN_BASELINE_N:
        flags.append("INSUFFICIENT_BASELINE")
    if zero_variance:
        flags.append("ZERO_VARIANCE")

    # Decisions on UNROUNDED intervals and rates
    ci_excludes_zero = (nw_lo > 0.0) or (nw_hi < 0.0)
    improved_dir = (risk_diff < 0.0) if better == "lower" else (risk_diff > 0.0)
    regressed_dir = (risk_diff > 0.0) if better == "lower" else (risk_diff < 0.0)

    if "INSUFFICIENT_BASELINE" in flags:
        verdict = "INSUFFICIENT_BASELINE"
    elif zero_variance:
        verdict = "NO_CLEAR_SHIFT"
    elif p_fisher < alpha and ci_excludes_zero:
        verdict = "IMPROVED" if improved_dir else ("REGRESSED" if regressed_dir else "NO_CLEAR_SHIFT")
    else:
        verdict = "NO_CLEAR_SHIFT"

    ci_out = [_r(nw_lo), _r(nw_hi)]
    return {
        "command": "proportions",
        "better": better,
        "verdict": verdict,
        "alpha": alpha,
        "n_pre": pre_n,
        "n_post": post_n,
        "ci_95": ci_out,
        "data_sha256": _hash_payload({"command": "proportions", "better": better, "pre_bad": pre_bad, "pre_n": pre_n, "post_bad": post_bad, "post_n": post_n}),
        "commit": _resolve_git_head(git_hint),
        "p90_regressed": False,
        "zero_variance": zero_variance,
        "autocorr_warn": False,
        "pre": {"bad": pre_bad, "n": pre_n, "rate": _r(p_pre), "wilson_ci95": [_r(w_pre[0]), _r(w_pre[1])]},
        "post": {"bad": post_bad, "n": post_n, "rate": _r(p_post), "wilson_ci95": [_r(w_post[0]), _r(w_post[1])]},
        "risk_diff": _r(risk_diff),
        "newcombe_wilson_ci95": ci_out,
        "bootstrap_ci95": [_r(percentile(boot_diffs, 0.025)), _r(percentile(boot_diffs, 0.975))],
        "fisher_exact_p": _r(p_fisher),
        "flags": flags,
    }


def run_power(
    sd: float, delta: float, *, alpha: float = 0.05, power: float = 0.80, git_hint: Path | None = None
) -> dict[str, Any]:
    sd = _ensure_finite(sd, "sd")
    delta = _ensure_finite(delta, "delta")
    alpha = _ensure_finite(alpha, "alpha")
    power = _ensure_finite(power, "power")
    if sd <= 0.0 or delta == 0.0 or not (0.0 < alpha < 0.5) or not (0.0 < power < 1.0):
        raise ValueError("power requires finite sd > 0, delta != 0, 0 < alpha < 0.5, and 0 < power < 1")

    d = abs(delta) / sd
    if not math.isfinite(d) or d == 0.0:
        raise ValueError("effect size delta/sd underflows or overflows")

    z_a = _norm_ppf(1.0 - alpha / 2.0)
    z_b = _norm_ppf(power)
    n_normal = int(math.ceil(2.0 * ((z_a + z_b) / d) ** 2))

    # Fast exact bisection: normal approx for df > 200 (n > 101), exact noncentral-t for df <= 200
    def _pwr(n_val: int) -> float:
        df_val = 2 * n_val - 2
        if df_val > 200:
            ncp_val = d * math.sqrt(n_val / 2.0)
            return min(1.0, max(0.0, (1.0 - _norm_cdf(z_a - ncp_val)) + _norm_cdf(-z_a - ncp_val)))
        t_crit_val = student_t_ppf(alpha, float(df_val))
        ncp_val = d * math.sqrt(n_val / 2.0)
        return noncentral_t_two_sided_power(ncp_val, df_val, t_crit_val)

    if n_normal > 101:
        # Bisection around n_normal in O(log n)
        lo = max(102, int(n_normal * 0.95))
        hi = max(lo + 10, int(n_normal * 1.05) + 10)
        while _pwr(hi) < power:
            hi *= 2
        while lo < hi:
            mid = (lo + hi) // 2
            if _pwr(mid) >= power:
                hi = mid
            else:
                lo = mid + 1
        n_t = lo
    else:
        lo, hi = 2, 105
        if _pwr(hi) < power:
            lo = 102
            hi = max(200, n_normal * 2 + 10)
            while _pwr(hi) < power:
                hi *= 2
        while lo < hi:
            mid = (lo + hi) // 2
            if _pwr(mid) >= power:
                hi = mid
            else:
                lo = mid + 1
        n_t = lo

    achieved = _pwr(n_t)
    rec = max(n_t, MIN_BASELINE_N)
    return {
        "command": "power",
        "better": None,
        "verdict": "PLAN_READY",
        "alpha": alpha,
        "n_pre": 0,
        "n_post": 0,
        "ci_95": [0.0, 0.0],
        "data_sha256": _hash_payload({"command": "power", "sd": sd, "delta": delta, "alpha": alpha, "power": power}),
        "commit": _resolve_git_head(git_hint),
        "p90_regressed": False,
        "zero_variance": False,
        "autocorr_warn": False,
        "sd": sd,
        "delta": abs(delta),
        "cohens_d": _r(d),
        "target_power": power,
        "achieved_power_t": _r(achieved),
        "n_per_group_normal": n_normal,
        "n_per_group_t": n_t,
        "total_n_t": 2 * n_t,
        "recommended_n_per_group": rec,
        "recommended_total_n": 2 * rec,
        "note": "Exact noncentral-t power (df <= 200) and normal bisection (df > 200); recommended_n_per_group enforces n >= 20.",
    }


def run_spc(values: list[float], *, baseline_n: int | None = None, git_hint: Path | None = None) -> dict[str, Any]:
    if len(values) < 2:
        raise ValueError("spc requires >= 2 finite numeric values")
    m_all = len(values)
    if baseline_n is not None:
        if baseline_n < 2 or baseline_n > m_all:
            raise ValueError(f"--baseline-n must be between 2 and len(values) ({m_all}), got {baseline_n}")
        base_vals = values[:baseline_n]
    else:
        base_vals = values
        baseline_n = m_all

    base_mrs = [abs(base_vals[i] - base_vals[i - 1]) for i in range(1, len(base_vals))]
    all_mrs = [abs(values[i] - values[i - 1]) for i in range(1, m_all)]

    cl_i = statistics.fmean(base_vals)
    cl_mr = statistics.fmean(base_mrs)
    ucl_i = cl_i + SPC_I_FACTOR * cl_mr
    lcl_i = cl_i - SPC_I_FACTOR * cl_mr
    ucl_mr = SPC_MR_D4 * cl_mr

    med_i = statistics.median(base_vals)
    mmr = statistics.median(base_mrs)
    if mmr == 0.0:
        robust_avail = False
        sigma_robust = None
        ucl_i_robust = None
        lcl_i_robust = None
        rule1_i_robust_breaches: list[int] = []
    else:
        robust_avail = True
        sigma_robust = mmr / ROBUST_D2_MEDIAN
        ucl_i_robust = med_i + 3.0 * sigma_robust
        lcl_i_robust = med_i - 3.0 * sigma_robust
        rule1_i_robust_breaches = [i for i, x in enumerate(values) if x > ucl_i_robust or x < lcl_i_robust]

    rule1_i_breaches = [i for i, x in enumerate(values) if x > ucl_i or x < lcl_i]
    mr_breaches = [i + 1 for i, mr in enumerate(all_mrs) if mr > ucl_mr]  # Rule-1 only on mR

    phi = lag1_autocorr(base_vals)
    zero_variance = sample_sd(base_vals) == 0.0
    autocorr_warn = phi is not None and abs(phi) > _autocorr_threshold(baseline_n)

    flags: list[str] = []
    if baseline_n < MIN_BASELINE_N:
        flags.append("INSUFFICIENT_BASELINE")
    if autocorr_warn:
        flags.append("AUTOCORR_WARN")
    if zero_variance:
        flags.append("ZERO_VARIANCE")
    if not robust_avail:
        flags.append("ROBUST_LIMITS_UNAVAILABLE")

    if baseline_n < MIN_BASELINE_N:
        verdict = "INSUFFICIENT_BASELINE"
    elif rule1_i_breaches and mr_breaches:
        verdict = "SPECIAL_CAUSE_BOTH"
    elif rule1_i_breaches:
        verdict = "SPECIAL_CAUSE_I"
    elif mr_breaches:
        verdict = "SPECIAL_CAUSE_MR"
    else:
        verdict = "IN_CONTROL"

    return {
        "command": "spc",
        "better": None,
        "verdict": verdict,
        "alpha": 0.0027,
        "n_pre": baseline_n,
        "n_post": m_all,
        "ci_95": [_r(lcl_i), _r(ucl_i)],
        "data_sha256": _hash_payload({"command": "spc", "values": values, "baseline_n": baseline_n}),
        "commit": _resolve_git_head(git_hint),
        "p90_regressed": False,
        "zero_variance": zero_variance,
        "autocorr_warn": autocorr_warn,
        "m": m_all,
        "baseline_n": baseline_n,
        "robust_limits_available": robust_avail,
        "xmr": {
            "CL_I": _r(cl_i),
            "UCL_I": _r(ucl_i),
            "LCL_I": _r(lcl_i),
            "CL_MR": _r(cl_mr),
            "UCL_MR": _r(ucl_mr),
            "median_I": _r(med_i),
            "MMR": _r(mmr),
            "sigma_robust": _r(sigma_robust),
            "UCL_I_robust": _r(ucl_i_robust),
            "LCL_I_robust": _r(lcl_i_robust),
        },
        "breaches": {
            "rule1_I_indices": rule1_i_breaches,
            "rule1_I_robust_indices": rule1_i_robust_breaches,
            "rule1_MR_indices": mr_breaches,
            "mr_run_rules_applied": False,
        },
        "lag1_phi": _r(phi),
        "autocorr_threshold": _r(_autocorr_threshold(baseline_n)),
        "flags": flags,
    }


def self_test() -> int:
    # 0. AST check: pure stdlib ONLY
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    banned = {"scipy", "numpy", "statsmodels", "pandas"}
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    assert not (imports & banned), f"non-stdlib imports found: {imports & banned}"

    # 1. Welch's t exact check + INSUFFICIENT_BASELINE on n=10
    r1 = run_compare([float(x) for x in range(1, 11)], [float(x) for x in range(4, 14)], better="higher", seed=42)
    assert abs(r1["tests"]["welch_t"]["t"] - 2.215647) < 1e-5, r1
    assert abs(r1["tests"]["welch_t"]["p"] - 0.03984501) < 1e-6, r1
    assert r1["verdict"] == "INSUFFICIENT_BASELINE", r1

    # 2. Paired 30-unit effect -> IMPROVED (H1)
    rng_p = random.Random(101)
    base_u = [rng_p.gauss(100.0, 20.0) for _ in range(30)]
    pre_p = [u + rng_p.gauss(0.0, 0.7) for u in base_u]
    post_p = [u - 2.0 + rng_p.gauss(0.0, 0.7) for u in base_u]
    r_paired = run_compare(pre_p, post_p, better="lower", paired=True, seed=42)
    assert r_paired["verdict"] == "IMPROVED", r_paired
    assert r_paired["tests"]["paired_t"]["p"] < 1e-6 and r_paired["tests"]["wilcoxon_signed_rank"]["p"] < 1e-5, r_paired

    # 3. 10% -> 80% defect regression -> REGRESSED (C2)
    r_reg = run_proportions(3, 30, 24, 30, better="lower")
    assert r_reg["verdict"] == "REGRESSED", r_reg

    # 4. Clean n=20 false-autocorrelation rate < 10% (H2)
    rng_ac = random.Random(2026)
    ac_warns = sum(
        1 for _ in range(400)
        if (phi := lag1_autocorr([rng_ac.gauss(0.0, 1.0) for _ in range(20)])) is not None and abs(phi) > _autocorr_threshold(20)
    )
    assert ac_warns / 400 < 0.10, f"clean n=20 false autocorr rate too high: {ac_warns}/400"

    # 5. NaN / Inf / ZeroDivisionError rejected with exit 2 (H3, M6)
    for bad_arg in (
        ["compare", "--pre", "1,2,3,nan", "--post", "1,2,3,4", "--better", "lower"],
        ["spc", "--values", "1,2,3,inf"],
        ["power", "--sd", "1e300", "--delta", "1e-300"],
    ):
        assert main(bad_arg) == 2, bad_arg

    # 6. N2: Unchanged noisy counter metric over 400 runs -> REGRESSED < 5%; counter n=2 -> INSUFFICIENT_BASELINE; true P90 conflict -> MEAN_P90_CONFLICT
    rng_n2 = random.Random(777)
    pri_pre = [100.0 + (i % 3) for i in range(25)]
    pri_post = [50.0 + (i % 3) for i in range(25)]
    false_reg = 0
    for idx in range(400):
        c_pre = [rng_n2.gauss(50.0, 10.0) for _ in range(25)]
        c_post = [rng_n2.gauss(50.0, 10.0) for _ in range(25)]
        rc_n2 = run_compare(
            pri_pre, pri_post, better="lower", n_boot=300, seed=idx + 1,
            counter_pre=c_pre, counter_post=c_post, counter_better="lower",
        )
        if rc_n2["verdict"] == "REGRESSED":
            false_reg += 1
    assert false_reg / 400 < 0.05, f"noisy unchanged counter regressed too often: {false_reg}/400"

    r_ctr_small = run_compare(
        pri_pre, pri_post, better="lower",
        counter_pre=[1.0, 2.0], counter_post=[5.0, 6.0], counter_better="lower",
    )
    assert r_ctr_small["verdict"] == "INSUFFICIENT_BASELINE", r_ctr_small

    pre_m = [50.0 + ((i * 7) % 5) - 2.0 for i in range(60)]
    post_m = [68.0 + (i % 5) if i % 4 == 0 else 25.0 + (i % 3) - 1.0 for i in range(60)]
    r_p90 = run_compare(pre_m, post_m, better="lower", seed=7)
    assert r_p90["p90_regressed"] is True and r_p90["verdict"] == "MEAN_P90_CONFLICT", r_p90

    # 7. N6: Fast Fisher exact: 1215/2500 vs 1285/2500 -> p > 0.05, and n=10000 < 0.05s
    p_sym = fishers_exact_two_sided(1215, 1285, 1285, 1215)
    assert 0.0509 < p_sym < 0.0511, f"fisher 1215/2500={p_sym}"
    t0 = time.monotonic()
    p_10k = fishers_exact_two_sided(2450, 2550, 2550, 2450)
    dt_10k = time.monotonic() - t0
    assert dt_10k < 0.05 and p_10k > 0.04, f"10k fisher dt={dt_10k} p={p_10k}"

    # 8. Zero-variance valid JSON & NO_CLEAR_SHIFT (M8)
    r_zv = run_compare([5.0] * 25, [6.0] * 25, better="higher")
    assert r_zv["zero_variance"] is True and r_zv["verdict"] == "NO_CLEAR_SHIFT" and r_zv["tests"]["welch_t"]["t"] is None, r_zv
    json.dumps(r_zv, allow_nan=False)

    # 9. SPC MMR == 0 safe (M4), --baseline-n (M5), I vs mR split (M3)
    mmr0 = run_spc([5.0] * 28 + [6.0])
    assert mmr0["robust_limits_available"] is False and mmr0["xmr"]["UCL_I_robust"] is None
    assert mmr0["breaches"]["rule1_I_robust_indices"] == [], mmr0

    base24 = [10.0, 11.0, 9.0, 10.0, 11.0, 9.0, 10.0, 11.0, 9.0, 10.0, 11.0, 9.0,
              10.0, 11.0, 9.0, 10.0, 11.0, 9.0, 10.0, 11.0, 9.0, 10.0, 11.0, 9.0]
    spc_bl = run_spc(base24 + [25.0, 26.0], baseline_n=24)
    assert spc_bl["baseline_n"] == 24 and spc_bl["xmr"]["CL_I"] == 10.0
    assert spc_bl["breaches"]["rule1_I_indices"] == [24, 25]
    assert spc_bl["verdict"] in ("SPECIAL_CAUSE_I", "SPECIAL_CAUSE_BOTH"), spc_bl

    # 10. N5: Power d=3.0 -> 4 (rec 20), small-effect d=0.02 -> ~39245, d=0.01 -> ~156978 instant
    pw3 = run_power(1.0, 3.0, alpha=0.05, power=0.80)
    assert pw3["n_per_group_t"] == 4 and pw3["recommended_n_per_group"] == 20, pw3
    pw02 = run_power(1.0, 0.02, alpha=0.05, power=0.80)
    assert 39240 <= pw02["n_per_group_t"] <= 39250 and pw02["achieved_power_t"] >= 0.80, pw02
    pw01 = run_power(1.0, 0.01, alpha=0.05, power=0.80)
    assert 156970 <= pw01["n_per_group_t"] <= 156990, pw01

    # 11. N11: Unrounded decision preserves 60% drop near 5e-7 -> IMPROVED
    tiny_pre = [1.0e-6 + (i % 3) * 1.0e-7 for i in range(25)]
    tiny_post = [4.0e-7 + (i % 3) * 4.0e-8 for i in range(25)]
    r_tiny = run_compare(tiny_pre, tiny_post, better="lower", seed=11)
    assert r_tiny["verdict"] == "IMPROVED" and r_tiny["ci_95"][1] < 0.0, r_tiny

    print("dmaic-check self-test ok: 11 adversarial & textbook test groups passed (stdlib-only AST verified)")
    return 0


def _emit(result: dict[str, Any], *, as_json: bool, out_path: str | None) -> None:
    payload_str = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if out_path:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(payload_str, encoding="utf-8")
    if as_json:
        sys.stdout.write(payload_str)
        return
    cmd = result["command"]
    if cmd == "compare":
        print(f"dmaic-check compare | better={result['better']} | verdict={result['verdict']} | flags={','.join(result['flags']) or 'none'}")
        print(f"  pre : n={result['pre']['n']} mean={result['pre']['mean']} med={result['pre']['median']} p90={result['pre']['p90']} sd={result['pre']['sd']} phi={result['pre']['lag1_phi']}")
        print(f"  post: n={result['post']['n']} mean={result['post']['mean']} med={result['post']['median']} p90={result['post']['p90']} sd={result['post']['sd']} phi={result['post']['lag1_phi']}")
        print(f"  diff: mean={result['diff']['mean']} (95% CI {result['ci_95']}) | p90={result['diff']['p90']} (p90_regressed={result['p90_regressed']})")
        if result["paired"]:
            pt, wx = result["tests"]["paired_t"], result["tests"]["wilcoxon_signed_rank"]
            print(f"  test: paired t={pt['t']} p={pt['p']} | wilcoxon W+={wx['w_plus']} p={wx['p']}")
        else:
            wt, mwu = result["tests"]["welch_t"], result["tests"]["mann_whitney_u"]
            print(f"  test: welch t={wt['t']} p={wt['p']} | mwu U={mwu['u']} p={mwu['p']}")
    elif cmd == "proportions":
        print(f"dmaic-check proportions | better={result['better']} | verdict={result['verdict']} | flags={','.join(result['flags']) or 'none'}")
        print(f"  pre : {result['pre']['bad']}/{result['pre']['n']} ({result['pre']['rate']:.4f}, Wilson {result['pre']['wilson_ci95']})")
        print(f"  post: {result['post']['bad']}/{result['post']['n']} ({result['post']['rate']:.4f}, Wilson {result['post']['wilson_ci95']})")
        print(f"  diff={result['risk_diff']} | NW 95% CI={result['ci_95']} | Fisher two-sided p={result['fisher_exact_p']}")
    elif cmd == "power":
        print(f"dmaic-check power | n_per_group_t={result['n_per_group_t']} (recommended={result['recommended_n_per_group']}, normal={result['n_per_group_normal']}) | d={result['cohens_d']} power={result['achieved_power_t']}")
    elif cmd == "spc":
        x = result["xmr"]
        print(f"dmaic-check spc | verdict={result['verdict']} | m={result['m']} (baseline_n={result['baseline_n']}) | phi={result['lag1_phi']} | flags={','.join(result['flags']) or 'none'}")
        print(f"  XmR : CL_I={x['CL_I']} LCL_I={x['LCL_I']} UCL_I={x['UCL_I']} | CL_MR={x['CL_MR']} UCL_MR={x['UCL_MR']} | robust=[{x['LCL_I_robust']}, {x['UCL_I_robust']}]")
        print(f"  R1  : I={result['breaches']['rule1_I_indices']} | I_robust={result['breaches']['rule1_I_robust_indices']} | MR={result['breaches']['rule1_MR_indices']}")


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    ap = argparse.ArgumentParser(
        description="Pure-stdlib DMAIC & statistical proof checker.",
        epilog="Tip: pass negative numeric lists with '=' (e.g. --values=-1,2,3 or --pre=-2,-1,0).",
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cmp = sub.add_parser("compare", help="Compare pre vs post samples.")
    p_cmp.add_argument("--input", help="JSON file with {pre, post, better, paired?, counter_pre?, counter_post?, counter_better?}")
    p_cmp.add_argument("--pre", help="Comma-separated pre numbers")
    p_cmp.add_argument("--post", help="Comma-separated post numbers")
    p_cmp.add_argument("--better", choices=("lower", "higher"), help="Which direction is an improvement (required)")
    p_cmp.add_argument("--paired", action="store_true")
    p_cmp.add_argument("--counter-pre", help="Optional comma-separated counter-metric pre numbers")
    p_cmp.add_argument("--counter-post", help="Optional comma-separated counter-metric post numbers")
    p_cmp.add_argument("--counter-better", choices=("lower", "higher"))
    p_cmp.add_argument("--alpha", type=float, default=0.05)
    p_cmp.add_argument("--seed", type=int, default=42)
    p_cmp.add_argument("--n-boot", type=int, default=2000)
    p_cmp.add_argument("--json", action="store_true")
    p_cmp.add_argument("--out")

    p_prop = sub.add_parser("proportions", help="2x2 Fisher exact test + risk diff + Wilson/NW/bootstrap CIs.")
    p_prop.add_argument("--pre-bad", type=int, required=True)
    p_prop.add_argument("--pre-n", type=int, required=True)
    p_prop.add_argument("--post-bad", type=int, required=True)
    p_prop.add_argument("--post-n", type=int, required=True)
    p_prop.add_argument("--better", choices=("lower", "higher"), required=True)
    p_prop.add_argument("--alpha", type=float, default=0.05)
    p_prop.add_argument("--seed", type=int, default=42)
    p_prop.add_argument("--n-boot", type=int, default=2000)
    p_prop.add_argument("--json", action="store_true")
    p_prop.add_argument("--out")

    p_pow = sub.add_parser("power", help="Exact t-based minimum sample size per group.")
    p_pow.add_argument("--sd", type=float, required=True)
    p_pow.add_argument("--delta", type=float, required=True)
    p_pow.add_argument("--alpha", type=float, default=0.05)
    p_pow.add_argument("--power", type=float, default=0.80)
    p_pow.add_argument("--json", action="store_true")
    p_pow.add_argument("--out")

    p_spc = sub.add_parser("spc", help="XmR individuals + moving range limits (use --values=-1,2,3 for negatives).")
    p_spc.add_argument("--values", help="Comma-separated time-ordered values (use --values=-1,2,3 for negatives)")
    p_spc.add_argument("--input", help="JSON file with {values: [...], baseline_n?: K} or JSON array")
    p_spc.add_argument("--baseline-n", type=int, help="Freeze XmR limits on the first K values")
    p_spc.add_argument("--json", action="store_true")
    p_spc.add_argument("--out")

    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return int(e.code) if isinstance(e.code, int) else 2

    try:
        if args.cmd == "compare":
            hint = Path(args.input).resolve() if args.input else Path.cwd()
            if args.input:
                raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    raise ValueError("--input JSON must be an object")
                pre = _validate_json_floats(raw.get("pre"), "pre")
                post = _validate_json_floats(raw.get("post"), "post")
                better = args.better or raw.get("better")
                paired = bool(args.paired or raw.get("paired"))
                c_pre = _validate_json_floats(raw["counter_pre"], "counter_pre") if raw.get("counter_pre") is not None else None
                c_post = _validate_json_floats(raw["counter_post"], "counter_post") if raw.get("counter_post") is not None else None
                c_better = args.counter_better or raw.get("counter_better")
            else:
                if not args.pre or not args.post:
                    raise ValueError("compare requires --input or both --pre and --post")
                pre = _parse_floats(args.pre, "pre")
                post = _parse_floats(args.post, "post")
                better = args.better
                paired = args.paired
                c_pre = _parse_floats(args.counter_pre, "counter-pre") if args.counter_pre else None
                c_post = _parse_floats(args.counter_post, "counter-post") if args.counter_post else None
                c_better = args.counter_better
            if not better:
                raise ValueError("compare requires --better lower|higher")
            res = run_compare(
                pre, post, better=better, paired=paired,
                alpha=_ensure_finite(args.alpha, "alpha"), n_boot=args.n_boot, seed=args.seed,
                counter_pre=c_pre, counter_post=c_post, counter_better=c_better, git_hint=hint,
            )
        elif args.cmd == "proportions":
            res = run_proportions(
                args.pre_bad, args.pre_n, args.post_bad, args.post_n,
                better=args.better, alpha=_ensure_finite(args.alpha, "alpha"), n_boot=args.n_boot, seed=args.seed,
            )
        elif args.cmd == "power":
            res = run_power(args.sd, args.delta, alpha=args.alpha, power=args.power)
        elif args.cmd == "spc":
            hint = Path(args.input).resolve() if args.input else Path.cwd()
            if args.input:
                raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
                vals_raw = raw["values"] if isinstance(raw, dict) else raw
                vals = _validate_json_floats(vals_raw, "values")
                bl = args.baseline_n if args.baseline_n is not None else (raw.get("baseline_n") if isinstance(raw, dict) else None)
            elif args.values:
                vals = _parse_floats(args.values, "values")
                bl = args.baseline_n
            else:
                raise ValueError("spc requires --values or --input")
            res = run_spc(vals, baseline_n=bl, git_hint=hint)
        else:
            raise ValueError(f"unknown command {args.cmd}")
    except (OSError, KeyError, TypeError, ValueError, OverflowError, ZeroDivisionError) as e:
        print(f"dmaic-check error: {e}", file=sys.stderr)
        return 2

    _emit(res, as_json=args.json, out_path=args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

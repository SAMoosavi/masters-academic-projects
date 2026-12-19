#!/usr/bin/env python3
"""Simulations: trust curve, forgery checks, attack scenarios, handshake rate.

Writes out/results.json (merged with bench.py output), out/trust_curve.png,
out/timings.png and out/scenario.txt.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cabc import cls, curve, yeh
from cabc.hashes import H2
from cabc.protocol import Network
from cabc.trust import Trust

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def trust_curve():
    t = Trust(window=30, threshold=0.6)
    rows = []
    for i in range(1, 101):
        ok = not (50 <= i <= 60)
        t.observe(ok)
        rows.append((i, t.value(), t.allowed()))

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=150)
    ax.plot([r[0] for r in rows], [r[1] for r in rows], color="#0E5C4A", lw=2)
    ax.axhline(0.6, color="#A8701C", ls="--", lw=1.4, label="threshold 0.6")
    ax.set_xlabel("interaction")
    ax.set_ylabel("TCM")
    ax.set_ylim(0, 1)
    ax.set_title("Trust value: successes 1-49, 61-100; failures 50-60 (window 30)")
    ax.legend(loc="lower right", frameon=False)
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "trust_curve.png"))

    keys = {str(k): round(next(v for i, v, _ in rows if i == k), 4)
            for k in (1, 20, 49, 60, 70, 80, 100)}
    allowed_at = [i for i, _, ok in rows if not ok][:3]
    return {"window": 30, "threshold": 0.6, "failures": "50-60",
            "values": keys, "first_denied_interactions": allowed_at}


def forgery_checks():
    p, s = yeh.setup(42)
    R, s_id = yeh.partial_key(p, s, "dev-1", r=7)
    x, PK = yeh.set_secret(9)
    orig = yeh.sign_with_partial(p, "dev-1", PK, R, s_id, x, b"m", t=11)
    PK_fake, forged = yeh.forge(p, "dev-1", orig, b"attack", z=13, t_star=17)

    params, msk = cls.setup(2024)
    Q, d = cls.partial_key(params, msk, "dev-1", r=7)
    x2, PK2 = cls.set_secret(9)
    sig = cls.sign(params, "dev-1", PK2, d, x2, b"m", t=11)

    attempts = []
    for z in (1, 13, 12345):
        for t_star in (17, 999):
            T = curve.mul(t_star, curve.G)
            PK_fake2 = curve.mul(z, curve.G)
            h2 = H2("dev-1", PK_fake2, T)
            tau = (t_star + h2 * z) % curve.N
            attempts.append(cls.verify(params, "dev-1", Q, PK_fake2, b"attack",
                                       cls.Signature(T=T, tau=tau)))
    return {
        "yeh_valid_verifies": yeh.verify(p, "dev-1", PK, b"m", orig),
        "yeh_forged_verifies_under_fake_pk": yeh.verify(p, "dev-1", PK_fake, b"attack", forged),
        "yeh_forged_verifies_under_real_pk": yeh.verify(p, "dev-1", PK, b"attack", forged),
        "cabc_valid_verifies": cls.verify(params, "dev-1", Q, PK2, b"m", sig),
        "cabc_type1_forgery_attempts": len(attempts),
        "cabc_type1_any_accepted": any(attempts),
    }


def scenarios():
    net = Network(msk=2024)
    A, B = net.add_domain("A"), net.add_domain("B")
    da = A.enroll("dev-A1", x=111)
    db = B.enroll("dev-B1", x=222)

    out = []

    r = net.handshake(da, db, t0=100.0)
    out.append(("normal handshake at t=100", r["ok"], r["reason"]))

    late = net.handshake(da, db, t0=100.0, check_at=161.0)
    out.append(("replay 61 s later (window 30 s)", late["ok"], late["reason"]))

    forged_sig = cls.Signature(T=curve.mul(7, curve.G), tau=12345)
    bad = net.handshake(da, db, t0=100.0, sig_a=forged_sig)
    out.append(("forged signature", bad["ok"], bad["reason"]))

    for _ in range(12):
        A.trust[da.ident].observe(False)
    denied = net.handshake(da, db, t0=300.0)
    out.append(("device with 12 recent failures", denied["ok"], denied["reason"]))

    # handshake rate for a healthy device pair
    net2 = Network(msk=2024)
    A2, B2 = net2.add_domain("A"), net2.add_domain("B")
    d1, d2 = A2.enroll("dev-A1", x=111), B2.enroll("dev-B1", x=222)
    n = 30
    t0 = time.perf_counter()
    for i in range(n):
        assert net2.handshake(d1, d2, t0=float(i))["ok"]
    per = (time.perf_counter() - t0) / n * 1000

    lines = [f"{name:36s} ok={str(ok):5s} reason={reason}" for name, ok, reason in out]
    lines.append(f"handshake duration: {per:.2f} ms median-ish (30 runs, single thread)")
    lines.append("")
    lines.append("last accepted transcript:")
    for step in r["transcript"]:
        lines.append(f"  {step[0]} {step[1]} -> {step[2]} ok={step[3]}")
    with open(os.path.join(OUT, "scenario.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))

    return {"cases": [{"case": n_, "ok": ok, "reason": r_} for n_, ok, r_ in out],
            "handshake_ms": round(per, 2),
            "handshakes_per_second": round(1000 / per, 1)}


def timings_chart(res):
    keys = ["scalar_mult", "point_add", "sign", "verify"]
    vals = [res["ms_median_of_10"][k] for k in keys]
    fig, ax = plt.subplots(figsize=(6.4, 3.0), dpi=150)
    ax.barh(keys[::-1], vals[::-1], color="#0E5C4A")
    for i, v in enumerate(vals[::-1]):
        ax.text(v, i, f" {v:.2f} ms", va="center", fontsize=8, color="#16191D")
    ax.set_xlabel("milliseconds (median of 10, pure Python 3.14, this machine)")
    ax.set_title("Measured cost of the implemented operations")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "timings.png"))


def main():
    path = os.path.join(OUT, "results.json")
    res = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    res["trust_simulation"] = trust_curve()
    res["forgery"] = forgery_checks()
    res["scenarios"] = scenarios()
    timings_chart(res)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("results ->", path)


if __name__ == "__main__":
    main()

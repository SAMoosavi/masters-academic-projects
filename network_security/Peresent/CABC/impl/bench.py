#!/usr/bin/env python3
"""Measure the implemented operations and write out/results.json.

Numbers describe *this* machine and a pure-Python implementation; they are
not comparable with the paper's Raspberry Pi 3B+ / Miracl C timings.
Operation counts (scalar multiplications, point additions) are comparable.
"""
import json
import os
import platform
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cabc import cls, curve
from cabc.chain import Ledger
from cabc.hashes import H1, H2, H3

REPS = 10


def median_ms(fn, reps=REPS):
    ts = []
    for _ in range(reps):
        t = time.perf_counter()
        fn()
        ts.append((time.perf_counter() - t) * 1000)
    return statistics.median(ts)


class OpCounter:
    """Counts scalar multiplications and point additions inside cls."""
    def __init__(self):
        self.sm = 0
        self.pa = 0
        self._mul, self._add = cls.mul, cls.add

    def __enter__(self):
        def mul(k, pt):
            self.sm += 1
            return self._mul(k, pt)

        def add(p, q):
            self.pa += 1
            return self._add(p, q)

        cls.mul, cls.add = mul, add
        return self

    def __exit__(self, *a):
        cls.mul, cls.add = self._mul, self._add


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)

    params, msk = cls.setup(2024)
    Q, d = cls.partial_key(params, msk, "dev-1", r=99)
    x, PK = cls.set_secret(111)
    msg = b"facA|workshopA|dev-1|TS=100"
    sig = cls.sign(params, "dev-1", PK, d, x, msg, t=(1 << 254) + 55)
    assert cls.verify(params, "dev-1", Q, PK, msg, sig)

    with OpCounter() as c_sign:
        cls.sign(params, "dev-1", PK, d, x, msg, t=(1 << 254) + 55)
    with OpCounter() as c_verify:
        cls.verify(params, "dev-1", Q, PK, msg, sig)

    led = Ledger()
    for i in range(200):
        led.put(f"d{i}", curve.mul(i + 1, curve.G), curve.mul(i + 2, curve.G))
    t = time.perf_counter()
    for i in range(200):
        led.query(f"d{i}")
    query_us = (time.perf_counter() - t) / 200 * 1e6

    full_scalar = (1 << 255) + 123456789     # 256-bit, like every hash output
    p1, p2 = curve.mul(3, curve.G), curve.mul(5, curve.G)
    res = {
        "environment": {
            "python": platform.python_version(),
            "machine": platform.platform(),
            "processor": platform.processor() or "unknown",
            "curve": "secp256r1 (P-256), order q ~ 2^256",
        },
        "ms_median_of_10": {
            "scalar_mult": median_ms(lambda: curve.mul(full_scalar, curve.G)),
            "point_add": median_ms(lambda: curve.add(p1, p2)),
            "inversion_mod_q": median_ms(lambda: pow(123456789, -1, curve.N)),
            "H1": median_ms(lambda: H1("dev-1", Q, params.Ppub)),
            "sign": median_ms(lambda: cls.sign(params, "dev-1", PK, d, x, msg, t=(1 << 254) + 55)),
            "verify": median_ms(lambda: cls.verify(params, "dev-1", Q, PK, msg, sig)),
            "ledger_query_us": round(query_us, 2),
        },
        "ops": {
            "sign": {"scalar_mult": c_sign.sm, "point_add": c_sign.pa},
            "verify": {"scalar_mult": c_verify.sm, "point_add": c_verify.pa},
            "device_per_handshake": {"scalar_mult": c_sign.sm + 1, "point_add": 0,
                                      "note": "one scalar mult to sign plus one to build x_i*PK_j"},
        },
    }
    path = os.path.join(out, "results.json")
    if os.path.exists(path):                 # keep the sim sections
        res = {**json.load(open(path, encoding="utf-8")), **res}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

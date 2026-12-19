"""Assert-based checks; run: python tests/test_cabc.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from cabc import cls, yeh, curve
from cabc.chain import Ledger
from cabc.protocol import Network
from cabc.trust import Trust


def test_cls_roundtrip_and_binding():
    params, msk = cls.setup(12345)
    Q, d = cls.partial_key(params, msk, "dev-1", r=99)
    x, PK = cls.set_secret(777)
    msg = b"workshopA|facA|TS=1"
    sig = cls.sign(params, "dev-1", PK, d, x, msg, t=55)
    assert cls.verify(params, "dev-1", Q, PK, msg, sig)
    assert not cls.verify(params, "dev-1", Q, PK, b"other", sig)
    # a different identity cannot reuse the signature
    assert not cls.verify(params, "dev-2", Q, PK, msg, sig)
    # KGC without x cannot sign for the device: a forged d' with x' fails
    x2, PK2 = cls.set_secret(888)
    assert not cls.verify(params, "dev-1", Q, PK, msg,
                          cls.sign(params, "dev-1", PK2, d, x2, msg, t=55))


def test_yeh_is_forgeable_and_cls_is_not():
    p, s = yeh.setup(42)
    R, s_id = yeh.partial_key(p, s, "dev-1", r=7)
    x, PK = yeh.set_secret(9)
    orig = yeh.sign_with_partial(p, "dev-1", PK, R, s_id, x, b"m", t=11)
    assert yeh.verify(p, "dev-1", PK, b"m", orig)
    PK_fake, forged = yeh.forge(p, "dev-1", orig, b"attack", z=13, t_star=17)
    assert yeh.verify(p, "dev-1", PK_fake, b"attack", forged)
    assert not yeh.verify(p, "dev-1", PK, b"attack", forged)

    params, msk = cls.setup(42)
    Q, d = cls.partial_key(params, msk, "dev-1", r=7)
    x, PK = cls.set_secret(9)
    sig = cls.sign(params, "dev-1", PK, d, x, b"m", t=11)
    # the same type-I move against CABC: choose z, publish PK' = zP and try
    # tau = t + h2*z.  The h3 term is tied to Q and Ppub, not to T, so the
    # equation no longer has a scalar solution and verification fails.
    from cabc.hashes import H2
    for z in (1, 2, 12345):
        for t_star in (3, 99):
            T = curve.mul(t_star, curve.G)
            PK_fake = curve.mul(z, curve.G)
            h2 = H2("dev-1", PK_fake, T)
            tau = (t_star + h2 * z) % curve.N
            assert not cls.verify(params, "dev-1", Q, PK_fake, b"attack",
                                  cls.Signature(T=T, tau=tau))
    # tampering with the message or the public key of a valid signature fails
    assert not cls.verify(params, "dev-1", Q, curve.mul(1, curve.G), b"m", sig)


def test_trust_curve_shape():
    t = Trust()
    t.observe(True)                     # after registration / first success
    v1 = t.value()
    assert abs(v1 - 0.6667) < 1e-3
    for _ in range(19):
        t.observe(True)
    v20 = t.value()
    assert abs(v20 - 21 / 22) < 1e-3    # 0.95
    for _ in range(30):
        t.observe(True)
    before = t.value()
    for _ in range(11):
        t.observe(False)
    assert t.value() < before - 0.4
    assert not t.allowed()


def test_ledger_tamper_is_detected():
    led = Ledger()
    led.put("a", curve.G, curve.mul(2, curve.G))
    led.put("b", curve.G, curve.mul(3, curve.G))
    assert led.check() is None
    led.blocks[0].token["PK"] = curve.mul(9, curve.G)
    assert led.check() == 0


def test_cross_domain_flow_and_attacks():
    net = Network(msk=2024)
    A = net.add_domain("A")
    B = net.add_domain("B")
    dev_a = A.enroll("dev-A1", x=111)
    dev_b = B.enroll("dev-B1", x=222)

    ok = net.handshake(dev_a, dev_b, t0=100.0)
    assert ok["ok"] and ok["reason"] == "accepted"
    assert ok["session"] == curve.mul(111 * 222, curve.G)

    # replay after the tolerance window
    late = net.handshake(dev_a, dev_b, t0=100.0, check_at=100.0 + 2 * 30)
    assert not late["ok"] and late["reason"] == "timestamp-out-of-window"

    # forged signature: type-I forgery from the paper (rejected by the contract)
    params = net.params
    req_a = b"facA|workshopA|dev-A1|TS=100.0"
    real = cls.sign(params, dev_a.ident, dev_a.PK, dev_a.d, dev_a.x, req_a, t=5)
    forged = cls.Signature(T=curve.mul(7, curve.G), tau=12345)
    bad = net.handshake(dev_a, dev_b, t0=100.0, sig_a=forged)
    assert not bad["ok"] and bad["reason"] == "bad-signature"

    # low-trust device is refused before any signature verification
    for _ in range(12):
        A.trust[dev_a.ident].observe(False)
    assert not A.trust[dev_a.ident].allowed()
    denied = net.handshake(dev_a, dev_b, t0=200.0)
    assert not denied["ok"] and denied["reason"] == "trust-below-threshold"


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("ok", fn.__name__)
    print(f"{len(fns)} tests passed")

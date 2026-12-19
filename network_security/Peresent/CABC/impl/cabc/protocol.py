"""Cross-domain authentication flow (paper section 4, steps 1-10, eq. 4.1-4.4).

One shared ledger serves every domain; each domain has its own gateway.  One
KGC key pair is shared by the whole experiment, so Ppub is the same in every
domain; a per-domain KGC only needs that domain's Ppub passed to verify.
Devices never talk to the ledger: their gateway calls
SC-Verify on their behalf.  Encryption of gateway-to-gateway messages is
replaced by plain messages plus the paper's V = hash(...) integrity tag; the
report lists that as a simplification.
"""
import hashlib
import secrets
from dataclasses import dataclass

from . import cls
from .chain import Ledger, SCVerify
from .curve import G, N, mul
from .trust import Trust

DELTA = 30.0            # timestamp tolerance in seconds, as |Tnow - TS| < dT


def _tag(*parts):
    h = hashlib.sha256()
    for p in parts:
        b = p if isinstance(p, bytes) else str(p).encode()
        h.update(len(b).to_bytes(2, "big"))
        h.update(b)
    return h.digest()


@dataclass
class Device:
    ident: str
    domain: str
    x: int
    PK: tuple
    Q: tuple
    d: int


class Domain:
    def __init__(self, name, net):
        self.name = name
        self.net = net
        self.devices = {}
        self.trust = {}

    def enroll(self, ident, x=None):
        """KGC issues (Q, d); device picks x; gateway writes the token."""
        Q, d = cls.partial_key(self.net.params, self.net.msk, ident)
        x, PK = cls.set_secret(x)
        dev = Device(ident, self.name, x, PK, Q, d)
        self.devices[ident] = dev
        self.net.ledger.put(ident, Q, PK)
        t = Trust()
        t.observe(True)                     # registration counts as a good contact
        self.trust[ident] = t
        return dev


class Network:
    def __init__(self, msk=None):
        self.params, self.msk = cls.setup(msk)
        self.ledger = Ledger()
        self.contract = SCVerify(self.ledger, self.params)
        self.domains = {}

    def add_domain(self, name):
        d = Domain(name, self)
        self.domains[name] = d
        return d

    def _trust(self, dev):
        """Reputation lives with the device's home domain."""
        return self.domains[dev.domain].trust[dev.ident]

    def handshake(self, a, b, t0=0.0, check_at=None, sig_a=None, pk_a=None,
                  q_a=None, target_msk_domain="A"):
        """Run steps 1-10 for device `a` (domain A) proving itself to `b` (B)."""
        check_at = t0 if check_at is None else check_at
        tr = []
        A, B = self.domains[a.domain], self.domains[b.domain]
        s = self.params

        # step 1 - device A signs its request
        req_a = f"facA|workshopA|{a.ident}|TS={t0}".encode()
        if sig_a is None:
            sig_a = cls.sign(s, a.ident, a.PK, a.d, a.x, req_a)
        tr.append(("1", f"Dev {a.ident}", "sign(request)", True))

        # step 2 - gateway A checks the timestamp and forwards m6
        if abs(check_at - t0) > DELTA:
            return self._fail(tr, f"GW {A.name}", "timestamp-out-of-window")
        v2 = _tag("V2", a.domain, req_a, sig_a.T, sig_a.tau, 7, t0)
        tr.append(("2", f"GW {A.name}", "check TS4, forward to GW B", True))

        # step 3 - gateway B checks TS5, checks V2, looks up the token
        if abs(check_at - t0) > DELTA:
            return self._fail(tr, f"GW {B.name}", "timestamp-out-of-window")
        if v2 != _tag("V2", a.domain, req_a, sig_a.T, sig_a.tau, 7, t0):
            return self._fail(tr, f"GW {B.name}", "integrity-tag-mismatch")
        if not self._trust(a).allowed():
            return self._fail(tr, f"GW {B.name}", "trust-below-threshold")
        if self.ledger.query(a.ident) is None:
            return self._fail(tr, f"GW {B.name}", "token-missing")

        # step 4 - contract verifies the signature against the on-chain token
        ok, why = self.contract.call(a.ident, req_a, sig_a)
        if not ok:
            self._trust(a).observe(False)
            return self._fail(tr, "SC-Verify", why)
        PK_a = self.ledger.query(a.ident)["PK"]
        tr.append(("4", "SC-Verify", "verify sigma_A, return PK_A", True))

        # step 5-6 - gateway B hands PK_A to device B; B derives the session key
        key_b = mul(b.x, PK_a)
        tr.append(("5", f"Dev {b.ident}", "Key = x_B * PK_A", True))

        # step 7-8 - device B signs its request; gateway B forwards to A
        req_b = f"facB|workshopB|{b.ident}|TS={t0}".encode()
        sig_b = cls.sign(s, b.ident, b.PK, b.d, b.x, req_b)
        v4 = _tag("V4", B.name, req_b, sig_b.T, sig_b.tau, t0)
        tr.append(("7", f"Dev {b.ident}", "sign(request_B)", True))

        # step 9 - gateway A asks the contract to verify B
        if abs(check_at - t0) > DELTA:
            return self._fail(tr, f"GW {A.name}", "timestamp-out-of-window")
        if v4 != _tag("V4", B.name, req_b, sig_b.T, sig_b.tau, t0):
            return self._fail(tr, f"GW {A.name}", "integrity-tag-mismatch")
        if not self._trust(b).allowed():
            return self._fail(tr, f"GW {A.name}", "trust-below-threshold")
        ok2, why2 = self.contract.call(b.ident, req_b, sig_b)
        if not ok2:
            self._trust(b).observe(False)
            return self._fail(tr, "SC-Verify", why2)
        PK_b = self.ledger.query(b.ident)["PK"]
        tr.append(("9", "SC-Verify", "verify sigma_B, return PK_B", True))

        # step 10 - device A derives its copy of the session key
        key_a = mul(a.x, PK_b)
        same = key_a == key_b and key_a is not None
        self._trust(b).observe(True)
        self._trust(a).observe(True)
        tr.append(("10", f"Dev {a.ident}", "Key = x_A * PK_B", same))
        return {"ok": same, "reason": "accepted" if same else "session-key-mismatch",
                "session": key_a, "transcript": tr}

    @staticmethod
    def _fail(tr, actor, why):
        tr.append(("!", actor, why, False))
        return {"ok": False, "reason": why, "session": None, "transcript": tr}

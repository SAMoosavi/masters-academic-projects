"""Yeh et al.'s certificateless signature and the type-I forgery against it.

Reproduces the attack described in paper section 3.B: because the public key
enters the verification equation linearly, an attacker can choose z, publish
PK' = zP - ID*R - h1*Ppub and sign any message with tau = t + h2*z.
The identity is used as a scalar in R*ID, exactly as in eq. (3.1).
"""
import hashlib
import secrets
from dataclasses import dataclass

from .curve import G, N, add, mul
from .hashes import _int


def H1(ident, R, Ppub):
    return _int(b"YEH-H1", ident, R, Ppub)


def H2(msg, T, PK, h1):
    return _int(b"YEH-H2", msg, T, PK, h1)


def id_scalar(ident):
    """The paper multiplies R by ID; IDs are mapped into Z_q here."""
    return int.from_bytes(hashlib.sha256(ident.encode()).digest(), "big") % N


@dataclass(frozen=True)
class Params:
    Ppub: tuple


@dataclass(frozen=True)
class Signature:
    T: tuple
    R: tuple
    tau: int


def setup(msk=None):
    s = msk if msk is not None else secrets.randbelow(N - 1) + 1
    return Params(Ppub=mul(s, G)), s


def partial_key(params, msk, ident, r=None):
    """s_ID = r*ID + s*h1 mod q (eq. 3.1)."""
    r = r if r is not None else secrets.randbelow(N - 1) + 1
    R = mul(r, G)
    h1 = H1(ident, R, params.Ppub)
    s_id = (r * id_scalar(ident) + msk * h1) % N
    return R, s_id


def set_secret(x=None):
    x = x if x is not None else secrets.randbelow(N - 1) + 1
    return x, mul(x, G)


def sign_with_partial(params, ident, PK, R, s_id, x, msg, t=None):
    t = t if t is not None else secrets.randbelow(N - 1) + 1
    T = mul(t, G)
    h1 = H1(ident, R, params.Ppub)
    h2 = H2(msg, T, PK, h1)
    tau = (t + h2 * (x + s_id)) % N
    return Signature(T=T, R=R, tau=tau)


def verify(params, ident, PK, msg, sig):
    """tau*P == T + h2*(PK + ID*R + h1*Ppub)  (eq. 3.3)."""
    h1 = H1(ident, sig.R, params.Ppub)
    h2 = H2(msg, sig.T, PK, h1)
    right = add(sig.T, mul(h2, add(add(PK, mul(id_scalar(ident), sig.R)),
                                  mul(h1, params.Ppub))))
    return mul(sig.tau, G) == right


def forge(params, ident, observed_sig, msg_star, z=None, t_star=None):
    """Type-I forgery: replace the public key, sign any message.

    observed_sig only supplies R, which is public on the wire.
    """
    z = z if z is not None else secrets.randbelow(N - 1) + 1
    t_star = t_star if t_star is not None else secrets.randbelow(N - 1) + 1
    R = observed_sig.R
    h1 = H1(ident, R, params.Ppub)
    PK_fake = add(add(mul(z, G), neg_mul(id_scalar(ident), R)), neg_mul(h1, params.Ppub))
    T = mul(t_star, G)
    h2 = H2(msg_star, T, PK_fake, h1)
    tau = (t_star + h2 * z) % N
    return PK_fake, Signature(T=T, R=R, tau=tau)


def neg_mul(k, pt):
    return mul((-k) % N, pt)

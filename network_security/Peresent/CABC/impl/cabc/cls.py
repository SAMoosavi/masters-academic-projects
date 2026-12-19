"""The proposed certificateless signature (paper section 3.C, eq. 3.4-3.6).

Entities: KGC (holds the master key), signer (holds a partial key d and its own
secret x), verifier (holds ID, Q, PK and params).

Note on eq. (3.6): the printed verification equation is missing the factor h3
on the last term.  The paper's own correctness derivation and Algorithm 2
(line 13) both read  tau*T = h2*(T+PK) + h3*(Q + h1*Ppub), and that is what is
implemented here.
"""
import secrets
from dataclasses import dataclass

from .curve import G, N, add, mul
from .hashes import H1, H2, H3


@dataclass(frozen=True)
class Params:
    """Public system parameters: {q, G, P, Ppub, H1, H2, H3}."""
    Ppub: tuple


@dataclass(frozen=True)
class Signature:
    T: tuple
    tau: int


def setup(msk=None):
    """System initialisation: returns (params, master key)."""
    s = msk if msk is not None else secrets.randbelow(N - 1) + 1
    return Params(Ppub=mul(s, G)), s


def partial_key(params, msk, ident, r=None):
    """KGC side: Q = rP, h1 = H1(ID, Q, Ppub), d = (r + h1*s) mod q."""
    r = r if r is not None else secrets.randbelow(N - 1) + 1
    Q = mul(r, G)
    h1 = H1(ident, Q, params.Ppub)
    return Q, (r + h1 * msk) % N


def set_secret(x=None):
    """Signer side: secret value x and public key PK = xP."""
    x = x if x is not None else secrets.randbelow(N - 1) + 1
    return x, mul(x, G)


def sign(params, ident, PK, d, x, msg, t=None):
    """Sign: T = tP, h2 = H2(ID, PK, T), h3 = H3(msg, ID, PK, T, Ppub),
    tau = t^-1 * (h2*(t + x) + h3*d) mod q."""
    t = t if t is not None else secrets.randbelow(N - 1) + 1
    T = mul(t, G)
    h2 = H2(ident, PK, T)
    h3 = H3(msg, ident, PK, T, params.Ppub)
    tau = pow(t, -1, N) * (h2 * (t + x) + h3 * d) % N
    return Signature(T=T, tau=tau)


def verify(params, ident, Q, PK, msg, sig):
    """Verify: tau*T == h2*(T + PK) + h3*(Q + h1*Ppub)."""
    h1 = H1(ident, Q, params.Ppub)
    h2 = H2(ident, PK, sig.T)
    h3 = H3(msg, ident, PK, sig.T, params.Ppub)
    left = mul(sig.tau, sig.T)
    if left is None:
        return False
    right = add(mul(h2, add(sig.T, PK)),
                mul(h3, add(Q, mul(h1, params.Ppub))))
    return left == right

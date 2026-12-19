"""Elliptic-curve arithmetic over secp256r1 (P-256).

The paper works in an additive cyclic group G of prime order q.  P-256 is a
concrete G of that shape, so every equation in the paper maps one-to-one onto
this module.  Affine points are (x, y) tuples; the identity is None.
"""
P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
A = P - 3
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
GX = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
GY = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
G = (GX, GY)
INF = None


def on_curve(pt):
    if pt is None:
        return True
    x, y = pt
    return (y * y - (x * x * x + A * x + B)) % P == 0


def neg(pt):
    return None if pt is None else (pt[0], (-pt[1]) % P)


def add(p1, p2):
    """Affine point addition."""
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P == 0:
            return None
        lam = (3 * x1 * x1 + A) * pow(2 * y1, -1, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (lam * lam - x1 - x2) % P
    return (x3, (lam * (x1 - x3) - y1) % P)


def _dbl(X, Y, Z):
    """Jacobian doubling (a = -3)."""
    if Z == 0 or Y == 0:
        return 0, 1, 0
    delta = Z * Z % P
    gamma = Y * Y % P
    beta = X * gamma % P
    alpha = 3 * (X - delta) * (X + delta) % P
    X3 = (alpha * alpha - 8 * beta) % P
    Z3 = ((Y + Z) ** 2 - gamma - delta) % P
    Y3 = (alpha * (4 * beta - X3) - 8 * gamma * gamma) % P
    return X3, Y3, Z3


def _add_mixed(X1, Y1, Z1, x2, y2):
    """Jacobian + affine addition."""
    if Z1 == 0:
        return x2, y2, 1
    z1z1 = Z1 * Z1 % P
    u2 = x2 * z1z1 % P
    s2 = y2 * Z1 * z1z1 % P
    h = (u2 - X1) % P
    r = (s2 - Y1) % P
    if h == 0:
        if r == 0:
            return _dbl(X1, Y1, Z1)
        return 0, 1, 0
    hh = h * h % P
    hhh = h * hh % P
    v = X1 * hh % P
    X3 = (r * r - hhh - 2 * v) % P
    Y3 = (r * (v - X3) - Y1 * hhh) % P
    Z3 = Z1 * h % P
    return X3, Y3, Z3


def mul(k, pt):
    """Scalar multiplication k*pt (double-and-add, Jacobian internals)."""
    k %= N
    if k == 0 or pt is None:
        return None
    X, Y, Z = pt[0], pt[1], 1
    for bit in bin(k)[3:]:      # the leading 1 bit is already loaded into (X, Y, Z)
        X, Y, Z = _dbl(X, Y, Z)
        if bit == "1":
            X, Y, Z = _add_mixed(X, Y, Z, pt[0], pt[1])
    if Z == 0:
        return None
    zinv = pow(Z, -1, P)
    z2 = zinv * zinv % P
    return (X * z2 % P, Y * z2 * zinv % P)


def encode(pt):
    """Compressed SEC1 encoding; the only point form that enters a hash."""
    if pt is None:
        return b"\x00"
    return bytes([2 + (pt[1] & 1)]) + pt[0].to_bytes(32, "big")

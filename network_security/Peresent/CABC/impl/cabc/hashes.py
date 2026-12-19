"""Domain-separated hashes H1, H2, H3 mapping onto Z_q (paper section 3.C)."""
import hashlib

from .curve import N, encode


def _int(tag, *parts):
    h = hashlib.sha256(tag)
    for p in parts:
        if isinstance(p, (bytes, bytearray)):
            b = bytes(p)
        elif isinstance(p, int):
            b = p.to_bytes(32, "big")
        elif isinstance(p, str):
            b = p.encode()
        else:                       # curve point
            b = encode(p)
        h.update(len(b).to_bytes(2, "big"))
        h.update(b)
    return int.from_bytes(h.digest(), "big") % N


def H1(ident, Q, Ppub):
    return _int(b"CABC-H1", ident, Q, Ppub)


def H2(ident, PK, T):
    return _int(b"CABC-H2", ident, PK, T)


def H3(msg, ident, PK, T, Ppub):
    return _int(b"CABC-H3", msg, ident, PK, T, Ppub)

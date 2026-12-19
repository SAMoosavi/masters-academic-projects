"""Minimal append-only ledger plus the SC-Verify contract (Algorithm 2).

Not Hyperledger Fabric: this is a hash-chained list with the same interface the
protocol needs (put token, query token, verify signature), so the flow and its
trust assumptions are reproducible on one machine.
"""
import hashlib
import json
import time
from dataclasses import dataclass

from . import cls


@dataclass
class Block:
    index: int
    ts: float
    token: dict
    prev: str
    digest: str


class Ledger:
    def __init__(self):
        self.blocks = []

    def _digest(self, prev, index, token):
        body = json.dumps({"i": index, "t": token}, sort_keys=True).encode()
        return hashlib.sha256(prev.encode() + body).hexdigest()

    def put(self, ident, Q, PK):
        prev = self.blocks[-1].digest if self.blocks else "0" * 64
        index = len(self.blocks)
        token = {"ID": ident, "Q": Q, "PK": PK}
        blk = Block(index, time.time(), token, prev, self._digest(prev, index, token))
        self.blocks.append(blk)
        return blk

    def query(self, ident):
        """Latest token for an identity, read straight from the chain."""
        for blk in reversed(self.blocks):
            if blk.token.get("ID") == ident:
                return blk.token
        return None

    def check(self):
        """Return the index of the first block whose hash no longer matches."""
        prev = "0" * 64
        for blk in self.blocks:
            if blk.prev != prev or blk.digest != self._digest(prev, blk.index, blk.token):
                return blk.index
            prev = blk.digest
        return None


class SCVerify:
    """Smart contract: token lookup + certificateless verification."""

    def __init__(self, ledger, params):
        self.ledger = ledger
        self.params = params

    def call(self, ident, msg, sig):
        token = self.ledger.query(ident)
        if token is None:
            return False, "token-missing"
        ok = cls.verify(self.params, ident, token["Q"], token["PK"], msg, sig)
        return ok, "verified" if ok else "bad-signature"

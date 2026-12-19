"""Trust-value access control (paper section 4.F, eq. 4.8-4.10).

TCM = E[Beta(a+1, b+1)] * Punish,  Punish = 1 - b_recent / total_recent.
`window` is the paper's "recent visits" horizon, which the paper does not
specify numerically; 30 is our choice and is reported as such.
"""
from collections import deque


class Trust:
    def __init__(self, window=30, threshold=0.6):
        self.a = 0                 # successful accesses (alpha)
        self.b = 0                 # malicious accesses (beta)
        self.recent = deque(maxlen=window)
        self.threshold = threshold

    def observe(self, ok):
        if ok:
            self.a += 1
        else:
            self.b += 1
        self.recent.append(ok)

    def expectation(self):
        """E(p) = (a+1) / ((a+1) + (b+1))   (eq. 4.8)"""
        return (self.a + 1) / (self.a + self.b + 2)

    def punish(self):
        """Punish(b) = 1 - b_recent / total_recent   (eq. 4.9)"""
        if not self.recent:
            return 1.0
        bad = sum(1 for ok in self.recent if not ok)
        return 1.0 - bad / len(self.recent)

    def value(self):
        """TCM = E(p) * Punish   (eq. 4.10)"""
        return self.expectation() * self.punish()

    def allowed(self):
        return self.value() >= self.threshold

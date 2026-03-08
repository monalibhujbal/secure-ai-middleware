from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ECPoint:
    x: int
    y: int


class EllipticCurve:
    def __init__(self, a: int, b: int, p: int) -> None:
        self.a = a
        self.b = b
        self.p = p

    def is_on_curve(self, point: Optional[ECPoint]) -> bool:
        if point is None:
            return True
        left = (point.y * point.y) % self.p
        right = (point.x * point.x * point.x + self.a * point.x + self.b) % self.p
        return left == right

    def _inv(self, x: int) -> int:
        return pow(x, -1, self.p)

    def add(self, p1: Optional[ECPoint], p2: Optional[ECPoint]) -> Optional[ECPoint]:
        if p1 is None:
            return p2
        if p2 is None:
            return p1

        if p1.x == p2.x and (p1.y + p2.y) % self.p == 0:
            return None

        if p1 == p2:
            slope = (3 * p1.x * p1.x + self.a) * self._inv(2 * p1.y % self.p)
        else:
            slope = (p2.y - p1.y) * self._inv((p2.x - p1.x) % self.p)

        slope %= self.p
        x3 = (slope * slope - p1.x - p2.x) % self.p
        y3 = (slope * (p1.x - x3) - p1.y) % self.p
        return ECPoint(x=x3, y=y3)

    def scalar_mul(self, k: int, point: Optional[ECPoint]) -> Optional[ECPoint]:
        result = None
        addend = point

        while k > 0:
            if k & 1:
                result = self.add(result, addend)
            addend = self.add(addend, addend)
            k >>= 1
        return result

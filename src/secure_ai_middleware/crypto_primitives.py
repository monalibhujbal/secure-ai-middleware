from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from typing import Optional, Tuple


def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def mod_inverse(a: int, m: int) -> int:
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        raise ValueError("Inverse does not exist")
    return x % m


def hash_with_salt(value: str, salt: Optional[str] = None, algo: str = "sha256") -> Tuple[str, str]:
    salt_value = salt or secrets.token_hex(16)
    digest = hashlib.new(algo)
    digest.update((salt_value + value).encode("utf-8"))
    return digest.hexdigest(), salt_value


def hmac_sha256(message: str, key: str) -> str:
    return hmac.new(key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()


def secure_nonce(length: int = 16) -> str:
    return secrets.token_hex(length)


# Educational-only small RSA helpers.
def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def _random_prime(low: int = 200, high: int = 500) -> int:
    while True:
        candidate = secrets.randbelow(high - low) + low
        if _is_prime(candidate):
            return candidate


@dataclass
class RSAKeyPair:
    n: int
    e: int
    d: int


def generate_rsa_keypair() -> RSAKeyPair:
    p = _random_prime()
    q = _random_prime()
    while q == p:
        q = _random_prime()

    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    if gcd(e, phi) != 1:
        e = 17
    d = mod_inverse(e, phi)
    return RSAKeyPair(n=n, e=e, d=d)


def rsa_encrypt(message_int: int, n: int, e: int) -> int:
    return pow(message_int, e, n)


def rsa_decrypt(cipher_int: int, n: int, d: int) -> int:
    return pow(cipher_int, d, n)

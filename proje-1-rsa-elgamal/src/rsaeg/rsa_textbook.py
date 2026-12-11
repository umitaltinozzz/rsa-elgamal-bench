"""Yalın RSA: anahtar üretimi, şifreleme, CRT'li ve CRT'siz deşifreleme."""

import math
from dataclasses import dataclass

from .primes import random_prime


@dataclass(frozen=True)
class RSAPublicKey:
    n: int
    e: int


@dataclass(frozen=True)
class RSAPrivateKey:
    n: int
    e: int
    d: int
    p: int
    q: int
    dp: int
    dq: int
    qinv: int

    @property
    def public(self) -> RSAPublicKey:
        return RSAPublicKey(self.n, self.e)


def keygen(bits: int, e: int = 65537) -> RSAPrivateKey:
    half = bits // 2
    while True:
        p = random_prime(half)
        q = random_prime(bits - half)
        # FIPS 186-5: |p - q| > 2^(bits/2 - 100)  -> Fermat çarpanlara ayırmaya karşı
        if abs(p - q) <= 1 << (half - 100):
            continue
        if math.gcd(e, p - 1) != 1 or math.gcd(e, q - 1) != 1:
            continue
        n = p * q
        phi = (p - 1) * (q - 1)  # Euler fonksiyonu ø(n)
        d = pow(e, -1, phi)
        return RSAPrivateKey(n, e, d, p, q, d % (p - 1), d % (q - 1), pow(q, -1, p))


def from_factors(p: int, q: int, e: int = None, d: int = None) -> RSAPrivateKey:
    """Verilen asallardan anahtar kurar (küçük sayılarla elle takip edilebilen örnekler için)."""
    n = p * q
    phi = (p - 1) * (q - 1)  # Euler fonksiyonu ø(n)
    if d is None:
        d = pow(e, -1, phi)
    if e is None:
        e = pow(d, -1, phi)
    return RSAPrivateKey(n, e, d, p, q, d % (p - 1), d % (q - 1), pow(q, -1, p))


def encrypt(pk: RSAPublicKey, m: int) -> int:
    if not 0 <= m < pk.n:
        raise ValueError("mesaj 0 <= m < n olmalı")
    return pow(m, pk.e, pk.n)


def decrypt(sk: RSAPrivateKey, c: int, crt: bool = True) -> int:
    if not crt:
        return pow(c, sk.d, sk.n)
    # Garner: iki yarım boyutlu üs alma + birleştirme
    m1 = pow(c, sk.dp, sk.p)
    m2 = pow(c, sk.dq, sk.q)
    h = (sk.qinv * (m1 - m2)) % sk.p
    return m2 + h * sk.q


def int_size_bytes(x: int) -> int:
    return (x.bit_length() + 7) // 8

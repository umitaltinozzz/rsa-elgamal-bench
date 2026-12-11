"""Yalın ElGamal, RFC 7919 güvenli asal grupları üzerinde.

Mesaj kodlaması: m in [1, q]; m karesel kalan ise m, değilse p - m kullanılır.
Böylece tüm değerler q mertebeli alt grupta kalır (DDH varsayımı geçerli olur).

Üs uzunluğu:
  - short=False: x, k  in [1, q-1]  (tam boy, ~p kadar bit)
  - short=True : x, k  RFC 7919'un önerdiği kısa uzunlukta (225/275/325 bit)
"""

import secrets
from dataclasses import dataclass

from .groups import G, P, SHORT_EXPONENT_BITS, q_of


@dataclass(frozen=True)
class ElGamalPublicKey:
    p: int
    g: int
    y: int
    exp_bits: int  # şifrelemede kullanılacak rastgele k'nin bit uzunluğu


@dataclass(frozen=True)
class ElGamalPrivateKey:
    p: int
    g: int
    y: int
    x: int
    exp_bits: int

    @property
    def public(self) -> ElGamalPublicKey:
        return ElGamalPublicKey(self.p, self.g, self.y, self.exp_bits)


def _random_exponent(q: int, exp_bits: int) -> int:
    while True:
        k = secrets.randbits(exp_bits)
        if 1 <= k < q:
            return k


def keygen(bits: int, short: bool = False) -> ElGamalPrivateKey:
    """Sabit grup kullanıldığı için anahtar üretimi = rastgele x seçip y = g^x hesaplamak."""
    p = P[bits]
    q = q_of(p)
    exp_bits = SHORT_EXPONENT_BITS[bits] if short else q.bit_length()
    x = _random_exponent(q, exp_bits)
    return ElGamalPrivateKey(p, G, pow(G, x, p), x, exp_bits)


def jacobi(a: int, n: int) -> int:
    """Jacobi sembolü (n tek). n asal ise Legendre sembolüne eşittir.
    O(k^2) maliyetlidir; pow(a, q, p) ile kontrol etmek tam bir üs alma (O(k^3)) olurdu."""
    a %= n
    result = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0


def encode(p: int, m: int) -> int:
    q = q_of(p)
    if not 1 <= m <= q:
        raise ValueError("mesaj 1 <= m <= q olmalı")
    return m if jacobi(m, p) == 1 else p - m


def decode(p: int, a: int) -> int:
    return a if a <= q_of(p) else p - a


def precompute(pk: ElGamalPublicKey):
    """Çevrim dışı aşama: mesajdan bağımsız (g^k, y^k) çifti. Her çift yalnızca BİR kez kullanılmalı."""
    k = _random_exponent(q_of(pk.p), pk.exp_bits)
    return pow(pk.g, k, pk.p), pow(pk.y, k, pk.p)


def encrypt(pk: ElGamalPublicKey, m: int, pre=None, k: int = None):
    """pre verilirse çevrim içi maliyet tek bir modüler çarpmadır.
    k parametresi yalnızca testler içindir; normalde her şifrelemede rastgele seçilir."""
    a = encode(pk.p, m)
    if pre is not None:
        c1, s = pre
    else:
        if k is None:
            k = _random_exponent(q_of(pk.p), pk.exp_bits)
        c1, s = pow(pk.g, k, pk.p), pow(pk.y, k, pk.p)
    return c1, (a * s) % pk.p


def decrypt(sk: ElGamalPrivateKey, ct) -> int:
    c1, c2 = ct
    s = pow(c1, sk.x, sk.p)
    return decode(sk.p, (c2 * pow(s, -1, sk.p)) % sk.p)

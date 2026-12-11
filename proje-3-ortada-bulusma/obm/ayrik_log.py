"""Ayrık logaritma: a^x = y (mod q) verildiğinde x'i bulmak.

Kaba kuvvet       : a^0, a^1, a^2, ... sırayla denenir          -> en fazla N adım
Baby-step giant-step (Shanks, 1971), bir ortada buluşma algoritması:
    m = ⌈√N⌉ seçilir ve x = i·m + j yazılır (0 ≤ i, j < m).
    Bebek adımları : a^j değerleri tabloya yazılır               (m adım, m bellek)
    Dev adımlar    : y · (a^-m)^i hesaplanır, tabloda aranır    (en fazla m adım)
    Eşleşme a^j = y · a^(-i·m) ise x = i·m + j.
Toplam ~2√N adım. N, x'in alabileceği değerlerin sayısıdır: x kısa seçilmişse
N = 2^(x'in bit uzunluğu) olur ve saldırı buna göre ucuzlar.
"""

import math
import secrets

from sympy import isprime


def kaba_kuvvet(a: int, y: int, q: int, N: int):
    """(x, adım sayısı) döndürür."""
    deger = 1
    for x in range(N):
        if deger == y:
            return x, x + 1
        deger = deger * a % q
    return None, N


def bebek_dev_adim(a: int, y: int, q: int, N: int):
    """(x, adım sayısı, tablo boyutu) döndürür."""
    m = math.isqrt(N - 1) + 1
    tablo = {}
    deger = 1
    for j in range(m):                       # bebek adımları
        tablo.setdefault(deger, j)
        deger = deger * a % q
    carpan = pow(a, -m, q)                   # a^(-m)
    g = y
    for i in range(m):                       # dev adımlar
        if g in tablo:
            return i * m + tablo[g], m + i + 1, len(tablo)
        g = g * carpan % q
    return None, 2 * m, len(tablo)


def guvenli_asal_ve_kok(bit: int):
    """q = 2r + 1 (r asal) biçiminde rastgele asal ve bir ilkel kök a döndürür."""
    while True:
        r = secrets.randbits(bit - 1) | (3 << (bit - 3)) | 1  # en üst iki bit 1: q, 2^bit değerine yakın olur
        q = 2 * r + 1
        if isprime(r) and isprime(q):
            break
    for a in range(2, q):
        if pow(a, 2, q) != 1 and pow(a, r, q) != 1:
            return q, a

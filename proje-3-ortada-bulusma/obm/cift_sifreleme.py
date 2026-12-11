"""Çift şifreleme ve ona karşı ortada buluşma saldırısı.

Şifre olarak gerçek AES kullanılır, ama anahtarın yalnızca k biti bilinmiyor kabul
edilir (anahtar = k bitlik sayı). Böylece deneyler kısa sürer; algoritmanın davranışı
gerçek anahtar boyutlarıyla aynıdır.

Çift şifreleme:  C = E(k2, E(k1, P))
Kaba kuvvet   :  bütün (k1, k2) çiftleri denenir         -> yaklaşık 2^(2k) işlem
Ortada buluşma:  E(k1, P) tablosu + D(k2, C) ile eşleştirme -> yaklaşık 2 * 2^k işlem, 2^k bellek
"""

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BLOK = 16


def _anahtar(k: int) -> bytes:
    return k.to_bytes(16, "big")


def sifrele(k: int, blok: bytes) -> bytes:
    return Cipher(algorithms.AES(_anahtar(k)), modes.ECB()).encryptor().update(blok)


def coz(k: int, blok: bytes) -> bytes:
    return Cipher(algorithms.AES(_anahtar(k)), modes.ECB()).decryptor().update(blok)


def cift_sifrele(k1: int, k2: int, blok: bytes) -> bytes:
    return sifrele(k2, sifrele(k1, blok))


def kaba_kuvvet(bit: int, P: bytes, C: bytes, P2: bytes, C2: bytes):
    """Bütün anahtar çiftlerini dener. (k1, k2, AES işlem sayısı) döndürür."""
    islem = 0
    for k1 in range(2**bit):
        ara = sifrele(k1, P)
        islem += 1
        for k2 in range(2**bit):
            islem += 1
            if sifrele(k2, ara) == C and cift_sifrele(k1, k2, P2) == C2:
                return k1, k2, islem
    return None, None, islem


def ortada_bulusma(bit: int, P: bytes, C: bytes, P2: bytes, C2: bytes):
    """1) Her k1 için E(k1, P) hesaplanıp tabloya yazılır.
    2) Her k2 için D(k2, C) hesaplanır; tabloda varsa aday bulunmuştur.
    3) Aday, ikinci bir (P2, C2) çiftiyle doğrulanır (yanlış eşleşmeleri elemek için).
    (k1, k2, AES işlem sayısı, tablo boyutu) döndürür."""
    tablo = {}
    islem = 0
    for k1 in range(2**bit):
        tablo.setdefault(sifrele(k1, P), []).append(k1)
        islem += 1
    for k2 in range(2**bit):
        islem += 1
        for k1 in tablo.get(coz(k2, C), ()):
            if cift_sifrele(k1, k2, P2) == C2:
                return k1, k2, islem, len(tablo)
    return None, None, islem, len(tablo)

"""Diffie-Hellman anahtar değişimi.

Yaygın gösterimle (Stallings): herkesin bildiği büyük asal q ve ilkel kök a.
Her kullanıcı gizli bir x seçer, açık anahtarı y = a^x mod q olur.
İki taraf ortak anahtarı K = (karşı tarafın y'si)^(kendi x'i) mod q ile hesaplar.

İki grup var:
  KUCUK: küçük sayılı örnek (q = 353, a = 3), adımları elle takip etmek için
  RFC7919_2048: gerçek hayatta kullanılan 2048 bitlik standart grup (RFC 7919, ffdhe2048)

Not: RFC 7919 grubunda a = 2 tam bir ilkel kök değildir; q'nun yarısı büyüklüğünde,
asal mertebeli bir alt grubun üretecidir. Güvenlik açısından tercih edilen budur
(Proje 1'deki "karesel kalan" açıklamasıyla aynı sebep).
"""

import secrets
from dataclasses import dataclass

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


@dataclass(frozen=True)
class Grup:
    ad: str
    q: int  # büyük asal
    a: int  # ilkel kök (üreteç)


KUCUK = Grup("küçük örnek (q=353, a=3)", 353, 3)

RFC7919_2048 = Grup("RFC 7919 ffdhe2048", int(
    "FFFFFFFFFFFFFFFFADF85458A2BB4A9AAFDC5620273D3CF1D8B9C583CE2D3695"
    "A9E13641146433FBCC939DCE249B3EF97D2FE363630C75D8F681B202AEC4617A"
    "D3DF1ED5D5FD65612433F51F5F066ED0856365553DED1AF3B557135E7F57C935"
    "984F0C70E0E68B77E2A689DAF3EFE8721DF158A136ADE73530ACCA4F483A797A"
    "BC0AB182B324FB61D108A94BB2C8E3FBB96ADAB760D7F4681D4F42A3DE394DF4"
    "AE56EDE76372BB190B07A7C8EE0A6D709E02FCE1CDF7E2ECC03404CD28342F61"
    "9172FE9CE98583FF8E4F1232EEF28183C3FE3B1B4C6FAD733BB5FCBC2EC22005"
    "C58EF1837D1683B2C6F34A26C1B2EFFA886B423861285C97FFFFFFFFFFFFFFFF"
    , 16), 2)


def anahtar_cifti(grup: Grup, x: int = None):
    """(gizli x, açık y) döndürür. x verilmezse güvenli rastgele sayı üreteciyle seçilir."""
    if x is None:
        x = 2 + secrets.randbelow(grup.q - 3)
    return x, pow(grup.a, x, grup.q)


def ortak_anahtar(grup: Grup, karsi_y: int, kendi_x: int) -> int:
    if not 1 < karsi_y < grup.q - 1:
        raise ValueError("geçersiz açık anahtar")
    return pow(karsi_y, kendi_x, grup.q)


def oturum_anahtari(K: int) -> bytes:
    """Ortak sayı K'dan 256 bitlik simetrik şifreleme anahtarı türetir (HKDF-SHA256)."""
    kb = K.to_bytes((K.bit_length() + 7) // 8 or 1, "big")
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"proje-2 oturum").derive(kb)


def sifrele(anahtar: bytes, mesaj: str) -> bytes:
    nonce = secrets.token_bytes(12)
    return nonce + AESGCM(anahtar).encrypt(nonce, mesaj.encode(), None)


def coz(anahtar: bytes, paket: bytes) -> str:
    """Yanlış anahtarla çözülmeye çalışılırsa cryptography.exceptions.InvalidTag fırlatır."""
    return AESGCM(anahtar).decrypt(paket[:12], paket[12:], None).decode()


def guvenlik_kodu(K: int) -> str:
    """Ortak anahtarın kısa parmak izi: iki taraf bunu telefonda veya yüz yüze karşılaştırabilir."""
    h = hashes.Hash(hashes.SHA256())
    h.update(K.to_bytes((K.bit_length() + 7) // 8 or 1, "big"))
    sayi = int.from_bytes(h.finalize()[:8], "big") % 10**12
    s = f"{sayi:012d}"
    return " ".join(s[i:i + 4] for i in range(0, 12, 4))

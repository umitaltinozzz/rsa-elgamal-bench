"""Çift şifrelemeye ortada buluşma saldırısı: 16 bitlik iki anahtar, 32 bitlik toplam anahtar."""

import secrets
import sys
import time

from obm import cift_sifreleme as cs

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BIT = 16
k1, k2 = secrets.randbelow(2**BIT), secrets.randbelow(2**BIT)
P, P2 = b"Merhaba dunya!!!", b"Ikinci mesaj...."
C, C2 = cs.cift_sifrele(k1, k2, P), cs.cift_sifrele(k1, k2, P2)

print(f"Gizli anahtarlar: k1 = {k1}, k2 = {k2}  (her biri {BIT} bit, toplam {2 * BIT} bit)")
print(f"Saldırganın elinde iki mesaj ve şifreli hâlleri var.\n")

t = time.perf_counter()
b1, b2, islem, tablo = cs.ortada_bulusma(BIT, P, C, P2, C2)
sure = time.perf_counter() - t
print("Ortada buluşma:")
print(f"  bulunan anahtarlar: k1 = {b1}, k2 = {b2}  -> {'DOĞRU' if (b1, b2) == (k1, k2) else 'yanlış'}")
print(f"  AES işlemi: {islem:,}   tablo: {tablo:,} kayıt   süre: {sure:.1f} s\n")

kaba = 2 ** (2 * BIT)
print("Kaba kuvvetle aynı iş:")
print(f"  en fazla {kaba:,} AES işlemi; bu bilgisayarda yaklaşık {kaba * 11e-6 / 3600:.0f} saat")
print(f"\nSonuç: iki kez şifrelemek {2 * BIT} bitlik değil, yaklaşık {BIT + 1} bitlik güvenlik sağladı.")

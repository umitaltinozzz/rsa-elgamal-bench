"""Baby-step giant-step: ayrık logaritmayı ortada buluşma ile çözmek."""

import math
import secrets
import sys
import time

from obm import ayrik_log as al

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

print("1) Küçük sayılar: q = 353, a = 3, açık anahtar y = 40")
q, a, y = 353, 3, 40
m = math.isqrt(q - 2) + 1
x, adim, tablo = al.bebek_dev_adim(a, y, q, q - 1)
print(f"   m = ⌈√352⌉ = {m}. Bebek adımları: 3^0 ... 3^{m - 1} tabloya yazılır ({tablo} kayıt).")
print(f"   Dev adımlar: 40 · 3^(-{m}·i) tabloda aranır.")
print(f"   Bulunan gizli anahtar x = {x}  (3^{x} mod 353 = {pow(3, x, 353)})  -> {adim} adım")
xb, adim_b = al.kaba_kuvvet(a, y, q, q - 1)
print(f"   Kaba kuvvetle aynı sonuç {adim_b} adımda.\n")

print("2) 40 bitlik asal")
q, a = al.guvenli_asal_ve_kok(40)
x = 1 + secrets.randbelow(q - 2)
y = pow(a, x, q)
t = time.perf_counter()
bx, adim, tablo = al.bebek_dev_adim(a, y, q, q - 1)
print(f"   q = {q}, gizli x = {x}")
print(f"   bebek-dev adım: x = {bx} bulundu, {adim:,} adım, {time.perf_counter() - t:.1f} s")
print(f"   kaba kuvvet en fazla {q - 1:,} adım sürerdi\n")

print("3) Gizli sayı kısaysa: 64 bitlik asal, ama x yalnızca 32 bit")
q, a = al.guvenli_asal_ve_kok(64)
x = secrets.randbits(32) | (1 << 31)
y = pow(a, x, q)
t = time.perf_counter()
bx, adim, tablo = al.bebek_dev_adim(a, y, q, 2**32)
print(f"   q {q.bit_length()} bit, x = {x}")
print(f"   bebek-dev adım: x = {bx} bulundu, {adim:,} adım, {time.perf_counter() - t:.2f} s")
print("   Asal ne kadar büyük olursa olsun, maliyeti x'in uzunluğu belirledi: √(2^32) = 2^16 adım.")
print("   Bu yüzden 112 bit güvenlik için x en az 2 · 112 = 224 bit olmalı.")

"""Küçük sayılarla örnek (Stallings: q = 353, a = 3, xA = 97, xB = 233) ve aynı sayılarla ortadaki adam saldırısı.

Sayılar küçük olduğu için her adım elle de kontrol edilebilir.
"""

import sys

from mitm import dh
from mitm.protokol import Veli, Taraf, anahtar_degisimi

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

G = dh.KUCUK
print(f"Grup: q = {G.q}, a = {G.a}\n")

print("1) Saldırı yokken")
ali, mehmet = Taraf("Ali", G, x=97), Taraf("Mehmet", G, x=233)
print(f"   Ali   : xA = 97  -> yA = 3^97  mod 353 = {ali.y}")
print(f"   Mehmet: xB = 233 -> yB = 3^233 mod 353 = {mehmet.y}")
anahtar_degisimi(ali, mehmet)
print(f"   Ali'nin hesapladığı    K = {mehmet.y}^97  mod 353 = {ali.K}")
print(f"   Mehmet'in hesapladığı K = {ali.y}^233 mod 353 = {mehmet.K}")
print(f"   Aynı mı? {'EVET' if ali.K == mehmet.K else 'HAYIR'}\n")

print("2) Veli araya girince (7 adım)")
ali, mehmet = Taraf("Ali", G, x=97), Taraf("Mehmet", G, x=233)
veli = Veli(G, XD1=158, XD2=29)
print(f"   Adım 1: Veli XD1 = 158 -> YD1 = {veli.YD1},  XD2 = 29 -> YD2 = {veli.YD2}")
anahtar_degisimi(ali, mehmet, veli)
print(f"   Adım 2-3: Ali yA = {ali.y} gönderir; Veli yakalar, Mehmet'e YD1 = {veli.YD1} gönderir")
print(f"             Veli K2 = yA^XD2 = {ali.y}^29 mod 353 = {veli.K2}")
print(f"   Adım 4:   Mehmet K1 = YD1^xB = {veli.YD1}^233 mod 353 = {mehmet.K}")
print(f"   Adım 5-6: Mehmet yB = {mehmet.y} gönderir; Veli yakalar, Ali'ye YD2 = {veli.YD2} gönderir")
print(f"             Veli K1 = yB^XD1 = {mehmet.y}^158 mod 353 = {veli.K1}")
print(f"   Adım 7:   Ali K2 = YD2^xA = {veli.YD2}^97 mod 353 = {ali.K}")
print()
print(f"   Ali'nin anahtarı {ali.K}, Mehmet'in anahtarı {mehmet.K}: birbirinden FARKLI.")
print(f"   Veli ikisini de biliyor: Ali ile {veli.K2}, Mehmet ile {veli.K1}.")

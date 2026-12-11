"""İki savunma:
  A) Güvenlik kodu karşılaştırma: ortak anahtarın parmak izini başka bir yoldan (telefon, yüz yüze) karşılaştırmak.
  B) İmzalı Diffie-Hellman: her taraf açık anahtarını önceden güvenle dağıtılmış kimlik anahtarıyla imzalar.
"""

import sys

from mitm import dh
from mitm.protokol import Veli, SaldiriTespitEdildi, Taraf, anahtar_degisimi, ilet, kimlik_olustur

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

G = dh.RFC7919_2048

print("A) Güvenlik kodu karşılaştırma")
for saldiri in (False, True):
    ali, mehmet = Taraf("Ali", G), Taraf("Mehmet", G)
    anahtar_degisimi(ali, mehmet, Veli(G) if saldiri else None)
    ayni = ali.guvenlik_kodu == mehmet.guvenlik_kodu
    print(f"   {'Veli araya girdi' if saldiri else 'Saldırı yok     '}: "
          f"Ali {ali.guvenlik_kodu} | Mehmet {mehmet.guvenlik_kodu} -> "
          f"{'eşleşiyor, güvenli' if ayni else 'EŞLEŞMİYOR, saldırı var'}")

print("\nB) İmzalı Diffie-Hellman")
a_gizli, a_acik = kimlik_olustur()
b_gizli, b_acik = kimlik_olustur()


def taraflar():
    ali = Taraf("Ali", G, imza_anahtari=a_gizli, bilinen_kimlikler={"Mehmet": b_acik})
    mehmet = Taraf("Mehmet", G, imza_anahtari=b_gizli, bilinen_kimlikler={"Ali": a_acik})
    return ali, mehmet


ali, mehmet = taraflar()
anahtar_degisimi(ali, mehmet)
print(f"   Saldırı yok     : anahtarlar aynı mı? {'EVET' if ali.K == mehmet.K else 'HAYIR'}; "
      f"mesaj: {mehmet.al(ilet(ali.gonder('Merhaba Mehmet')))!r}")

ali, mehmet = taraflar()
try:
    anahtar_degisimi(ali, mehmet, Veli(G))
    print("   Veli araya girdi: fark EDİLMEDİ")
except SaldiriTespitEdildi as e:
    print(f"   Veli araya girdi: bağlantı kesildi -> {e}")

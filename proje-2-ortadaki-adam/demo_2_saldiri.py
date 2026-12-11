"""Gerçek boyutta (2048 bit) saldırı: Veli mesajı okur ve değiştirir. Ali ile Mehmet hiçbir şey fark etmez."""

import sys

from mitm import dh
from mitm.protokol import Veli, Taraf, anahtar_degisimi, ilet

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

G = dh.RFC7919_2048
ali, mehmet = Taraf("Ali", G), Taraf("Mehmet", G)
veli = Veli(G, degistir=lambda m: m.replace("TR12 3456", "TR99 6666"))

anahtar_degisimi(ali, mehmet, veli)
print("Anahtar değişimi bitti. Ali ve Mehmet şifreli konuştuklarını sanıyor.\n")

mesaj = "Kira için IBAN: TR12 3456"
paket = ilet(ali.gonder(mesaj), veli)
print(f"Ali gönderdi    : {mesaj!r}")
print(f"Veli okudu     : {veli.okunanlar[-1][1]!r}")
print(f"Mehmet aldı     : {mehmet.al(paket)!r}   <- Veli değiştirdi\n")

cevap = "Tamam, hemen gönderiyorum."
paket = ilet(mehmet.gonder(cevap), veli)
print(f"Mehmet gönderdi : {cevap!r}")
print(f"Veli okudu     : {veli.okunanlar[-1][1]!r}")
print(f"Ali aldı        : {ali.al(paket)!r}")

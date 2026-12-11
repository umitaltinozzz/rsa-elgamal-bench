"""Kaba kuvvet ile ortada buluşmanın anahtar boyutuna göre ölçeklenmesi.

En kötü durum ölçülür: aranan anahtar / x, denenecek son değerdir. Böylece sonuç
rastgele seçilen anahtara bağlı olmaz.

Çıktı: results/olcum.csv, results/grafik.png, results/ozet.md
"""

import csv
import math
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from obm import ayrik_log as al  # noqa: E402
from obm import cift_sifreleme as cs  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RES = Path(__file__).resolve().parent / "results"
RES.mkdir(exist_ok=True)
satirlar = []


def kaydet(deney, yontem, bit, islem, sure):
    satirlar.append((deney, yontem, bit, islem, sure))
    print(f"  {deney:<15} {yontem:<15} {bit:>3} bit  {islem:>15,} işlem  {sure:>8.2f} s")


print("Çift şifreleme (AES, k bitlik iki anahtar)")
P, P2 = b"Merhaba dunya!!!", b"Ikinci mesaj...."
for bit in (6, 8, 10, 12, 14, 16, 18):
    k = 2**bit - 1
    C, C2 = cs.cift_sifrele(k, k, P), cs.cift_sifrele(k, k, P2)
    t = time.perf_counter()
    _, _, islem, _ = cs.ortada_bulusma(bit, P, C, P2, C2)
    kaydet("cift_sifreleme", "ortada_bulusma", bit, islem, time.perf_counter() - t)
    if bit <= 10:
        t = time.perf_counter()
        _, _, islem = cs.kaba_kuvvet(bit, P, C, P2, C2)
        kaydet("cift_sifreleme", "kaba_kuvvet", bit, islem, time.perf_counter() - t)

print("\nAyrık logaritma (q bitlik güvenli asal, x = q - 2)")
for bit in (16, 20, 24, 28, 32, 36, 40):
    q, a = al.guvenli_asal_ve_kok(bit)
    x = q - 2
    y = pow(a, x, q)
    t = time.perf_counter()
    bx, islem, _ = al.bebek_dev_adim(a, y, q, q - 1)
    assert bx == x
    kaydet("ayrik_log", "bebek_dev_adim", bit, islem, time.perf_counter() - t)
    if bit <= 24:
        t = time.perf_counter()
        bx, islem = al.kaba_kuvvet(a, y, q, q - 1)
        assert bx == x
        kaydet("ayrik_log", "kaba_kuvvet", bit, islem, time.perf_counter() - t)

with open(RES / "olcum.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["deney", "yontem", "bit", "islem", "sure_s"])
    w.writerows(satirlar)


def seri(deney, yontem):
    s = [(b, i, t) for d, y, b, i, t in satirlar if d == deney and y == yontem]
    return [r[0] for r in s], [r[1] for r in s], [r[2] for r in s]


def egim(xs, ys):
    """log2(işlem) ~ bit doğrusunun eğimi: bit başına işlem sayısının kaç kat arttığını gösterir."""
    lx, ly = xs, [math.log2(v) for v in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


fig, axes = plt.subplots(1, 2, figsize=(13, 5))
basliklar = {"cift_sifreleme": "Çift şifreleme: iki anahtarın bulunması",
             "ayrik_log": "Ayrık logaritma: x'in bulunması"}
etiket = {"kaba_kuvvet": "Kaba kuvvet", "ortada_bulusma": "Ortada buluşma", "bebek_dev_adim": "Bebek-dev adım"}
ozet = ["# Ölçüm özeti", "",
        "En kötü durum ölçüldü (aranan değer en son denenen). Eğim: anahtar 1 bit büyüdüğünde",
        "işlem sayısının log2'si ne kadar artıyor. 2 ise işlem sayısı her bitte 4 katına çıkıyor,",
        "1 ise 2 katına, 0,5 ise √2 katına.", ""]
for ax, deney in zip(axes, ("cift_sifreleme", "ayrik_log")):
    ozet += [f"## {basliklar[deney]}", "", "| Yöntem | Bit | İşlem | Süre (s) |", "|---|---|---|---|"]
    for yontem in ("kaba_kuvvet", "ortada_bulusma", "bebek_dev_adim"):
        xs, ys, ts = seri(deney, yontem)
        if not xs:
            continue
        e = egim(xs, ys)
        ax.plot(xs, ys, marker="o", label=f"{etiket[yontem]} (eğim {e:.2f})")
        for b, i, t in zip(xs, ys, ts):
            ozet.append(f"| {etiket[yontem]} | {b} | {i:,} | {t:.2f} |")
        ozet.append(f"| **{etiket[yontem]} eğimi** | | **{e:.2f}** | |")
    ozet.append("")
    ax.set_yscale("log", base=2)
    ax.set_title(basliklar[deney])
    ax.set_xlabel("her bir anahtarın uzunluğu (bit)" if deney == "cift_sifreleme" else "asal q'nun uzunluğu (bit)")
    ax.set_ylabel("işlem sayısı (log2 ölçek)")
    ax.grid(True, alpha=0.3)
    ax.legend()
fig.tight_layout()
fig.savefig(RES / "grafik.png", dpi=130)
ozet += ["![Grafik](grafik.png)", ""]
(RES / "ozet.md").write_text("\n".join(ozet), encoding="utf-8")
print(f"\nyazıldı: {RES}")

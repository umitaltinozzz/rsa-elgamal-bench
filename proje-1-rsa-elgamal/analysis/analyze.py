"""results/raw/*.csv -> results/summary.md + results/*.png

Medyan ve IQR (çeyrekler arası aralık) raporlanır; ortalama aykırı değerlere
duyarlı olduğu için kullanılmaz. Ölçekleme üssü, log(süre) ~ log(bit) doğrusuna
en küçük kareler ile uydurulan eğimdir.
"""

import csv
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def load():
    data = defaultdict(list)
    with open(RES / "raw" / "samples.csv") as f:
        for r in csv.DictReader(f):
            data[(r["alg"], r["variant"], r["op"], int(r["bits"]))].append(int(r["ns"]) / 1e3)
    stats = {}
    for k, v in data.items():
        q = statistics.quantiles(v, n=4)
        stats[k] = (statistics.median(v), q[0], q[2], len(v))
    with open(RES / "raw" / "sizes.csv", encoding="utf-8") as f:
        sizes = list(csv.DictReader(f))
    return stats, sizes


def slope(xs, ys):
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = statistics.mean(lx), statistics.mean(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def fmt(us):
    if us >= 1e6:
        return f"{us / 1e6:.2f} s"
    if us >= 1e3:
        return f"{us / 1e3:.2f} ms"
    return f"{us:.1f} µs"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    stats, sizes = load()
    bits_all = sorted({k[3] for k in stats})
    series = sorted({k[:3] for k in stats}, key=lambda s: (s[2], s[0], s[1]))
    md = ["# Ölçüm özeti", "", "Kaynak: `results/raw/samples.csv`, ortam: `results/env.txt`.", ""]

    # 1) süre tablosu
    md += ["## Süreler (medyan, parantez içinde IQR)", ""]
    md.append("| İşlem | Algoritma | Varyant | " + " | ".join(f"{b} bit" for b in bits_all) + " | Ölçekleme üssü |")
    md.append("|---|---|---|" + "---|" * len(bits_all) + "---|")
    slopes = {}
    for s in series:
        cells, xs, ys = [], [], []
        for b in bits_all:
            st = stats.get((*s, b))
            if st:
                cells.append(f"{fmt(st[0])} ({fmt(st[1])}–{fmt(st[2])})")
                xs.append(b)
                ys.append(st[0])
            else:
                cells.append("–")
        sl = slope(xs, ys) if len(xs) >= 2 else float("nan")
        slopes[s] = sl
        md.append(f"| {s[2]} | {s[0]} | {s[1]} | " + " | ".join(cells) + f" | {sl:.2f} |")
    md.append("")

    # 2) oranlar
    def med(alg, var, op, b):
        return stats[(alg, var, op, b)][0]

    md += ["## Oranlar", "", "| Karşılaştırma | " + " | ".join(f"{b}" for b in bits_all) + " |", "|---|" + "---|" * len(bits_all)]
    ratios = [
        ("ElGamal (tam üs) şifreleme / RSA şifreleme", lambda b: med("ElGamal", "full-exp", "encrypt", b) / med("RSA", "python", "encrypt", b)),
        ("ElGamal (kısa üs) şifreleme / RSA şifreleme", lambda b: med("ElGamal", "short-exp", "encrypt", b) / med("RSA", "python", "encrypt", b)),
        ("RSA deşifreleme: CRT'siz / CRT'li (CRT kazancı)", lambda b: med("RSA", "python-noCRT", "decrypt", b) / med("RSA", "python-CRT", "decrypt", b)),
        ("ElGamal (tam üs) deşifreleme / RSA CRT'li deşifreleme", lambda b: med("ElGamal", "full-exp", "decrypt", b) / med("RSA", "python-CRT", "decrypt", b)),
        ("ElGamal (kısa üs) deşifreleme / RSA CRT'li deşifreleme", lambda b: med("ElGamal", "short-exp", "decrypt", b) / med("RSA", "python-CRT", "decrypt", b)),
        ("ElGamal tam üs → kısa üs şifreleme hızlanması", lambda b: med("ElGamal", "full-exp", "encrypt", b) / med("ElGamal", "short-exp", "encrypt", b)),
        ("ElGamal önhesapsız / önhesaplı şifreleme (kısa üs)", lambda b: med("ElGamal", "short-exp", "encrypt", b) / med("ElGamal", "short-exp+precomp", "encrypt", b)),
        ("RSA anahtar üretimi / ElGamal (tam üs) anahtar üretimi", lambda b: med("RSA", "python", "keygen", b) / med("ElGamal", "full-exp", "keygen", b)),
        ("RSA: Python / OpenSSL deşifreleme (dil farkı)", lambda b: med("RSA", "python-CRT", "decrypt", b) / med("RSA-OAEP", "openssl", "decrypt", b)),
    ]
    ratio_vals = {}
    for name, fn in ratios:
        vals = [fn(b) for b in bits_all]
        ratio_vals[name] = vals
        md.append(f"| {name} | " + " | ".join(f"{v:.1f}×" for v in vals) + " |")
    md.append("")

    # 3) boyutlar
    md += ["## Boyutlar (bayt)", "", "| Algoritma | Varyant | Bit | Açık anahtar | Gizli anahtar | Şifreli metin |", "|---|---|---|---|---|---|"]
    for r in sizes:
        md.append(f"| {r['alg']} | {r['variant']} | {r['bits']} | {r['public_key_bytes']} | {r['private_key_bytes']} | {r['ciphertext_bytes']} |")
    md.append("")
    md += [
        "## Grafikler",
        "",
        "![Süre ve anahtar boyutu](times.png)",
        "",
        "![Optimizasyon kazançları](gains.png)",
        "",
        "![Boyutlar](sizes.png)",
        "",
    ]
    (RES / "summary.md").write_text("\n".join(md), encoding="utf-8")

    # ---------- grafikler ----------
    ops = ["keygen", "encrypt", "decrypt"]
    titles = {"keygen": "Anahtar üretimi", "encrypt": "Şifreleme", "decrypt": "Deşifreleme"}
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    for ax, op in zip(axes, ops):
        for s in series:
            if s[2] != op:
                continue
            xs = [b for b in bits_all if (*s, b) in stats]
            ys = [stats[(*s, b)][0] / 1e3 for b in xs]
            lo = [stats[(*s, b)][1] / 1e3 for b in xs]
            hi = [stats[(*s, b)][2] / 1e3 for b in xs]
            style = "--" if s[0] == "RSA-OAEP" else "-"
            ax.plot(xs, ys, style, marker="o", label=f"{s[0]} {s[1]} (eğim {slopes[s]:.2f})")
            ax.fill_between(xs, lo, hi, alpha=0.15)
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xticks(bits_all, [str(b) for b in bits_all])
        ax.set_title(titles[op])
        ax.set_xlabel("modül boyutu (bit)")
        ax.set_ylabel("medyan süre (ms, log)")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend(fontsize=7)
    fig.suptitle("RSA ve ElGamal: süre ve anahtar boyutu (log-log, gölge = IQR)")
    fig.tight_layout()
    fig.savefig(RES / "times.png", dpi=130)
    plt.close(fig)

    gain_keys = [
        ("RSA deşifreleme: CRT'siz / CRT'li (CRT kazancı)", "RSA: CRT"),
        ("ElGamal tam üs → kısa üs şifreleme hızlanması", "ElGamal: kısa üs"),
        ("ElGamal önhesapsız / önhesaplı şifreleme (kısa üs)", "ElGamal: önhesap"),
    ]
    fig, ax = plt.subplots(figsize=(9, 5))
    w = 0.8 / len(bits_all)
    for i, b in enumerate(bits_all):
        vals = [ratio_vals[k][i] for k, _ in gain_keys]
        bars = ax.bar([j + i * w for j in range(len(gain_keys))], vals, w, label=f"{b} bit")
        ax.bar_label(bars, fmt="%.1f×", fontsize=8)
    ax.set_xticks([j + w * (len(bits_all) - 1) / 2 for j in range(len(gain_keys))], [lbl for _, lbl in gain_keys])
    ax.set_yscale("log")
    ax.set_ylabel("hızlanma (kat, log)")
    ax.set_title("Optimizasyon kazançları")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RES / "gains.png", dpi=130)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    pick = [r for r in sizes if r["variant"] in ("textbook",)]
    labels = sorted({(r["alg"], int(r["bits"])) for r in pick}, key=lambda t: (t[1], t[0]))
    xs = range(len(labels))
    lookup = {(r["alg"], int(r["bits"])): r for r in pick}
    pkb = [int(lookup[l]["public_key_bytes"]) for l in labels]
    ctb = [int(lookup[l]["ciphertext_bytes"]) for l in labels]
    b1 = ax.bar([x - 0.2 for x in xs], pkb, 0.4, label="açık anahtar")
    b2 = ax.bar([x + 0.2 for x in xs], ctb, 0.4, label="şifreli metin")
    ax.bar_label(b1, fontsize=8)
    ax.bar_label(b2, fontsize=8)
    ax.set_xticks(list(xs), [f"{a}\n{b}" for a, b in labels])
    ax.set_ylabel("bayt")
    ax.set_title("Anahtar ve şifreli metin boyutu (ElGamal: p, g dahil)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RES / "sizes.png", dpi=130)
    plt.close(fig)
    print((RES / "summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()

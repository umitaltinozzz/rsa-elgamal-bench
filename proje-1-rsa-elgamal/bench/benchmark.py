"""RSA ve ElGamal ölçümleri.

Adil karşılaştırma için iki algoritma da AYNI büyük sayı motoruyla (CPython int,
pow) çalışır. Ek olarak RSA-OAEP, OpenSSL (cryptography paketi) üzerinden
referans olarak ölçülür; Python ile C arasındaki sabit çarpanı gösterir.

Çıktılar:
  results/raw/samples.csv   her tekrarın süresi (ns)
  results/raw/sizes.csv     anahtar ve şifreli metin boyutları
  results/env.txt           donanım / yazılım bilgisi

Kullanım:
  python bench/benchmark.py              # varsayılan: 200 tekrar, anahtar üretimi 20
  python bench/benchmark.py --quick      # hızlı deneme
"""

import argparse
import csv
import gc
import itertools
import os
import platform
import secrets
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rsaeg import elgamal, rsa_textbook as rsa  # noqa: E402
from rsaeg.groups import SECURITY_BITS  # noqa: E402

from cryptography.hazmat.primitives import hashes  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import padding  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import rsa as crsa  # noqa: E402

SIZES = [2048, 3072, 4096]
MSG_BYTES = 32  # tipik kullanım: 256 bitlik simetrik anahtar taşımak
MSG_POOL = 16


def pin_process():
    """Mümkünse tek çekirdeğe sabitle ve önceliği yükselt. Başarıyı döndürür."""
    notes = []
    try:
        import psutil

        proc = psutil.Process()
        cpus = proc.cpu_affinity()
        proc.cpu_affinity([cpus[-1]])
        notes.append(f"affinity=cpu{cpus[-1]}")
        try:
            if os.name == "nt":
                proc.nice(psutil.HIGH_PRIORITY_CLASS)
            else:
                proc.nice(-5)
            notes.append("priority=high")
        except Exception:
            notes.append("priority=default")
    except Exception as exc:
        notes.append(f"affinity=yok ({exc.__class__.__name__})")
    return ", ".join(notes)


def timeit(fn, reps, warmup):
    for _ in range(warmup):
        fn()
    out = []
    gc_was = gc.isenabled()
    gc.disable()
    try:
        for _ in range(reps):
            t0 = time.perf_counter_ns()
            fn()
            out.append(time.perf_counter_ns() - t0)
    finally:
        if gc_was:
            gc.enable()
    return out


def bench_size(bits, reps, kg_reps, rows, sizes, log):
    # Tek bir mesaj kullanmak sonucu o mesaja bağlar (küçük sayılarda karesel kalan olmayan mesajlar daha pahalı):
    # her işlem MSG_POOL farklı rastgele mesaj arasında sırayla döner.
    msgs = [int.from_bytes(secrets.token_bytes(MSG_BYTES), "big") | 1 for _ in range(MSG_POOL)]
    msgs_b = [secrets.token_bytes(MSG_BYTES) for _ in range(MSG_POOL)]
    cyc = lambda seq: itertools.cycle(seq).__next__  # noqa: E731

    def add(alg, variant, op, samples):
        med = statistics.median(samples) / 1e3
        log(f"  {alg:<12} {variant:<14} {op:<8} medyan {med:>12.1f} µs  (n={len(samples)})")
        for i, ns in enumerate(samples):
            rows.append((alg, variant, bits, op, i, ns))

    # ---------- RSA (Python, yalın) ----------
    add("RSA", "python", "keygen", timeit(lambda: rsa.keygen(bits), kg_reps, 1))
    sk = rsa.keygen(bits)
    pk = sk.public
    cts = [rsa.encrypt(pk, m) for m in msgs]
    for m, c in zip(msgs, cts):
        assert rsa.decrypt(sk, c, crt=True) == m == rsa.decrypt(sk, c, crt=False)
    nm, nc1, nc2 = cyc(msgs), cyc(cts), cyc(cts)
    add("RSA", "python", "encrypt", timeit(lambda: rsa.encrypt(pk, nm()), reps, 5))
    add("RSA", "python-noCRT", "decrypt", timeit(lambda: rsa.decrypt(sk, nc1(), crt=False), reps, 5))
    add("RSA", "python-CRT", "decrypt", timeit(lambda: rsa.decrypt(sk, nc2(), crt=True), reps, 5))

    nb = rsa.int_size_bytes
    sizes.append(("RSA", "textbook", bits, nb(pk.n) + nb(pk.e), nb(sk.n) + nb(sk.d) + nb(sk.p) + nb(sk.q) + nb(sk.dp) + nb(sk.dq) + nb(sk.qinv), nb(sk.n)))

    # ---------- RSA-OAEP (OpenSSL referansı) ----------
    oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    add("RSA-OAEP", "openssl", "keygen", timeit(lambda: crsa.generate_private_key(65537, bits), kg_reps, 1))
    csk = crsa.generate_private_key(65537, bits)
    cpk = csk.public_key()
    ccs = [cpk.encrypt(m, oaep) for m in msgs_b]
    assert all(csk.decrypt(c, oaep) == m for m, c in zip(msgs_b, ccs))
    nmb, ncc = cyc(msgs_b), cyc(ccs)
    add("RSA-OAEP", "openssl", "encrypt", timeit(lambda: cpk.encrypt(nmb(), oaep), reps, 5))
    add("RSA-OAEP", "openssl", "decrypt", timeit(lambda: csk.decrypt(ncc(), oaep), reps, 5))

    # ---------- ElGamal (Python, yalın) ----------
    for short in (False, True):
        tag = "short-exp" if short else "full-exp"
        add("ElGamal", tag, "keygen", timeit(lambda: elgamal.keygen(bits, short=short), max(kg_reps, 20), 2))
        esk = elgamal.keygen(bits, short=short)
        epk = esk.public
        ects = [elgamal.encrypt(epk, m) for m in msgs]
        assert all(elgamal.decrypt(esk, c) == m for m, c in zip(msgs, ects))
        nm, nm2, nct = cyc(msgs), cyc(msgs), cyc(ects)
        add("ElGamal", tag, "encrypt", timeit(lambda: elgamal.encrypt(epk, nm()), reps, 5))
        # çevrim dışı (g^k, y^k) hazır: yalnızca çevrim içi maliyet ölçülür
        pres = [elgamal.precompute(epk) for _ in range(reps + 5)]
        it = iter(pres)
        add("ElGamal", tag + "+precomp", "encrypt", timeit(lambda: elgamal.encrypt(epk, nm2(), pre=next(it)), reps, 5))
        add("ElGamal", tag, "decrypt", timeit(lambda: elgamal.decrypt(esk, nct()), reps, 5))
        if not short:
            sizes.append(("ElGamal", "textbook", bits, nb(epk.p) + nb(epk.g) + nb(epk.y), nb(esk.x), nb(epk.p) * 2))
            sizes.append(("ElGamal", "sabit grup, p ve g paylaşılır", bits, nb(epk.y), nb(esk.x), nb(epk.p) * 2))


def env_report(pin_note):
    lines = [
        f"tarih: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"platform: {platform.platform()}",
        f"islemci: {platform.processor()}",
        f"makine: {platform.machine()}",
        f"python: {sys.version.split()[0]} ({platform.python_implementation()})",
    ]
    try:
        import cryptography
        from cryptography.hazmat.backends.openssl.backend import backend

        lines.append(f"cryptography: {cryptography.__version__}, {backend.openssl_version_text()}")
    except Exception:
        pass
    try:
        import psutil

        lines.append(f"cekirdek: {psutil.cpu_count(logical=False)} fiziksel / {psutil.cpu_count()} mantiksal")
        f = psutil.cpu_freq()
        if f:
            lines.append(f"frekans: su an {f.current:.0f} MHz, maks {f.max:.0f} MHz")
    except Exception:
        pass
    lines.append(f"sabitleme: {pin_note}")
    lines.append("not: CPU frekansi / turbo bu ortamda sabitlenmedi; sonuclar medyan + IQR olarak raporlanir.")
    return "\n".join(lines) + "\n"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--keygen-reps", type=int, default=20)
    ap.add_argument("--sizes", type=int, nargs="+", default=SIZES)
    ap.add_argument("--quick", action="store_true", help="reps=20, keygen-reps=3")
    ap.add_argument("--out", default=str(ROOT / "results"))
    args = ap.parse_args()
    if args.quick:
        args.reps, args.keygen_reps = 20, 3

    out = Path(args.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    pin_note = pin_process()
    print(f"[{pin_note}] reps={args.reps}, keygen-reps={args.keygen_reps}")

    rows, sizes = [], []
    for bits in args.sizes:
        print(f"\n== {bits} bit (ElGamal grubu ffdhe{bits}, ~{SECURITY_BITS[bits]} bit güvenlik) ==")
        bench_size(bits, args.reps, args.keygen_reps, rows, sizes, print)

    with open(out / "raw" / "samples.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["alg", "variant", "bits", "op", "i", "ns"])
        w.writerows(rows)
    with open(out / "raw" / "sizes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["alg", "variant", "bits", "public_key_bytes", "private_key_bytes", "ciphertext_bytes"])
        w.writerows(sizes)
    (out / "env.txt").write_text(env_report(pin_note), encoding="utf-8")
    print(f"\nyazıldı: {out / 'raw'}")


if __name__ == "__main__":
    main()

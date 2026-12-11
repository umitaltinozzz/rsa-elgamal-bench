# Ölçüm özeti

Kaynak: `results/raw/samples.csv`, ortam: `results/env.txt`.

## Süreler (medyan, parantez içinde IQR)

| İşlem | Algoritma | Varyant | 2048 bit | 3072 bit | 4096 bit | Ölçekleme üssü |
|---|---|---|---|---|---|---|
| decrypt | ElGamal | full-exp | 22.60 ms (22.55 ms–22.78 ms) | 67.67 ms (67.39 ms–68.37 ms) | 153.33 ms (152.73 ms–154.94 ms) | 2.76 |
| decrypt | ElGamal | short-exp | 2.94 ms (2.92 ms–2.97 ms) | 6.95 ms (6.90 ms–7.03 ms) | 13.55 ms (13.51 ms–13.59 ms) | 2.20 |
| decrypt | RSA | python-CRT | 7.10 ms (7.07 ms–7.14 ms) | 19.93 ms (19.81 ms–20.03 ms) | 43.66 ms (43.52 ms–43.93 ms) | 2.61 |
| decrypt | RSA | python-noCRT | 22.96 ms (22.78 ms–23.39 ms) | 66.98 ms (66.58 ms–68.03 ms) | 151.93 ms (151.60 ms–152.85 ms) | 2.72 |
| decrypt | RSA-OAEP | openssl | 290.0 µs (289.1 µs–297.3 µs) | 816.7 µs (809.6 µs–821.2 µs) | 1.65 ms (1.63 ms–1.65 ms) | 2.51 |
| encrypt | ElGamal | full-exp | 40.95 ms (40.79 ms–41.27 ms) | 123.47 ms (122.99 ms–124.93 ms) | 278.33 ms (277.42 ms–280.75 ms) | 2.76 |
| encrypt | ElGamal | full-exp+precomp | 46.7 µs (38.7 µs–48.4 µs) | 57.2 µs (54.6 µs–59.8 µs) | 71.7 µs (41.6 µs–74.3 µs) | 0.61 |
| encrypt | ElGamal | short-exp | 4.53 ms (4.51 ms–4.56 ms) | 11.08 ms (11.02 ms–11.21 ms) | 22.11 ms (22.02 ms–22.21 ms) | 2.28 |
| encrypt | ElGamal | short-exp+precomp | 47.2 µs (38.9 µs–48.7 µs) | 56.8 µs (54.4 µs–59.6 µs) | 71.6 µs (42.0 µs–74.4 µs) | 0.59 |
| encrypt | RSA | python | 123.3 µs (122.9 µs–123.6 µs) | 228.1 µs (226.5 µs–232.3 µs) | 378.8 µs (378.3 µs–379.6 µs) | 1.61 |
| encrypt | RSA-OAEP | openssl | 26.3 µs (26.2 µs–26.3 µs) | 45.8 µs (45.6 µs–46.8 µs) | 73.9 µs (72.1 µs–75.9 µs) | 1.48 |
| keygen | ElGamal | full-exp | 18.49 ms (18.45 ms–18.62 ms) | 56.15 ms (55.99 ms–56.36 ms) | 126.70 ms (126.51 ms–127.83 ms) | 2.77 |
| keygen | ElGamal | short-exp | 1.93 ms (1.90 ms–1.94 ms) | 4.78 ms (4.76 ms–4.80 ms) | 9.93 ms (9.82 ms–9.98 ms) | 2.35 |
| keygen | RSA | python | 724.89 ms (516.38 ms–863.03 ms) | 2.42 s (1.83 s–2.92 s) | 4.46 s (3.74 s–6.64 s) | 2.64 |
| keygen | RSA-OAEP | openssl | 40.83 ms (28.48 ms–57.58 ms) | 119.83 ms (59.34 ms–194.78 ms) | 437.39 ms (221.75 ms–646.45 ms) | 3.37 |

## Oranlar

| Karşılaştırma | 2048 | 3072 | 4096 |
|---|---|---|---|
| ElGamal (tam üs) şifreleme / RSA şifreleme | 332.1× | 541.3× | 734.8× |
| ElGamal (kısa üs) şifreleme / RSA şifreleme | 36.7× | 48.6× | 58.4× |
| RSA deşifreleme: CRT'siz / CRT'li (CRT kazancı) | 3.2× | 3.4× | 3.5× |
| ElGamal (tam üs) deşifreleme / RSA CRT'li deşifreleme | 3.2× | 3.4× | 3.5× |
| ElGamal (kısa üs) deşifreleme / RSA CRT'li deşifreleme | 0.4× | 0.3× | 0.3× |
| ElGamal tam üs → kısa üs şifreleme hızlanması | 9.0× | 11.1× | 12.6× |
| ElGamal önhesapsız / önhesaplı şifreleme (kısa üs) | 96.0× | 195.1× | 308.8× |
| RSA anahtar üretimi / ElGamal (tam üs) anahtar üretimi | 39.2× | 43.0× | 35.2× |
| RSA: Python / OpenSSL deşifreleme (dil farkı) | 24.5× | 24.4× | 26.4× |

## Boyutlar (bayt)

| Algoritma | Varyant | Bit | Açık anahtar | Gizli anahtar | Şifreli metin |
|---|---|---|---|---|---|
| RSA | textbook | 2048 | 259 | 1152 | 256 |
| ElGamal | textbook | 2048 | 513 | 256 | 512 |
| ElGamal | sabit grup, p ve g paylaşılır | 2048 | 256 | 256 | 512 |
| RSA | textbook | 3072 | 387 | 1727 | 384 |
| ElGamal | textbook | 3072 | 769 | 384 | 768 |
| ElGamal | sabit grup, p ve g paylaşılır | 3072 | 384 | 384 | 768 |
| RSA | textbook | 4096 | 515 | 2304 | 512 |
| ElGamal | textbook | 4096 | 1025 | 512 | 1024 |
| ElGamal | sabit grup, p ve g paylaşılır | 4096 | 512 | 512 | 1024 |

## Grafikler

![Süre ve anahtar boyutu](times.png)

![Optimizasyon kazançları](gains.png)

![Boyutlar](sizes.png)

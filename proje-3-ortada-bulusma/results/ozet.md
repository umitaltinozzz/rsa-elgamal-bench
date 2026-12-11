# Ölçüm özeti

En kötü durum ölçüldü (aranan değer en son denenen). Eğim: anahtar 1 bit büyüdüğünde
işlem sayısının log2'si ne kadar artıyor. 2 ise işlem sayısı her bitte 4 katına çıkıyor,
1 ise 2 katına, 0,5 ise √2 katına.

## Çift şifreleme: iki anahtarın bulunması

| Yöntem | Bit | İşlem | Süre (s) |
|---|---|---|---|
| Kaba kuvvet | 6 | 4,160 | 0.04 |
| Kaba kuvvet | 8 | 65,792 | 0.69 |
| Kaba kuvvet | 10 | 1,049,600 | 11.30 |
| **Kaba kuvvet eğimi** | | **1.99** | |
| Ortada buluşma | 6 | 128 | 0.00 |
| Ortada buluşma | 8 | 512 | 0.00 |
| Ortada buluşma | 10 | 2,048 | 0.02 |
| Ortada buluşma | 12 | 8,192 | 0.09 |
| Ortada buluşma | 14 | 32,768 | 0.48 |
| Ortada buluşma | 16 | 131,072 | 1.45 |
| Ortada buluşma | 18 | 524,288 | 5.61 |
| **Ortada buluşma eğimi** | | **1.00** | |

## Ayrık logaritma: x'in bulunması

| Yöntem | Bit | İşlem | Süre (s) |
|---|---|---|---|
| Kaba kuvvet | 16 | 60,538 | 0.00 |
| Kaba kuvvet | 20 | 820,186 | 0.06 |
| Kaba kuvvet | 24 | 12,993,718 | 0.89 |
| **Kaba kuvvet eğimi** | | **0.97** | |
| Bebek-dev adım | 16 | 493 | 0.00 |
| Bebek-dev adım | 20 | 1,812 | 0.00 |
| Bebek-dev adım | 24 | 7,210 | 0.00 |
| Bebek-dev adım | 28 | 32,308 | 0.00 |
| Bebek-dev adım | 32 | 125,534 | 0.03 |
| Bebek-dev adım | 36 | 505,851 | 0.11 |
| Bebek-dev adım | 40 | 1,957,620 | 0.58 |
| **Bebek-dev adım eğimi** | | **0.50** | |

![Grafik](grafik.png)

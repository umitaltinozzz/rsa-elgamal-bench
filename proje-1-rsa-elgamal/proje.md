# RSA ve ElGamal: Eşit Güvenlik Düzeyinde Deneysel Karşılaştırma — Proje Planı

> **Araştırma sorusu:** RSA ve ElGamal algoritmik açıdan nasıl farklılaşır ve bu
> farklar aynı koşullarda yapılan ölçümlerde görünür mü?
>
> Kısa teorik karşılaştırma `README.md`'nin başındadır. Bu dosya, o karşılaştırmayı
> ölçümle doğrulamak için yapılan çalışmanın planıdır.

Plan üç katmandan oluşur. Her katman kendi başına tamamlanmış bir çıktıdır.

| Katman | İçerik | Durum |
|---|---|---|
| 1. Teorik karşılaştırma | README'de algoritma, karmaşıklık, boyut ve güvenlik tablosu | ✅ |
| 2. Deney | Python ile eşit koşullarda süre ve boyut ölçümü, grafikler | ✅ |
| İleri çalışma | Bölüm 8 | ⏳ |

## 1. Amaç

RSA ve ElGamal şifreleme şemalarını **aynı büyük sayı motorunda** ve **aynı ölçüm
koşullarında** karşılaştırmak. Teorik karmaşıklık iddialarını (üs alma maliyeti,
ElGamal'ın 2 kat şifreli metin boyutu, RSA'da CRT kazancı vb.) ölçümle doğrulamak.

## 2. Araştırma soruları

1. Aynı modül boyutunda anahtar üretimi, şifreleme ve deşifreleme süreleri nasıl farklılaşıyor?
2. Süreler modül boyutuyla nasıl büyüyor? Teorik O(k³) eğilimi gözleniyor mu?
3. Optimizasyonların etkisi ne kadar?
   - RSA: CRT açık / kapalı
   - ElGamal: tam boy üs / kısa üs (RFC 7919), (gᵏ, yᵏ) önhesaplı / önhesapsız
4. Şifreli metin ve anahtar boyutu maliyeti ne?

## 3. Deney tasarımı

### 3.1 Adil karşılaştırma kararları

| Karar | Gerekçe |
|---|---|
| İki algoritma da aynı motorda (CPython `int` + `pow`) gerçeklenir | Kütüphane farkı algoritma farkı gibi görünmesin |
| RSA-OAEP ayrıca OpenSSL (`cryptography`) ile ölçülür | Python ile C arasındaki sabit çarpanı göstermek için referans |
| ElGamal sabit grup kullanır: RFC 7919 ffdhe2048/3072/4096 | 3072+ bitlik güvenli asal üretmek saatler sürer; pratikte sabit grup kullanılır |
| ElGamal anahtar üretimi = rastgele x + bir üs alma | Grup parametreleri anahtar üretimine dahil edilmez (bu açıkça belirtilir) |
| ElGamal hem tam boy hem kısa üsle ölçülür | Kütüphaneler kısa üs kullanır; ölçekleme eğilimini değiştirir (H4) |
| Mesaj: 32 bayt (256 bit simetrik anahtar) | Açık anahtarlı şifrelemenin tipik kullanımı (anahtar taşıma) |
| Yalın (padding'siz) şemalar ölçülür | Algoritmik maliyet karşılaştırılır; padding'in maliyeti OpenSSL referansında görünür |

### 3.2 Bağımsız değişken: modül boyutu

| Modül (bit) | RSA güvenliği (NIST SP 800-57) | ElGamal grubu | Not |
|---|---|---|---|
| 2048 | 112 bit | ffdhe2048 | |
| 3072 | 128 bit | ffdhe3072 | |
| 4096 | ~140 bit | ffdhe4096 | Eğim hesabı için üçüncü nokta |

7680 bit (192 bit güvenlik) için RFC 7919 grubu yoktur (ffdhe6144/8192 vardır).
Bu boyut ileri çalışmaya bırakıldı.

### 3.3 Bağımlı değişkenler

- Anahtar üretimi, şifreleme ve deşifreleme süresi
- Şifreli metin boyutu (bayt)
- Açık / gizli anahtar boyutu (bayt)

### 3.4 Ölçüm koşulları

- [x] İşlem tek çekirdeğe sabitlenmiş, öncelik yüksek (`psutil`)
- [x] Isınma turu sonrası şifreleme ve deşifrelemede 200 tekrar, anahtar üretiminde 20 tekrar
- [x] Ölçüm sırasında çöp toplayıcı kapalı
- [x] Medyan ve IQR raporlanır, ortalama değil
- [x] Donanım ve yazılım sürümleri `results/env.txt` dosyasında
- [ ] CPU frekansı ve turbo sabitlenmedi: Windows'ta mümkün değil. Linux'ta `cpupower` ile yapılabilir.

## 4. Hipotezler

| Hipotez | Gerekçe |
|---|---|
| H1: RSA şifrelemesi ElGamal'dan çok daha hızlı | e = 65537 → 16 kare alma + 1 çarpma; ElGamal 2 tam üs alma |
| H2: CRT, RSA deşifrelemesini ~3–4 kat hızlandırır | mod p ve mod q'da yarım boyutlu iki üs alma |
| H3: ElGamal şifreli metni RSA'nın 2 katı | (c₁, c₂) çifti |
| H4: Tam üs alma ~k³ ile büyür. Kısa üste ~k² beklenir | Üs bitleri sabit kalınca yalnızca çarpma maliyeti büyür |
| H5: RSA anahtar üretimi en pahalı işlem | Büyük asal arama; ElGamal'da grup sabit |

## 5. Araçlar

| Amaç | Araç |
|---|---|
| Gerçekleme ve ölçüm | Python 3.12, `time.perf_counter_ns`, `psutil` |
| Referans RSA-OAEP | `cryptography` (OpenSSL 3.x) |
| Grup parametreleri | OpenSSL'in yerleşik RFC 7919 grupları, `mpmath` ile formül doğrulaması |
| Test | `pytest` |
| Analiz | `matplotlib` |

## 6. Repo yapısı

```
rsa-elgamal-bench/
├── README.md               # kısa karşılaştırma + sonuçlar
├── proje.md                # bu plan
├── src/rsaeg/              # yalın RSA, ElGamal, asal üretimi, RFC 7919 grupları
├── bench/benchmark.py      # ölçümler -> results/raw/*.csv
├── analysis/analyze.py     # tablolar ve grafikler -> results/
├── tests/                  # doğruluk testleri
└── results/                # ham veri, ortam bilgisi, özet, grafikler
```

## 7. Çıktılar

- [x] Teorik karşılaştırma tablosu (README)
- [x] Ham ölçüm verisi ve ortam bilgisi (`results/raw/`, `results/env.txt`)
- [x] 3 grafik: süre ve boyut, optimizasyon kazançları, anahtar ve şifreli metin boyutları
- [ ] Rapor (.docx), gerekirse README'den üretilir

## 8. İleri çalışma

- C++ ile Botan / Crypto++ üzerinde aynı ölçümler (çapraz doğrulama)
- 7680 bit (192 bit güvenlik) ve EC-ElGamal (P-256, P-384) karşılaştırması
- Linux'ta frekansı sabitlenmiş ölçüm, CPU döngüsü cinsinden raporlama
- CADO-NFS ile küçük modüllerin çarpanlarına ayrılması ve L[1/3] ekstrapolasyonu
- Kuantum sonrası: ML-KEM (liboqs) karşılaştırması

## 9. Kaynaklar

- Rivest, Shamir, Adleman (1978). *A Method for Obtaining Digital Signatures and Public-Key Cryptosystems.* CACM 21(2).
- ElGamal, T. (1985). *A Public Key Cryptosystem and a Signature Scheme Based on Discrete Logarithms.* IEEE Trans. IT 31(4).
- NIST SP 800-57 Part 1 Rev. 5 — anahtar boyutu önerileri
- NIST FIPS 186-5 — RSA anahtar üretimi koşulları
- RFC 7919 — TLS için sonlu cisim Diffie-Hellman grupları (ffdhe)
- RFC 8017 — PKCS #1 v2.2 (OAEP, PSS)
- Menezes, van Oorschot, Vanstone (1996). *Handbook of Applied Cryptography*, Bölüm 8 ve 14.

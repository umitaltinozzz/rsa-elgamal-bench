# Proje 3: Ortada Buluşma Saldırısı (Meet-in-the-Middle)

> **Araştırma sorusu:** Ortada buluşma saldırısı nasıl çalışır, bir mesajı iki kez
> şifrelemek neden güvenliği iki katına çıkarmaz ve bu fikir Diffie-Hellman'ın
> dayandığı ayrık logaritma problemine nasıl uygulanır?

---

## 1. Fikir

Bir hesabın başı ve sonu biliniyor, ortası bilinmiyorsa iki uçtan birden
başlanabilir:

1. Baştan başlayıp mümkün olan bütün ara sonuçları hesapla ve bir **tabloya** yaz.
2. Sondan geriye doğru hesapla; her adımda sonucun tabloda olup olmadığına bak.
3. Eşleşme bulunduğunda iki yarı ortada buluşmuştur ve cevap bulunur.

İki parçayı birlikte denemek **çarpım** kadar iş gerektirir (2ᵏ · 2ᵏ). Ortada
buluşmada ise iki parçayı ayrı ayrı denemek **toplam** kadar iş gerektirir
(2ᵏ + 2ᵏ). Bunun bedeli, tabloyu tutmak için gereken bellektir.

Bu fikri ilk kez Diffie ve Hellman, 1977'de DES şifresini iki kez uygulamanın neden
yeterli olmadığını gösterirken ortaya koydu.

## 2. Birinci uygulama: çift şifreleme

Diyelim ki k bitlik anahtar kullanan bir şifre zayıf kaldı. Akla gelen çözüm, mesajı
iki farklı anahtarla art arda şifrelemek:

> C = E(k₂, E(k₁, P))

Toplam anahtar 2k bit olduğu için saldırganın 2²ᵏ olasılık denemesi gerekiyor
gibi görünür. Ama ortada buluşma bunu kısaltır:

1. Her k₁ için **E(k₁, P)** hesaplanır ve tabloya yazılır (2ᵏ işlem).
2. Her k₂ için **D(k₂, C)**, yani şifrenin k₂ ile çözülmüş hâli hesaplanır ve
   tabloda aranır (2ᵏ işlem).
3. E(k₁, P) = D(k₂, C) ise anahtar çifti bulunmuştur. Yanlış eşleşmeleri elemek için
   ikinci bir mesaj–şifreli metin çiftiyle kontrol edilir.

Toplam yaklaşık **2 · 2ᵏ = 2ᵏ⁺¹** işlem. Yani iki kez şifrelemek güvenliği 2k bite
değil, yalnızca **k + 1** bite çıkarır. **Üçlü DES**'in (3DES) iki değil üç aşamalı
olmasının sebebi budur.

### Deney

Gerçek AES şifresini kullandım, ama anahtarın yalnızca k bitinin bilinmediğini
kabul ettim. Böylece deneyler kısa sürüyor; yöntemin davranışı gerçek anahtar
boyutlarıyla aynı. Her ölçümde en kötü durumu aldım, yani aranan anahtar en son
denenen değerdi.

| Her anahtar | Kaba kuvvet | Ortada buluşma |
|---|---|---|
| 6 bit | 4.160 işlem | 128 işlem |
| 8 bit | 65.792 işlem | 512 işlem |
| 10 bit | 1.049.600 işlem (10,7 s) | 2.048 işlem (0,02 s) |
| 16 bit | ~4,3 milyar işlem (~13 saat, tahmini) | 131.072 işlem (1,3 s) |
| 18 bit | – | 524.288 işlem (5,5 s) |

Anahtar 1 bit büyüdüğünde kaba kuvvette iş **4 katına**, ortada buluşmada ise
**2 katına** çıkıyor. Grafikteki eğimler bunu gösteriyor: 1,99 ve 1,00.

## 3. İkinci uygulama: ayrık logaritma (bebek adım – dev adım)

Diffie-Hellman ve ElGamal'ın güvenliği şu soruya dayanır: **aˣ mod q = y**
verildiğinde x nedir? Kaba kuvvetle a⁰, a¹, a², … sırayla denenir; en kötü
durumda q kadar adım sürer.

Shanks'ın 1971'de yayımladığı **bebek adım – dev adım** (baby-step giant-step)
algoritması bir ortada buluşma yöntemidir:

1. m ≈ √q seçilir ve x = i·m + j yazılır.
2. **Bebek adımları:** a⁰, a¹, …, aᵐ⁻¹ hesaplanıp tabloya yazılır.
3. **Dev adımları:** y, y·a⁻ᵐ, y·a⁻²ᵐ, … hesaplanır ve her biri tabloda aranır.
4. aʲ = y · a⁻ⁱᵐ eşleşmesi bulununca x = i·m + j olur.

Toplam yaklaşık **2√q** adım. Yani q'nun bit uzunluğu iki katına çıkınca saldırının
maliyeti ancak karekökü kadar artar.

### Deney

**Küçük sayılarla:** q = 353, a = 3 ve açık anahtar y = 40 (Proje 2'deki Ali'nin
açık anahtarı). Bebek adım – dev adım, gizli x = 97'yi 25 adımda buldu; kaba kuvvet
98 adım sürdü.

**Büyüyen asallarla:**

| Asal q | Kaba kuvvet | Bebek adım – dev adım |
|---|---|---|
| 16 bit | 60.538 adım | 493 adım |
| 24 bit | ~13 milyon adım (0,9 s) | 7.210 adım |
| 40 bit | ~1 trilyon adım (denenmedi) | ~2 milyon adım (0,6 s) |

Eğimler: kaba kuvvet 0,97, bebek adım – dev adım 0,50. Yani q 1 bit büyüyünce kaba
kuvvette iş 2 katına, bu algoritmada ise yalnızca **√2 katına** çıkıyor.

![Grafik](results/grafik.png)

## 4. Bu sonuçlar ne anlama geliyor?

- **Çift şifreleme işe yaramaz.** İki kez şifrelemek güvenliği yalnızca 1 bit
  artırır. Gerçekten güvenliği artırmak için ya daha uzun anahtar ya da üç aşamalı
  şifreleme gerekir.
- **Ayrık logaritmanın güvenliği bit uzunluğunun yarısıdır.** Bebek adım – dev adım
  her grupta çalışır. Bu yüzden n bitlik bir grubun sağlayabileceği güvenlik en fazla
  n/2 bittir. Eliptik eğrilerde 256 bitlik anahtarın "128 bit güvenlik" sağlaması
  bundandır.
- **Gizli sayı kısaysa maliyeti asal değil, gizli sayı belirler.** Demo 2'de 64 bitlik
  asal kullandım ama gizli x yalnızca 32 bitti; algoritma x'i √(2³²) = 2¹⁶ adımda
  buldu. Proje 1'deki kısa gizli sayıların neden 225–325 bit seçildiği de buradan
  çıkıyor: 112 bit güvenlik için x en az 2 · 112 = 224 bit olmalı.
- **2048 bitlik bir grupta** bebek adım – dev adım yaklaşık 2¹⁰²⁴ adım ve bir o
  kadar bellek gerektirirdi; bu imkânsızdır. Büyük gruplarda daha hızlı yöntemler
  (sayı cismi eleği gibi) vardır, ama onlar da pratikte erişilemeyecek kadar yavaştır.

## Çalıştırma

```bash
pip install -r requirements.txt
python demo_1_cift_sifreleme.py     # 16+16 bit çift AES'i ortada buluşma ile kırmak
python demo_2_ayrik_logaritma.py    # bebek adım – dev adım: küçük örnek, 40 bit, kısa x
python olcum.py                     # ölçekleme deneyi -> results/ (~30 s)
python -m pytest tests              # 10 test
```

## Dosyalar

```
obm/cift_sifreleme.py   çift AES, kaba kuvvet ve ortada buluşma
obm/ayrik_log.py        kaba kuvvet ve bebek adım – dev adım
demo_*.py               gösterimler
olcum.py                ölçekleme deneyi
results/                ölçüm verisi (olcum.csv), özet (ozet.md), grafik
tests/test_obm.py       testler
```

## Kaynaklar

- Diffie, W., Hellman, M. (1977). *Exhaustive Cryptanalysis of the NBS Data Encryption Standard.* Computer 10(6).
- Merkle, R., Hellman, M. (1981). *On the Security of Multiple Encryption.* CACM 24(7).
- Shanks, D. (1971). *Class number, a theory of factorization, and genera.* Proc. Symp. Pure Math. 20.
- Menezes, van Oorschot, Vanstone (1996). *Handbook of Applied Cryptography*, Bölüm 3.6 ve 7.2.
- Stallings, W. *Cryptography and Network Security*, çoklu şifreleme ve 3DES bölümü.

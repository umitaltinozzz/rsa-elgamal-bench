# Proje 1: RSA ve ElGamal — Algoritmik Karşılaştırma

> **Araştırma sorusu:** RSA ve ElGamal algoritmik açıdan nasıl farklılaşır ve bu
> farklar aynı koşullarda yapılan ölçümlerde görünür mü?

Bu proje iki bölümden oluşuyor. Önce iki yöntemi kâğıt üzerinde karşılaştırıyorum,
ardından bu karşılaştırmayı bilgisayarda ölçerek doğruluyorum.

Plan: [`proje.md`](proje.md) · Bütün ölçüm tabloları: [`results/summary.md`](results/summary.md)

---

## 1. Kısa karşılaştırma

RSA ve ElGamal, **açık anahtarlı** şifreleme yöntemleridir. Herkesin bildiği bir
açık anahtar ve yalnızca sahibinin bildiği bir gizli anahtar vardır. Mesajı herkes
açık anahtarla şifreleyebilir, ama şifreyi yalnızca gizli anahtarın sahibi
çözebilir.

Aşağıda "mod n" ifadesi, bir sayının n'ye bölümünden kalan demektir (örneğin
17 mod 5 = 2).

### İki yöntem yan yana

| | **RSA** (1977) | **ElGamal** (1985) |
|---|---|---|
| Neye dayanıyor? | Büyük bir sayıyı asal çarpanlarına ayırmanın zorluğuna | Ayrık logaritmanın zorluğuna: aˣ mod q biliniyorken x'i bulmak |
| Anahtar nasıl üretilir? | İki büyük asal p ve q seçilir. n = p·q, ø(n) = (p−1)(q−1). e seçilir, d·e = 1 mod ø(n) olacak şekilde d bulunur | Herkesin bildiği büyük asal q ve a sayısı kullanılır. Gizli x seçilir, y = aˣ mod q hesaplanır |
| Açık anahtar / gizli anahtar | {e, n} / {d, n} | y / x |
| Şifreleme | C = Mᵉ mod n | Her seferinde yeni bir rastgele k seçilir: C₁ = aᵏ mod q, C₂ = M·yᵏ mod q |
| Şifre çözme | M = Cᵈ mod n | K = C₁ˣ mod q bulunur, M = C₂ · K⁻¹ mod q |
| Şifreleme ne kadar zahmetli? | Az. e genelde 65537 seçilir; bu sayıyla kuvvet almak 16 kare alma ve 1 çarpma demek | Çok. İki büyük kuvvet alma işlemi var (aᵏ ve yᵏ) |
| Şifre çözme ne kadar zahmetli? | Çok. d çok uzun bir sayı. Ama Çin Kalan Teoremi ile 3–4 kat hızlandırılabilir | Bir büyük kuvvet alma ve bir bölme |
| Aynı mesaj iki kez şifrelenirse? | Yalın hâliyle aynı sonucu verir (deterministik). Bu bir zayıflık | Her seferinde farklı sonuç verir, çünkü k her seferinde değişir |
| Şifreli metnin boyutu | Anahtar boyutu kadar | Anahtar boyutunun **2 katı** (C₁ ve C₂) |
| Önceden hesaplama | Gerek yok, şifreleme zaten hızlı | aᵏ ve yᵏ mesaja bağlı değil; mesaj gelmeden önce hesaplanabilir |

### Zorluk karşılaştırması

Bu tabloda "anahtar uzunluğu 2 katına çıkınca işlem süresi kaç katına çıkar?"
sorusuna verilen teorik cevaplar var. Kuvvet alma işlemi, anahtar uzunluğunun
**küpüyle** büyür: uzunluk 2 katına çıkınca süre
yaklaşık 8 katına çıkar.

| İşlem | RSA | ElGamal |
|---|---|---|
| Anahtar üretimi | En pahalı işlem: uygun asal bulunana kadar birçok sayı denenir (~16 kat) | Bir kuvvet alma (~8 kat) |
| Şifreleme | Ucuz: e küçük ve sabit, sadece çarpmanın maliyeti artar (~4 kat) | İki kuvvet alma (~8 kat) |
| Şifre çözme | Bir kuvvet alma (~8 kat) | Bir kuvvet alma (~8 kat) |

### Güvenlik ve günlük kullanım

- **Anahtar boyutu:** İki yöntem aynı güvenlik için benzer boyutta anahtar ister:
  bugün en az 2048 bit (yaklaşık 617 basamaklı sayılar), uzun vadede 3072 bit
  önerilir.
- **RSA'nın zayıf noktası:** Yalın RSA deterministiktir, yani aynı mesaj hep aynı
  şifreli metni verir. Bu yüzden gerçekte mesaj, şifrelenmeden önce rastgele
  baytlarla doldurulur. Bu işleme **padding** denir; RSA için standart padding
  yönteminin adı **OAEP**'tir.
- **ElGamal'ın zayıf noktası:** Güvenliği, her şifrelemede yeni ve gizli bir k
  kullanılmasına bağlıdır. k bir kez bile tekrar ederse, şifreli mesajlar gizli
  anahtar bilinmeden çözülebilir.
- **Günümüzde:** ElGamal'ın fikri eliptik eğri denen yapılara taşınabiliyor ve
  böylece çok daha kısa anahtarlarla aynı güvenlik sağlanıyor. Bu yüzden bugün
  internette ayrık logaritmaya dayalı eliptik eğri yöntemleri giderek RSA'nın
  yerini alıyor.
- **Kuantum bilgisayarlar:** İki yöntem de yeterince güçlü bir kuantum bilgisayar
  tarafından kırılabilir. Bu yüzden yerlerini alacak yeni yöntemler üzerinde
  çalışılıyor.

**Özet:** RSA'da şifreleme ucuz; şifre çözme ve anahtar üretme pahalı. Şifreli
metin küçük. ElGamal'da şifreleme pahalı ama önceden hesaplanabiliyor; şifreli
metin iki kat büyük ama aynı mesaj her seferinde farklı şifreleniyor.

---

## 2. Deney: teoriyi ölçmek

Yukarıdaki iddiaları bilgisayarda ölçerek sınadım.

- İki yöntemi de **aynı ortamda, Python ile kendim yazdım.** Böylece ölçülen farklar
  kullanılan araçtan değil, yöntemlerin kendisinden kaynaklanıyor.
- ElGamal için q ve a sayılarını kendim üretmedim. Gerçek sistemlerde kullanılan
  ve RFC 7919 adlı internet standardında yayımlanan hazır sayıları kullandım.
- Her işlemi 200 kez, anahtar üretimini 20 kez ölçtüm. Sonuç olarak **medyanı**
  verdim: ölçümler küçükten büyüğe sıralandığında ortada kalan değer. Medyan,
  arada bir yaşanan aşırı yavaş ölçümlerden etkilenmez.
- ElGamal'ı iki şekilde ölçtüm. "Uzun gizli sayı"da x ve k, q kadar uzun. "Kısa
  gizli sayı"da ise gerçek uygulamaların yaptığı gibi 225–325 bit uzunluğunda.
- Bilgisayar: Intel işlemci, Windows 11, Python 3.12. Ayrıntılar `results/env.txt`'de.

### Temel sonuçlar

Süreler milisaniye (ms) cinsinden; 1 saniye = 1000 ms.

| İşlem | RSA 2048 bit | ElGamal 2048 bit | RSA 3072 bit | ElGamal 3072 bit |
|---|---|---|---|---|
| Anahtar üretimi | 725 ms | 18,5 ms (kısa: 1,9 ms) | 2,42 saniye | 56 ms (kısa: 4,8 ms) |
| Şifreleme | **0,12 ms** | 41 ms (kısa: 4,5 ms) | **0,23 ms** | 123 ms (kısa: 11 ms) |
| Şifreleme, önceden hesaplama ile | – | **0,05 ms** | – | **0,06 ms** |
| Şifre çözme | 7,1 ms (Çin Kalan Teoremi olmadan: 23 ms) | 22,6 ms (kısa: **2,9 ms**) | 19,9 ms (Çin Kalan Teoremi olmadan: 67 ms) | 68 ms (kısa: **7,0 ms**) |
| Şifreli metin boyutu | 256 bayt | **512 bayt** | 384 bayt | **768 bayt** |

4096 bit sonuçları dahil bütün tablolar: [`results/summary.md`](results/summary.md)

![Süre ve anahtar boyutu](results/times.png)

### Beklentiler tuttu mu?

| Beklenti | Sonuç | Ölçüm |
|---|---|---|
| RSA ile şifreleme çok daha hızlı | ✅ | ElGamal, uzun gizli sayıyla 330–735 kat, kısa gizli sayıyla 37–58 kat daha yavaş |
| Çin Kalan Teoremi şifre çözmeyi 3–4 kat hızlandırır | ✅ | 3,2 / 3,4 / 3,5 kat |
| ElGamal'ın şifreli metni 2 kat büyük | ✅ | Tam olarak 2 kat |
| İşlem süresi anahtar uzunluğunun küpüyle artar | ⚠️ Kısmen | 3 yerine 2,6–2,8 çıktı (aşağıda açıklıyorum) |
| RSA'da anahtar üretmek en pahalı işlem | ✅ | ElGamal'dakinin 35–43 katı |

![Hızlandırma yöntemlerinin etkisi](results/gains.png)

### Beklentiden farklı çıkanlar

- **Neden küp değil?** "Küpüyle artar" hesabı, büyük sayıların okulda öğrendiğimiz
  alt alta çarpma yöntemiyle çarpıldığını varsayar. Python ise büyük sayıları
  **Karatsuba** adlı daha hızlı bir yöntemle çarpıyor. Bunu hesaba katınca
  beklenen değer 3 değil yaklaşık 2,6 oluyor. Ölçtüğüm değerler buna çok yakın:

  | İşlem | Beklenen | Ölçülen |
  |---|---|---|
  | Uzun gizli sayıyla kuvvet alma | 2,58 | 2,72–2,77 |
  | RSA ile şifreleme (e hep 65537) | 1,58 | 1,61 |
  | Kısa gizli sayıyla kuvvet alma | ~2,1 | 2,20–2,35 |

- **Kısa gizli sayılı ElGamal, RSA'dan hızlı şifre çözüyor.** ElGamal'daki x
  yalnızca 225–325 bit, RSA'daki d ise yaklaşık 2048 bit. Uzun gizli sayılı ElGamal
  ise Çin Kalan Teoremi kullanmayan RSA ile neredeyse aynı sürede şifre çözüyor,
  çünkü ikisi de aynı büyüklükte tek bir kuvvet alma işlemi yapıyor.
- **Önceden hesaplama ElGamal şifrelemesini 100–300 kat hızlandırıyor.** Mesaj
  geldiğinde geriye tek bir çarpma kalıyor. Bu, ElGamal'ın RSA'ya göre en önemli
  pratik avantajı.
- **Python, C ile yazılmış OpenSSL kütüphanesinden yaklaşık 25 kat yavaş.** Ama
  anahtar büyüdükçe sürenin artış biçimi ikisinde de aynı. Yani dil yalnızca
  hızı değiştiriyor, yöntemin davranışını değiştirmiyor.
- RSA anahtar üretiminin artış oranı (2,6) güvenilir değil. Asal sayı arama rastgele
  bir süreç olduğu için süreler çok dağınık çıktı (örneğin 4096 bitte 3,7 ile 6,6
  saniye arasında).

---

## Çalıştırma

```bash
pip install -r requirements.txt

python -m pytest                    # doğruluk testleri
python bench/benchmark.py           # tam ölçüm (~15 dakika); --quick ile ~1 dakika
python analysis/analyze.py          # results/summary.md ve grafikler
```

## Dosyalar

```
src/rsaeg/         RSA ve ElGamal kodu, asal sayı üretimi, RFC 7919 sayıları
bench/             ölçüm programı
analysis/          tablo ve grafikleri üreten program
tests/             doğruluk testleri (küçük sayılı RSA örneği dahil)
results/           ham ölçüm verisi, bilgisayar bilgisi, özet ve grafikler
```

> **Uyarı:** Buradaki kod eğitim ve ölçüm amaçlıdır. Padding kullanmaz ve saldırılara
> karşı korunmamıştır. Gerçek verileri korumak için denetlenmiş kütüphaneler
> kullanılmalıdır.

## Lisans

MIT

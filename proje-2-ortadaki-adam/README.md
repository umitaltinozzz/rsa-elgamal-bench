# Proje 2: Diffie-Hellman'a Karşı Ortadaki Adam Saldırısı

> **Araştırma sorusu:** Diffie-Hellman anahtar değişimi ortadaki adam saldırısına
> neden açıktır ve bu saldırı nasıl önlenir?

Bu klasörde saldırının ne olduğunu açıklıyor, saldırının 7 adımını kodla
birebir uyguluyor ve saldırıyı durduran iki yöntemi gösteriyorum. Her şey
bilgisayarın içinde çalışan bir **simülasyon**; gerçek bir ağa ya da başka birinin
cihazına hiçbir şey yapılmıyor.

---

## 1. Diffie-Hellman kısaca

Diffie-Hellman (1976), iki kişinin herkesin dinleyebildiği bir kanal üzerinden,
**hiç buluşmadan ortak bir gizli anahtar** oluşturmasını sağlayan yöntemdir. Bu
anahtar daha sonra mesajları hızlı bir simetrik şifreleme yöntemiyle (örneğin AES)
şifrelemek için kullanılır.

1. Herkes iki sayı üzerinde anlaşır: büyük bir asal sayı **q** ve **a** sayısı.
2. Ali gizli bir **xA** seçer, **yA = a^xA mod q** sayısını Mehmet'e gönderir.
3. Mehmet gizli bir **xB** seçer, **yB = a^xB mod q** sayısını Ali'ye gönderir.
4. Ali **K = yB^xA mod q**, Mehmet **K = yA^xB mod q** hesaplar. İkisi de aynı
   sayıyı bulur, çünkü ikisi de a^(xA·xB) mod q'ya eşittir.

Kanalı dinleyen biri yA ve yB'yi görür, ama K'yı bulmak için xA ya da xB'yi
bilmesi gerekir. Bunu bulmak "ayrık logaritma" problemini çözmek demektir ve büyük
sayılarda pratikte imkânsızdır.

## 2. Saldırı: sorun nerede?

Diffie-Hellman, **gelen sayının gerçekten karşı taraftan geldiğini kontrol
etmez.** Mehmet, eline geçen yA'nın Ali'ye ait olduğunu varsayar. Kanalda yalnızca
dinlemekle kalmayıp mesajları **değiştirebilen** biri (Veli) bu varsayımı kullanır:

| Adım | Ne oluyor |
|---|---|
| 1 | Veli iki gizli sayı seçer (XD1, XD2) ve açık hâllerini hesaplar (YD1, YD2) |
| 2 | Ali yA'yı Mehmet'e gönderir |
| 3 | Veli yA'yı yakalar, Mehmet'e kendi YD1'ini gönderir. Ali ile ortak anahtarı K2'yi hesaplar |
| 4 | Mehmet, YD1'in Ali'den geldiğini sanarak K1'i hesaplar |
| 5 | Mehmet yB'yi Ali'ye gönderir |
| 6 | Veli yB'yi yakalar, Ali'ye kendi YD2'sini gönderir. Mehmet ile ortak anahtarı K1'i hesaplar |
| 7 | Ali, YD2'nin Mehmet'ten geldiğini sanarak K2'yi hesaplar |

Sonuçta Ali ile Mehmet aynı anahtarı paylaştıklarını sanır. Gerçekte ise Ali
Veli ile (K2), Mehmet da Veli ile (K1) konuşur. Veli her mesajı bir anahtarla
çözer, okur, isterse değiştirir ve diğer anahtarla yeniden şifreleyip iletir.
Şifreleme matematiksel olarak hiç kırılmamıştır; saldırı tamamen **kimlik
doğrulamanın eksik olmasından** kaynaklanır.

Aynı sorun Proje 1'deki RSA ve ElGamal için de geçerlidir: Mehmet'in elindeki
"Ali'nin açık anahtarı" aslında Veli'ye aitse, Mehmet mesajını doğrudan Veli için
şifrelemiş olur.

### Gerçek hayattan örnekler

- **Sahte Wi-Fi ağları:** Kafe ya da havalimanında gerçek ağı taklit eden bir
  erişim noktası, bağlanan herkesin trafiğinin arasına girebilir.
- **DigiNotar (2011):** Hollandalı bir sertifika otoritesi hacklendi ve
  google.com için sahte sertifika üretildi. Bu sertifika, ağırlıklı olarak
  İran'daki kullanıcıların trafiğine ortadaki adam saldırısı yapmak için kullanıldı.
- **Superfish (2015):** Bazı Lenovo dizüstü bilgisayarlarda önceden yüklü gelen bir
  reklam yazılımı, kendi kök sertifikasını sisteme ekliyordu. Bu sertifikanın gizli
  anahtarı bütün cihazlarda aynıydı; o anahtarı ele geçiren herkes bu cihazların
  şifreli trafiğine ortadaki adam saldırısı yapabilirdi.
- **Logjam (2015):** Ortadaki saldırgan, TLS bağlantısını eski ve zayıf 512 bitlik
  Diffie-Hellman'a düşürmeye zorlayabiliyordu. Bu boyutta ayrık logaritma
  çözülebildiği için bağlantı kırılabiliyordu.

## 3. Savunmalar

Hepsinin ortak fikri aynı: **açık anahtarın gerçekten beklenen kişiye ait olduğunu
doğrulamak.**

| Yöntem | Nasıl çalışır | Nerede kullanılır |
|---|---|---|
| **İmzalı Diffie-Hellman** | Her taraf, Diffie-Hellman sayısını kendi uzun süreli kimlik anahtarıyla imzalar. Karşı taraf imzayı önceden güvenle aldığı açık anahtarla doğrular. Veli sayıyı değiştirirse imza tutmaz | TLS 1.3 (sunucu anahtar değişimini sertifikasındaki anahtarla imzalar), SSH |
| **Sertifikalar** | Kimlik anahtarının kime ait olduğuna güvenilen bir kurum (sertifika otoritesi) kefil olur | HTTPS'teki kilit simgesi |
| **Güvenlik kodu karşılaştırma** | İki taraf ortak anahtarın kısa bir özetini başka bir yoldan (telefonda, yüz yüze) karşılaştırır. Veli varsa kodlar farklı çıkar | WhatsApp ve Signal'deki güvenlik numaraları |
| **İlk kullanımda güven** | İlk bağlantıda görülen anahtar kaydedilir, sonra değişirse uyarı verilir | SSH'nin "host key changed" uyarısı |

Bu projede ilk ve üçüncü yöntemi kodladım.

## 4. Kod ve sonuçlar

```bash
pip install -r requirements.txt
python demo_1_kucuk_sayilar.py  # küçük sayılarla (q = 353, a = 3) 7 adım
python demo_2_saldiri.py        # 2048 bitte: Veli mesajı okur ve değiştirir
python demo_3_savunma.py        # güvenlik kodu ve imzalı Diffie-Hellman
python -m pytest tests          # 10 test
```

**Küçük sayılarla (demo 1):** Saldırı yokken Ali ve Mehmet ortak anahtar olarak 160'ı
bulur. Veli araya girdiğinde Ali'nin anahtarı 170, Mehmet'inki
259 olur. Veli ikisini de bilir.

**Gerçek boyutta saldırı (demo 2):** 2048 bitlik standart grup (RFC 7919) ve
AES-GCM şifrelemesiyle Ali "Kira için IBAN: TR12 3456" yazar. Veli mesajı okur,
IBAN'ı değiştirir; Mehmet "TR99 6666" alır ve hiçbir hata görmez.

**Savunmalar (demo 3):**
- Güvenlik kodları saldırı yokken aynı çıkar (örneğin `7249 0577 6251`).
  Veli varken farklı çıkar ve saldırı fark edilir.
- İmzalı Diffie-Hellman'da Veli sayıyı değiştirince Mehmet'in imza kontrolü başarısız
  olur ve bağlantı kesilir: *"Mehmet: Ali'nin açık anahtarındaki imza geçersiz"*.

### Dosyalar

```
mitm/dh.py          Diffie-Hellman, anahtar türetme, AES-GCM, güvenlik kodu
mitm/protokol.py    Ali, Mehmet, Veli ve mesajların geçtiği kanal
demo_*.py           gösterimler
tests/test_mitm.py  saldırının ve savunmaların testleri
```

> **Not:** Buradaki kod eğitim amaçlıdır. Saldırı yalnızca program içindeki
> simülasyonda çalışır; gerçek ağ trafiğine müdahale etmez.

## Kaynaklar

- Diffie, W., Hellman, M. (1976). *New Directions in Cryptography.* IEEE Trans. IT 22(6).
- Stallings, W. *Cryptography and Network Security*, Diffie-Hellman ve ortadaki adam saldırısı bölümü (küçük sayılı örnekler buradan).
- RFC 7919: TLS için sonlu cisim Diffie-Hellman grupları
- RFC 8446: TLS 1.3 (anahtar değişiminin imzalanması: CertificateVerify)
- Adrian, D. ve diğ. (2015). *Imperfect Forward Secrecy: How Diffie-Hellman Fails in Practice* (Logjam).

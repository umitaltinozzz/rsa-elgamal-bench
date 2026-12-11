# Açık Anahtarlı Kriptografi Üzerine Üç Araştırma

Bu repoda üç araştırma var. Her klasör kendi başına çalışır ve kendi açıklamasını,
kodunu ve testlerini içerir.

| | Konu | Klasör |
|---|---|---|
| **Proje 1** | RSA ve ElGamal yöntemlerini algoritmik açıdan karşılaştırma: teori ve ölçüm | [`proje-1-rsa-elgamal/`](proje-1-rsa-elgamal/) |
| **Proje 2** | Diffie-Hellman anahtar değişimine ortadaki adam saldırısı: araştırma, simülasyon ve savunmalar | [`proje-2-ortadaki-adam/`](proje-2-ortadaki-adam/) |
| **Proje 3** | Ortada buluşma saldırısı: çift şifreleme neden güvenliği ikiye katlamaz, ayrık logaritmada bebek adım – dev adım | [`proje-3-ortada-bulusma/`](proje-3-ortada-bulusma/) |

## Çalıştırma

```bash
cd proje-1-rsa-elgamal && pip install -r requirements.txt && python -m pytest
cd proje-2-ortadaki-adam && pip install -r requirements.txt && python -m pytest tests
cd proje-3-ortada-bulusma && pip install -r requirements.txt && python -m pytest tests
```

Kodların hepsi eğitim amaçlıdır. Saldırılar yalnızca projelerin kendi ürettiği
anahtarlara ve program içindeki simülasyona uygulanır.

## Lisans

MIT

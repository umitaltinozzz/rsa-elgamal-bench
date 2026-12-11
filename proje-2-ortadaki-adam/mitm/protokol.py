"""Ali, Mehmet ve saldırgan Veli'nin yerel simülasyonu.

Ağ yoktur: mesajlar Python nesneleri olarak bir "kanal"dan geçer. Kanala bir
saldırgan bağlanırsa her mesajı görebilir, değiştirebilir veya yerine başka
mesaj koyabilir. Bu, gerçek ağda saldırganın trafiğin arasına girmesinin modelidir.
"""

from dataclasses import dataclass, field

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from . import dh


# İsimlerin Türkçe ekleri (ilgi hâli ve ayrılma hâli)
_EKLER = {"Ali": ("Ali'nin", "Ali'den"), "Mehmet": ("Mehmet'in", "Mehmet'ten")}


def _ilgi(ad):
    return _EKLER.get(ad, (ad + "'in", ""))[0]


def _ayrilma(ad):
    return _EKLER.get(ad, ("", ad + "'den"))[1]


class SaldiriTespitEdildi(Exception):
    """İmza doğrulanamadı: açık anahtar yolda değiştirilmiş."""


def _y_bayt(y: int) -> bytes:
    return y.to_bytes((y.bit_length() + 7) // 8 or 1, "big")


@dataclass
class Taraf:
    ad: str
    grup: dh.Grup
    x: int = None
    imza_anahtari: Ed25519PrivateKey = None          # uzun süreli kimlik anahtarı (imzalı modda)
    bilinen_kimlikler: dict = field(default_factory=dict)  # ad -> Ed25519PublicKey (önceden güvenle alınmış)
    K: int = None
    anahtar: bytes = None
    gunluk: list = field(default_factory=list)

    def __post_init__(self):
        self.x, self.y = dh.anahtar_cifti(self.grup, self.x)

    def dh_mesaji(self) -> dict:
        msg = {"tip": "dh", "kimden": self.ad, "y": self.y, "imza": None}
        if self.imza_anahtari is not None:
            msg["imza"] = self.imza_anahtari.sign(b"DH|" + self.ad.encode() + b"|" + _y_bayt(self.y))
        return msg

    def dh_al(self, msg: dict):
        kimden, y = msg["kimden"], msg["y"]
        if kimden in self.bilinen_kimlikler:
            pub: Ed25519PublicKey = self.bilinen_kimlikler[kimden]
            if msg["imza"] is None:
                raise SaldiriTespitEdildi(f"{self.ad}: {_ayrilma(kimden)} gelen açık anahtar imzasız")
            try:
                pub.verify(msg["imza"], b"DH|" + kimden.encode() + b"|" + _y_bayt(y))
            except InvalidSignature:
                raise SaldiriTespitEdildi(f"{self.ad}: {_ilgi(kimden)} açık anahtarındaki imza geçersiz")
        self.K = dh.ortak_anahtar(self.grup, y, self.x)
        self.anahtar = dh.oturum_anahtari(self.K)
        self.gunluk.append(f"aldığım açık anahtar y = {y}, ortak anahtar K = {self.K}")

    def gonder(self, metin: str) -> dict:
        return {"tip": "veri", "kimden": self.ad, "paket": dh.sifrele(self.anahtar, metin)}

    def al(self, msg: dict) -> str:
        return dh.coz(self.anahtar, msg["paket"])

    @property
    def guvenlik_kodu(self) -> str:
        return dh.guvenlik_kodu(self.K)


@dataclass
class Veli:
    """Saldırgan. Adım 1: iki gizli anahtar (XD1, XD2) ve bunların açık anahtarları (YD1, YD2).

    K1: Mehmet ile paylaştığı anahtar   (YB ^ XD1)
    K2: Ali ile paylaştığı anahtar (YA ^ XD2)
    """

    grup: dh.Grup
    XD1: int = None
    XD2: int = None
    degistir: callable = None  # mesajı değiştirmek isterse: metin -> yeni metin
    K1: int = None
    K2: int = None
    okunanlar: list = field(default_factory=list)

    def __post_init__(self):
        self.XD1, self.YD1 = dh.anahtar_cifti(self.grup, self.XD1)
        self.XD2, self.YD2 = dh.anahtar_cifti(self.grup, self.XD2)

    def araya_gir(self, msg: dict) -> dict:
        if msg["tip"] == "dh":
            yeni = dict(msg)
            if msg["kimden"] == "Ali":      # adım 3: YA'yı yakala, Mehmet'e YD1 gönder
                self.K2 = pow(msg["y"], self.XD2, self.grup.q)
                yeni["y"] = self.YD1
            else:                              # adım 6: YB'yi yakala, Ali'ye YD2 gönder
                self.K1 = pow(msg["y"], self.XD1, self.grup.q)
                yeni["y"] = self.YD2
            return yeni  # imza (varsa) olduğu gibi kalır: Veli Ali/Mehmet adına imza atamaz
        # veri mesajı: gönderenin anahtarıyla çöz, oku, (gerekirse değiştir), alıcının anahtarıyla yeniden şifrele
        if msg["kimden"] == "Ali":
            gelen_anahtar, giden_anahtar = dh.oturum_anahtari(self.K2), dh.oturum_anahtari(self.K1)
        else:
            gelen_anahtar, giden_anahtar = dh.oturum_anahtari(self.K1), dh.oturum_anahtari(self.K2)
        metin = dh.coz(gelen_anahtar, msg["paket"])
        self.okunanlar.append((msg["kimden"], metin))
        if self.degistir:
            metin = self.degistir(metin)
        return {**msg, "paket": dh.sifrele(giden_anahtar, metin)}


def ilet(msg: dict, saldirgan: Veli = None) -> dict:
    """Kanal: saldırgan varsa mesaj önce ondan geçer."""
    return saldirgan.araya_gir(msg) if saldirgan else msg


def anahtar_degisimi(ali: Taraf, mehmet: Taraf, saldirgan: Veli = None):
    """Sıra: Ali YA'yı gönderir (adım 2), Mehmet YB'yi gönderir (adım 5)."""
    mehmet.dh_al(ilet(ali.dh_mesaji(), saldirgan))
    ali.dh_al(ilet(mehmet.dh_mesaji(), saldirgan))


def kimlik_olustur():
    """Uzun süreli imza anahtarı ve herkese dağıtılacak açık hâli (gerçekte: sertifika)."""
    k = Ed25519PrivateKey.generate()
    return k, k.public_key()

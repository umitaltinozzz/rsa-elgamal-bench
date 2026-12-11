import pytest
from cryptography.exceptions import InvalidTag

from mitm import dh
from mitm.protokol import Veli, SaldiriTespitEdildi, Taraf, anahtar_degisimi, ilet, kimlik_olustur

G = dh.RFC7919_2048


def test_kucuk_sayili_ornek():
    ali, mehmet = Taraf("Ali", dh.KUCUK, x=97), Taraf("Mehmet", dh.KUCUK, x=233)
    assert (ali.y, mehmet.y) == (40, 248)
    anahtar_degisimi(ali, mehmet)
    assert ali.K == mehmet.K == 160


def test_kucuk_grup_ilkel_kok():
    assert len({pow(3, i, 353) for i in range(1, 353)}) == 352


def test_saldiri_yokken_mesaj_iletilir():
    ali, mehmet = Taraf("Ali", G), Taraf("Mehmet", G)
    anahtar_degisimi(ali, mehmet)
    assert ali.K == mehmet.K
    assert mehmet.al(ilet(ali.gonder("merhaba"))) == "merhaba"


def test_veli_okur_ve_degistirir():
    ali, mehmet = Taraf("Ali", G), Taraf("Mehmet", G)
    veli = Veli(G, degistir=lambda m: m.upper())
    anahtar_degisimi(ali, mehmet, veli)
    assert ali.K != mehmet.K
    assert (veli.K2, veli.K1) == (ali.K, mehmet.K)
    assert mehmet.al(ilet(ali.gonder("gizli"), veli)) == "GIZLI"
    assert veli.okunanlar == [("Ali", "gizli")]


def test_veli_cevirmezse_cozulemez():
    ali, mehmet = Taraf("Ali", G), Taraf("Mehmet", G)
    anahtar_degisimi(ali, mehmet, Veli(G))
    with pytest.raises(InvalidTag):
        mehmet.al(ali.gonder("x"))  # Veli paketi çevirmezse Mehmet çözemez


def test_guvenlik_kodu():
    ali, mehmet = Taraf("Ali", G), Taraf("Mehmet", G)
    anahtar_degisimi(ali, mehmet)
    assert ali.guvenlik_kodu == mehmet.guvenlik_kodu
    ali, mehmet = Taraf("Ali", G), Taraf("Mehmet", G)
    anahtar_degisimi(ali, mehmet, Veli(G))
    assert ali.guvenlik_kodu != mehmet.guvenlik_kodu


def _imzali():
    a, a_pub = kimlik_olustur()
    b, b_pub = kimlik_olustur()
    return (Taraf("Ali", G, imza_anahtari=a, bilinen_kimlikler={"Mehmet": b_pub}),
            Taraf("Mehmet", G, imza_anahtari=b, bilinen_kimlikler={"Ali": a_pub}))


def test_imzali_dh_normal_calisir():
    ali, mehmet = _imzali()
    anahtar_degisimi(ali, mehmet)
    assert ali.K == mehmet.K


def test_imzali_dh_saldiriyi_yakalar():
    ali, mehmet = _imzali()
    with pytest.raises(SaldiriTespitEdildi):
        anahtar_degisimi(ali, mehmet, Veli(G))


def test_imzasiz_mesaj_reddedilir():
    ali, mehmet = _imzali()
    msg = ali.dh_mesaji()
    msg["imza"] = None
    with pytest.raises(SaldiriTespitEdildi):
        mehmet.dh_al(msg)


def test_gecersiz_acik_anahtar_reddedilir():
    mehmet = Taraf("Mehmet", G)
    for kotu in (0, 1, G.q - 1, G.q):
        with pytest.raises(ValueError):
            mehmet.dh_al({"tip": "dh", "kimden": "X", "y": kotu, "imza": None})

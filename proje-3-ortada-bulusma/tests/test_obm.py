import secrets

import pytest

from obm import ayrik_log as al
from obm import cift_sifreleme as cs

P, P2 = b"Merhaba dunya!!!", b"Ikinci mesaj...."


def test_aes_sifrele_coz():
    assert cs.coz(5, cs.sifrele(5, P)) == P


@pytest.mark.parametrize("bit", [6, 10])
def test_ortada_bulusma_anahtarlari_bulur(bit):
    k1, k2 = secrets.randbelow(2**bit), secrets.randbelow(2**bit)
    C, C2 = cs.cift_sifrele(k1, k2, P), cs.cift_sifrele(k1, k2, P2)
    b1, b2, islem, tablo = cs.ortada_bulusma(bit, P, C, P2, C2)
    assert cs.cift_sifrele(b1, b2, P) == C and cs.cift_sifrele(b1, b2, P2) == C2
    assert islem <= 2 * 2**bit and tablo <= 2**bit


def test_kaba_kuvvet_ayni_sonucu_bulur():
    k1, k2 = 13, 50
    C, C2 = cs.cift_sifrele(k1, k2, P), cs.cift_sifrele(k1, k2, P2)
    assert cs.kaba_kuvvet(6, P, C, P2, C2)[:2] == (k1, k2)


def test_en_kotu_durum_islem_sayilari():
    bit, k = 8, 2**8 - 1
    C, C2 = cs.cift_sifrele(k, k, P), cs.cift_sifrele(k, k, P2)
    assert cs.ortada_bulusma(bit, P, C, P2, C2)[2] == 2 * 2**bit
    assert cs.kaba_kuvvet(bit, P, C, P2, C2)[2] == 2 ** (2 * bit) + 2**bit


def test_kucuk_sayili_ayrik_log():
    # q = 353, a = 3: 3^97 = 40 ve 3^233 = 248 (mod 353)
    assert al.bebek_dev_adim(3, 40, 353, 352)[0] == 97
    assert al.bebek_dev_adim(3, 248, 353, 352)[0] == 233
    assert al.kaba_kuvvet(3, 40, 353, 352)[0] == 97


@pytest.mark.parametrize("bit", [20, 32])
def test_bebek_dev_adim_rastgele(bit):
    q, a = al.guvenli_asal_ve_kok(bit)
    x = 1 + secrets.randbelow(q - 2)
    bx, adim, tablo = al.bebek_dev_adim(a, pow(a, x, q), q, q - 1)
    assert bx == x
    assert adim <= 2 * (q ** 0.5 + 1)


def test_kisa_x_icin_maliyet_x_uzunluguna_bagli():
    q, a = al.guvenli_asal_ve_kok(64)
    x = secrets.randbits(24)
    bx, adim, _ = al.bebek_dev_adim(a, pow(a, x, q), q, 2**24)
    assert bx == x and adim <= 2 * 2**12 + 2


def test_guvenli_asal_ve_ilkel_kok():
    q, a = al.guvenli_asal_ve_kok(24)
    r = (q - 1) // 2
    assert pow(a, 2, q) != 1 and pow(a, r, q) != 1

import secrets

import pytest
from mpmath import e as E
from mpmath import mp

from rsaeg import elgamal, rsa_textbook as rsa
from rsaeg.groups import G, P, RFC7919_X, q_of
from rsaeg.primes import is_probable_prime


@pytest.mark.parametrize("bits", sorted(P))
def test_groups_are_rfc7919_safe_primes(bits):
    p = P[bits]
    assert p.bit_length() == bits
    assert is_probable_prime(p) and is_probable_prime(q_of(p))
    mp.prec = bits + 100
    expected = 2**bits - 2 ** (bits - 64) + (int(mp.floor(mp.mpf(2) ** (bits - 130) * E)) + RFC7919_X[bits]) * 2**64 - 1
    assert p == expected
    assert pow(G, q_of(p), p) == 1  # g=2, q mertebeli alt grupta


def test_jacobi_matches_euler_criterion():
    p = P[2048]
    for _ in range(50):
        a = 1 + secrets.randbelow(p - 1)
        euler = pow(a, q_of(p), p)
        assert elgamal.jacobi(a, p) == (1 if euler == 1 else -1)


@pytest.mark.parametrize("crt", [True, False])
def test_rsa_roundtrip(crt):
    sk = rsa.keygen(1024)
    assert sk.n.bit_length() == 1024
    for _ in range(20):
        m = secrets.randbelow(sk.n)
        assert rsa.decrypt(sk, rsa.encrypt(sk.public, m), crt=crt) == m


@pytest.mark.parametrize("short", [True, False])
def test_elgamal_roundtrip(short):
    sk = elgamal.keygen(2048, short=short)
    q = q_of(sk.p)
    for m in [1, 2, q, q - 1] + [1 + secrets.randbelow(q) for _ in range(10)]:
        ct = elgamal.encrypt(sk.public, m)
        assert elgamal.decrypt(sk, ct) == m
        assert pow(ct[1], q, sk.p) == 1  # şifreli metin alt grupta


def test_elgamal_precompute_roundtrip():
    sk = elgamal.keygen(2048, short=True)
    m = 123456789
    assert elgamal.decrypt(sk, elgamal.encrypt(sk.public, m, pre=elgamal.precompute(sk.public))) == m


def test_elgamal_is_randomized():
    sk = elgamal.keygen(2048, short=True)
    assert elgamal.encrypt(sk.public, 42) != elgamal.encrypt(sk.public, 42)


def test_kucuk_sayili_rsa_ornegi():
    # Stallings'teki klasik örnek: p = 17, q = 11, e = 7 -> d = 23; M = 88 -> C = 11
    sk = rsa.from_factors(17, 11, e=7)
    assert (sk.n, sk.d) == (187, 23)
    assert rsa.encrypt(sk.public, 88) == 11
    assert rsa.decrypt(sk, 11, crt=False) == 88 == rsa.decrypt(sk, 11, crt=True)

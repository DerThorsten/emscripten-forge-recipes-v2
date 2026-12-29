import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# Crypto is not imported at the top of this file: the first test has to be
# the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Hashes, ciphers and signatures on n bytes; returns plain data."""
    from Crypto.Cipher import AES, ChaCha20_Poly1305
    from Crypto.Hash import HMAC, SHA1, SHA256, SHA3_256, BLAKE2b
    from Crypto.Protocol.KDF import PBKDF2, scrypt
    from Crypto.PublicKey import ECC
    from Crypto.Signature import DSS, eddsa
    from Crypto.Util.Padding import pad, unpad

    data = bytes(i % 251 for i in range(n))
    key = SHA256.new(b"key").digest()

    cbc = AES.new(key, AES.MODE_CBC, iv=bytes(16)).encrypt(pad(data, 16))
    assert unpad(AES.new(key, AES.MODE_CBC, iv=bytes(16)).decrypt(cbc), 16) == data

    gcm = AES.new(key, AES.MODE_GCM, nonce=bytes(12))
    gcm.update(b"header")
    sealed, tag = gcm.encrypt_and_digest(data)
    opened = AES.new(key, AES.MODE_GCM, nonce=bytes(12))
    opened.update(b"header")
    assert opened.decrypt_and_verify(sealed, tag) == data
    wrong = AES.new(key, AES.MODE_GCM, nonce=bytes(12))
    with pytest.raises(ValueError):
        wrong.decrypt_and_verify(sealed, bytes(16))

    chacha = ChaCha20_Poly1305.new(key=key, nonce=bytes(12))
    sealed2, tag2 = chacha.encrypt_and_digest(data)
    assert ChaCha20_Poly1305.new(key=key, nonce=bytes(12)).decrypt_and_verify(sealed2, tag2) == data

    # signatures: a key from a fixed number, deterministic signatures
    p256 = ECC.construct(curve="P-256", d=int.from_bytes(key, "big") % (2**255))
    signature = DSS.new(p256, "deterministic-rfc6979").sign(SHA256.new(data))
    DSS.new(p256.public_key(), "fips-186-3").verify(SHA256.new(data), signature)
    with pytest.raises(ValueError):
        DSS.new(p256.public_key(), "fips-186-3").verify(SHA256.new(data + b"x"), signature)

    ed = ECC.construct(curve="Ed25519", seed=key)
    ed_signature = eddsa.new(ed, "rfc8032").sign(data)
    eddsa.new(ed.public_key(), "rfc8032").verify(data, ed_signature)

    return (
        SHA256.new(data).hexdigest(),
        SHA3_256.new(data).hexdigest(),
        BLAKE2b.new(digest_bits=256, data=data).hexdigest(),
        HMAC.new(key, data, SHA256).hexdigest(),
        cbc[-16:].hex(),
        tag.hex(),
        tag2.hex(),
        PBKDF2(b"password", b"salt", 20, count=1, hmac_hash_module=SHA1).hex(),
        scrypt(b"password", b"salt", 16, N=16, r=1, p=1).hex(),
        signature.hex(),
        ed_signature.hex(),
    )


def known_results():
    import hashlib

    from Crypto.Cipher import AES
    from Crypto.Hash import MD5, SHA256

    # published test vectors
    assert MD5.new(b"Hello, World!").hexdigest() == "65a8e27d8879283831b664bd8b7f0ad4"
    assert (
        SHA256.new(b"abc").hexdigest()
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
    # FIPS 197, appendix C.1
    cipher = AES.new(bytes(range(16)), AES.MODE_ECB)
    assert (
        cipher.encrypt(bytes.fromhex("00112233445566778899aabbccddeeff")).hex()
        == "69c4e0d86a7b0430d8cdb78070b4c55a"
    )

    result = work(1000)
    data = bytes(i % 251 for i in range(1000))
    # against Python's own hashlib
    assert result[0] == hashlib.sha256(data).hexdigest()
    assert result[1] == hashlib.sha3_256(data).hexdigest()
    assert result[2] == hashlib.blake2b(data, digest_size=32).hexdigest()
    assert result[7] == "0c60c80f961f0e71f3a9b524af6012062fe037a6"  # RFC 6070
    assert (len(result[9]), len(result[10])) == (128, 128)
    # everything is deterministic
    assert work(1000) == result


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "Crypto" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


def test_random():
    from Crypto.Random import get_random_bytes

    assert len(get_random_bytes(32)) == 32
    assert get_random_bytes(32) != get_random_bytes(32)


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [2000, 3000, 4000, 5000]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(1000)
    assert thread_pool.free() == thread_pool.size

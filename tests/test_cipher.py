import pytest
import os
from hd_des_quantum.cipher import HDDesQuantum

def test_encryption_decryption():
    key = os.urandom(32)
    cipher = HDDesQuantum(key)
    
    plaintext = b"This is a test message that needs to be encrypted."
    ciphertext = cipher.encrypt(plaintext)
    
    assert plaintext != ciphertext
    
    decrypted = cipher.decrypt(ciphertext)
    assert plaintext == decrypted

def test_invalid_key_length():
    with pytest.raises(ValueError):
        HDDesQuantum(b"short_key")

from .core.validators import validate_key
from .core.padding import pkcs7_pad, pkcs7_unpad
from .key_schedule import KeySchedule
from .hash_schedule import HashSchedule
from .feistel import FeistelNetwork

class HDDesQuantum:
    """
    HD-DES Quantum (HD-DES-Q)
    A 32-round Feistel cipher with dynamic structures driven by SHAKE-256.
    """
    def __init__(self, key: bytes):
        validate_key(key)
        self.key_schedule = KeySchedule(key)
        self.hash_schedule = HashSchedule(self.key_schedule)
        self.feistel = FeistelNetwork(self.hash_schedule)
        
    def encrypt(self, data: bytes) -> bytes:
        padded = pkcs7_pad(data, 16)
        ciphertext = bytearray()
        for i in range(0, len(padded), 16):
            block = padded[i:i+16]
            encrypted_block = self.feistel.process_block(block, decrypt=False)
            ciphertext.extend(encrypted_block)
        return bytes(ciphertext)
        
    def decrypt(self, data: bytes) -> bytes:
        if len(data) % 16 != 0:
            raise ValueError("Ciphertext length must be a multiple of the block size (16 bytes).")
        plaintext = bytearray()
        for i in range(0, len(data), 16):
            block = data[i:i+16]
            decrypted_block = self.feistel.process_block(block, decrypt=True)
            plaintext.extend(decrypted_block)
        return pkcs7_unpad(bytes(plaintext), 16)

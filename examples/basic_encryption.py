import os
from hd_des_quantum.cipher import HDDesQuantum
from hd_des_quantum.security.avalanche import calculate_avalanche

def main():
    # 1. Generate a random 256-bit key
    key = os.urandom(32)
    print(f"Master Key (hex): {key.hex()}")

    # 2. Initialize the HD-DES-Q cipher
    cipher = HDDesQuantum(key)

    # 3. Encrypt data
    plaintext = b"This is a demonstration of HD-DES Quantum cipher."
    print(f"\nPlaintext: {plaintext.decode()}")
    
    ciphertext = cipher.encrypt(plaintext)
    print(f"Ciphertext (hex): {ciphertext.hex()}")

    # 4. Decrypt data
    decrypted = cipher.decrypt(ciphertext)
    print(f"Decrypted: {decrypted.decode()}")
    
    # 5. Avalanche effect demonstration
    # Flip one bit in plaintext
    modified_plaintext = bytearray(plaintext)
    modified_plaintext[0] ^= 1
    modified_plaintext = bytes(modified_plaintext)
    
    modified_ciphertext = cipher.encrypt(modified_plaintext)
    score = calculate_avalanche(ciphertext, modified_ciphertext)
    print(f"\nAvalanche Score (1 bit changed in plaintext): {score:.2f}%")

if __name__ == "__main__":
    main()

import time
import os
from hd_des_quantum.cipher import HDDesQuantum

def run_speed_test():
    print("--- HD-DES Quantum Speed Test ---")
    key = os.urandom(32)
    
    start_init = time.perf_counter()
    cipher = HDDesQuantum(key)
    end_init = time.perf_counter()
    print(f"Key Schedule & Init Time: {(end_init - start_init)*1000:.2f} ms")
    
    # 1 MB of data
    data_size = 1024 * 1024
    plaintext = os.urandom(data_size)
    
    start_enc = time.perf_counter()
    ciphertext = cipher.encrypt(plaintext)
    end_enc = time.perf_counter()
    
    enc_time = end_enc - start_enc
    print(f"Encryption Time (1MB): {enc_time:.4f} s")
    print(f"Throughput: {1.0 / enc_time:.2f} MB/s")

if __name__ == "__main__":
    run_speed_test()

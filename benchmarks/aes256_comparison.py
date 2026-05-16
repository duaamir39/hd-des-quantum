import os
import time
import tracemalloc
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from hd_des_quantum.cipher import HDDesQuantum
from hd_des_quantum.security.avalanche import calculate_avalanche
from hd_des_quantum.security.entropy_metrics import (
    calculate_shannon_entropy,
    bit_distribution_analysis,
    uniformity_score
)

def benchmark_encrypt(cipher_func, data, iterations=10):
    times = []
    
    for _ in range(iterations):
        start_time = time.perf_counter_ns()
        ciphertext = cipher_func(data)
        end_time = time.perf_counter_ns()
        
        times.append((end_time - start_time) / 1e6) # ms
        
    avg_time = np.mean(times)
    std_time = np.std(times)
    min_time = np.min(times)
    max_time = np.max(times)
    
    # Throughput MB/s = (len(data) / 1024 / 1024) / (avg_time / 1000)
    mb = len(data) / (1024 * 1024)
    throughput = mb / (avg_time / 1000) if avg_time > 0 else 0
    
    return {
        "avg_time_ms": avg_time,
        "std_time_ms": std_time,
        "min_time_ms": min_time,
        "max_time_ms": max_time,
        "ns_per_block": (avg_time * 1e6) / (len(data) / 16) if len(data) > 0 else 0,
        "throughput_mb_s": throughput
    }

def flip_bit(data, byte_index, bit_index):
    mutable = bytearray(data)
    mutable[byte_index] ^= (1 << bit_index)
    return bytes(mutable)

def benchmark_avalanche(cipher_func_factory, key, data, iterations=10):
    # Plaintext avalanche
    pt_avalanche_results = []
    cipher_func = cipher_func_factory(key)
    base_ciphertext = cipher_func(data)
    
    max_iters_data = min(iterations, len(data) * 8)
    for i in range(max_iters_data):
        byte_idx = i // 8
        bit_idx = i % 8
        mod_data = flip_bit(data, byte_idx, bit_idx)
        mod_ciphertext = cipher_func(mod_data)
        val = calculate_avalanche(base_ciphertext, mod_ciphertext)
        pt_avalanche_results.append(val)
        
    # Key avalanche
    key_avalanche_results = []
    max_iters_key = min(iterations, len(key) * 8)
    for i in range(max_iters_key):
        byte_idx = i // 8
        bit_idx = i % 8
        mod_key = flip_bit(key, byte_idx, bit_idx)
        mod_cipher_func = cipher_func_factory(mod_key)
        mod_ciphertext = mod_cipher_func(data)
        val = calculate_avalanche(base_ciphertext, mod_ciphertext)
        key_avalanche_results.append(val)
        
    return {
        "pt_avalanche_avg": np.mean(pt_avalanche_results) if pt_avalanche_results else 0,
        "pt_avalanche_std": np.std(pt_avalanche_results) if pt_avalanche_results else 0,
        "key_avalanche_avg": np.mean(key_avalanche_results) if key_avalanche_results else 0,
        "key_avalanche_std": np.std(key_avalanche_results) if key_avalanche_results else 0,
    }

def benchmark_entropy(ciphertext):
    shannon = calculate_shannon_entropy(ciphertext)
    bit_dist = bit_distribution_analysis(ciphertext)
    uniformity = uniformity_score(ciphertext)
    
    return {
        "shannon_entropy": shannon,
        "bit_dist_zeros": bit_dist['zeros'],
        "bit_dist_ones": bit_dist['ones'],
        "uniformity_score": uniformity
    }

def hddes_factory(key):
    cipher = HDDesQuantum(key)
    
    def encrypt_with_progress(data):
        import sys
        # HD-DES-Q pad function equivalent (PKCS7)
        padded = pad(data, 16) 
        ciphertext = bytearray()
        total_blocks = len(padded) // 16
        
        print(f"      [HD-DES-Q] Processing {total_blocks} blocks: [", end="", flush=True)
        step = max(1, total_blocks // 20)
        
        for i in range(0, len(padded), 16):
            if (i // 16) % step == 0:
                print("=", end="", flush=True)
            block = padded[i:i+16]
            encrypted_block = cipher.feistel.process_block(block, decrypt=False)
            ciphertext.extend(encrypted_block)
            
        print("] Done!", flush=True)
        return bytes(ciphertext)
        
    return encrypt_with_progress

def aes_factory(key):
    # Notice: ECB Mode is used strictly for structural comparison experiments.
    def encrypt(data):
        cipher = AES.new(key, AES.MODE_ECB)
        return cipher.encrypt(pad(data, 16))
    return encrypt

def benchmark_memory(cipher_func, data):
    tracemalloc.start()
    cipher_func(data)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"peak_mem_bytes": peak, "avg_mem_bytes": current}

def main():
    sizes = {
        "1 KB": 1024,
        "16 KB": 16 * 1024,
        "64 KB": 64 * 1024,
        "1 MB": 1024 * 1024,
        "10 MB": 10 * 1024 * 1024
    }
    
    iterations = 10
    key = os.urandom(32)
    
    results = []
    avalanche_results = []
    entropy_results = []
    
    print("Starting Comparative Benchmarking Phase: HD-DES-Q vs AES-256 (ECB)")
    print("Note: AES-256 ECB mode is used ONLY for controlled benchmarking and structural comparison experiments.\n")
    
    for size_name, size_bytes in sizes.items():
        print(f"\nBenchmarking {size_name}...")
        
        # Dynamically scale down iterations for large sizes to save time
        if size_bytes >= 10 * 1024 * 1024:
            current_iters = 1
        elif size_bytes >= 1024 * 1024:
            current_iters = 1
        elif size_bytes >= 64 * 1024:
            current_iters = 3
        else:
            current_iters = 10
            
        print(f"Running with {current_iters} iterations...")
        
        data = os.urandom(size_bytes)
        
        # We test avalanche on a 1KB chunk to avoid extremely long diffing times
        avalanche_data = data[:1024] if len(data) >= 1024 else data
        
        # HD-DES-Q Benchmark
        hddes_func = hddes_factory(key)
        hddes_perf = benchmark_encrypt(hddes_func, data, current_iters)
        
        # Memory benchmark on 1KB only to avoid extreme tracemalloc overhead
        hddes_mem = benchmark_memory(hddes_func, avalanche_data)
        
        hddes_base_ct = hddes_func(data)
        hddes_ent = benchmark_entropy(hddes_base_ct)
        hddes_aval = benchmark_avalanche(hddes_factory, key, avalanche_data, 20)
        
        results.append({
            "Algorithm": "HD-DES-Q",
            "Data Size": size_name,
            **hddes_perf,
            **hddes_mem
        })
        avalanche_results.append({
            "Algorithm": "HD-DES-Q",
            "Data Size": size_name,
            **hddes_aval
        })
        entropy_results.append({
            "Algorithm": "HD-DES-Q",
            "Data Size": size_name,
            **hddes_ent
        })
        
        # AES-256 Benchmark
        aes_func = aes_factory(key)
        aes_perf = benchmark_encrypt(aes_func, data, current_iters)
        
        aes_mem = benchmark_memory(aes_func, avalanche_data)
        
        aes_base_ct = aes_func(data)
        aes_ent = benchmark_entropy(aes_base_ct)
        aes_aval = benchmark_avalanche(aes_factory, key, avalanche_data, 20)
        
        results.append({
            "Algorithm": "AES-256",
            "Data Size": size_name,
            **aes_perf,
            **aes_mem
        })
        avalanche_results.append({
            "Algorithm": "AES-256",
            "Data Size": size_name,
            **aes_aval
        })
        entropy_results.append({
            "Algorithm": "AES-256",
            "Data Size": size_name,
            **aes_ent
        })
        
    df_results = pd.DataFrame(results)
    df_avalanche = pd.DataFrame(avalanche_results)
    df_entropy = pd.DataFrame(entropy_results)
    
    os.makedirs('research/datasets', exist_ok=True)
    os.makedirs('docs/diagrams', exist_ok=True)
    
    df_results.to_csv('research/datasets/benchmark_results.csv', index=False)
    df_avalanche.to_csv('research/datasets/avalanche_results.csv', index=False)
    df_entropy.to_csv('research/datasets/entropy_results.csv', index=False)
    
    # Plotting Throughput Comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(sizes))
    width = 0.35
    
    hddes_tp = df_results[df_results['Algorithm'] == 'HD-DES-Q']['throughput_mb_s']
    aes_tp = df_results[df_results['Algorithm'] == 'AES-256']['throughput_mb_s']
    
    ax.bar(x - width/2, hddes_tp, width, label='HD-DES-Q')
    ax.bar(x + width/2, aes_tp, width, label='AES-256 (ECB)')
    
    ax.set_ylabel('Throughput (MB/s)')
    ax.set_title('Encryption Throughput Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(sizes.keys())
    ax.legend()
    plt.savefig('docs/diagrams/throughput_comparison.png')
    plt.close()
    
    # Plotting Memory Comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    hddes_mem = df_results[df_results['Algorithm'] == 'HD-DES-Q']['peak_mem_bytes'] / 1024
    aes_mem = df_results[df_results['Algorithm'] == 'AES-256']['peak_mem_bytes'] / 1024
    
    ax.bar(x - width/2, hddes_mem, width, label='HD-DES-Q')
    ax.bar(x + width/2, aes_mem, width, label='AES-256 (ECB)')
    
    ax.set_ylabel('Peak Memory Usage (KB)')
    ax.set_title('Memory Usage Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(sizes.keys())
    ax.legend()
    plt.savefig('docs/diagrams/memory_comparison.png')
    plt.close()
    
    # Plotting Avalanche Comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    hddes_aval_pt = df_avalanche[df_avalanche['Algorithm'] == 'HD-DES-Q']['pt_avalanche_avg']
    aes_aval_pt = df_avalanche[df_avalanche['Algorithm'] == 'AES-256']['pt_avalanche_avg']
    
    ax.bar(x - width/2, hddes_aval_pt, width, label='HD-DES-Q')
    ax.bar(x + width/2, aes_aval_pt, width, label='AES-256 (ECB)')
    
    ax.set_ylabel('Avalanche Effect (%)')
    ax.set_title('Plaintext Avalanche Effect Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(sizes.keys())
    ax.axhline(y=50, color='r', linestyle='--', label='Ideal (50%)')
    ax.legend()
    plt.savefig('docs/diagrams/avalanche_comparison.png')
    plt.close()

    # Plotting Entropy Comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    hddes_shannon = df_entropy[df_entropy['Algorithm'] == 'HD-DES-Q']['shannon_entropy']
    aes_shannon = df_entropy[df_entropy['Algorithm'] == 'AES-256']['shannon_entropy']
    
    ax.bar(x - width/2, hddes_shannon, width, label='HD-DES-Q')
    ax.bar(x + width/2, aes_shannon, width, label='AES-256 (ECB)')
    
    ax.set_ylabel('Shannon Entropy (bits)')
    ax.set_title('Shannon Entropy Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(sizes.keys())
    ax.axhline(y=8.0, color='r', linestyle='--', label='Ideal (8.0)')
    ax.legend()
    plt.savefig('docs/diagrams/entropy_comparison.png')
    plt.close()

    print("Benchmarking completed. Results and graphs have been saved to research/datasets/ and docs/diagrams/.")

if __name__ == "__main__":
    main()

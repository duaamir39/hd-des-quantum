# HD-DES-Q Comparative Benchmarking Phase

## Objective
This document outlines the experimental comparison of HD-DES-Q against AES-256. The purpose of this benchmark is to evaluate adaptive entropy behavior, measure avalanche properties, analyze diffusion quality, and quantify computational overhead under controlled experimental conditions.

**Disclaimer:** This is a research-oriented prototype. The goal is an adaptive diffusion study and entropy-focused architecture analysis, not to present an "AES replacement" or claim the cipher is "unbreakable" or "post-quantum certified."

## Benchmark Methodology
The benchmark was conducted using the custom analysis framework with the following conditions:
- **Algorithms:** HD-DES-Q and AES-256.
- **AES Mode:** ECB mode was used strictly for structural comparison experiments to evaluate block-level diffusion without the chaining effects of other modes.
- **Data Sizes:** 1 KB, 16 KB, 64 KB, 1 MB, 10 MB of random data generated via `os.urandom()`.
- **Iterations:** 10-20 iterations for each benchmark to compute standard deviations and averages.

## Measured Metrics
1. **Encryption Throughput:** MB/s processed.
2. **Average Encryption Time:** Milliseconds and nanoseconds per block.
3. **Memory Usage:** Peak and average RAM usage via `tracemalloc`.
4. **Avalanche Effect:** Percentage of output bits changed when a single bit in the plaintext or key is flipped.
5. **Entropy Metrics:** Shannon entropy, bit distribution, and byte uniformity.

## Interpretation of Results
- **Throughput & Overhead:** HD-DES-Q's dynamic operations (such as dynamic S-boxes, P-boxes, and key-whitening) introduce computational tradeoffs compared to AES-256's highly optimized static structure. The comparison highlights the cost of dynamic entropy integration.
- **Avalanche Effect:** Measures the adaptive diffusion quality. Ideal avalanche is near 50%, and HD-DES-Q's dynamic structures aim to consistently reach this threshold across various key and plaintext setups.
- **Entropy Analysis:** High Shannon entropy and optimal byte uniformity confirm that the cipher's output acts as pseudo-random noise, reflecting a robust entropy-focused architecture.

## Limitations
- Python-level implementation introduces inherent overhead.
- Benchmark does not utilize native C extensions or assembly-level optimizations, affecting raw throughput comparisons.
- Hardware/Software environment variance may impact the absolute numbers, though relative computational tradeoffs remain consistent.

## Benchmark Artifacts
The benchmark framework exports the following reproducible datasets:
- `research/datasets/benchmark_results.csv`
- `research/datasets/avalanche_results.csv`
- `research/datasets/entropy_results.csv`

Graphical comparisons can be found in `docs/diagrams/`.

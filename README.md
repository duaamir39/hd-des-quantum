# HD-DES-Q (Highly Dynamic Data Encryption Standard - Quantum-inspired)

## Overview
An experimental research-oriented cryptographic Python library.
HD-DES-Q is an **Adaptive Entropy-Driven Dynamic Feistel Cipher**. It abandons the static structures of traditional algorithms, instead using SHAKE-256 to dynamically generate its entire internal geometry (S-boxes, P-boxes, rotations, and constants) for every unique 256-bit key.

Read the full formal research analysis in the [Whitepaper](docs/whitepaper.md).

## Core Architecture
- **256-bit Key & 128-bit Block Size:** Expanded beyond legacy DES structures.
- **SHAKE-256 Entropy Engine:** Deterministically morphs the cipher topology per session.
- **32-Round Dynamic Feistel Network:** Deep adaptive diffusion and confusion layers.
- **Dynamic S-Boxes and Dual P-Boxes:** Mathematically compiled into precomputed lookup tables (LUTs) for extreme throughput.
- **C-Level Optimizations:** Built with unrolled 64-bit and 128-bit integer math and Python `bytes.translate()` for high-speed block processing.

## Installation
```bash
pip install -r requirements.txt
pip install -e .
```

## Academic Disclaimer
HD-DES-Q is a **research prototype** designed to study dynamic Feistel architectures and adaptive structural randomness. It is **not** a production-ready encryption algorithm, has not undergone formal cryptanalytic peer review, and does not claim to replace established standards like AES.

## Documentation & Benchmarks
* [Formal Whitepaper](docs/whitepaper.md)
* [Benchmark Architecture](docs/benchmark_results.md)
* [Empirical Datasets](research/datasets/)

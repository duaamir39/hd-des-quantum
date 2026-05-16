# HD-DES Quantum (HD-DES-Q)

## Overview
Research-Oriented Cryptographic Python Library.
A modernized Feistel-based symmetric cipher inspired by DES architecture but hardened against modern brute-force and quantum-assisted search attacks.

## Core Features
- **256-bit entropy:** Mandatory 256-bit master key.
- **SHAKE-256 driven structures:** Dynamic S-boxes, P-boxes, and permutation maps.
- **32-round Feistel Network:** Enhanced diffusion and confusion.
- **Dynamic S-Box and P-Box:** Unique, key-derived mappings for every round.

## Installation
```bash
pip install -r requirements.txt
pip install -e .
```

## Disclaimer
This is a Quantum-Hardened Symmetric Cipher, specifically a Grover-Resistant Feistel Cipher. It is designed for research purposes.

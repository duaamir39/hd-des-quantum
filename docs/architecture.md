# HD-DES Quantum Architecture

## Overview
HD-DES-Q is an experimental, research-oriented Quantum-Hardened prototype based on the classical Feistel network. It aims to eliminate structural vulnerabilities found in classical block ciphers like DES by making internal components fully dynamic, unpredictable, and strictly key-dependent. It incorporates an adaptive entropy-based architecture.

## Core Components
- **Block Size**: 128 bits
- **Key Size**: 256 bits
- **Rounds**: 32
- **Entropy Engine**: SHAKE-256

## The Entropy Engine
Instead of static key schedules, HD-DES-Q utilizes `hashlib.shake_256` to expand the 256-bit master key into a deterministic stream of pseudo-random bytes. This stream is partitioned into seeds for:
1. Round Subkeys (8 bytes each per round)
2. Round Constants (8 bytes each per round)
3. Dynamic Rotations (per round)
4. S-Box Generation (per round)
5. Twin P-Box Generation (per round)
6. Initial Permutation (IP) and Final Permutation (FP)
7. Pre-whitening and Post-whitening keys

## Hardened Round Function
The classical Feistel round function has been hardened to increase diffusion and structural randomness:

```
F(R, K) = PBOX_2(ROTATE(PBOX_1(SBOX(XOR(R, K, ROUND_CONSTANT)))))
```
1. **XOR Phase**: The Right Half (R) is XORed with the subkey (K) and a unique SHAKE-256 derived Round Constant.
2. **S-Box Phase**: A dynamically generated bijective 8-bit to 8-bit S-Box is applied to ensure non-linearity.
3. **P-Box 1**: First dynamic permutation applied bit-by-bit.
4. **Rotation**: A dynamic, key-dependent left-rotation.
5. **P-Box 2**: Second dynamic permutation applied bit-by-bit.

## Pre-Whitening & Post-Whitening
Before the Feistel rounds begin, the 128-bit plaintext block is XORed with a 128-bit pre-whitening key. After the Final Permutation, the block is XORed with a 128-bit post-whitening key. This thwarts certain exhaustive search approaches on the outer layers of the cipher.

## Security Goals & Assumptions
- High resistance to differential and linear cryptanalysis due to round-varying non-linear components.
- Strong Grover-resistance due to the 256-bit master key size.
- Maximum diffusion achieved rapidly.

**Threat Model & Limitations**:
HD-DES-Q assumes a computationally bounded adversary up to post-quantum standards. It is an experimental prototype and has not been formally proven. Side-channel attacks (like timing analysis) are not inherently protected against in this software-based implementation.

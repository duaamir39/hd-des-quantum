from typing import List
from .core.xor_ops import xor_bytes
from .core.bit_utils import left_rotate
from .core.converters import bytes_to_bits, bits_to_bytes

def apply_sbox(data: bytes, sbox: List[int]) -> bytes:
    """Apply the round S-box byte-by-byte."""
    return bytes(sbox[b] for b in data)

def apply_pbox(data: bytes, pbox: List[int]) -> bytes:
    """Apply the round P-box bit-by-bit."""
    bits = bytes_to_bits(data)
    permuted = [0] * len(bits)
    for i, p in enumerate(pbox):
        permuted[i] = bits[p]
    return bits_to_bytes(permuted)

def round_function(
    r_half: bytes, 
    subkey: bytes, 
    round_constant: bytes, 
    rotation_amount: int, 
    sbox: List[int], 
    pbox1: List[int], 
    pbox2: List[int]
) -> bytes:
    """
    F(R, K) = PBOX_2(ROTATE(PBOX_1(SBOX(XOR(R, K, ROUND_CONSTANT)))))
    """
    # 1. XOR with subkey and round constant
    xored1 = xor_bytes(r_half, subkey)
    xored2 = xor_bytes(xored1, round_constant)
    
    # 2. S-BOX Substitution
    substituted = apply_sbox(xored2, sbox)
    
    # 3. P-BOX 1
    permuted1 = apply_pbox(substituted, pbox1)
    
    # 4. ROTATE
    bits = bytes_to_bits(permuted1)
    rotated_bits = left_rotate(bits, rotation_amount)
    rotated_bytes = bits_to_bytes(rotated_bits)
    
    # 5. P-BOX 2
    permuted2 = apply_pbox(rotated_bytes, pbox2)
    
    return permuted2

def build_64bit_pbox_lut(pbox_list: List[int]) -> List[List[int]]:
    """Compile a 64-bit permutation box into an 8x256 integer lookup table for O(1) byte-wise processing."""
    lut = [[0] * 256 for _ in range(8)]
    for byte_idx in range(8):
        for val in range(256):
            out_val = 0
            for i, p in enumerate(pbox_list):
                if p // 8 == byte_idx:
                    bit_in_byte = 7 - (p % 8)
                    if (val >> bit_in_byte) & 1:
                        out_val |= (1 << (63 - i))
            lut[byte_idx][val] = out_val
    return lut

def round_function_optimized(
    r_int: int, 
    subkey_int: int, 
    round_constant_int: int, 
    rotation_amount: int, 
    sbox_bytes: bytes, 
    pbox1_lut: List[List[int]], 
    pbox2_lut: List[List[int]]
) -> int:
    """Highly optimized integer-based round function replacing bit-arrays with LUTs and 64-bit math."""
    # 1. XOR with subkey and round constant
    xored = r_int ^ subkey_int ^ round_constant_int
    
    # 2. S-BOX Substitution (Native C-level bytes.translate)
    substituted_bytes = xored.to_bytes(8, 'big').translate(sbox_bytes)
    substituted_int = int.from_bytes(substituted_bytes, 'big')
    
    # 3. P-BOX 1 (Unrolled LUT lookup)
    res1 = (
        pbox1_lut[0][(substituted_int >> 56) & 0xFF] |
        pbox1_lut[1][(substituted_int >> 48) & 0xFF] |
        pbox1_lut[2][(substituted_int >> 40) & 0xFF] |
        pbox1_lut[3][(substituted_int >> 32) & 0xFF] |
        pbox1_lut[4][(substituted_int >> 24) & 0xFF] |
        pbox1_lut[5][(substituted_int >> 16) & 0xFF] |
        pbox1_lut[6][(substituted_int >>  8) & 0xFF] |
        pbox1_lut[7][ substituted_int        & 0xFF]
    )
    
    # 4. ROTATE (64-bit integer left rotate)
    rotated = ((res1 << rotation_amount) | (res1 >> (64 - rotation_amount))) & 0xFFFFFFFFFFFFFFFF
    
    # 5. P-BOX 2 (Unrolled LUT lookup)
    res2 = (
        pbox2_lut[0][(rotated >> 56) & 0xFF] |
        pbox2_lut[1][(rotated >> 48) & 0xFF] |
        pbox2_lut[2][(rotated >> 40) & 0xFF] |
        pbox2_lut[3][(rotated >> 32) & 0xFF] |
        pbox2_lut[4][(rotated >> 24) & 0xFF] |
        pbox2_lut[5][(rotated >> 16) & 0xFF] |
        pbox2_lut[6][(rotated >>  8) & 0xFF] |
        pbox2_lut[7][ rotated        & 0xFF]
    )
    
    return res2

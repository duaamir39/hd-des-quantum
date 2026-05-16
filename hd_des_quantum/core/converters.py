from typing import List

def bytes_to_bits(data: bytes) -> List[int]:
    """Convert a sequence of bytes to a list of bits (0s and 1s)."""
    return [ (b >> i) & 1 for b in data for i in range(7, -1, -1) ]

def bits_to_bytes(bits: List[int]) -> bytes:
    """Convert a list of bits back to a sequence of bytes."""
    if len(bits) % 8 != 0:
        raise ValueError("Bit list length must be a multiple of 8.")
    result = bytearray(len(bits) // 8)
    for i, bit in enumerate(bits):
        if bit:
            result[i // 8] |= (1 << (7 - (i % 8)))
    return bytes(result)

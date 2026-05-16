from typing import List

def xor_bytes(a: bytes, b: bytes) -> bytes:
    """XOR two byte sequences of the same length."""
    if len(a) != len(b):
        raise ValueError("Inputs to XOR must have the same length")
    return bytes(x ^ y for x, y in zip(a, b))

def xor_bits(a: List[int], b: List[int]) -> List[int]:
    """XOR two lists of bits of the same length."""
    if len(a) != len(b):
        raise ValueError("Inputs to XOR must have the same length")
    return [x ^ y for x, y in zip(a, b)]

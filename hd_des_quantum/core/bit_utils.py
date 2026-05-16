from typing import List

def left_rotate(bits: List[int], n: int) -> List[int]:
    """Perform a left rotation on a list of bits."""
    if not bits:
        return bits
    n = n % len(bits)
    return bits[n:] + bits[:n]

def right_rotate(bits: List[int], n: int) -> List[int]:
    """Perform a right rotation on a list of bits."""
    if not bits:
        return bits
    n = n % len(bits)
    return bits[-n:] + bits[:-n]

import math
from collections import Counter
from typing import List, Dict
from ..core.converters import bytes_to_bits

def calculate_shannon_entropy(data: bytes) -> float:
    """Calculate the Shannon entropy of a byte sequence."""
    if not data:
        return 0.0
    entropy = 0.0
    length = len(data)
    counts = Counter(data)
    for count in counts.values():
        p = count / length
        entropy -= p * math.log2(p)
    return entropy

def bit_distribution_analysis(data: bytes) -> Dict[str, float]:
    """Analyze the ratio of 1s and 0s in the byte sequence."""
    bits = bytes_to_bits(data)
    if not bits:
        return {"zeros": 0.0, "ones": 0.0}
    ones_count = sum(bits)
    zeros_count = len(bits) - ones_count
    return {
        "zeros": (zeros_count / len(bits)) * 100,
        "ones": (ones_count / len(bits)) * 100
    }

def byte_frequency_analysis(data: bytes) -> Dict[int, int]:
    """Return the frequency of each byte (0-255)."""
    counts = Counter(data)
    return {i: counts.get(i, 0) for i in range(256)}

def uniformity_score(data: bytes) -> float:
    """
    Calculate a uniformity score based on byte distribution.
    1.0 means perfectly uniform (every byte appears exactly len/256 times).
    0.0 means completely skewed (one byte appears len times).
    """
    if not data:
        return 0.0
    counts = Counter(data)
    expected = len(data) / 256.0
    if expected == 0:
        return 0.0
        
    chi_square = 0.0
    for i in range(256):
        observed = counts.get(i, 0)
        chi_square += ((observed - expected) ** 2) / expected
        
    max_chi_square = len(data) * 255.0 if len(data) > 0 else 1.0
    score = 1.0 - (chi_square / max_chi_square)
    return max(0.0, score)

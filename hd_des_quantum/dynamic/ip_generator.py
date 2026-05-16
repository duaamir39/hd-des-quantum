from .pbox_generator import generate_pbox
from typing import List

def generate_ip(seed: bytes, block_size_bits: int = 128) -> List[int]:
    """
    Generate the Initial Permutation (IP) map.
    """
    return generate_pbox(seed, size=block_size_bits)

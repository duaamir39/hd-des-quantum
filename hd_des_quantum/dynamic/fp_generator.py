from .pbox_generator import generate_pbox
from typing import List

def generate_fp(ip_map: List[int]) -> List[int]:
    """
    Generate the Final Permutation (FP) map.
    The FP is typically the inverse of the IP in DES.
    """
    size = len(ip_map)
    fp_map = [0] * size
    for i, val in enumerate(ip_map):
        fp_map[val] = i
    return fp_map

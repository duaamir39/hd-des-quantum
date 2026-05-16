import hashlib
from typing import List

def generate_sbox(seed: bytes) -> List[int]:
    """
    Generate an 8-bit to 8-bit bijective S-box using the provided seed.
    Returns a list of 256 unique integers from 0 to 255.
    """
    shake = hashlib.shake_256()
    shake.update(seed)
    
    sbox = []
    seen = set()
    
    length = 2048
    stream = shake.digest(length)
    
    idx = 0
    while len(sbox) < 256:
        if idx >= len(stream):
            length += 1024
            stream = shake.digest(length)
        b = stream[idx]
        if b not in seen:
            seen.add(b)
            sbox.append(b)
        idx += 1
        
    return sbox

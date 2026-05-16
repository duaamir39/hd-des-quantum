import hashlib
from typing import List

def generate_pbox(seed: bytes, size: int = 64) -> List[int]:
    """
    Generate a permutation box of the given size (default 64 bits).
    Returns a list of unique integers from 0 to size - 1.
    Uses Fisher-Yates shuffle with SHAKE-256 stream for unbiased generation.
    """
    shake = hashlib.shake_256()
    shake.update(seed)
    
    stream = shake.digest(size * 4)
    
    arr = list(range(size))
    for i in range(size - 1, 0, -1):
        rand_bytes = stream[i*4 : (i+1)*4]
        rand_int = int.from_bytes(rand_bytes, byteorder='little')
        j = rand_int % (i + 1)
        arr[i], arr[j] = arr[j], arr[i]
        
    return arr

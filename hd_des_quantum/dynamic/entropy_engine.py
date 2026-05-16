import hashlib
from typing import List, Dict

class EntropyEngine:
    """
    Entropy Engine based on SHAKE-256.
    Generates dynamic material for round structures and keys.
    """
    def __init__(self, master_key: bytes):
        if len(master_key) != 32:
            raise ValueError("Master key must be exactly 256 bits (32 bytes).")
        self.master_key = master_key
        
    def generate_bytes(self, context: bytes, num_bytes: int) -> bytes:
        """
        Generate num_bytes of deterministic entropy using the master key and context.
        """
        shake = hashlib.shake_256()
        shake.update(self.master_key)
        shake.update(context)
        return shake.digest(num_bytes)
        
    def get_round_subkeys(self, num_rounds: int = 32, subkey_size: int = 8) -> List[bytes]:
        """Generate subkeys for each round."""
        total_bytes = num_rounds * subkey_size
        entropy = self.generate_bytes(b"subkeys", total_bytes)
        return [entropy[i*subkey_size : (i+1)*subkey_size] for i in range(num_rounds)]
        
    def get_round_constants(self, num_rounds: int = 32, constant_size: int = 8) -> List[bytes]:
        """Generate unique constants for each round."""
        total_bytes = num_rounds * constant_size
        entropy = self.generate_bytes(b"round_constants", total_bytes)
        return [entropy[i*constant_size : (i+1)*constant_size] for i in range(num_rounds)]
        
    def get_sbox_seeds(self, num_rounds: int = 32, seed_size: int = 32) -> List[bytes]:
        """Generate seeds to construct dynamic S-boxes."""
        total_bytes = num_rounds * seed_size
        entropy = self.generate_bytes(b"sbox_seeds", total_bytes)
        return [entropy[i*seed_size : (i+1)*seed_size] for i in range(num_rounds)]
        
    def get_pbox_seeds(self, context: bytes = b"pbox_seeds", num_rounds: int = 32, seed_size: int = 32) -> List[bytes]:
        """Generate seeds to construct dynamic P-boxes."""
        total_bytes = num_rounds * seed_size
        entropy = self.generate_bytes(context, total_bytes)
        return [entropy[i*seed_size : (i+1)*seed_size] for i in range(num_rounds)]
        
    def get_rotations(self, num_rounds: int = 32, max_rot: int = 64) -> List[int]:
        """Generate dynamic rotation amounts for each round."""
        entropy = self.generate_bytes(b"rotations", num_rounds)
        return [b % max_rot for b in entropy]

    def get_permutation_seeds(self, seed_size: int = 32) -> Dict[str, bytes]:
        """Generate seeds for initial (IP) and final (FP) permutations."""
        return {
            "ip": self.generate_bytes(b"ip_seed", seed_size),
            "fp": self.generate_bytes(b"fp_seed", seed_size)
        }
        
    def get_whitening_keys(self, key_size: int = 16) -> Dict[str, bytes]:
        """Generate pre-whitening and post-whitening keys."""
        return {
            "pre": self.generate_bytes(b"pre_whitening", key_size),
            "post": self.generate_bytes(b"post_whitening", key_size)
        }

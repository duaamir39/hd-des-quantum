from .dynamic.entropy_engine import EntropyEngine

class KeySchedule:
    """
    Generates and holds subkeys, round constants, rotation values,
    and seeds for dynamic structures using the EntropyEngine.
    """
    def __init__(self, master_key: bytes, num_rounds: int = 32):
        self.engine = EntropyEngine(master_key)
        self.num_rounds = num_rounds
        self.subkeys = self.engine.get_round_subkeys(num_rounds, subkey_size=8)
        self.round_constants = self.engine.get_round_constants(num_rounds, constant_size=8)
        self.rotations = self.engine.get_rotations(num_rounds, max_rot=64)
        
        self.sbox_seeds = self.engine.get_sbox_seeds(num_rounds)
        self.pbox1_seeds = self.engine.get_pbox_seeds(b"pbox1_seeds", num_rounds)
        self.pbox2_seeds = self.engine.get_pbox_seeds(b"pbox2_seeds", num_rounds)
        
        self.perm_seeds = self.engine.get_permutation_seeds()
        self.whitening_keys = self.engine.get_whitening_keys(key_size=16)

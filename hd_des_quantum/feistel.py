from .round_function import round_function, round_function_optimized, build_64bit_pbox_lut
from .hash_schedule import HashSchedule
from .core.xor_ops import xor_bytes
from .core.converters import bytes_to_bits, bits_to_bytes

def apply_permutation(data: bytes, perm_map: list[int]) -> bytes:
    bits = bytes_to_bits(data)
    permuted = [0] * len(bits)
    for i, p in enumerate(perm_map):
        permuted[i] = bits[p]
    return bits_to_bytes(permuted)

def build_128bit_pbox_lut(pbox_list: list[int]) -> list[list[int]]:
    lut = [[0] * 256 for _ in range(16)]
    for byte_idx in range(16):
        for val in range(256):
            out_val = 0
            for i, p in enumerate(pbox_list):
                if p // 8 == byte_idx:
                    bit_in_byte = 7 - (p % 8)
                    if (val >> bit_in_byte) & 1:
                        out_val |= (1 << (127 - i))
            lut[byte_idx][val] = out_val
    return lut

def apply_128bit_pbox_lut(data_int: int, lut: list[list[int]]) -> int:
    return (
        lut[0][(data_int >> 120) & 0xFF] | lut[1][(data_int >> 112) & 0xFF] |
        lut[2][(data_int >> 104) & 0xFF] | lut[3][(data_int >> 96) & 0xFF] |
        lut[4][(data_int >> 88) & 0xFF] | lut[5][(data_int >> 80) & 0xFF] |
        lut[6][(data_int >> 72) & 0xFF] | lut[7][(data_int >> 64) & 0xFF] |
        lut[8][(data_int >> 56) & 0xFF] | lut[9][(data_int >> 48) & 0xFF] |
        lut[10][(data_int >> 40) & 0xFF] | lut[11][(data_int >> 32) & 0xFF] |
        lut[12][(data_int >> 24) & 0xFF] | lut[13][(data_int >> 16) & 0xFF] |
        lut[14][(data_int >> 8) & 0xFF] | lut[15][data_int & 0xFF]
    )

class FeistelNetwork:
    """
    Implements the 32-round Feistel Network for HD-DES Quantum.
    """
    def __init__(self, hash_schedule: HashSchedule):
        self.hash_schedule = hash_schedule
        self.num_rounds = hash_schedule.key_schedule.num_rounds
        
        # Compile Optimized Structures for blazing fast integer math
        self.ip_lut = build_128bit_pbox_lut(self.hash_schedule.ip_map)
        self.fp_lut = build_128bit_pbox_lut(self.hash_schedule.fp_map)
        
        self.opt_sboxes = [bytes(s) for s in self.hash_schedule.sboxes]
        self.opt_pboxes1 = [build_64bit_pbox_lut(p) for p in self.hash_schedule.pboxes1]
        self.opt_pboxes2 = [build_64bit_pbox_lut(p) for p in self.hash_schedule.pboxes2]
        
        self.opt_subkeys = [int.from_bytes(k, 'big') for k in self.hash_schedule.key_schedule.subkeys]
        self.opt_round_constants = [int.from_bytes(k, 'big') for k in self.hash_schedule.key_schedule.round_constants]
        
        self.opt_pre_key = int.from_bytes(self.hash_schedule.key_schedule.whitening_keys["pre"], 'big')
        self.opt_post_key = int.from_bytes(self.hash_schedule.key_schedule.whitening_keys["post"], 'big')

    def process_block(self, block: bytes, decrypt: bool = False) -> bytes:
        if len(block) != 16:
            raise ValueError("Block size must be 128 bits (16 bytes).")
            
        block_int = int.from_bytes(block, 'big')

        # 1. Whitening (first stage)
        block_int ^= (self.opt_post_key if decrypt else self.opt_pre_key)

        # 2. Initial Permutation
        block_int = apply_128bit_pbox_lut(block_int, self.ip_lut)
        
        l_half = (block_int >> 64) & 0xFFFFFFFFFFFFFFFF
        r_half = block_int & 0xFFFFFFFFFFFFFFFF
        
        rounds = list(range(self.num_rounds))
        if decrypt:
            rounds = list(reversed(rounds))
            
        for i in rounds:
            f_out = round_function_optimized(
                r_half, 
                self.opt_subkeys[i], 
                self.opt_round_constants[i], 
                self.hash_schedule.key_schedule.rotations[i], 
                self.opt_sboxes[i], 
                self.opt_pboxes1[i], 
                self.opt_pboxes2[i]
            )
            new_r = l_half ^ f_out
            l_half = r_half
            r_half = new_r
            
        # Swap halves after the final round
        pre_fp = (r_half << 64) | l_half
        
        # 3. Final Permutation
        cipher_int = apply_128bit_pbox_lut(pre_fp, self.fp_lut)
        
        # 4. Whitening (second stage)
        cipher_int ^= (self.opt_pre_key if decrypt else self.opt_post_key)
        
        return cipher_int.to_bytes(16, 'big')

    def process_block_trace(self, block: bytes) -> list[bytes]:
        """Returns a list of intermediate states (128-bit) after each round for analysis."""
        trace = []
        block_int = int.from_bytes(block, 'big')
        
        block_int ^= self.opt_pre_key
        block_int = apply_128bit_pbox_lut(block_int, self.ip_lut)
        
        l_half = (block_int >> 64) & 0xFFFFFFFFFFFFFFFF
        r_half = block_int & 0xFFFFFFFFFFFFFFFF
        
        for i in range(self.num_rounds):
            f_out = round_function_optimized(
                r_half, 
                self.opt_subkeys[i], 
                self.opt_round_constants[i], 
                self.hash_schedule.key_schedule.rotations[i], 
                self.opt_sboxes[i], 
                self.opt_pboxes1[i], 
                self.opt_pboxes2[i]
            )
            new_r = l_half ^ f_out
            l_half = r_half
            r_half = new_r
            
            state_int = (l_half << 64) | r_half
            trace.append(state_int.to_bytes(16, 'big'))
            
        return trace

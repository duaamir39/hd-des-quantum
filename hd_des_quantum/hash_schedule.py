from .key_schedule import KeySchedule
from .dynamic.sbox_generator import generate_sbox
from .dynamic.pbox_generator import generate_pbox
from .dynamic.ip_generator import generate_ip
from .dynamic.fp_generator import generate_fp

class HashSchedule:
    """
    Precomputes and caches the dynamic S-boxes, P-boxes, and permutation maps.
    """
    def __init__(self, key_schedule: KeySchedule):
        self.key_schedule = key_schedule
        self.sboxes = []
        self.pboxes1 = []
        self.pboxes2 = []
        
        # Precompute round structures
        for i in range(key_schedule.num_rounds):
            self.sboxes.append(generate_sbox(key_schedule.sbox_seeds[i]))
            self.pboxes1.append(generate_pbox(key_schedule.pbox1_seeds[i], size=64))
            self.pboxes2.append(generate_pbox(key_schedule.pbox2_seeds[i], size=64))
            
        ip_seed = key_schedule.perm_seeds["ip"]
        self.ip_map = generate_ip(ip_seed, block_size_bits=128)
        self.fp_map = generate_fp(self.ip_map)

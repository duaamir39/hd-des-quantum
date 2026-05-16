from ..core.converters import bytes_to_bits

def calculate_avalanche(original_cipher: bytes, modified_cipher: bytes) -> float:
    """Calculate the percentage of bit differences between two ciphertexts."""
    orig_bits = bytes_to_bits(original_cipher)
    mod_bits = bytes_to_bits(modified_cipher)
    
    if len(orig_bits) != len(mod_bits):
        raise ValueError("Ciphertexts must have the same length.")
        
    diff_count = sum(1 for a, b in zip(orig_bits, mod_bits) if a != b)
    return (diff_count / len(orig_bits)) * 100

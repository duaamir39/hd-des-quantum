def validate_key(key: bytes) -> bytes:
    """Ensure the key is exactly 256 bits (32 bytes)."""
    if len(key) != 32:
        raise ValueError(f"Key must be exactly 256 bits (32 bytes), got {len(key)} bytes.")
    return key

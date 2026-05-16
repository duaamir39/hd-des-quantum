def pkcs7_pad(data: bytes, block_size: int = 16) -> bytes:
    """Pad the input byte sequence using PKCS#7 padding."""
    if block_size < 1 or block_size > 255:
        raise ValueError("Block size must be between 1 and 255 bytes.")
    padding_len = block_size - (len(data) % block_size)
    padding = bytes([padding_len] * padding_len)
    return data + padding

def pkcs7_unpad(data: bytes, block_size: int = 16) -> bytes:
    """Remove PKCS#7 padding from the byte sequence."""
    if len(data) == 0 or len(data) % block_size != 0:
        raise ValueError("Invalid data length for unpadding")
    padding_len = data[-1]
    if padding_len < 1 or padding_len > block_size:
        raise ValueError("Invalid padding value")
    if data[-padding_len:] != bytes([padding_len] * padding_len):
        raise ValueError("Invalid PKCS7 padding")
    return data[:-padding_len]

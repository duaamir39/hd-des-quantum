import pytest
import os
from hd_des_quantum.cipher import HDDesQuantum
from hd_des_quantum.security.avalanche import calculate_avalanche

def test_avalanche_effect_plaintext():
    key = os.urandom(32)
    cipher = HDDesQuantum(key)
    
    plaintext1 = bytes([0] * 16)
    plaintext2 = bytearray(plaintext1)
    plaintext2[0] = 1
    plaintext2 = bytes(plaintext2)
    
    c1 = cipher.feistel.process_block(plaintext1)
    c2 = cipher.feistel.process_block(plaintext2)
    
    score = calculate_avalanche(c1, c2)
    assert 40.0 <= score <= 70.0, f"Avalanche score {score}% is outside expected range"

def test_avalanche_effect_key():
    key1 = bytearray([0] * 32)
    key2 = bytearray([0] * 32)
    key2[0] = 1
    
    cipher1 = HDDesQuantum(bytes(key1))
    cipher2 = HDDesQuantum(bytes(key2))
    
    plaintext = bytes([0] * 16)
    
    c1 = cipher1.feistel.process_block(plaintext)
    c2 = cipher2.feistel.process_block(plaintext)
    
    score = calculate_avalanche(c1, c2)
    assert 40.0 <= score <= 70.0, f"Avalanche score {score}% is outside expected range"

def test_round_by_round_avalanche():
    key = os.urandom(32)
    cipher = HDDesQuantum(key)
    
    plaintext1 = bytes([0] * 16)
    plaintext2 = bytearray(plaintext1)
    plaintext2[0] = 1
    plaintext2 = bytes(plaintext2)
    
    trace1 = cipher.feistel.process_block_trace(plaintext1)
    trace2 = cipher.feistel.process_block_trace(plaintext2)
    
    scores = [calculate_avalanche(t1, t2) for t1, t2 in zip(trace1, trace2)]
    # Check that it reaches ~50% quickly (e.g. by final round)
    assert scores[-1] >= 40.0, f"Final round avalanche {scores[-1]}% too low"

import matplotlib.pyplot as plt
from typing import List
from ..security.avalanche import calculate_avalanche

def plot_avalanche_trace(trace1: List[bytes], trace2: List[bytes], save_path: str = "avalanche_plot.png"):
    """
    Plot the round-by-round avalanche effect.
    """
    if len(trace1) != len(trace2):
        raise ValueError("Traces must have the same number of rounds.")
        
    rounds = list(range(1, len(trace1) + 1))
    scores = [calculate_avalanche(t1, t2) for t1, t2 in zip(trace1, trace2)]
    
    plt.figure(figsize=(10, 6))
    plt.plot(rounds, scores, marker='o', linestyle='-', color='b')
    plt.axhline(y=50, color='r', linestyle='--', label='Ideal 50%')
    plt.title("Round-by-Round Avalanche Effect")
    plt.xlabel("Round Number")
    plt.ylabel("Bit Difference (%)")
    plt.ylim(0, 100)
    plt.grid(True)
    plt.legend()
    plt.savefig(save_path)
    plt.close()

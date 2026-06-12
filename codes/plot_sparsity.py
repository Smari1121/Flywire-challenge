import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

print("Loading data...")
sol = pd.read_csv("trial_result.csv", dtype=str)
fafb_nodes = list(set(sol.iloc[:, 1].str.strip()))
N = len(fafb_nodes)
edges = pd.read_csv("fafb_783_edge_list.csv", usecols=[0, 1], dtype=str)
edges.columns = ['source', 'target']
circuit_edges = edges[edges['source'].isin(fafb_nodes) & edges['target'].isin(fafb_nodes)]

print("Building graph and calculating sparsity...")
G = nx.from_pandas_edgelist(circuit_edges, source='source', target='target', create_using=nx.DiGraph())
G.add_nodes_from(fafb_nodes)
total_possible_edges = N * N
actual_edges = len(circuit_edges)
density = (actual_edges / total_possible_edges) * 100
sparsity = 100 - density

print(f"Total Nodes: {N}")
print(f"Actual Edges: {actual_edges}")
print(f"Network Sparsity: {sparsity:.4f}%")

print("Generating Adjacency Matrix (Spy Plot)...")
adj_matrix = nx.to_numpy_array(G, nodelist=fafb_nodes)
fig, ax = plt.subplots(figsize=(10, 10))
ax.spy(adj_matrix, markersize=0.5, color='black', alpha=0.8)
plt.title(f"Network Adjacency Matrix ($N={N}$)\nSparsity: {sparsity:.4f}%", pad=20, fontsize=16, fontweight='bold')
plt.xlabel("Target Neuron Index", fontsize=14, labelpad=10)
plt.ylabel("Source Neuron Index", fontsize=14, labelpad=10)
ax.set_xticks([])
ax.set_yticks([])

plt.tight_layout()
plt.savefig("figure6_adjacency_matrix.png", dpi=300)
print("Saved high-resolution plot to 'figure6_adjacency_matrix.png'!")
plt.show()
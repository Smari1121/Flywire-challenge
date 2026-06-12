import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

print("Loading data...")
sol = pd.read_csv("trial_result.csv", dtype=str)
fafb_nodes = list(set(sol.iloc[:, 1].str.strip()))

edges = pd.read_csv("fafb_783_edge_list.csv", usecols=[0, 1], dtype=str)
edges.columns = ['source', 'target']
circuit_edges = edges[edges['source'].isin(fafb_nodes) & edges['target'].isin(fafb_nodes)]

print("Building graph...")
G = nx.from_pandas_edgelist(circuit_edges, source='source', target='target', create_using=nx.DiGraph())
G.add_nodes_from(fafb_nodes)

print("Filtering for the Core Highway...")
core_nodes = [node for node, degree in dict(G.degree()).items() if degree > 3]
G_core = G.subgraph(core_nodes)

print(f"Reduced from {len(G.nodes)} background cells to {len(G_core.nodes)} core highway cells.")
pos = nx.spring_layout(G_core, k=0.15, iterations=50, seed=42)

print("Drawing the network...")
fig, ax = plt.subplots(figsize=(10, 10), facecolor='white')
nx.draw_networkx_edges(G_core, pos, 
                       alpha=0.4,          
                       edge_color='gray',   
                       arrows=True,         
                       arrowsize=10, 
                       ax=ax)
nx.draw_networkx_nodes(G_core, pos, 
                       node_size=50,        
                       node_color='#ff7f0e', 
                       edgecolors='black', 
                       linewidths=1,
                       ax=ax)

plt.title(f"Core Visual-Motor Highway (N={len(G_core.nodes)})\nEdges Explicitly Visualized", 
          fontsize=16, fontweight='bold', pad=20)
plt.axis('off')

plt.tight_layout()
plt.savefig("figure7_core_edges_network.png", dpi=300)
print("Saved clean edge graph to 'figure7_core_edges_network.png'!")
plt.show()
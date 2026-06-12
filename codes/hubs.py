import pandas as pd
import networkx as nx

sol = pd.read_csv("trial_result.csv", dtype=str)
fafb_nodes = set(sol.iloc[:, 1].str.strip()) 

edges = pd.read_csv("fafb_783_edge_list.csv", usecols=[0, 1], dtype=str)
edges.columns = ['source', 'target']

circuit_edges = edges[edges['source'].isin(fafb_nodes) & edges['target'].isin(fafb_nodes)]

G = nx.from_pandas_edgelist(circuit_edges, source='source', target='target', create_using=nx.DiGraph())
out_degrees = dict(G.out_degree())

top_hubs = sorted(out_degrees.items(), key=lambda item: item[1], reverse=True)

print("Top hubs:")
for rank, (node_id, degree) in enumerate(top_hubs[:10], 1):
    print(f"{rank}. {node_id} (out_degree: {degree})")
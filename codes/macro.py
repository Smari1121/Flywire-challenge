import pandas as pd
import networkx as nx

sol = pd.read_csv("trial_result.csv", dtype=str)
fafb_nodes = set(sol.iloc[:, 1].str.strip()) 

edges = pd.read_csv("fafb_783_edge_list.csv", usecols=[0, 1], dtype=str)
edges.columns = ['source', 'target']
circuit_edges = edges[edges['source'].isin(fafb_nodes) & edges['target'].isin(fafb_nodes)]
G = nx.from_pandas_edgelist(circuit_edges, source='source', target='target', create_using=nx.DiGraph())

cls = pd.read_csv('classification.csv', dtype=str)
circuit_cls = cls[cls['root_id'].isin(fafb_nodes)]

degrees = dict(G.degree())
representatives = []
grouped = circuit_cls.groupby('super_class')

for super_class, group in grouped:
    if pd.isna(super_class): 
        continue
    
    valid_nodes = [n for n in group['root_id'].tolist() if n in degrees]
    if not valid_nodes:
        continue
        
    best_node = max(valid_nodes, key=lambda n: degrees[n])
    representatives.append(best_node)
    
    print(f"{super_class:<20} max_deg_node: {best_node} (deg: {degrees[best_node]})")

print("\n" + ", ".join(representatives))
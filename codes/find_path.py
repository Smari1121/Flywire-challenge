import pandas as pd
import networkx as nx

sol = pd.read_csv("trial_result.csv", dtype=str)
fafb_nodes = set(sol.iloc[:, 1].str.strip()) 

edges = pd.read_csv("fafb_783_edge_list.csv", usecols=[0, 1], dtype=str)
edges.columns = ['source', 'target']

circuit_edges = edges[edges['source'].isin(fafb_nodes) & edges['target'].isin(fafb_nodes)]
G = nx.from_pandas_edgelist(circuit_edges, source='source', target='target', create_using=nx.DiGraph())

cls = pd.read_csv('classification.csv', dtype=str)
dns = cls[(cls['root_id'].isin(fafb_nodes)) & (cls['super_class'] == 'descending')]['root_id'].tolist()

hub_id = "720575940619519092"

found = False

for dn_id in dns:
    try:
        path = nx.shortest_path(G, source=hub_id, target=dn_id)
        print(f"Path to {dn_id}:")
        
        for i, node in enumerate(path):
            print(f"{i+1}. {node}")
                
        found = True
        break
        
    except nx.NetworkXNoPath:
        continue

if not found:
    print("No path found.")
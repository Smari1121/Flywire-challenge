import pandas as pd
import csv, time, sys
from collections import defaultdict

target_file = sys.argv[1] if len(sys.argv) > 1 else "trial_result.csv"

def main():
    start_time = time.time()
    print(f"\nValidating: {target_file}\n")

    sol = pd.read_csv(target_file, dtype=str)
    N = len(sol)
    col_names = list(sol.columns)
    
    print(f"  N = {N}")
    print(f"  Datasets: {col_names}\n")

    nodes_A = sol.iloc[:, 0].tolist()
    nodes_B = sol.iloc[:, 1].tolist()
    nodes_C = sol.iloc[:, 2].tolist()

    results = {}

    print("Check 1: Node uniqueness...")
    unique_A = len(set(nodes_A))
    unique_B = len(set(nodes_B))
    unique_C = len(set(nodes_C))
    
    dup_A = N - unique_A
    dup_B = N - unique_B
    dup_C = N - unique_C
    
    uniq_pass = (dup_A == 0 and dup_B == 0 and dup_C == 0)
    
    print(f"  {col_names[0]}: {unique_A}/{N} unique")
    print(f"  {col_names[1]}: {unique_B}/{N} unique")
    print(f"  {col_names[2]}: {unique_C}/{N} unique")
    print(f"  Result: {'PASS' if uniq_pass else 'FAIL'}\n")
    results['uniqueness'] = uniq_pass

    print("Loading edge lists...")
    def load_adj(path, node_set):
        adj = set()
        for chunk in pd.read_csv(path, usecols=[0, 1], dtype=str, chunksize=500000):
            chunk.columns = ['source', 'target']
            for _, row in chunk.iterrows():
                s, t = row['source'], row['target']
                if s in node_set and t in node_set and s != t:
                    adj.add((s, t))
        return adj

    setA = set(nodes_A)
    setB = set(nodes_B)
    setC = set(nodes_C)

    adjA = load_adj(col_names[0], setA)
    adjB = load_adj(col_names[1], setB)
    adjC = load_adj(col_names[2], setC)
    print("Done loading.\n")

    print("Check 2: Exact row-wise isomorphism...")
    mismatches = 0
    mismatch_examples = []
    total_pairs = N * (N - 1)
    checked = 0

    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            eA = (nodes_A[i], nodes_A[j]) in adjA
            eB = (nodes_B[i], nodes_B[j]) in adjB
            eC = (nodes_C[i], nodes_C[j]) in adjC

            if not (eA == eB == eC):
                mismatches += 1
                if len(mismatch_examples) < 5:
                    mismatch_examples.append(f"Row {i}->{j}: A={eA} B={eB} C={eC}")

            checked += 1

    iso_pass = (mismatches == 0)
    print(f"  Mismatches: {mismatches}")
    print(f"  Result: {'PASS' if iso_pass else 'FAIL'}\n")
    results['isomorphism'] = iso_pass

    print("Check 3: Edge counts...")
    edges_A = sum(1 for (u, v) in adjA if u in setA and v in setA)
    edges_B = sum(1 for (u, v) in adjB if u in setB and v in setB)
    edges_C = sum(1 for (u, v) in adjC if u in setC and v in setC)
    edge_pass = (edges_A == edges_B == edges_C)
    
    print(f"  {col_names[0]}: {edges_A} edges")
    print(f"  {col_names[1]}: {edges_B} edges")
    print(f"  {col_names[2]}: {edges_C} edges")
    print(f"  Result: {'PASS' if edge_pass else 'FAIL'}\n")
    results['edge_counts'] = edge_pass

    print("Check 4: Weak connectivity...")

    def check_weak_connectivity(nodes, adj):
        n = len(nodes)
        if n <= 1:
            return True, 1
            
        node_set = set(nodes)
        parent = list(range(n))
        
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
            
        def union(x, y):
            px, py = find(x), find(y)
            if px != py: parent[px] = py

        idx = {node: i for i, node in enumerate(nodes)}
        for (u, v) in adj:
            if u in idx and v in idx:
                union(idx[u], idx[v])

        n_components = len(set(find(i) for i in range(n)))
        return n_components == 1, n_components

    wcA, ncA = check_weak_connectivity(nodes_A, adjA)
    wcB, ncB = check_weak_connectivity(nodes_B, adjB)
    wcC, ncC = check_weak_connectivity(nodes_C, adjC)
    wc_pass = wcA and wcB and wcC

    print(f"  {col_names[0]}: connected={wcA}")
    print(f"  {col_names[1]}: connected={wcB}")
    print(f"  {col_names[2]}: connected={wcC}")
    print(f"  Result: {'PASS' if wc_pass else 'FAIL'}\n")
    results['weak_connectivity'] = wc_pass

    all_pass = all(results.values())
    elapsed = time.time() - start_time

    print(f"OVERALL: {'PASS' if all_pass else 'FAIL'} ({elapsed:.1f}s)\n")

    with open("validation.txt", "w") as f:
        f.write(f"Solution file: {target_file}\n")
        f.write(f"N = {N}\n")
        f.write(f"Datasets: {col_names}\n\n")
        f.write(f"Unique nodes: {'PASS' if results['uniqueness'] else 'FAIL'}\n")
        f.write(f"Adjacency mismatches: {mismatches}\n")
        f.write(f"Edge counts: A={edges_A} B={edges_B} C={edges_C}\n")
        f.write(f"Weak connectivity: A={wcA} B={wcB} C={wcC}\n")
        f.write(f"OVERALL: {'PASS' if all_pass else 'FAIL'}\n")

    return 0 if all_pass else 1

if __name__ == "__main__":
    exit(main())

import pandas as pd
import csv, gc, time, random, traceback, sys
from collections import defaultdict
from itertools import combinations

random.seed(42)

DATASET_PATHS = [
    'banc_626_edge_list.csv',
    'fafb_783_edge_list.csv',
    'manc_1.2.1_edge_list.csv',
    'maol_1.1_edge_list.csv',
    'mcns_0.9_edge_list.csv',
]
DATASET_NAMES = ['BANC', 'FAFB', 'MANC', 'MAOL', 'MCNS']
OUTPUT_FILE = "best_flywire_solution.csv"
CHECKPOINT  = "checkpoint_best.csv"

MAX_BATCH_SEC = 2700
MAX_SEEDS = 3000
NB_NC_LIMIT = 80
MAX_EXPAND_CANDIDATES = 300
MAX_ROUNDS = 100

def load_adjacency(path):
    print(f"  Loading {path}...", end=" ", flush=True)
    adj_set = set()
    out_nbrs = defaultdict(set)
    in_nbrs = defaultdict(set)

    # load in chunks
    for chunk in pd.read_csv(path, usecols=[0, 1], dtype=str, chunksize=500000):
        chunk.columns = ['source', 'target']
        for _, row in chunk.iterrows():
            s, t = sys.intern(row['source']), sys.intern(row['target'])
            if s != t:
                if (s, t) not in adj_set:
                    adj_set.add((s, t))
                    out_nbrs[s].add(t)
                    in_nbrs[t].add(s)
        del chunk
        gc.collect()

    n_nodes = len(set(out_nbrs.keys()) | set(in_nbrs.keys()))
    print(f"{n_nodes} neurons, {len(adj_set)} edges")
    return adj_set, dict(out_nbrs), dict(in_nbrs)

def compute_edge_hashes(adj_set, out_nbrs, in_nbrs):
    def bin_count(c):
        if c == 0: return 0
        if c <= 2: return 1
        if c <= 5: return 2
        if c <= 15: return 3
        if c <= 50: return 4
        return 5

    def bin_deg(d):
        if d == 0: return 0
        if d == 1: return 1
        if d <= 3: return 2
        if d <= 8: return 3
        if d <= 20: return 4
        if d <= 50: return 5
        if d <= 150: return 6
        return 7

    edge_hash = {}
    count = 0
    total = len(adj_set)
    empty = set()

    for edge in adj_set:
        u, v = edge
        mutual = (v, u) in adj_set
        u_out = out_nbrs.get(u, empty)
        v_out = out_nbrs.get(v, empty)
        u_in = in_nbrs.get(u, empty)
        v_in = in_nbrs.get(v, empty)

        common_out = len(u_out & v_out)
        common_in = len(u_in & v_in)

        # bit pack
        h = (int(mutual) << 18) | \
            (bin_count(common_out) << 15) | \
            (bin_count(common_in) << 12) | \
            (bin_deg(len(u_out)) << 9) | \
            (bin_deg(len(v_in)) << 6) | \
            (bin_deg(len(u_in)) << 3) | \
            bin_deg(len(v_out))

        edge_hash[edge] = h

        count += 1
        if count % 500000 == 0:
            print(f"    {count}/{total} edges...", flush=True)

    return edge_hash

def find_matched_edges(ehA, ehB, ehC, max_per_hash=10, max_total=6000):
    grpA = defaultdict(list)
    grpB = defaultdict(list)
    grpC = defaultdict(list)
    
    for edge, h in ehA.items(): grpA[h].append(edge)
    for edge, h in ehB.items(): grpB[h].append(edge)
    for edge, h in ehC.items(): grpC[h].append(edge)

    common = set(grpA) & set(grpB) & set(grpC)
    print(f"  Common edge hashes: {len(common)}", flush=True)

    sorted_h = sorted(common, key=lambda h: len(grpA[h]) + len(grpB[h]) + len(grpC[h]))

    matched = []
    for h in sorted_h:
        for eA in grpA[h][:max_per_hash]:
            for eB in grpB[h][:max_per_hash]:
                for eC in grpC[h][:max_per_hash]:
                    matched.append((eA, eB, eC))
        if len(matched) >= max_total:
            break

    print(f"  Matched edge triples: {len(matched)}", flush=True)
    return matched

def greedy_expand(seed_A, seed_B, seed_C, adjA, adjB, adjC, out_nA, in_nA, out_nB, in_nB, out_nC, in_nC):
    uA, vA = seed_A
    uB, vB = seed_B
    uC, vC = seed_C

    if ((vA, uA) in adjA) != ((vB, uB) in adjB):
        return []
    if ((vA, uA) in adjA) != ((vC, uC) in adjC):
        return []

    circuit = [(uA, uB, uC), (vA, vB, vC)]
    used_A = {uA, vA}
    used_B = {uB, vB}
    used_C = {uC, vC}
    empty = set()

    for _ in range(MAX_ROUNDS):
        expanded = False

        cand_nAs = set()
        for (eA, eB, eC) in circuit:
            cand_nAs.update(out_nA.get(eA, empty) - used_A)
            cand_nAs.update(in_nA.get(eA, empty) - used_A)

        cand_list = list(cand_nAs)
        random.shuffle(cand_list)

        for nA in cand_list[:MAX_EXPAND_CANDIDATES]:
            pattern = []
            for (eA, eB, eC) in circuit:
                fwd = (eA, nA) in adjA
                bwd = (nA, eA) in adjA
                pattern.append((fwd, bwd))

            if not any(f or b for f, b in pattern):
                continue

            cand_nBs = set()
            for idx, (eA, eB, eC) in enumerate(circuit):
                fwd, bwd = pattern[idx]
                if fwd: cand_nBs.update(out_nB.get(eB, empty))
                if bwd: cand_nBs.update(in_nB.get(eB, empty))
            cand_nBs -= used_B

            cand_nCs = set()
            for idx, (eA, eB, eC) in enumerate(circuit):
                fwd, bwd = pattern[idx]
                if fwd: cand_nCs.update(out_nC.get(eC, empty))
                if bwd: cand_nCs.update(in_nC.get(eC, empty))
            cand_nCs -= used_C

            nB_list = list(cand_nBs)[:NB_NC_LIMIT]
            nC_list = list(cand_nCs)[:NB_NC_LIMIT]

            found = False
            fwd0, bwd0 = pattern[0]
            eB0 = circuit[0][1]
            eC0 = circuit[0][2]

            for nB in nB_list:
                if ((eB0, nB) in adjB) != fwd0: continue
                if ((nB, eB0) in adjB) != bwd0: continue

                for nC in nC_list:
                    if ((eC0, nC) in adjC) != fwd0: continue
                    if ((nC, eC0) in adjC) != bwd0: continue

                    ok = True
                    for idx in range(1, len(circuit)):
                        fwd, bwd = pattern[idx]
                        eB_i = circuit[idx][1]
                        eC_i = circuit[idx][2]
                        if ((eB_i, nB) in adjB) != fwd: ok = False; break
                        if ((nB, eB_i) in adjB) != bwd: ok = False; break
                        if ((eC_i, nC) in adjC) != fwd: ok = False; break
                        if ((nC, eC_i) in adjC) != bwd: ok = False; break

                    if ok:
                        circuit.append((nA, nB, nC))
                        used_A.add(nA)
                        used_B.add(nB)
                        used_C.add(nC)
                        found = True
                        expanded = True
                        break
                        
                if found:
                    break

        if not expanded:
            break

    return circuit

def quick_iso_check(circuit, adjA, adjB, adjC):
    n = len(circuit)
    for i in range(n):
        aI, bI, cI = circuit[i]
        for j in range(n):
            if i == j: continue
            aJ, bJ, cJ = circuit[j]
            eA = (aI, aJ) in adjA
            eB = (bI, bJ) in adjB
            eC = (cI, cJ) in adjC
            if not (eA == eB == eC):
                return False
    return True

def quick_connected_check(circuit, adjA):
    if len(circuit) <= 1:
        return True
    nodes = [t[0] for t in circuit]
    n = len(nodes)
    parent = list(range(n))
    
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
        
    def union(x, y):
        px, py = find(x), find(y)
        if px != py: parent[px] = py
        
    for i in range(n):
        for j in range(i+1, n):
            if (nodes[i], nodes[j]) in adjA or (nodes[j], nodes[i]) in adjA:
                union(i, j)
                
    return len(set(find(i) for i in range(n))) == 1

def full_validate_with_igraph(circuit, pathA, pathB, pathC):
    import igraph as ig

    print("  Loading graphs for VF2 validation...", flush=True)

    def load_small(path, node_set):
        df = pd.read_csv(path, usecols=[0, 1], dtype=str)
        df.columns = ['source', 'target']
        mask = df['source'].isin(node_set) & df['target'].isin(node_set)
        df = df[mask].drop_duplicates()
        df = df[df['source'] != df['target']]
        g = ig.Graph.DataFrame(df, directed=True, use_vids=False)
        del df, mask
        gc.collect()
        return g

    nodesA = set(m[0] for m in circuit)
    nodesB = set(m[1] for m in circuit)
    nodesC = set(m[2] for m in circuit)

    gA = load_small(pathA, nodesA)
    gB = load_small(pathB, nodesB)
    gC = load_small(pathC, nodesC)

    vidA = {v['name']: i for i, v in enumerate(gA.vs)}
    vidB = {v['name']: i for i, v in enumerate(gB.vs)}
    vidC = {v['name']: i for i, v in enumerate(gC.vs)}

    try:
        idsA = [vidA[m[0]] for m in circuit]
        idsB = [vidB[m[1]] for m in circuit]
        idsC = [vidC[m[2]] for m in circuit]
    except KeyError as e:
        del gA, gB, gC
        gc.collect()
        return False, f"Neuron not found: {e}"

    sA = gA.induced_subgraph(idsA)
    sB = gB.induced_subgraph(idsB)
    sC = gC.induced_subgraph(idsC)

    ab = sA.isomorphic_vf2(sB)
    ac = sA.isomorphic_vf2(sC)
    eA, eB, eC = sA.ecount(), sB.ecount(), sC.ecount()
    wcA = sA.is_connected(mode='weak')
    wcB = sB.is_connected(mode='weak')
    wcC = sC.is_connected(mode='weak')

    details = (f"N={len(circuit)} iso_AB={ab} iso_AC={ac} "
               f"edges={eA}/{eB}/{eC} wc={wcA}/{wcB}/{wcC}")
    ok = ab and ac and (eA == eB == eC) and wcA and wcB and wcC

    del gA, gB, gC, sA, sB, sC
    gc.collect()
    return ok, details

def save_solution(names, circuit, path):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(names)
        for row in circuit:
            w.writerow(row)
    print(f"  Saved {path} (N={len(circuit)})")

def main():
    start_t = time.time()
    
    print("\nPhase 1: Loading adjacency structures...")
    adj_sets = []
    out_nbrs = []
    in_nbrs = []
    
    for i, path in enumerate(DATASET_PATHS):
        a, o, n = load_adjacency(path)
        adj_sets.append(a)
        out_nbrs.append(o)
        in_nbrs.append(n)
        gc.collect()

    print("\nPhase 2: Computing edge structure hashes...")
    edge_hashes = []
    
    for i in range(5):
        print(f"  [{DATASET_NAMES[i]}]...", flush=True)
        t = time.time()
        eh = compute_edge_hashes(adj_sets[i], out_nbrs[i], in_nbrs[i])
        edge_hashes.append(eh)
        n_unique = len(set(eh.values()))
        print(f"  [{DATASET_NAMES[i]}] done ({time.time()-t:.1f}s), {n_unique} unique hashes")

    best_found = []
    best_names = []
    best_triple = None

    all_triples = list(combinations(range(5), 3))

    for batch_idx, triple in enumerate(all_triples):
        iA, iB, iC = triple
        names = [DATASET_NAMES[i] for i in triple]
        batch_start = time.time()
        
        print(f"\n  BATCH {batch_idx+1}/10: {names}")

        try:
            adjA, adjB, adjC = adj_sets[iA], adj_sets[iB], adj_sets[iC]
            onA, inA = out_nbrs[iA], in_nbrs[iA]
            onB, inB = out_nbrs[iB], in_nbrs[iB]
            onC, inC = out_nbrs[iC], in_nbrs[iC]

            matched = find_matched_edges(
                edge_hashes[iA], edge_hashes[iB], edge_hashes[iC],
                max_per_hash=10, max_total=MAX_SEEDS * 2)

            if not matched:
                print("  No matched edges - skipping")
                continue

            random.shuffle(matched)

            best_for_triple = []
            n_valid = 0
            seeds_tried = 0

            for seed_idx, (eA, eB, eC) in enumerate(matched[:MAX_SEEDS]):
                elapsed = time.time() - batch_start
                if elapsed > MAX_BATCH_SEC:
                    break
                    
                seeds_tried += 1

                circuit = greedy_expand(
                    eA, eB, eC, adjA, adjB, adjC,
                    onA, inA, onB, inB, onC, inC)

                if len(circuit) <= 1:
                    continue

                if not quick_iso_check(circuit, adjA, adjB, adjC):
                    continue
                if not quick_connected_check(circuit, adjA):
                    continue

                n_valid += 1
                if len(circuit) > len(best_for_triple):
                    best_for_triple = circuit
                    print(f"    Seed {seed_idx}: N={len(circuit)}", flush=True)

            if len(best_for_triple) > len(best_found):
                best_found = best_for_triple
                best_names = [DATASET_PATHS[i] for i in triple]
                best_triple = triple
                print(f"\n  >>> NEW GLOBAL BEST: N={len(best_found)} <<<")
                save_solution(best_names, best_found, CHECKPOINT)
                save_solution(best_names, best_found, OUTPUT_FILE)

        except Exception as e:
            traceback.print_exc()

        gc.collect()
        
    print(f"\nPhase 4: Final VF2 validation")
    if best_found:
        print(f"  Best circuit: N={len(best_found)}")

        del adj_sets, out_nbrs, in_nbrs, edge_hashes
        gc.collect()

        valid, details = full_validate_with_igraph(
            best_found,
            DATASET_PATHS[best_triple[0]],
            DATASET_PATHS[best_triple[1]],
            DATASET_PATHS[best_triple[2]])
            
        print(f"  {details}")

        if valid:
            save_solution(best_names, best_found, OUTPUT_FILE)

if __name__ == "__main__":
    main()

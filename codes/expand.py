import pandas as pd
import csv, gc, time, random, os, sys, copy
from collections import defaultdict

random.seed(42)

EXISTING_SOLUTION = "expanded_solution.csv"
OUTPUT_FILE = "trial_result.csv"
CHECKPOINT = "checkpoint_trial.csv"
MAX_RUNTIME_SEC = 12 * 3600
NB_NC_LIMIT = 500
MAX_EXPAND_CANDIDATES = 1200
MAX_ROUNDS = 400

def load_adjacency(path):
    print(f"  Loading {path}...", end=" ", flush=True)
    adj_set = set()
    out_nbrs = defaultdict(set)
    in_nbrs = defaultdict(set)
    
    # Process in chunks to reduce memory footprint
    for chunk in pd.read_csv(path, usecols=[0, 1], dtype=str, chunksize=500000):
        chunk.columns = ['source', 'target']
        for _, row in chunk.iterrows():
            s, t = row['source'], row['target']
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

def try_expand(circuit, adjA, adjB, adjC,
               out_nA, in_nA, out_nB, in_nB, out_nC, in_nC,
               nb_limit, cand_limit, max_rounds, end_time_limit):
    
    used_A = set(t[0] for t in circuit)
    used_B = set(t[1] for t in circuit)
    used_C = set(t[2] for t in circuit)
    circuit = list(circuit)
    empty = set()
    added = 0

    for round_num in range(max_rounds):
        if time.time() > end_time_limit:
            break
            
        expanded = False
        cand_nAs = set()
        
        # Collect candidate neighbors
        for (eA, eB, eC) in circuit:
            cand_nAs.update(out_nA.get(eA, empty) - used_A)
            cand_nAs.update(in_nA.get(eA, empty) - used_A)

        cand_list = list(cand_nAs)
        random.shuffle(cand_list)

        for nA in cand_list[:cand_limit]:
            if time.time() > end_time_limit:
                break
                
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

            nB_list = list(cand_nBs)[:nb_limit]
            nC_list = list(cand_nCs)[:nb_limit]

            fwd0, bwd0 = pattern[0]
            eB0 = circuit[0][1]
            eC0 = circuit[0][2]
            found = False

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
                        used_A.add(nA); used_B.add(nB); used_C.add(nC)
                        found = True
                        expanded = True
                        added += 1
                        break
                        
                if found: break

        if not expanded:
            break

    return circuit, added

def quick_connected_check(circuit, adjA):
    if len(circuit) <= 1: return True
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

def save_solution(names, circuit, path):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(names)
        for row in circuit:
            w.writerow(row)
    print(f"  Saved {path} (N={len(circuit)})")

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
    empty = set()
    
    for (u, v) in adj_set:
        mutual = (v, u) in adj_set
        u_out = out_nbrs.get(u, empty)
        v_out = out_nbrs.get(v, empty)
        u_in = in_nbrs.get(u, empty)
        v_in = in_nbrs.get(v, empty)
        
        h = (mutual, bin_count(len(u_out & v_out)), bin_count(len(u_in & v_in)),
             bin_deg(len(u_out)), bin_deg(len(v_in)),
             bin_deg(len(u_in)), bin_deg(len(v_out)))
        edge_hash[(u, v)] = h
        
    return edge_hash

def perturb_solution(circuit, remove_k):
    keep = random.sample(circuit, len(circuit) - remove_k)
    return keep

def main():
    start_t = time.time()
    end_time_limit = start_t + MAX_RUNTIME_SEC

    print(f"\nLoading existing solution: {EXISTING_SOLUTION}")
    sol = pd.read_csv(EXISTING_SOLUTION, dtype=str)
    col_names = list(sol.columns)
    existing_circuit = [tuple(row) for _, row in sol.iterrows()]
    print(f"  Existing N = {len(existing_circuit)}")

    print("\nLoading graphs...")
    adjA, onA, inA = load_adjacency(col_names[0])
    gc.collect()
    adjB, onB, inB = load_adjacency(col_names[1])
    gc.collect()
    adjC, onC, inC = load_adjacency(col_names[2])
    gc.collect()

    best_circuit = list(existing_circuit)
    best_N = len(best_circuit)

    print(f"\nPhase 1: Re-expand")
    
    p1_budget = 0.5 * 3600
    n_restarts = 50

    for restart in range(n_restarts):
        if time.time() > start_t + p1_budget:
            break

        random.seed(restart * 137 + 42)
        attempt_circuit = list(best_circuit)

        t_start = time.time()
        expanded, added = try_expand(
            attempt_circuit, adjA, adjB, adjC,
            onA, inA, onB, inB, onC, inC,
            nb_limit=NB_NC_LIMIT,
            cand_limit=MAX_EXPAND_CANDIDATES,
            max_rounds=MAX_ROUNDS,
            end_time_limit=min(start_t + p1_budget, end_time_limit)
        )

        if len(expanded) > best_N:
            if quick_connected_check(expanded, adjA):
                best_circuit = expanded
                best_N = len(best_circuit)
                print(f"  Restart {restart}: N={best_N} (+{added}) - NEW BEST")
                save_solution(col_names, best_circuit, CHECKPOINT)
        else:
            if restart % 5 == 0:
                print(f"  Restart {restart}: no improvement (+{added})")

    remaining_time = end_time_limit - time.time()
    
    if remaining_time > 600:
        print(f"\nPhase 2: Fresh seeds")
        
        ehA = compute_edge_hashes(adjA, onA, inA)
        ehB = compute_edge_hashes(adjB, onB, inB)
        ehC = compute_edge_hashes(adjC, onC, inC)

        grpA = defaultdict(list)
        grpB = defaultdict(list)
        grpC = defaultdict(list)
        
        for edge, h in ehA.items(): grpA[h].append(edge)
        for edge, h in ehB.items(): grpB[h].append(edge)
        for edge, h in ehC.items(): grpC[h].append(edge)
        
        common = set(grpA) & set(grpB) & set(grpC)
        sorted_h = sorted(common, key=lambda h: len(grpA[h]) + len(grpB[h]) + len(grpC[h]))

        matched = []
        for h in sorted_h:
            for eA in grpA[h][:10]:
                for eB in grpB[h][:10]:
                    for eC in grpC[h][:10]:
                        matched.append((eA, eB, eC))
            if len(matched) >= 10000:
                break

        random.shuffle(matched)
        seeds_tried = 0

        for seed_idx, (eA, eB, eC) in enumerate(matched[:5000]):
            if time.time() > end_time_limit:
                break
                
            seeds_tried += 1
            uA, vA = eA; uB, vB = eB; uC, vC = eC
            
            if ((vA, uA) in adjA) != ((vB, uB) in adjB): continue
            if ((vA, uA) in adjA) != ((vC, uC) in adjC): continue

            seed_circuit = [(uA, uB, uC), (vA, vB, vC)]
            expanded, added = try_expand(
                seed_circuit, adjA, adjB, adjC,
                onA, inA, onB, inB, onC, inC,
                nb_limit=NB_NC_LIMIT,
                cand_limit=MAX_EXPAND_CANDIDATES,
                max_rounds=MAX_ROUNDS,
                end_time_limit=end_time_limit
            )

            if len(expanded) > best_N:
                if quick_connected_check(expanded, adjA):
                    best_circuit = expanded
                    best_N = len(best_circuit)
                    print(f"    Seed {seed_idx}: N={best_N} - NEW BEST")
                    save_solution(col_names, best_circuit, CHECKPOINT)

    print(f"\nPhase 3: Perturb")

    trial = 0
    while time.time() < end_time_limit:
        trial += 1
        remove_k = random.randint(50, 150)
        candidate = perturb_solution(best_circuit, remove_k)

        expanded, added = try_expand(
            candidate,
            adjA, adjB, adjC,
            onA, inA, onB, inB, onC, inC,
            nb_limit=NB_NC_LIMIT,
            cand_limit=MAX_EXPAND_CANDIDATES,
            max_rounds=MAX_ROUNDS,
            end_time_limit=end_time_limit
        )

        if len(expanded) > best_N:
            if quick_connected_check(expanded, adjA):
                best_circuit = expanded
                best_N = len(expanded)
                print(f"  Trial {trial}: N={best_N} - NEW BEST")
                save_solution(col_names, best_circuit, CHECKPOINT)

        if trial % 10 == 0:
            print(f"  Trial {trial} | best={best_N}")

    print(f"\nFinished. Final N: {best_N}")

    if best_N > len(existing_circuit):
        save_solution(col_names, best_circuit, OUTPUT_FILE)

if __name__ == "__main__":
    main()

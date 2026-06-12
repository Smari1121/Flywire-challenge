# analyze_circuit.py
import pandas as pd

sol = pd.read_csv('trial_result.csv', dtype=str)
fafb_ids = set(sol.iloc[:, 1].str.strip().tolist())
print(f"Circuit neurons: {len(fafb_ids)}")

files = {
    'cell_types'    : 'consolidated_cell_types.csv',
    'classification': 'classification.csv',
    'neurotrans'    : 'neurons.csv',
    'visual'        : 'visual_neuron_types.csv',
}

dfs = {}
for label, fname in files.items():
    df = pd.read_csv(fname, dtype=str, low_memory=False)
    print(f"\n{fname}: {df.shape} — columns: {list(df.columns)}")

    id_col = next((c for c in df.columns
                   if c.lower() in ['root_id','id','cell_id','pt_root_id']), None)
    if id_col is None:
        id_col = next((c for c in df.columns if 'id' in c.lower()), None)
    if id_col is None:
        print(f"  WARNING: no ID column found")
        continue

    df[id_col] = df[id_col].str.strip()
    matched = df[df[id_col].isin(fafb_ids)].copy()
    print(f"  ID column: '{id_col}' — matched {len(matched)} of {len(fafb_ids)} circuit neurons")
    dfs[label] = (id_col, matched)

for label, (id_col, df) in dfs.items():
    print(f"\n{'='*50}")
    print(f"  {label.upper()} ({len(df)} neurons)")
    print(f"{'='*50}")
    for col in df.columns:
        if col == id_col:
            continue
        vc = df[col].value_counts(dropna=False)
        n_unique = len(vc)
        if n_unique == 1 or n_unique > 200:
            continue
        print(f"\n  [{col}]  ({n_unique} unique values)")
        for val, cnt in vc.head(12).items():
            pct = cnt / len(df) * 100
            print(f"    {str(val):<35} {cnt:>5}  ({pct:.1f}%)")

# Save merged
merged = None
for label, (id_col, df) in dfs.items():
    df = df.rename(columns={id_col: 'root_id'})
    if merged is None:
        merged = df
    else:
        overlap = [c for c in df.columns
                   if c in merged.columns and c != 'root_id']
        df = df.drop(columns=overlap)
        merged = merged.merge(df, on='root_id', how='outer')

merged.to_csv('trial_result_annotations.csv', index=False)
print(f"\nMerged saved → trial_result_annotations.csv  {merged.shape}")
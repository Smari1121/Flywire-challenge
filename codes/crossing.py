# hemisphere_crossings.py

import pandas as pd

print("Loading scaffold...")

sol = pd.read_csv("network.csv", dtype=str)

# FAFB column
fafb_nodes = set(sol.iloc[:, 1].str.strip())

print(f"Scaffold neurons: {len(fafb_nodes)}")

# Load FAFB edges
edges = pd.read_csv(
    "fafb_783_edge_list.csv",
    usecols=[0, 1],
    dtype=str
)

edges.columns = ["source", "target"]

circuit_edges = edges[
    edges["source"].isin(fafb_nodes) &
    edges["target"].isin(fafb_nodes)
].copy()

print(f"Scaffold edges: {len(circuit_edges)}")

# Load side annotations
cls = pd.read_csv("classification.csv", dtype=str)

cls = cls[cls["root_id"].isin(fafb_nodes)]

side_map = dict(
    zip(
        cls["root_id"],
        cls["side"]
    )
)

# -------------------------------
# Node distribution
# -------------------------------

left_nodes = 0
right_nodes = 0
unknown_nodes = 0

for node in fafb_nodes:

    side = str(side_map.get(node, "")).strip().lower()

    if side == "left":
        left_nodes += 1

    elif side == "right":
        right_nodes += 1

    else:
        unknown_nodes += 1

print("\n===== NODE DISTRIBUTION =====")

print(f"Left neurons   : {left_nodes}")
print(f"Right neurons  : {right_nodes}")
print(f"Unknown neurons: {unknown_nodes}")

# -------------------------------
# Edge distribution
# -------------------------------

LL = 0
RR = 0
LR = 0
RL = 0
UNK = 0

for _, row in circuit_edges.iterrows():

    s = row["source"]
    t = row["target"]

    side_s = str(side_map.get(s, "")).strip().lower()
    side_t = str(side_map.get(t, "")).strip().lower()

    if side_s not in ["left", "right"]:
        UNK += 1
        continue

    if side_t not in ["left", "right"]:
        UNK += 1
        continue

    if side_s == "left" and side_t == "left":
        LL += 1

    elif side_s == "right" and side_t == "right":
        RR += 1

    elif side_s == "left" and side_t == "right":
        LR += 1

    elif side_s == "right" and side_t == "left":
        RL += 1

same_side = LL + RR
cross_side = LR + RL

print("\n===== EDGE DISTRIBUTION =====")

print(f"Left  -> Left  : {LL}")
print(f"Right -> Right : {RR}")
print(f"Left  -> Right : {LR}")
print(f"Right -> Left  : {RL}")
print(f"Unknown        : {UNK}")

print("\n===== SUMMARY =====")

print(f"Same-side edges  : {same_side}")
print(f"Cross-side edges : {cross_side}")

if same_side + cross_side > 0:

    pct = (
        100 * cross_side /
        (same_side + cross_side)
    )

    print(
        f"Cross-hemisphere percentage: "
        f"{pct:.2f}%"
    )
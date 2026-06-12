# Technical Strategy and Reproducibility

## Overview

The challenge can be viewed as a large-scale **Maximum Common Induced Subgraph (MCIS)** problem across multiple directed connectomes. Given the size of the datasets (hundreds of thousands of neurons and millions of edges), an exact search is computationally infeasible. Instead, I developed a heuristic pipeline combining structural edge matching, greedy graph expansion, randomized exploration, and exhaustive validation.

The final submitted solution contains **3158 neurons** and satisfies all required constraints:

* Exact directed induced isomorphism across all three datasets
* One-to-one neuron correspondence
* Weak connectivity
* Equal induced edge counts

The objective throughout the search was to maximize the number of conserved neurons while preserving these constraints exactly.

---

## High-Level Strategy

The search proceeds in three stages:

1. **Identify promising dataset triplets and construct an initial scaffold.**
2. **Expand the scaffold using larger search bounds and randomized restarts.**
3. **Escape local optima through perturb-and-repair search.**

At every stage, candidate additions are accepted only if they preserve exact induced connectivity patterns.

---

## Stage 1: Structural Seeding and Initial Expansion

Five connectomes were provided:

* BANC
* FAFB
* MANC
* MAOL
* MCNS

All 10 possible dataset triplets were evaluated.

To avoid brute-force comparison of individual neurons, I first computed a compact structural signature for every directed edge. Each signature encodes:

* Reciprocity of the edge
* Shared incoming neighbors
* Shared outgoing neighbors
* In-degree and out-degree characteristics of both endpoints

Degree statistics were discretized into bins to improve robustness and reduce the search space.

The intuition behind this representation is that edges embedded in similar local neighborhoods are more likely to belong to conserved structures across connectomes, making them useful starting points for graph matching.

Edges with identical signatures across datasets were treated as candidate correspondences. These matched edge triples served as seeds for graph growth.

Starting from each seed, the algorithm greedily expanded the circuit by adding neurons whose complete directed connection patterns matched across all datasets. Both edges and non-edges were preserved, ensuring that every intermediate solution remained an induced isomorphic subgraph.

Because every candidate neuron is checked against its full forward and backward connectivity pattern to the existing scaffold before insertion, any accepted expansion preserves induced correspondence by construction.

This stage was executed across all triplets. The triplet:

**BANC + FAFB + MCNS**

consistently produced the largest solutions and therefore became the focus of later optimization.

The best scaffold discovered during this stage contained approximately **2942 neurons**.

---

## Stage 2: Expansion with Relaxed Search Bounds

Greedy graph growth is highly sensitive to exploration order. Once a large scaffold has formed, locally optimal decisions can prevent access to alternative growth paths.

To address this, I reran the expansion process starting from the best previously discovered scaffold while substantially increasing the search limits:

* Larger neighbor candidate pools
* Larger matching candidate pools
* More expansion rounds
* Multiple randomized restarts

Each restart explores candidate neurons in a different order, allowing the search to traverse structural bottlenecks that may have terminated earlier runs.

This stage increased the recovered circuit size from approximately **2942 neurons** to **3143 neurons**.

---

## Stage 3: Perturb-and-Repair Search

The final optimization stage attempts to escape deeper local optima.

Rather than continuing to grow the current scaffold directly, the algorithm repeatedly removes a random subset of neurons and then re-expands the remaining structure.

Each iteration consists of:

1. Randomly removing 50–150 neurons.
2. Re-running the expansion procedure.
3. Replacing the current best solution if a larger valid scaffold is discovered.

This strategy is inspired by large-neighborhood search methods. By temporarily destroying part of the solution, the algorithm can explore growth trajectories that were inaccessible from the original configuration.

Using this approach, the final solution reached:

**N = 3158 neurons**

while maintaining all validity constraints.

---

## Exact Constraints Enforced During Search

Every accepted neuron correspondence satisfies:

### Directed Induced Consistency

For every neuron already present in the scaffold, both forward and backward edge relationships must match across all datasets.

This preserves not only edges but also non-edges, ensuring that the recovered structure is an induced subgraph.

### One-to-One Mapping

A neuron may appear at most once within a dataset column.

Duplicate assignments are forbidden.

### Weak Connectivity

The recovered circuit must remain a single weakly connected component.

This prevents the solution from degenerating into disconnected collections of unrelated motifs.

---

## Validation

Validation is performed both during search and after the final solution is produced.

### During Search

Every candidate expansion must satisfy:

* One-to-one neuron correspondence
* Exact directed edge-pattern consistency with the current scaffold
* Weak connectivity

Any candidate violating these constraints is immediately discarded.

### Final Verification

The provided `validate.py` script performs four independent checks:

#### 1. Node Uniqueness

Ensures that every neuron appears only once within each dataset.

#### 2. Exact Row-Wise Isomorphism

Every directed pair of rows is examined.

For each pair `(i,j)`, the existence or absence of an edge must match across all three datasets.

This explicitly verifies exact induced correspondence.

#### 3. Edge Count Equality

The induced subgraph must contain the same number of edges in all datasets.

#### 4. Weak Connectivity

The recovered scaffold must form a single connected component when edge direction is ignored.

Only solutions passing all four tests are accepted.

---

## Reproducing the Results

### Step 1 — Initial Search

Run:

```bash
python code.py
```

This performs:

* Dataset loading
* Structural edge signature computation
* Evaluation of all dataset triplets
* Greedy expansion from matched seeds

Output:

```text
best_flywire_solution.csv
```

Expected result:

```text
BANC + FAFB + MCNS
N ≈ 2942
```

---

### Step 2 — Expansion

Run:

```bash
python expand.py
```

This performs:

* Re-expansion from the best scaffold
* Randomized restarts
* Fresh-seed exploration
* Perturb-and-repair optimization

Output:

```text
trial_result.csv
```

Expected result:

```text
N = 3158
```

---

### Step 3 — Verification

Run:

```bash
python validate.py trial_result.csv
```

Expected output:

```text
OVERALL: PASS
```

confirming exact directed induced isomorphism, weak connectivity, and equal edge counts across all three datasets.

---

## Limitations and Future Improvements

The reported solution should be viewed as a strong lower bound rather than a guaranteed optimum.

The search remains heuristic, and larger conserved circuits may still exist.

Several avenues could plausibly improve the result:

### More Extensive Triplet Exploration

Once BANC–FAFB–MCNS clearly outperformed the other triplets, most computational effort was redirected toward that combination. A more gradual elimination strategy, where weaker triplets continue receiving reduced but non-zero computational budget, could potentially uncover alternative large scaffolds that were not explored fully.

### Larger Seed Exploration

Only a subset of structurally matched edge seeds was explored. Evaluating substantially more seeds would increase coverage of the search space, though at significant computational cost.

### Incremental Expansion Across Triplets

An alternative strategy would be to repeatedly promote only the strongest-performing triplets through increasingly expensive search stages. Due to runtime constraints, optimization efforts were concentrated on the empirically best triplet relatively early.

### Longer Perturb-and-Repair Runs

The final optimization phase was limited by available runtime. Running perturb-and-repair search for several days rather than several hours would likely discover additional escape routes from local optima.

### Adaptive Search Parameters

The current implementation uses fixed candidate limits. Dynamically adjusting these limits based on local search progress could improve exploration efficiency.

Importantly, failure to discover a larger scaffold does not imply that no larger scaffold exists. The search space remains extremely large, and runtime constraints required aggressive pruning through candidate limits, seed selection, and randomized exploration. Consequently, the reported solution should be interpreted as the largest scaffold discovered under the available computational budget rather than a proven optimum.

The progression from approximately **2942 → 3143 → 3158 neurons** demonstrates that additional computation continued to uncover new conserved structure, suggesting that further improvements may remain possible.

---

## Repository Structure

* `network.csv` – Final conserved scaffold submitted for evaluation.
* `science.md` – Scientific summary, biological observations, and hypotheses derived from the recovered circuit.
* `codes/` – Search, validation, analysis, and visualization scripts.
* `figures/` – Figures referenced throughout `science.md`.
* `misc/` – Supporting annotations, validation outputs, and auxiliary analysis files.

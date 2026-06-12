This directory contains the scripts used to discover, validate, analyze, and visualize the final conserved scaffold.

## Core Search

* `code.py` - Main search pipeline. Evaluates all dataset triplets, finds structurally similar edge seeds, and grows conserved circuits through greedy expansion. Produced the initial scaffold (~2942 neurons).

* `expand.py` - Optimization pipeline that starts from the best existing scaffold and performs larger-scale expansion, random restarts, fresh-seed exploration, and perturb-and-repair search. Produced the final submitted solution (3158 neurons).

* `validate.py` - Verifies exact induced correspondence, unique neuron mappings, equal edge counts, and weak connectivity for a recovered solution.

## Circuit Analysis

* `hubs.py` - Identifies the most connected neurons in the recovered scaffold. Used to find the ascending hub analyzed in the report.

* `descending.py` - Identifies descending neurons present in the scaffold. Used to select neurons for morphology analysis.

* `find_path.py` - Searches for directed paths between the main hub neuron and descending neurons. Used to identify the conserved cross-hemisphere relay pathway.

* `info.py` - Matches scaffold neurons against FlyWire annotation tables, summarizes biological properties, and generates `trial_result_annotations.csv`.

* `demo.py` - Generates cell-class and neurotransmitter composition plots from the annotation data.

* `macro.py` - Selects representative high-degree neurons from each major superclass for large-scale anatomical visualization in Codex.

* `crossing.py` - Measures how often conserved connections cross between the left and right hemispheres and was used to quantify bilateral routing within the scaffold.

## Visualization

* `plot_net.py` - Generates a simplified network view by focusing on highly connected neurons. Used for the core-highway visualization.

* `plot_sparsity.py` - Computes network sparsity and generates the adjacency-matrix figure used in the report.

## Typical Workflow

```text
code.py
    ↓
best_flywire_solution.csv

expand.py (you can be here varying parameters to improve your final scaffold multiple times)
    ↓
trial_result.csv

validate.py
    ↓
validation.txt
```

The remaining scripts were used to analyze the recovered circuit and generate the figures discussed in the report.

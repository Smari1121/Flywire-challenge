
# A Conserved Sensorimotor Scaffold in the Fly Brain

> **Note:** Figure *n* corresponds to the file prefixed with `0n_` in the `figures/` directory.

## Finding a Conserved Circuit

To identify neural circuits that remain structurally preserved across connectomes, I searched for induced subgraphs shared between the BANC, FAFB, and MCNS FlyWire datasets (Dorkenwald et al., 2023). This produced a conserved circuit containing **3158 neurons** and **3180 directed edges**. A custom validation pipeline confirmed exact row-wise isomorphism across all three datasets, indicating that the same connectivity pattern is preserved despite originating from different reconstructions.

Visualizing the entire circuit as a network graph reveals a large connected scaffold with numerous peripheral branches surrounding a denser central core (Figure 1). To better understand the organization of information flow, I additionally visualized a reduced "core highway" consisting of strongly connected pathways within the scaffold (Figure 2). This simplified view exposes long-range routes that are difficult to distinguish within the full network.

One of the most striking properties of the recovered circuit is its sparsity. Despite containing 3158 neurons, only 3180 conserved edges remain. The resulting adjacency matrix exhibits a sparsity of **99.9681%** (Figure 3). Direct network visualization quickly becomes difficult to interpret because of the sheer number of neurons, whereas the adjacency matrix reveals a different picture. Rather than forming dense blocks, the conserved edges appear as isolated interactions distributed throughout the graph. The scaffold therefore resembles a sparse communication backbone connecting distant neuronal populations rather than a tightly packed processing module.

## Cellular Composition of the Scaffold

Functional profiling of the recovered neurons revealed a highly skewed cellular composition (Figure 4). Optic neurons account for **42.0%** of the scaffold, while central neurons contribute **41.6%**. Visual projection neurons form another **10.1%**, with sensory and ascending populations making up much smaller fractions.

The neurotransmitter composition is similarly non-uniform. Cholinergic neurons dominate the network (**64.7%**), followed by glutamatergic (**19.9%**) and GABAergic (**14.3%**) populations. Together, acetylcholine and glutamate account for more than 84% of constituent neurons, suggesting that the scaffold is strongly biased toward excitatory signaling while retaining a substantial inhibitory component.

Several highly connected neurons belong to visual cell classes including LC9, LC17, LPC1, Tm3, Tm5e, Tm8a, and TmY neurons, indicating that visual processing plays a major role within the conserved structure (Wu et al., 2016).

An observation I found particularly interesting is that ascending neurons make up only **2.3%** of the scaffold, yet the highest-centrality neuron recovered from the network belongs to this small population. This suggests that relatively few ascending neurons may exert a disproportionately large influence on information flow.

## Large-Scale Anatomical Organization

To determine where the scaffold resides physically within the brain, representative high-degree neurons from different functional classes were rendered using FlyWire Codex (Matsliah et al., 2024). The resulting reconstruction reveals three broad anatomical territories (Figure 5).

First, extensive arborizations occupy peripheral visual regions near the optic lobes. Second, multiple projections converge toward a central integration zone where several pathways overlap. Finally, ventral projections extend toward the cervical region through relatively focused tracts.

Viewed at this scale, the scaffold resembles a transportation network more than a localized reflex circuit. Information appears to enter through peripheral sensory territories, pass through central integration regions, and eventually reach pathways associated with behavioral output.

## Descending Neurons as Output Integrators

To investigate the output side of the scaffold, I examined representative descending neurons using Codex morphology reconstructions (Figures 6 and 7).

The dendritic compartment forms an extensive arbor within central brain regions (Figure 6), suggesting access to information from multiple upstream pathways. In contrast, the axonal compartment follows a much more focused ventral trajectory (Figure 7), directed toward downstream motor systems.

This asymmetry is noteworthy. The neuron devotes substantially more structure to gathering information than to distributing it. One interpretation is that descending neurons act as integration points where information from multiple pathways is combined before being transmitted toward motor circuits.

Together, the two reconstructions suggest a separation between information collection and information transmission. Rather than functioning as simple relay neurons, descending neurons within the scaffold may represent decision points where multiple streams of information converge before being converted into behavioral output.

## A Conserved Cross-Hemisphere Relay

While exploring individual motifs within the scaffold, one pathway repeatedly stood out (Figure 9):

**AN_AVLP_PVLP_1(R) → CB1932(R) → AVLP347(R) → CB3099(R) → AVLP312b(L) → CB2082(L) → DNbe002(L)**

This seven-neuron sequence begins with an ascending neuron and terminates in a descending neuron. Importantly, the pathway crosses hemispheres between **CB3099(R)** and **AVLP312b(L)**, transferring information from the right side of the brain to the left.

What makes this pathway compelling is that it can be followed neuron-by-neuron rather than inferred statistically from a large network. It provides a concrete example of how signals may travel through the scaffold.

The pathway contains five intermediate processing stages between its entry and exit points. Connectivity alone cannot reveal the precise computation being performed, but the architecture suggests that information is processed progressively rather than being routed directly from sensory input to motor output. One possibility is that these intermediate stages act as a biological thresholding mechanism, requiring a signal to survive several processing steps before triggering a downstream response. Such an arrangement could reduce false alarms during behaviors where unnecessary actions are costly.

The contralateral routing is equally intriguing. Information originating on one side of the brain ultimately influences a descending neuron on the opposite side, providing a potential substrate for coordinated directional behaviors.
This relay is not the only example of cross-hemisphere communication in the scaffold. Approximately 11.0% of conserved edges with known laterality connect neurons in opposite hemispheres, suggesting that bilateral information transfer is a recurring feature of the recovered network rather than an isolated motif.

## The Highest-Centrality Hub

The most unexpected result emerged from the centrality analysis.

The highest-centrality neuron in the entire scaffold (ID: **720575940619519092**) is not a visual neuron but an ascending neuron classified as **AN_AVLP_PVLP_1** (Figure 8). Codex identifies this neuron as cholinergic and tags it as a rich-club member, feedforward-loop participant, reciprocal partner, and three-cycle participant.

Despite ascending neurons constituting only **2.3%** of the scaffold, this neuron possesses more than **2500 outgoing synapses** and targets the LC9 visual population more strongly than any other downstream partner.

Its morphology is equally notable. A long projection rises from lower brain regions into a concentrated arborization associated with visual processing areas, creating a direct anatomical link between body-associated and visual circuits.

This observation motivated two hypotheses.

The first is what I think of as the **camera stabilizer hypothesis**. During rapid escape maneuvers, visual input changes dramatically because the animal itself is moving. An ascending signal could inform visual circuits that some incoming motion is self-generated, functioning similarly to a corollary discharge and helping the visual system distinguish external events from self-induced motion.

The second is the **hair-trigger hypothesis**. Mechanosensory signals from the body could reach visual centers before a threat is fully localized, effectively priming visual circuits and providing a small but potentially important behavioral advantage.

Connectivity alone cannot distinguish between these explanations. However, the prominence of this ascending hub suggests that body-derived information plays a more important role within the scaffold than its numerical representation would initially imply.

## Working Hypothesis

Taken together, the recovered scaffold appears to function as more than a purely visual network. It contains extensive visual circuitry, strong excitatory drive balanced by inhibitory populations, explicit ascending-to-descending pathways, rich-club hubs, feedforward motifs, and cross-hemisphere routes.

My working hypothesis is that this conserved scaffold serves as a communication backbone linking perception, body state, and action. Visual information is clearly a major component of the network, but signals originating from the body appear deeply integrated into its architecture. Rather than operating as a simple feedforward pathway from sensory neurons to motor neurons, the scaffold seems to support continuous interaction between what the fly sees, what its body experiences, and how it responds.

## References

Dorkenwald, S. et al. (2023). *A neuronal wiring diagram of an adult brain.*

Eckstein, N. et al. (2024). *Neurotransmitter classification from electron microscopy images at synaptic sites in Drosophila.*

Matsliah, A., Sterling, A., et al. (2024). *Codex: FlyWire Connectome Explorer.*

Wu, M. et al. (2016). *Visual projection neurons in the Drosophila lobula link feature detection to distinct behavioral programs.* *eLife*, 5:e21022.


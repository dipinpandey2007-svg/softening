# Literature check and project angle (stage 2, 1 Dec 2026)

Written by Claude. Each paper below was read in full text (HTML), not only from its abstract. Parts that were only skimmed or summarised are marked.

## What has been tested

| Paper | Models | Property and reference | Finding | Gap for us |
| --- | --- | --- | --- | --- |
| [Deng et al. 2024, arXiv 2405.07105](https://arxiv.org/abs/2405.07105) | M3GNet, CHGNet, MACE-MP-0 | Surfaces, defects, phonons, migration barriers, high-energy forces vs PBE | Over 90% of materials softened. Blamed on training data drawn from near-equilibrium relaxations. One scalar correction (fine-tuning) largely fixes it | **No elastic constants**; 2023 models only |
| [Hart & Pursley, Oct 2026, arXiv 2610.30641](https://arxiv.org/abs/2610.30641) (preprint) | 14 models; elastic panel of 8 (incl. UMA, MACE-MPA, CHGNet) | Bulk and shear moduli (VRH) vs AFLOW PBE; about 795 structures without +U for shear | Old models soft on shear (CHGNet 0.48×, M3GNet 0.71×, SevenNet-0 0.73×); **UMA, MACE-MPA, GRACE, Orb-v3 at 0.97–1.03×**. Most "failures" were reference artefacts | No C11/C12/C44; MACE-OMAT and MACE-MP-0 not in elastic panel; no experiment |
| [Gao & Wang 2025, arXiv 2510.22999](https://arxiv.org/abs/2510.22999) (Mechanics of Materials) | CHGNet, MACE, SevenNet, MatterSim | VRH moduli vs Materials Project, about 11,000 compounds | Median shear error: CHGNet −48%, MACE +14%, SevenNet +10%, MatterSim −2% | No UMA/OMat models; no split by material class; MACE checkpoint not stated (in text read) |
| [UniFFBench, arXiv 2508.05762](https://arxiv.org/abs/2508.05762) | Includes UMA-S 1.1 and MACE-OMAT | Elastic tensors of about 100 minerals and moduli of about 10 metals vs experiment | Large scatter; UMA shear MAPE 77%; errors of both signs | Mostly minerals; experimental-vs-PBE gap not separated (supplementary tables only seen in summary) |

## Angle chosen (decided 1 Dec 2026)

Average shear softening in the newest models is largely answered (Hart & Pursley: no). The open space:

1. **Per-constant split.** C11, C12, C44 and C′ = (C11 − C12)/2 for cubic metals and intermetallics. C′ and C44 give much smaller energy signals than bulk stretching, so softening could survive there while bulk and averaged moduli look fine.
2. **Three generations under one protocol.** MACE-MP-0 (2023, MPtrj) → MACE-OMAT-0 (2025, OMat24) → UMA-S 1.2.1 (2025–26). The MACE pair shares an architecture, so their difference mainly reflects training data, which is Deng et al.'s proposed cause.
3. **Two references.** PBE values test how faithfully each model copies its training method. Low-temperature experimental values for the elements show whether that matters for real materials.

Materials: 40 cubic metals and intermetallics in `data/materials.csv`. Cubic only, so three constants each. NiTi (B2) is kept as a deliberate stress test because it is unstable at 0 K.

Possible add-ons for later (not part of the core): Deng's one-scalar correction applied to elastic constants; a fourth model chosen per target lab (GRACE, NEP89, SevenNet).

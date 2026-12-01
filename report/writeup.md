# Newer universal interatomic potentials stop softening on average, but still under-predict small shear stiffnesses in some intermetallics

*Elastic constants of 40 cubic metals and intermetallics from MACE-MP-0, MACE-OMAT-0 and UMA-S, compared with DFT (PBE)*

Dipin Pandey · B.Tech, Materials Science and Engineering, IIT Kanpur · December 2026

**Summary.** Elastic constants of cubic metals and intermetallics from three universal interatomic potentials were compared with DFT (PBE) values for 35 materials. The 2023 model, MACE-MP-0, is clearly too soft in C44 and C′ (slopes 0.58 and 0.40, where 1 means no overall bias), although its bulk modulus slope is 0.95. MACE-OMAT-0 and UMA-S show no softening on average. All three still under-predict C′ in four B2 compounds where it is small, and all three predict that cubic AuZn is unstable, unlike two PBE calculations.

## Question

A universal machine-learning interatomic potential predicts energies, forces and stresses for almost any material, after training on density functional theory (DFT) calculations. Early models were found to *soften*: they under-predict how sharply the energy rises when atoms are moved (Deng et al. [1], who did not test elastic constants). A 2026 preprint found that several newer models no longer soften on the *averaged* shear modulus (Hart & Pursley [2]). An average can hide errors that cancel, so this study looks at the three separate elastic constants of cubic crystals, C11, C12 and C44, and at C′ = (C11 − C12)/2. C44 and C′ measure resistance to two kinds of shape change; the bulk modulus B = (C11 + 2 C12)/3 measures resistance to uniform squeezing.

## Method

- **Models:** MACE-MP-0 medium [3] (2023, trained on Materials Project relaxation data), MACE-OMAT-0 medium [5] (a related MACE model trained on OMat24 [4], which has many more structures away from equilibrium) and UMA-S 1.2.1 [6] (`omat` task).
- **Materials:** 40 cubic metals and intermetallics, built from their structure prototypes.
- **Calculation:** for each model, find its own lattice constant; apply a stretch and a shear at ±0.5% and ±1%; relax the atoms in each deformed cell; take each elastic constant as the slope of a straight-line fit of stress against strain (float64, CPU).
- **Reference:** DFT with the PBE functional, for 35 materials: 28 from the Materials Project (MP) [7], 4 from its 2015 dataset (de Jong et al. [8]) and 3 from Shang et al. [9]. Some values were cross-checked against published PBE results [9–12]. K, Nb, NiTi, Ni3Ga and ZrCo2 have no accepted value. Ten of the 35 are flagged (uncertain reference, magnetism, structural-phase doubts or very soft).
- **Score:** the slope of model against PBE, for a line through the origin. Below 1 means too soft overall. Ranges are 95% intervals from resampling the materials 2000 times.

## Results

**1. MACE-MP-0 softens in C11, C44 and C′; the two newer models do not on average.**

| Slope against PBE (95% range) | MACE-MP-0 | MACE-OMAT-0 | UMA-S |
| --- | --- | --- | --- |
| C11 | 0.77 (0.72–0.84) | 1.05 (1.00–1.10) | 1.12 (1.05–1.22) |
| C12 | 1.09 (0.99–1.18) | 1.06 (1.01–1.11) | 1.07 (1.01–1.14) |
| C44 | **0.58** (0.51–0.69) | 1.03 (0.97–1.07) | 1.04 (1.01–1.09) |
| C′ | **0.40** (0.34–0.50) | 1.03 (0.95–1.11) | 1.19 (1.05–1.34) |
| B | 0.95 (0.89–1.00) | 1.06 (1.01–1.10) | 1.09 (1.04–1.16) |
| Median / mean absolute error, GPa (C11, C12, C44) | 18.3 / 34.7 | 9.2 / 16.1 | 7.3 / 18.3 |
| Mean absolute error without flagged materials, GPa | 34.9 | 14.3 | 10.9 |

MACE-MP-0 is below PBE for C′ in all 35 materials. Its bulk modulus looks nearly right partly because a low C11 and a mostly high C12 offset each other in B, while they add up in C′. Its lattice constants are also close to PBE (mean absolute difference 0.24%): the position of the energy minimum can be right while its curvature is wrong. The newer models lean slightly stiff, although some ranges include 1. Pooling C11, C12 and C44, the slopes change little across five choices of reference set: 0.80–0.83, 1.03–1.05 and 1.05–1.10 respectively.

![C44 and C′ against PBE for the three models](../results/figures/three_models_vs_pbe.png)

*Figure: C44 (top) and C′ (bottom) against PBE. On the grey line, model equals PBE; crosses are flagged materials.*

Neither newer model is better on every measure. UMA-S has the smaller median error, but its large misses raise its mean error (C11 of Fe: 660 GPa against 274, a flagged reference; also Cr and Fe3Al). MACE-OMAT-0 gives V a negative C44 (−9 against 29 GPa) and moves further from PBE than MACE-MP-0 for Ta's C44 (26 against 72; MACE-MP-0 gives 56). These misses have not been investigated.

**2. A weak spot remains in B2 compounds with small C′.** Of five structure groups, B2 is where both newer models fall furthest short in C′: the median error over seven B2 compounds is −44% (MACE-OMAT-0) and −33% (UMA-S), against −51% for MACE-MP-0. Four of the seven have a small C′ in the MP reference, and all three models are low on all four. This is not true of every B2 compound: for the other three, MACE-MP-0 stays low, but UMA-S is slightly high for NiAl and MACE-OMAT-0 nearly matches FeAl. Small-C′ shortfalls also occur outside B2 (AlLi is low in all three).

| C′ (GPa) | MP reference | Second PBE value | MACE-MP-0 | MACE-OMAT-0 | UMA-S |
| --- | --- | --- | --- | --- | --- |
| AuZn | 5.0 | 6.0 | −6.1 | −2.9 | −1.0 |
| CuZn | 18.0 | 7.9 | 0.0 | 2.7 | 5.4 |
| CuPd | 15.0 | none found | 4.7 | 5.1 | 10.1 |
| AgMg | 17.0 | none found | 10.1 | 9.5 | 8.4 |

**3. All three models make cubic AuZn unstable.** A cubic crystal with negative C′ lowers its energy by distorting, so this is an error of sign. MP and an independent PBE calculation (Alsalmi et al. [12], energy fit) give 5.0 and 6.0 GPa; the experimental constants quoted in that paper give 6.7 GPa (their temperature was not checked). A separate fit to energies gives −6.1, −2.9 and −1.0 GPa, within 0.1 GPa of the stress fit, so the sign does not come from the stress method. In absolute terms the models are 6–12 GPa low, depending on the model and the PBE value, and this is one compound.

The evidence is weaker for the others. For CuZn the two PBE values differ by 10 GPa; both newer models are 2.5–5.2 GPa below even the lower one. C′ is a small difference between two large numbers, so modest errors in C11 and C12 become large errors in C′. CuPd and AgMg rest on MP alone.

**4. Agreement with PBE is not agreement with experiment.** Checked low-temperature experimental values were available for only seven fcc metals (Al, Cu, Ag, Au, Ni, Pd, Pt) [10]. There the PBE reference itself is low, with median errors of −12% (C11), −12% (C12) and −18% (C44). The models' medians are also all negative (−5% to −26%). For gold's C44, experiment gives 45.4 GPa, PBE 27.6, and MACE-MP-0, MACE-OMAT-0 and UMA-S 20.6, 29.3 and 32.9. A model that lands nearer experiment than its training method does may be benefiting from cancelling errors.

## Limitations

- **Training overlap is unchecked.** These crystals, or close relatives, may be in the training data. MACE-MP-0 was trained on MP's own PBE data, and most references come from MP. Strained cells may be less exposed, but this was not tested.
- **References are uneven.** An independent PBE cross-check was applied systematically only to nine fcc elements, plus a few individual materials (such as V, CuZn and AuZn). Most intermetallic values rest on MP alone, which proved unreliable for some soft metals.
- **Settings differ.** OMat24 used somewhat different PBE settings from MP. This could contribute to the newer models' few-percent stiff lean; it was not tested.
- **Cause is not isolated.** The two MACE results are consistent with the training-data explanation of softening, but other details of the models and their DFT labels differ too. UMA-S differs from both in several ways.
- **Scope.** Cubic crystals only, one checkpoint per model, zero temperature, no control of magnetic state, 4–10 materials per structure group. A slope through the origin is weighted towards stiff materials. NiTi, included because its cubic form should be unstable at low temperature, has no accepted reference here (all three models give a small positive C′: 4.5, 6.9 and 13.1 GPa).

## Open questions and next steps

Find independent PBE values for CuPd and AgMg; compute C′ along the full distortion path for AuZn; check whether magnetic states explain the Fe, Cr and Fe3Al outliers; add low-temperature experimental data.

**Acknowledgement.** An AI assistant was used for much of the code, calculations, literature search, analysis and drafting.

## References and data sources

1. Deng et al. (2024), [arXiv:2405.07105](https://arxiv.org/abs/2405.07105).
2. Hart & Pursley (2026), preprint, [arXiv:2610.30641](https://arxiv.org/abs/2610.30641).
3. Batatia et al., "A foundation model for atomistic materials chemistry" (MACE-MP-0), [arXiv:2401.00096](https://arxiv.org/abs/2401.00096).
4. Barroso-Luque et al., "Open Materials 2024 (OMat24) Inorganic Materials Dataset and Models", [arXiv:2410.12771](https://arxiv.org/abs/2410.12771).
5. MACE-OMAT-0 medium weights, release `mace_omat_0`, [github.com/ACEsuit/mace-mp](https://github.com/ACEsuit/mace-mp).
6. Wood et al., "UMA: A Family of Universal Models for Atoms", [arXiv:2506.23971](https://arxiv.org/abs/2506.23971); checkpoint `uma-s-1p2p1`, [huggingface.co/facebook/UMA](https://huggingface.co/facebook/UMA).
7. Materials Project, [elasticity data and methodology](https://docs.materialsproject.org/methodology/materials-methodology/elasticity).
8. de Jong et al. (2015), *Sci. Data* 2, 150009; data: [doi:10.5061/dryad.h505v](https://doi.org/10.5061/dryad.h505v).
9. Shang et al. (2010), *Comput. Mater. Sci.* 48, 813; values as reprinted in [10].
10. Li, Lu & Vitos, [arXiv:2102.01972](https://arxiv.org/abs/2102.01972), Table S3: PBE cross-check values, and experimental values it cites from Simmons & Wang.
11. Wang, Geng, Wu & Chen (2020), *J. Chem. Phys.* 152, 024118, [arXiv:2003.06626](https://arxiv.org/abs/2003.06626).
12. Alsalmi et al. (2018), *Phys. Rev. Materials* 2, 113601, [accepted manuscript](https://link.aps.org/accepted/10.1103/PhysRevMaterials.2.113601).

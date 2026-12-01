# Stage 6 analysis (1 Dec 2026)

Written by Claude. Numbers from `src/analyse.py` (output in `results/analysis_summary.txt`) unless stated. Decisions are the user's.

## 1. Headline slopes and their uncertainty

Slope of model against PBE, 35 materials. The 95% range comes from resampling the materials 2000 times (bootstrap).

| Model | C11 | C12 | C44 | C′ | B |
| --- | --- | --- | --- | --- | --- |
| MACE-MP-0 | 0.77 (0.72–0.84) | 1.09 (0.99–1.18) | 0.58 (0.51–0.69) | 0.40 (0.34–0.50) | 0.95 (0.89–1.00) |
| MACE-OMAT-0 | 1.05 (1.00–1.10) | 1.06 (1.01–1.11) | 1.03 (0.97–1.07) | 1.03 (0.95–1.11) | 1.06 (1.01–1.10) |
| UMA-S | 1.12 (1.05–1.22) | 1.07 (1.01–1.14) | 1.04 (1.01–1.09) | 1.19 (1.05–1.34) | 1.09 (1.04–1.16) |

- MACE-MP-0's softening (C11, C44, C′) is outside the resampling range of 1.
- The newer models lean slightly stiff: most ranges sit just above 1.

## 2. Robustness to the reference

Pooled slope (C11, C12, C44) hardly moves across reference choices: MACE-MP-0 0.80–0.83, MACE-OMAT-0 1.03–1.05, UMA-S 1.05–1.10 (all 35; unflagged 25; the 9 cross-checked fcc metals; MP2015 values for Cr, Fe, Cu3Au; without Fe, Cr, Fe3Al).

## 3. Residual softening: C′ of B2 compounds

By family, the newer models' median C′ error is largest for B2: MACE-OMAT-0 −44%, UMA-S −33% (MACE-MP-0 −51%). The other families lie between −3% and +10% for MACE-OMAT-0 and between −18% and +8% for UMA-S. (Corrected at stage 7: an earlier version said "near zero except for B2".) The low points are CuZn, AuZn, AgMg and CuPd, which all have small C′ (5–18 GPa in MP).

Check against an independent PBE calculation (Alsalmi et al. 2018, VASP PAW PBE, energy fit; `data/pbe_literature.csv`), C′ in GPa:

| | MP (our reference) | Alsalmi 2018 PBE | Experiment (in Alsalmi) | MACE-MP-0 | MACE-OMAT-0 | UMA-S |
| --- | --- | --- | --- | --- | --- | --- |
| CuZn | 18.0 | 7.9 | 9.7 | 0.0 | 2.7 | 5.4 |
| AuZn | 5.0 | 6.0 | 6.7 | −6.1 | −2.9 | −1.0 |

- **AuZn:** two independent PBE calculations and experiment give a small positive C′; all three models give zero or negative (cubic AuZn predicted unstable). An energy fit (`src/energy_check.py`, outputs `results/energy_check_AuZn_*.txt`) gives −6.1, −2.9 and −1.0 GPa, within 0.1 GPa of the stress fit, so this is not an artefact of the stress fit. (Corrected at stage 7: an earlier one-off run, not saved, reported −5.5, −2.2 and 0.0 and could not be reproduced.) This is the most robust residual failure found.
- **CuZn:** the two PBE values differ by 10 GPa, more than the newer models' gap to the lower value. MP's C11 and C12 each pass the 15% cross-check, but C′ is their small difference, so 10% errors in each become a factor 2 in C′. Against Alsalmi, MACE-OMAT-0 and UMA-S are 2.5–5 GPa low.
- **AgMg, CuPd:** no independent PBE value found. A paper reporting PBE AgMg as 308.6/88.0/57.9 GPa was not used: its bulk modulus (about 161 GPa) is far from MP (63) and all three models (about 60–67).

**Claim the data support:** the newer models remove average softening, but near-unstable B2 compounds with very small C′ remain under-predicted, and AuZn is put on the wrong side of the stability line by all three models. Supported firmly for AuZn; partly for CuZn; resting on MP alone for AgMg and CuPd.

## 4. Stability calls (C44 > 0 and C′ > 0) that disagree with PBE

- MACE-MP-0: V (C44 −5.9), CuZn (C′ 0.0), AuZn (C′ −6.1); K negative C′ (no PBE value).
- MACE-OMAT-0: V (C44 −9.4), AuZn (C′ −2.9).
- UMA-S: Pb (C44 −6.8, C′ −3.5), AuZn (C′ −1.0).
- NiTi B2 (no PBE value here): all three give small positive C′ (4.5, 6.9, 13.1 GPa).

## 5. Experiment (7 fcc metals only)

Median signed error against low-temperature experiment: PBE C11 −12%, C12 −12%, C44 −18%. The newer models follow PBE (C44 −8 to −9%). Gold C44: experiment 45.4, PBE 27.6, models 20.6 / 29.3 / 32.9. Model–PBE agreement is not agreement with reality.

## Sceptical critique (things a supervisor would push on)

1. **Training-set overlap.** Every model saw Materials Project structures, and MACE-MP-0 was trained on MP's own PBE calculations. Elastic tensors test strained cells, which are less likely to be in training, but this is not checked.
2. **The reference is mostly unverified.** Only 9 fcc metals, plus CuZn and AuZn now, have an independent PBE check. Intermetallic references rest on MP alone, which was shown to be noisy for small constants.
3. **Small numbers make percentages explode.** Percent errors for C′ ≈ 5 GPa are not comparable with those for C11 ≈ 500 GPa. Report GPa as well.
4. **Different PBE flavours.** OMat24 (MACE-OMAT-0, UMA) used different settings from MP; a few-% stiff bias in the newer models could partly come from that rather than the models.
5. **One strain recipe, 0 K, no magnetism control.** Fe, Cr, Fe3Al outliers may reflect magnetic states the models cannot represent explicitly; not investigated.
6. **Small samples.** 35 materials overall, 4–10 per family; family medians are fragile.
7. **Slope through the origin is dominated by stiff materials.** Medians and per-family results are reported alongside.

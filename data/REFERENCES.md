# Reference data (stage 3, 1 Dec 2026)

Written by Claude. Decisions are the user's (1 Dec 2026); sources were read on the dates given, not quoted from memory. Anything marked "unverified" is a lead to check, not a value.

## Files

| File | What | State |
| --- | --- | --- |
| `reference_pbe_mp.csv` | Materials Project PBE C11, C12, C44, lattice constant, MP ID, magnetic ordering | Fetched 1 Dec 2026: 31 of 40 have a tensor; **several are unreliable** (see below) |
| `reference_pbe.csv` | **Chosen** PBE reference (hybrid), with source and reasons | 32 of 40 filled |
| `pbe_literature.csv` | Published PBE values used as fallback and cross-check | fcc elements only so far |
| `reference_exp.csv` | Experimental C11, C12, C44 (GPa), temperature, tier, source, flags | 9 low-T or RT fcc values verified; 7 bcc RT values; 24 pending or none |
| `raw/` | Raw API responses (gitignored) | created by the script |

## Decisions (user, 1 Dec 2026)

1. **DFT reference = Materials Project elastic tensors.** They use the same calculation family as MACE-MP-0's training data (MPtrj): PBE, VASP PAW, no +U for these compositions (MP applies +U only to oxides and fluorides). Gaps get filled from published PBE papers, flagged.
2. **Experiment = low temperature only.** The main experimental comparison uses values measured at 0–80 K or extrapolated to 0 K. Room-temperature (RT) values are recorded with tier `RT` and kept out of the experimental fit. They can be shown separately.
3. **Hard cases kept and flagged, none dropped.** Main statistics will be computed with and without flagged materials.

## Materials Project method (read 1 Dec 2026)

From [MP elasticity methodology](https://docs.materialsproject.org/methodology/materials-methodology/elasticity) and the [Hubbard U page](https://docs.materialsproject.org/methodology/materials-methodology/calculation-details/gga+u-calculations/hubbard-u-values):

- PBE GGA, VASP PAW; 700 eV cutoff; 7000 k-points per reciprocal atom for metals.
- Conventional cell. Strains are −1%, −0.5%, +0.5% and +1% in six strain states (24 cells), with ions relaxed in each strained cell. The fit is stress against strain (not energy), using Green–Lagrange strain.
- +U applies only to oxides and fluorides of Co, Cr, Fe, Mn, Mo, Ni, V and W, so it does not affect any of our 40.
- Magnetism setup is **not described** on these pages. The script records each entry's magnetic ordering and moment, and Fe, Ni, Cr, FeAl and Fe3Al get checked by hand.
- Unconverged tensors are re-run with tighter settings; the page claims about 5% convergence for over 95% of systems.
- API details (from the [OpenAPI spec](https://api.materialsproject.org/openapi.json), v0.88.3): `/materials/elasticity/` filters by `chemsys` or `material_ids`, not by formula. Fields `elastic_tensor.ieee_format` (GPa), `state`, `deprecated`, `warnings`. The functional is not stored per entry.

**Mismatch to remember:** MACE-OMAT-0 and UMA (omat head) were trained on OMat24, which uses PBE/PBE+U with newer VASP pseudopotentials. MP is therefore an exact match for MACE-MP-0's training labels and a close one for the other two. Say this in the write-up.

## Experimental sources used

| Key | Source | What we took | Temperature |
| --- | --- | --- | --- |
| LLV2021 | Li, Lu & Vitos, arXiv [2102.01972](https://arxiv.org/abs/2102.01972), Supplementary Table S3 (citing Simmons & Wang) | Al, Cu, Ag, Au, Ni, Pd, Pt; Rh, Ir | Caption: all values 0 K "except those … at the room temperature marked by *". The asterisks were lost in PDF-to-text extraction; the HTML version marks Rh and Ir |
| MP1996 | Mehl & Papaconstantopoulos, PRB 54, 4519 (1996), arXiv [mtrl-th/9602003](https://arxiv.org/abs/mtrl-th/9602003), Table III "Exp" (from Simmons & Wang 1971) | V, Nb, Ta, Cr, Mo, W | Not stated. Treated as RT because its Cu row (168/121/75) is the RT set, while the 0 K set is 176/125/82 |
| LR1973 | Ledbetter & Reed, J. Phys. Chem. Ref. Data 2, 531 (1973), [NIST reprint](https://srd.nist.gov/jpcrdreprint/1.3253127.pdf), Table 5 | Fe "best values" 229/134/115 GPa (uncertainty 9/9/3) | RT. Low-T curves appear only as a figure |
| — | Bijjala, Atlas & Kumar, arXiv [2501.00127](https://arxiv.org/abs/2501.00127) | No values. Confirms Featherston & Neighbours, Phys. Rev. 130, 1324 (1963) measured Mo, Ta, W at 4.2 K, and that 4.2 K vs 298 K differs by under 2.2% (C11, C12) and 1.5–6.3% (C44) | — |

Not used: the experimental lattice constants in LLV2021 have only two decimals and look like room-temperature values (Cu 3.62 Å). **Lattice-constant reference still to choose:** ideally values corrected to 0 K for thermal expansion and zero-point motion.

## What the MP fetch showed (1 Dec 2026)

All tensors were last updated 20 Mar 2025 and are rounded to whole GPa.

- **Missing, 9 materials.** The fcc entries for Al (mp-134) and Au (mp-81) are marked failed and deprecated, with *negative* shear moduli; real fcc Al and Au are stable. Na and K have no usable bcc tensor. Ni3Al, Ni3Ga and Al3Sc are deprecated with incomplete strain sets ("got 8 of 24 strain states"). B2 NiTi failed with a negative shear modulus, which is the real physics. ZrCo2 failed with absurd values.
- **Suspect, 2 materials.** Ag (mp-124) gives C44 = 18 GPa against about 43 in two independent PBE calculations (LLV2021; Shang et al. 2010) and 51 in experiment. Nb (mp-75) is not even cubic: its three C44 entries are 43, 42 and 26 GPa.
- **Agree, the stiff fcc metals.** Ni, Pd, Pt, Rh and Ir are within a few % of the LLV2021 and Shang 2010 PBE values (for example Pt 300/222/58 against 310/218/58). Cu is about 5–10% high on C11 and C12.
- **Likely cause:** MP fits *stress* at 0.5–1% strain. In a soft metal those stresses are tiny, so numerical noise in the stress swamps them (the same small-signal problem as stage 1). This is a reading of the pattern, not something MP states.
- **Magnetism:** MP's summary moments look like r2SCAN values, not PBE: Fe shows 2.64 μB, where PBE gives about 2.2. The elastic tensors themselves are PBE (per the methodology page). Cr came out non-magnetic, and FeAl magnetic (0.72 μB), as expected for PBE started ferromagnetic.

Consequence: MP cannot be used blindly as the PBE reference.

## Hybrid PBE reference (decided by user, 1 Dec 2026)

`src/build_pbe_reference.py` writes **`reference_pbe.csv`**. For each material it takes the first source that passes the checks, in the order today's MP → MP 2015 (de Jong et al.) → published paper:

1. The tensor is cubic to within 2 GPa.
2. It is mechanically stable (C44 > 0, C11 > |C12|), except NiTi, which is expected to be unstable.
3. Where an independent published PBE value exists, each constant agrees within 15% or 5 GPa, whichever is larger.

All candidate values are kept in the table, with the reason for any rejection.

Result (1 Dec 2026, after the gap search): **28 from MP, 4 from MP 2015 (Ni, Na, Ni3Al, Al3Sc), 3 from Shang et al. 2010 (Al, Ag, Au), 5 with no value** (K, Nb, NiTi, Ni3Ga, ZrCo2).

- **V resolved:** Wang et al. 2020 (*J. Chem. Phys.* 152, 024118, arXiv 2003.06626; VASP PAW PBE) gives 266.8/138.5/25.5 GPa, which matches today's MP (271/136/29), so MP is kept. The same paper finds PBE under-predicts V's C44 by about 40% against experiment: a known PBE failure, not noise.
- **Nb has no reliable PBE value:** the same paper gives PBE C44 = 19.7 GPa, and the other PBE values it cites are 10.3, 17.2 and 24 GPa. MP 2015 (11 GPa) fails the cross-check, and today's MP is not cubic. Nb's PBE C44 is therefore genuinely unsettled, so drop Nb from the PBE comparison or report it separately.
- **Still UNCERTAIN** (the two MP databases disagree and no open paper settles it): Cr (C11 395 against 499), Fe (C12 175 against 150), Cu3Au (C11 134 against 178).
- **Searched but not usable (1 Dec 2026):** arXiv 2207.02569 (Fe) has been withdrawn; the RSC supplementary c6ra05194d1 (alkali metals, Cr) returns 404; no open PBE table was found for B2 NiTi, Ni3Ga or C15 ZrCo2.

**Caveat:** only the nine fcc elements had an independent cross-check. The MP values for bcc elements, Pb, Li and all intermetallics are accepted on the cubic and stability checks alone, so treat them as less certain.

- **MP 2015 dataset:** [de Jong et al. 2015](https://escholarship.org/uc/item/36n8b4sp), *Sci. Data* 2, 150009; data on [Dryad](https://doi.org/10.5061/dryad.h505v), file `ec.json` (8.1 MB). Dryad refuses scripted downloads, so it has to be downloaded in a browser and saved as `data/raw/dejong2015/ec.json` (gitignored). The paper (read 1 Dec 2026) states: ferromagnetic start for magnetic elements ("not … anti-ferromagnetic states"); Al and Cu were flagged at normal k-points and re-run at about 25,000 per reciprocal atom; V, Ti and Nb results depend noticeably on the PAW potential chosen.
- **Published values:** `pbe_literature.csv`. Shang et al., *Comput. Mater. Sci.* 48, 813 (2010), PAW PBE, values as reprinted in LLV2021 Table S3; LLV2021's own VASP-PAW PBE values serve as the cross-check.

## Hard cases

| Material | Problem | Handling |
| --- | --- | --- |
| NiTi | Cubic B2 exists only above about 330 K | PBE only; `exclude-exp`. Stress test: C′ should be negative or close to zero |
| Cr | Antiferromagnetic; Néel temperature about 311 K, so RT data carry magnetic anomalies | PBE only (`exclude-exp`); check MP's magnetic state |
| FeAl | PBE predicts a ferromagnet; the real material is not ordered | Flag `magnetic`; report separately |
| Fe, Ni, Fe3Al | Ferromagnets (PBE handles Fe and Ni well) | Flag `magnetic`; check MP moment (Fe about 2.2, Ni about 0.6 μB per atom expected) |
| Li, Na | bcc partly transforms at low T | Flag `phase`; use bcc measured above the transition, noting the temperature |
| Pt3Al | Cubic L1₂ reportedly not the low-T phase (unverified) | Flag `phase`; check MP polymorph |
| Pb, K | Very soft, so signals are small | Flag `soft` (numerical noise matters more) |

## Still to do (needs library access; open sources exhausted 1 Dec 2026)

1. **PBE:** K, NiTi (B2), Ni3Ga, ZrCo2; a settled value for Cr, Fe and Cu3Au. Check papers' functional (PBE) and magnetic state.
2. **Low-T experiment:** Featherston & Neighbours 1963 (Mo, Ta, W at 4.2 K); Trivisonno et al. (Nb, *J. Low Temp. Phys.*, C44 28.7 GPa as cited in Wang 2020; values not seen); plus the unverified candidates in `reference_exp.csv`.
3. **Lattice-constant reference:** still to choose (0 K, zero-point corrected).
4. Experimental coverage of intermetallics will stay thin, so the PBE comparison is the backbone and experiment is a check on the elements.

## Stage 6 cross-check of B2 compounds (1 Dec 2026)

- Alsalmi et al., Phys. Rev. Materials 2, 113601 (2018), accepted manuscript (link.aps.org/accepted/10.1103/PhysRevMaterials.2.113601), Table I, VASP PAW PBE, energy-strain fit: CuZn 126.3/110.5/89.3 GPa (C′ 7.9), AuZn 121.3/109.3/62.0 (C′ 6.0). Added to `pbe_literature.csv`.
- MP's CuZn (140/104/85) passes the 15% rule constant by constant, yet its C′ (18) is more than twice Alsalmi's (7.9). The rule does not protect small differences such as C′.
- AgMg and CuPd: no usable independent PBE value found. One paper's PBE AgMg values (308.6/88.0/57.9) were rejected as implausible (bulk modulus about 161 GPa against about 63 in MP and the models).


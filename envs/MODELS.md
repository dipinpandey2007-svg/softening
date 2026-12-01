# Candidate models (checked 14 Nov 2026 from PyPI, GitHub, Hugging Face)

| Role | Model | Package (version) | Weights licence |
| --- | --- | --- | --- |
| 2023 baseline | MACE-MP-0 (a/b/b3 variants exist) | mace-torch 0.3.17 | MIT |
| OMat24 | MACE-OMAT-0 (medium or small) | mace-torch 0.3.17 | ASL (Academic Software License; check terms before use) |
| Newest | UMA-S (uma-s-1p2p1 listed on HF; 1p1 is the one in the paper) | fairchem-core 2.25.0 (MIT code) | FAIR Chemistry licence + use policy, gated on Hugging Face (needs account and agreement) |
| Alternative baseline | CHGNet | chgnet 0.4.2 | Modified BSD |

Notes
- Both MACE models share one environment; UMA needs its own (fairchem vs MACE conflict).
- UMA has task heads; bulk crystals should use `omat` (PBE/PBE+U, VASP 54 like OMat24). Confirm at stage 3.
- Downloaded (1 Dec 2026): MACE-MP-0 medium only (`20231203mace128L1_epoch199model`).
- **Decided 1 Dec 2026 (stage 2): MACE-MP-0, MACE-OMAT-0, UMA-S.** Use checkpoint `uma-s-1p2p1` (Hugging Face says uma-s-1 "has a known extensivity bug").
- Checked 1 Dec 2026: the MACE-OMAT-0 licence (ASL) is "for academic non-commercial use only"; needs mace-torch ≥ 0.3.10. UMA access form asks for legal name, date of birth and organisation.
- UMA access on Hugging Face granted 1 Dec 2026. Weights not downloaded yet; needs its own fairchem environment.
- 1 Dec 2026: MACE-OMAT-0 medium was downloaded for use under the ASL (non-commercial academic use). Source: github.com/ACEsuit/mace-mp, release mace_omat_0, `mace-omat-0-medium.model` (79,463,999 bytes), loaded with `mace_mp(model="medium-omat-0")`.
- 1 Dec 2026: UMA environment installed outside OneDrive (`C:\Users\Dipin\envs\softening-uma`, Python 3.13, CPU-only torch); import works and lists `uma-s-1p2p1`. Pins in `requirements-uma.txt`. Weights not downloaded yet.
- 1 Dec 2026 (extra model, for outreach to ICAMS): GRACE environment at `C:\Users\Dipin\envs\softening-grace` (Python 3.13, tensorpotential 0.6.2.2, TensorFlow 2.21 CPU; pins in `requirements-grace.txt`). Model `GRACE-2L-OMAT-medium-base-fp64` (trained on OMat24; 189 MB archive from AMS-ICAMS-RUB/grace-foundation-models on Hugging Face, fetched with `grace_models download`; Academic Software License, the same terms as MACE-OMAT-0). Not part of the three-model write-up.
- 1 Dec 2026: `uma-s-1p2p1.pt` (2,333,393,615 bytes, facebook/UMA on Hugging Face, FAIR Chemistry licence) was approved for download. It sits in the default Hugging Face cache and is loaded by path, without the per-element reference energies (a constant per atom: no effect on stress or lattice constant). Run in float64, unmerged and uncompiled ("batch" mode), task `omat`.

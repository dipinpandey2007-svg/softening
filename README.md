# Do universal ML potentials still soften?

**Question:** do the newest universal machine-learning interatomic potentials still under-predict the curvature of the energy surface ("softening")?

**Method:** compute elastic constants and bulk modulus for ~40 metals and intermetallics with three models from different generations; compare to reference values. Softening shows as a parity-plot slope below one.

**Angle (from the stage 2 literature check, `report/literature.md`):** a 2026 preprint found the newest models no longer soften on *average* shear modulus. This project splits the stiffness into the separate cubic constants (C11, C12, C44), where softening may survive, and compares three model generations (MACE-MP-0, MACE-OMAT-0, UMA-S) against PBE and experimental references.

Status: stages 1–6 done, except that some reference values are still missing (`data/REFERENCES.md`). First result for MACE-MP-0 against PBE (35 materials, preliminary): parity slopes C11 0.77, C12 1.09, C44 0.58, bulk modulus 0.95. MACE-OMAT-0: C11 1.05, C12 1.06, C44 1.03, bulk modulus 1.06, with some large single-material misses. UMA-S: C11 1.12, C12 1.07, C44 1.04, bulk modulus 1.09; smaller typical error than MACE-OMAT-0, larger average error because of a few big misses. All preliminary: no experimental comparison yet. Stage 6 analysis (`report/analysis.md`): the newer models remove the average softening, but all three under-predict the small C′ of B2 compounds, and all three make cubic AuZn unstable. Next: write-up.

## Running

```
python src/check_elastic.py   # tests the stress-strain fit
python src/run_elastic.py      # MACE-MP-0 on all materials -> results/mace_mp0.csv
python src/run_elastic.py --model medium-omat-0   # MACE-OMAT-0 (ASL: academic non-commercial)
python src/run_elastic.py --model uma-s-1p2p1     # UMA-S; use the UMA environment
python src/compare_pbe.py      # parity tables and figure (default: MACE-MP-0)
python src/compare_pbe.py results/uma_s.csv
python src/analyse.py         # stage 6: bootstrap, families, reference choices, experiment
```

The fit in `src/elastic.py` is mine (written with step-by-step help); the rest of the code was written by Claude.

## Layout

- `src/` code (including `elastic.py`, the strain fit, written by me)
- `data/` reference values and structures
- `envs/` pinned requirements, one file per model (fairchem and MACE conflict)
- `results/figures/` plots
- `report/` 2-page write-up
- `LOG.md` lives one level up, in the parent folder

## Environments

Virtual environments live outside OneDrive (e.g. `C:\Users\Dipin\envs\softening-mace`), recreated from `envs/requirements-*.txt` with Python 3.13.

## Models (checked 14 Nov 2026)

See `envs/MODELS.md`.

# Do universal ML potentials still soften?

**Question:** do the newest universal machine-learning interatomic potentials still under-predict the curvature of the energy surface ("softening")?

**Method:** compute elastic constants and bulk modulus for ~40 metals and intermetallics with three models from different generations; compare to reference values. Softening shows as a parity-plot slope below one.

**Angle (from the stage 2 literature check, `report/literature.md`):** a 2026 preprint found the newest models no longer soften on *average* shear modulus. This project splits the stiffness into the separate cubic constants (C11, C12, C44), where softening may survive, and compares three model generations (MACE-MP-0, MACE-OMAT-0, UMA-S) against PBE and experimental references.

Status: stage 1 done (setup and a copper check, `src/cu_smoke.py`); stage 2 done (literature, 40 cubic materials in `data/materials.csv`); stage 3 in progress (reference data: `data/REFERENCES.md`, `data/reference_exp.csv`, `src/fetch_mp_elastic.py`, which needs an MP API key in `.env`). Results, figures and write-up come later.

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

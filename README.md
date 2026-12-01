# Do universal ML potentials still soften?

**Question:** do the newest universal machine-learning interatomic potentials still under-predict the curvature of the energy surface ("softening")?

**Method:** compute elastic constants and bulk modulus for ~40 metals and intermetallics with three models from different generations; compare to reference values. Softening shows as a parity-plot slope below one.

Status: stage 1 done (setup and a copper check, `src/cu_smoke.py`). Results, figures and write-up come later.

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

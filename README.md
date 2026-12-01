# Do newer universal ML potentials still soften?

Elastic constants of cubic metals and intermetallics from three universal machine-learning interatomic potentials, compared with DFT (PBE).

**Write-up (about 2 pages):** [report/writeup.md](report/writeup.md)

## Question

"Softening" means a model under-predicts how sharply the energy rises when atoms are moved. A [2026 preprint](https://arxiv.org/abs/2610.30641) found that several newer models no longer soften on the *averaged* shear modulus. Does that still hold for the separate cubic constants C11, C12 and C44, and for C′ = (C11 − C12)/2?

## Method

- **Models:** MACE-MP-0 medium (2023), MACE-OMAT-0 medium and UMA-S 1.2.1 (`omat` task).
- **Materials:** 40 cubic metals and intermetallics ([data/materials.csv](data/materials.csv)); 35 have an accepted PBE reference.
- **Calculation:** per model, relax the lattice constant; strain the cell by ±0.5% and ±1%; relax the atoms; take the slope of stress against strain.
- **Score:** slope of model against PBE for a line through the origin. Below 1 means too soft overall.

## Results

| Slope against PBE, 35 materials | MACE-MP-0 | MACE-OMAT-0 | UMA-S |
| --- | --- | --- | --- |
| C11 | 0.77 | 1.05 | 1.12 |
| C12 | 1.09 | 1.06 | 1.07 |
| C44 | **0.58** | 1.03 | 1.04 |
| C′ | **0.40** | 1.03 | 1.19 |
| Bulk modulus | 0.95 | 1.06 | 1.09 |
| Median absolute error, GPa (C11, C12, C44) | 18.3 | 9.2 | 7.3 |
| Mean absolute error, GPa (C11, C12, C44) | 34.7 | 16.1 | 18.3 |

- **MACE-MP-0 softens in C11, C44 and C′.** Its bulk modulus slope (0.95) hides most of this.
- **The two newer models do not soften on average**; they lean slightly stiff. Large single-material misses remain (for example Fe, Ta or V, depending on the model).
- **A weak spot remains:** in four B2 compounds with small C′ (CuZn, AuZn, AgMg, CuPd), all three models are below the Materials Project value.
- **All three make cubic AuZn unstable (negative C′).** Two PBE calculations and experimental constants quoted in one of them (temperature not checked) give a small positive C′. The evidence is weaker for CuZn; AgMg and CuPd rest on Materials Project alone.
- **This is a comparison with PBE, not with real materials.** Low-temperature experimental values cover only seven fcc metals, where PBE itself is low.

![C44 and C′ against PBE for the three models](results/figures/three_models_vs_pbe.png)

Parity plots of C11, C12 and C44: [MACE-MP-0](results/figures/parity_mace_mp0_vs_pbe.png), [MACE-OMAT-0](results/figures/parity_mace_omat0_vs_pbe.png), [UMA-S](results/figures/parity_uma_s_vs_pbe.png). Uncertainty ranges and robustness checks: [report/analysis.md](report/analysis.md).

## How to run

The commands are for Windows PowerShell with Python 3.13, run from the repository root. The two model families need **separate environments** because their packages conflict. Everything runs on CPU. Setup from the pinned files has not been re-tested on a clean machine.

### Analysis only (no model downloads)

The model results are committed, so the comparison and figures can be rebuilt with the MACE environment:

```powershell
py -3.13 -m venv $HOME\envs\softening-mace
```

```powershell
& $HOME\envs\softening-mace\Scripts\python.exe -m pip install -r envs\requirements-mace.txt
```

```powershell
& $HOME\envs\softening-mace\Scripts\Activate.ps1
```

```powershell
python src\compare_pbe.py results\mace_mp0.csv
```

```powershell
python src\compare_pbe.py results\mace_omat0.csv
```

```powershell
python src\compare_pbe.py results\uma_s.csv
```

```powershell
python src\analyse.py
```

### Recompute the elastic constants

These overwrite the committed result files. The two MACE models download their weights on first use; using MACE-OMAT-0 accepts its licence.

```powershell
python src\check_elastic.py
```

```powershell
python src\run_elastic.py --model medium
```

```powershell
python src\run_elastic.py --model medium-omat-0
```

```powershell
python src\energy_check.py medium medium-omat-0
```

For UMA-S, first get access to [facebook/UMA](https://huggingface.co/facebook/UMA) on Hugging Face and log in. The script does not download the weights itself.

```powershell
py -3.13 -m venv $HOME\envs\softening-uma
```

```powershell
& $HOME\envs\softening-uma\Scripts\python.exe -m pip install -r envs\requirements-uma.txt
```

```powershell
& $HOME\envs\softening-uma\Scripts\hf.exe download facebook/UMA checkpoints/uma-s-1p2p1.pt
```

```powershell
& $HOME\envs\softening-uma\Scripts\python.exe src\run_elastic.py --model uma-s-1p2p1
```

```powershell
& $HOME\envs\softening-uma\Scripts\python.exe src\energy_check.py uma-s-1p2p1
```

### Reference data

The chosen PBE table, [data/reference_pbe.csv](data/reference_pbe.csv), is committed. Rebuilding it also needs a Materials Project API key in a gitignored `.env` file (`MP_API_KEY=...`) for `src/fetch_mp_elastic.py`, and the 2015 dataset file `ec.json`, downloaded by hand into `data/raw/dejong2015/`, for `src/build_pbe_reference.py`. Sources and selection rules: [data/REFERENCES.md](data/REFERENCES.md).

## Limitations

- Overlap between these materials and the models' training data is not checked. MACE-MP-0 was trained on Materials Project's own PBE data, which also supplies most references.
- Most intermetallic references rest on Materials Project alone. Five materials have no accepted PBE value; ten of the other 35 are flagged. Missing values and doubts are listed in [data/REFERENCES.md](data/REFERENCES.md).
- OMat24's PBE settings differ somewhat from Materials Project's.
- The causes of the differences between models, and of the Fe, Cr and Fe3Al outliers, are not established.
- Experimental comparison covers only seven fcc metals.
- Cubic crystals only, one checkpoint per model, zero temperature, no control of magnetic state.

## Layout

| Path | Contents |
| --- | --- |
| `src/` | code; `elastic.py` holds the strain fit |
| `data/` | material list and reference values |
| `envs/` | pinned requirements and model notes ([envs/MODELS.md](envs/MODELS.md)) |
| `results/` | elastic constants, raw stresses, comparison tables; figures in `results/figures/` |
| `report/` | write-up ([writeup.md](report/writeup.md), [PDF](report/writeup.pdf), rebuilt with `src/render_writeup.py`), analysis with critique, literature check |

## Who did what

This project was done with heavy help from Claude, an AI assistant. In `src/elastic.py`, I supplied the idea that the stiffness is the slope and wrote the two lines of `fit_stiffness` with step-by-step help. Claude wrote the rest of the code, ran the calculations, did the literature search and analysis, and drafted this README and the write-up. I made the main choices, several of them on Claude's suggestion.

## Licences and credits

- **This repository:** no licence has been chosen for the code or text. No model weights are included.
- **MACE-MP-0 weights:** MIT.
- **MACE-OMAT-0 weights:** Academic Software License (ASL), for academic non-commercial use only. The results here that come from it were produced for non-commercial academic work.
- **UMA-S weights:** FAIR Chemistry licence and acceptable-use policy; gated on Hugging Face.
- **Reference values:** from the Materials Project, de Jong et al. (2015, *Sci. Data* 2, 150009) and the papers listed in [data/REFERENCES.md](data/REFERENCES.md). Check each source's terms before redistributing its values.

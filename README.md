# FootyAttributeScout

Find footballers with similar statistical profiles and inspect the actions that put them close together or far apart. The Python console ranks players using 23 per-90 attributes across five European leagues. You can restrict a search to one position, compare two players or change how much each group of attributes matters.

**Phase 1 result** — Balanced Euclidean remains the default. Balanced cosine led the development benchmark on median rank, but both models found just one of nine nominated similar players in the held-out top ten. Use the rankings to identify players for further review.

[Run the console](#run-the-console) · [See an example](#finding-midfielders-like-rodri) · [Read the evidence](#what-the-evaluation-showed) · [Explore the methodology](docs/methodology.md)

## Run the console

The local Phase 1 environment uses Python 3.11.9. From the repository root in PowerShell, run the following if you already have the environment and dataset.

```powershell
.\.venv\Scripts\python.exe main.py
```

<details>
<summary>Set up a fresh checkout</summary>

Supply a compatible, appropriately licensed CSV at `data/raw/players_data.csv`. The raw file is excluded from Git. See the [input requirements](docs/methodology.md#input-and-eligibility) for the exact columns. You can run the automated tests without the raw data.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

</details>

| Menu | Try it |
|---|---|
| **1** Find similar players | Enter `Rodri`, accept five results and type `y` for midfielders only. |
| **2** Compare two players | Enter `Mohamed Salah` and `Bukayo Saka` to inspect the largest differences. |
| **3** View a profile | Check per-90 values, z-scores and feature multipliers for one player. |
| **4** Change settings | Select Euclidean, cosine or Manhattan, choose a weighting profile and set minimum playing time in reported 90s for Phase 1 or exact minutes for a selected season. |
| **5** Evaluate | Choose `dev` to compare your settings with uniform Euclidean. |
| **6** Explore the dataset | View eligible player counts by competition and primary position. |
| **7** Change season | Choose `2024/25`, then press Enter for 270 minutes or enter `900`. Choose `P` to restore Phase 1 defaults. |
| **0** Exit | End the session and discard custom settings. |

To replay the [guided demo inputs](docs/demo-inputs.txt) with the Phase 1 dataset, run the following in PowerShell.

```powershell
Get-Content docs/demo-inputs.txt | .\.venv\Scripts\python.exe main.py
```

## Finding midfielders like Rodri

With balanced Euclidean distance and the primary-position filter enabled, the engine returned these five midfielders. A smaller distance means a closer match under the chosen settings.

| Rank | Player | Club | Distance |
|---:|---|---|---:|
| 1 | Nicolás González | Manchester City | 1.305 |
| 2 | Laurent Abergel | Lorient | 1.334 |
| 3 | Charles Vanhoutte | Nice | 1.495 |
| 4 | Antonio Blanco | Alavés | 1.508 |
| 5 | Pathé Ciss | Rayo Vallecano | 1.532 |

The engine standardises per-90 statistics across all eligible players, then weights five groups of actions. Each group contributes its mean squared standardised gap to the default squared distance. The engine removes the query player, applies any position restriction and ranks every eligible candidate.

**Why compare individual attributes?** Salah and Saka averaged almost identical attacking-box touches per 90, yet Saka ranked 185th for Salah across all positions. Successful dribbles alone explained 44.8% of their squared Euclidean distance. Their playing samples were only 7.0 and 3.8 full-match equivalents. The [worked comparison](docs/methodology.md#why-saka-ranked-185th-for-salah) explains how the distance metric affects that result.

## What the evaluation showed

The [validation CSV](data/validation/player_pairs.csv) contains 60 directed pairs reviewed for footballing similarity. The engine uses no pair labels when calculating distances. We compared six configurations on 42 development pairs, then evaluated two finalists on 18 reserved pairs. No player ID appeared in both sets of labels. All searches ranked 1,043 alternatives without a position filter.

| Split | Balanced model | Hits in five | Hits in ten | Median similar rank ↓ | Mean reciprocal rank ↑ |
|---|---|---:|---:|---:|---:|
| Development | Euclidean | 3/21 | 5/21 | 86 | 0.1131 |
| Development | Cosine | 5/21 | 7/21 | 44 | 0.1362 |
| Held out | Euclidean | 1/9 | 1/9 | 58 | 0.0488 |
| Held out | Cosine | 1/9 | 1/9 | 94 | 0.0459 |

On the held-out split, both models placed Dean Huijsen third for Pau Cubarsí. That was their only top-ten hit. Euclidean ranked seven of the nine similar targets closer than cosine did. Neither model returned a labelled dissimilar target in the first ten.

Each positive query has just one nominated target. Other returned players remain unjudged, so the hit rate cannot tell us what proportion of a shortlist is useful. With nine positives, a single extra hit changes the rate by 11.1 percentage points.

| Research record | What it covers |
|---|---|
| [Exploratory notebook](notebooks/similarity_experiments.ipynb) | Feature correlations, PCA, weighting and the original eight examples |
| [Methodology and error analysis](docs/methodology.md) | Input schema, distance formulas, sensitivity checks and limitations |
| [Six-model development benchmark](docs/phase1-benchmark.md) | All 42 pairs, stability, position breakdowns and the cosine shortlist decision |
| [Held-out evaluation](docs/phase1-held-out.md) | All 18 reserved pairs and the decision to keep balanced Euclidean |
| [Implementation guide](docs/implementation.md) | Function-by-function walkthrough of the console and engine |

### Reproduce the checks

With the virtual environment activated, run the [automated tests](tests/) and the [development benchmark](benchmarks/phase1.py) from the repository root.

```bash
python -m unittest discover -v
python -m benchmarks.phase1
```

The tests use synthetic statistics. The benchmark requires the local CSV. The [methodology](docs/methodology.md#reproducing-the-comparison) describes how to inspect the archived test result without confusing the console reference model with the two finalists.

## Multi-season research

Explore the [nine-season notebook](notebooks/multiseason_data_analysis.ipynb) and [data setup guide](docs/multiseason.md). The research loader uses exact minutes and keeps 2025/26 separate as a partial season. The console starts with the Phase 1 snapshot. Option 7 loads `data/raw/players_2017_2025.csv` on demand. Each search uses one season at a time.

## Roadmap

### Phase 1 — Player similarity and methodological validation (completed)

- [x] Preprocessing and player identifiers
- [x] Per-90 feature engineering
- [x] Standardisation and baseline nearest-neighbour search
- [x] Euclidean and cosine distance support
- [x] Position filtering and player comparison explanations
- [x] Experimental notebook covering feature space and similarity evaluation
- [x] Run and document experiment results and select a justified baseline
- [x] Improve position-restricted retrieval and handle edge cases
- [x] Add reproducible checks and tests

### Phase 2 — Advanced player profiling (in progress)

- [ ] Position-specific feature sets and more flexible role definitions
- [ ] Investigate feature selection, skew-aware transformations and league-aware scaling
- [ ] Configurable, role-specific feature weighting
- [ ] Unsupervised role discovery using clustering algorithms such as K-Means
- [ ] Validate findings with larger samples and more independently assessed player pairs

### Phase 3 — Scouting applications (proposed)

- [ ] Player shortlist generation with configurable scouting criteria
- [ ] Player comparison visualisations and role-based profiles
- [ ] Interactive scouting dashboard
- [ ] Investigate multi-season data and contextual factors where reliable data is available

## Limitations

- The current dataset covers no more than roughly eight matches per player, so per-90 rates can be noisy.
- Statistical similarity is not the same as tactical equivalence, player quality or recruitment suitability.
- Broad primary-position categories do not fully capture hybrid roles.
- Team style, opponent quality, league context, off-ball movement and physical attributes may not be represented in the data.
- Correlated features can give certain football actions disproportionate influence.
- The current approach lacks objective ground-truth similarity labels; evaluation relies on multiple imperfect checks.
- Goalkeepers are excluded, and results should not be used as standalone recruitment recommendations.

## Tech stack

Python, pandas, NumPy, scikit-learn, Matplotlib, Jupyter Notebook, Git and GitHub.

## Author

Aryan Ghildiyal — B.Tech Computer Science and Engineering, Manipal Institute of Technology, Bengaluru.

Built as an ongoing personal project combining football, data science and machine learning.

## Data and code licensing

Source-data rights are separate from the project code. Do not redistribute the football dataset unless its applicable terms permit it. A code license has not yet been selected.

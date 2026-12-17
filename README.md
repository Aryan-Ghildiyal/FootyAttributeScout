# FootyAttributeScout

A Python-based football analytics project that explores how statistical player profiles can support player similarity searches and data-driven scouting.

**Status:** Active development — Phase 1: player similarity and experimental evaluation.

## Overview

When a club needs to replace a player, goals and assists alone rarely tell the whole story. FootyAttributeScout aims to identify players with similar statistical characteristics across attacking, creative, progressive and defensive actions.

Given a reference player, the engine retrieves nearby players in a standardised numerical feature space. The project is an exploratory scouting aid, not a definitive measure of player quality or tactical suitability.

## Current capabilities

- Load and preprocess a merged FBref-style football statistics CSV.
- Construct player identifiers and extract primary playing positions (FW, MF, DF).
- Exclude goalkeepers and players with fewer than three 90-minute equivalents of playing time.
- Convert counting statistics to 23 per-90 metrics.
- Standardise features using scikit-learn's StandardScaler.
- Retrieve statistically similar players using nearest-neighbour search.
- Support Euclidean and cosine distance.
- Resolve player names, optionally filter results by primary position, and inspect differences between players' profiles.

The baseline engine is implemented. Experimental evaluation and refinement are ongoing.

## Dataset and feature engineering

The original dataset used during development contained 2,176 player records and 267 columns across five competitions, before preprocessing. The current feature set includes:

| Feature group | Example metrics (per 90 minutes) |
| --- | --- |
| Finishing | Non-penalty expected goals, shots, shots on target, attacking-box touches |
| Creation | Expected assisted goals, shot-creating actions, key passes, passes and crosses into the penalty area |
| Progression | Progressive passes, progressive carries, successful dribbles, progressive passes received |
| Defending | Tackles, interceptions, clearances, blocks, ball recoveries, aerial duels won, defensive-box touches |
| Involvement | Completed passes, carries, touches |

Per-90 rates improve comparability across players with different playing time, while feature standardisation prevents metrics with larger numerical scales from automatically dominating distance calculations.

The raw dataset is not included in this repository. Obtain an appropriately licensed copy of the required input data before running the project. The exact dataset source, season, acquisition date and reuse terms should be documented before distributing any data or derived outputs.

## Methodology

```mermaid
flowchart LR
    A[Raw player statistics] --> B[Filter and preprocess]
    B --> C[Per-90 feature table]
    C --> D[Standardise features]
    D --> E[Nearest-neighbour search]
    E --> F[Optional position filter]
    F --> G[Ranked similar players]
```

The engine explores two distance metrics:

- **Euclidean distance:** measures geometric separation between standardised player profiles.
- **Cosine distance:** measures angular separation between standardised profiles, emphasising their relative patterns rather than vector magnitude.

Nearest-neighbour retrieval is an unsupervised similarity approach. It does not require training labels or predict a player's future performance.

## Repository structure

```text
FootyAttributeScout/
├── players_data.csv                # Local dataset; excluded from Git
│           
├── src/
│   ├── __init__.py
│   ├── config.py                   # Minimum playing time and feature definitions
│   ├── data.py                     # Loading, preprocessing and feature engineering
│   └── similarity.py               # Player similarity and retrieval
│
├── similarity_experiments.ipynb    # Similarity experiments notebook 
├── test_data.py
├── test_similarity.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

The notebook `similarity_experiments.ipynb` contains the experimental analysis. Its exact location may vary with the local project layout.

## Getting started

Clone the repository and open its root folder in VS Code.

```powershell
git clone https://github.com/Aryan-Ghildiyal/FootyAttributeScout.git
cd FootyAttributeScout
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux, use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

Place a compatible CSV at `data/players_data.csv`. Its original columns must match the mappings in `src/config.py` and the requirements of `src/data.py`. Install the VS Code Python and Jupyter extensions if you want to work with the notebook, and select the project's virtual environment as the interpreter and notebook kernel.

### Example: search for similar players

From the repository root, start Python in the source directory:

```powershell
cd src
..\.venv\Scripts\python.exe
```

Then run:

```python
from data import load_raw, build_feature_table
from similarity import PlayerSimilarityEngine

raw = load_raw("../data/players_data.csv")
features = build_feature_table(raw)
engine = PlayerSimilarityEngine(features, metric="euclidean")

player_id = engine.resolve_player("Rodri")
print(engine.find_similar(player_id, n=5, same_position=True))
```

The example uses an existing player name and assumes the compatible dataset includes that player. Change the reference player or set `metric="cosine"` to explore other results.

## Research and experiments

The similarity experiments notebook is designed to evaluate the baseline engine before introducing additional scouting modules. It includes:

- Euclidean versus cosine comparison using top-k neighbour overlap and differences in involvement.
- Position-filtered versus unrestricted retrieval.
- Principal Component Analysis (PCA) to visualise the feature space.
- Feature correlation analysis and investigation of redundant or potentially useful attributes.
- Experiments with feature weighting, balanced feature groups and scouting profiles.
- Exploratory evaluation using top-k same-position share, neighbour stability under added noise, and manually selected player pairs.

For the current notebook's direct module imports, run it with the working directory set to `src/` (or configure its Python import path to include `src/`). The notebook searches common relative paths for the input CSV; from `src/`, set the dataset path to `../data/players_data.csv` if necessary.

These are experimental methods, not evidence of validated scouting accuracy. Comparative results and conclusions will be added once experiments have been run, reviewed and reproduced.

## Roadmap

### Phase 1 — Player similarity and methodological validation (in progress)

- [x] Preprocessing and player identifiers
- [x] Per-90 feature engineering
- [x] Standardisation and baseline nearest-neighbour search
- [x] Euclidean and cosine distance support
- [x] Position filtering and player comparison explanations
- [x] Experimental notebook covering feature space and similarity evaluation
- [ ] Run and document experiment results and select a justified baseline
- [ ] Improve position-restricted retrieval and handle edge cases
- [ ] Add reproducible checks and tests

### Phase 2 — Advanced player profiling (proposed)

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

# Multi-season data guide

Start with [the analysis notebook](../notebooks/multiseason_data_analysis.ipynb). Use the project virtual environment and run all cells from the repository root or the notebooks folder. The saved outputs include two charts and a 2024/25 search. The console starts on the original Phase 1 snapshot. Choose option 7 to load the season list.

## Files and provenance

- Historical input at `data/raw/players_2017_2025.csv`. Download [emrey3lmaz’s Kaggle dataset](https://www.kaggle.com/datasets/emrey3lmaz/top-5-league-football-player-stats-2017-2025) and rename the extracted `Top5_League_Players_2017to2024_dataset.csv`. Version 1 contains 2017/18 through 2024/25. The uploader describes FBref via soccerdata and lists CC0. Verify source rights before redistributing data.
- Partial input at `data/raw/players_data.csv`. The project identifies it as 2025/26. The source CSV has no season column. Replace the season mapping if changing this input.
- Derived local output at `data/processed/player_seasons.csv`. Both inputs and the generated CSV are ignored by Git. This format works with the current environment without an extra Parquet dependency.

Rebuild the derived file from the repository root with the environment activated. This overwrites only the generated CSV.

```powershell
python -m src.ingestion
```

## Use from Python

```python
from src.ingestion import load_spells, prepare_spells, season_features
from src.similarity import PlayerSimilarityEngine

raw = load_spells()
clean, excluded = prepare_spells(raw, min_minutes=900)
print(excluded.reason.value_counts())
table = season_features(clean, "2024/25")
engine = PlayerSimilarityEngine(table)
print(engine.find_similar("Mohamed Salah", n=5, same_position=True))
```

The 900-minute screen is one experiment. At this threshold 1,450 club spells qualify in 2024/25 and none in the partial season. Start with 270 for comparisons across all seasons.

## Data contract

[The loader](../src/ingestion.py) reads only the shared identifying fields, playing time and the 23 original counting totals. All additional source columns remain available in the raw files. It normalises leagues and seasons, including code 2021 for 2020/21. Each observation identifies one club spell by season, league, club and player name. Transfers remain separate. Sum raw counts and minutes before calculating any future combined rates.

The audit returns every rejected row with its first exclusion reason. Conflicting keys are excluded in full. The 512 records for Emanuele Torrasi at Milan in 2017/18 all report six minutes. At 270 minutes the exclusion totals are 512 conflicting records, 1 invalid time, 1 invalid position, 1,786 goalkeepers and 5,610 short spells. That leaves 17,195 of 25,105 source rows.

The export includes both `reported_90s` and exact `90s` (minutes divided by 90), the source totals, derived rates and a partial-season flag. Using `prepare_spells(raw, reported=True)` restores the rounded Phase 1 threshold and denominator for comparisons. It admits 46 more records. Keep that distinction explicit when comparing experiments.

The provisional `person_key` combines name and birth year. Of 1,035 current spells, 900 have a candidate historical match. The historical population contains 23 names associated with multiple birth years and 374 possible multi-club player seasons. Confirm identities before linking careers. The exported `player_id` is unique within a season on this snapshot, so use `observation_id` for the full panel.

## Research boundary

Use `season_features` to select a single season before fitting the scaler. Pooling seasons would mix different reference populations and allow a player's other seasons into the recommendations. The [2024/25 development benchmark](benchmark-2024-25.md) reconciles historical clubs and reports the missing targets. Preserve the original [Phase 1 test results](phase1-held-out.md).

## Choosing a minimum for 2024/25

See the [playing-time notebook](../notebooks/playing_time_analysis.ipynb) for the analysis. Run `python -m benchmarks.playing_time` with the project environment active to regenerate summary, control and rank CSVs in `outputs/playing_time/`. The notebook uses these local results if present. Set `RECOMPUTE = True` when changing inputs.

With balanced Euclidean, the 270-minute pool retained 2,040 spells and all 40 aligned pairs. The 900-minute pool retained 1,450 spells and 36 pairs, adding one top-ten match. At 1,800 minutes only 761 spells remained. Top-five stability grew from 37.55% to 46.15% across those endpoints, but the increase disappeared when every draw contained 761 spells. Keep 270 as the inclusive historical default and offer 900 as an optional full-season filter. Option 7 previews eligible counts before you choose. Option 4 lets you change the cutoff again.

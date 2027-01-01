# FootyAttributeScout implementation guide

## A five-minute demonstration

Run `python main.py` with the project environment active. Start with option 6 to show the sample size. Choose 1, type Rodri, press Enter for five results and type y to restrict the pool. The first result on the current snapshot is Nicolás González. A smaller distance indicates a closer statistical profile within this model.

Choose 2 and compare Erling Haaland with Robert Lewandowski. Lewandowski ranks second out of 1,043 other players. Look at the feature rows with the largest contributions to see what separates them. Select 3 to inspect one player in detail. Select 4 to try another model, then repeat the search. Compare rankings between models because their distance scales differ.

Option 5 evaluates the active configuration against uniform Euclidean on the same eligible players. Select dev for demonstrations. The Phase 1 test split has already been evaluated. Use new reserved labels for future model selection. Option 0 exits and discards settings.

## What changed

| Change | Where to review | Effect |
| --- | --- | --- |
| 1 | [config.py](../src/config.py) | Five named groups cover all 23 features |
| 2 | [weighting.py](../src/weighting.py) | Uniform, balanced and custom scaling |
| 3 | [similarity.py](../src/similarity.py) | Balanced Euclidean by default, cosine and Manhattan available |
| 4 | ranked_distances | Search every eligible player after filtering |
| 5 | explain_pair and explain_groups | Trace distance back to raw stats and group contributions |
| 6 | [data.py](../src/data.py) | Validate records and retain secondary positions |
| 7 | [evaluation.py](../src/evaluation.py) | Reusable measures and repeated noise tests |
| 8 | [player_pairs.csv](../data/validation/player_pairs.csv) | 60 reviewed pairs across five categories |

## From a CSV row to a recommendation

### src/config.py

The paths are anchored to the directory containing the project. ROOT finds the repository, RAW_PATH locates the private CSV and PAIRS_PATH locates labels. MIN_90S is 3, equivalent to 270 minutes. COUNTING_FEATURES maps the original column names to the 23 per-90 names. GROUPS assigns each to finishing, creation, progression, defending or volume.

### src/data.py

| Function | What it does and why |
| --- | --- |
| load_raw | Reads the default CSV or a supplied path. Keeps preprocessing separate so experiments can inspect raw values. |
| add_player_id | Combines name and club. The same name at two clubs can be resolved separately. A duplicate combination raises an error. |
| add_primary_position | Validates position codes, keeps the original Pos and extracts the first two positions. MF,FW is treated as MF for strict matching. |
| feature_columns | Returns the ordered names of numerical features. This prevents metadata such as age from entering the distance calculation. |
| _validate_numbers | Rejects nonnumeric, missing, infinite or negative values in the specified columns. |
| build_feature_table | Checks the schema, identity fields, positions and playing time. Excludes goalkeepers, zero minutes and players below the threshold. Checks eligible ages and counts, divides counts by 90s, verifies the rates and indexes the result by player ID. |

For example, 12 shots across four full games gives 3 shots per 90. The current input contains three missing ages outside the eligible population. They do not affect the default search. Lowering the threshold may expose incomplete rows that require review.

### src/weighting.py

**feature_weights** validates complete, unique group membership and produces a labelled multiplier for each column. Uniform uses 1 everywhere. Balanced gives each group a weight budget of 1. The [methodology](methodology.md) explains how each distance uses it. Custom accepts a dictionary such as `{"creation": 2, "defending": 0.5}`. Missing groups default to 1. Values must be finite and nonnegative, and at least one must be positive.

For Euclidean and cosine, given n features with importance W, each multiplier is sqrt(W / n). With four finishing features, the balanced multiplier is 0.5. A two-standard-deviation gap in shots then contributes (2 × 0.5)² = 1 to squared Euclidean distance. Doubling W doubles this contribution. Equal budgets allow actual differences between two players to determine how much each group contributes.

The notebook's historical attacking and defensive experiments use direct multipliers. To reproduce their group multipliers with the custom interface, square each historical group weight. The balanced case is identical in both conventions.

### src/similarity.py

| Function | What it does and why |
| --- | --- |
| distances | Uses SciPy to calculate exact Euclidean, Manhattan or cosine distances from one or more queries to candidates. Both the console and evaluation use this operation. |
| PlayerSimilarityEngine.__init__ | Stores the per-90 table, fits StandardScaler across all eligible players, keeps z-scores in X, then applies multipliers in weighted. A z-score measures the gap from the population mean in standard deviations. |
| resolve_player | Accepts a full ID, exact case-insensitive name or unique partial name. Ambiguous requests raise an error listing possible IDs. |
| ranked_distances | Removes the query and optionally filters by primary position before computing every remaining distance. Stable sorting preserves input order in ties. |
| find_similar | Returns up to n eligible players with club, position, age, playing time and distance. Rounding happens after ranking. An undersized pool returns all available candidates. |
| explain_pair | Returns the two per-90 values, absolute z-score gap, group, contribution and percentage for each feature. The default shows five smallest and five largest contributions. Pass top=None for every row. |
| explain_groups | Sums the full explanation by group and sorts largest first. |

The original engine queried a limited pool and filtered afterwards. On the original uniform model, five players received incomplete lists. The new method returned five for every player in this dataset. The scaler remains global when filtering, so eligible players retain the same distances.

For Manhattan, the group multiplier per feature is W / n. Each contribution is the absolute weighted gap. The sum equals the distance. Option 2 also shows playing time and the rank among peers when both players have the same primary position.

For Euclidean, each contribution is the squared difference of the weighted coordinates. Add them and take the square root to reconstruct the displayed distance. For cosine, first normalise both weighted vectors to length one. Each contribution is half the squared gap between the normalised coordinates. Their sum equals cosine distance directly. A zero vector has no direction. Search assigns it a neutral cosine distance of 1, and comparison suggests Euclidean. Identical profiles have zero total separation and zero shares. A disabled feature contributes zero even when its raw values differ.

## Evaluating the results

### data/validation/player_pairs.csv

Add one directed comparison per row. Copy exact IDs from the profile screen when names are ambiguous. Quote any CSV field containing a comma.

| Column | Meaning |
| --- | --- |
| player_a | Query player |
| player_b | Player whose rank you want to measure |
| label | similar or different |
| split | dev for model development or test for the archived Phase 1 comparison |
| notes | Football reasoning, optional |

Phase 1 uses 42 development and 18 held-out pairs. The first two rows use Haaland as the query, with Lewandowski labelled similar and Rice labelled different. Preserve this snapshot when preparing a new evaluation. Choose labels before viewing results, keep reverse pairs in the same split and avoid duplicates. Try difficult comparisons within a position. The rank of B for A can differ from the rank of A for B because their other neighbours differ.

### src/evaluation.py

| Function | Interpretation |
| --- | --- |
| neighbour_indices | Searches all other players in batches of 256 queries, excludes self, caps k at the available population and returns row indices. |
| overlap_at_k | Fraction of shared neighbours per query, ignoring order. Three shared names in two lists of five give 0.6. |
| same_pos_share | Fraction sharing the query's primary position. Measured on unrestricted searches because filtering would force agreement. |
| volume_gap | Average absolute gap in involvement, using the mean z-score of touches, carries and completed passes. Lower means closer involvement. |
| stability_at_k | Adds Gaussian noise with standard deviation 0.3 to z-scores before weighting. Averages overlap with the original lists across seeds 0 through 9. This tests sensitivity to simulated noise. |
| read_pairs | Checks CSV headings, labels and split names, then selects dev or test. |
| rank_pairs | Finds B's one-based rank among all alternatives for A. Unavailable, ambiguous or identical players get a visible issue and no score. |
| hit_rate | Fraction of valid similar pairs whose target appears in the first k results. |
| mean_reciprocal_rank | Averages 1/rank for valid similar pairs. Ranks 1 and 4 give (1 + 0.25)/2 = 0.625. |
| evaluate | Combines all diagnostics, median ranks by label and optional overlap against a reference with the same player order. Returns scores and the individual pair rows. |

Lower ranks are better for similar pairs, higher for different pairs. Missing metrics appear as a dash. The [held-out report](phase1-held-out.md) shows how one high-ranked pair can dominate MRR in a small sample.

### Selecting a season in main.py

1. Choose 7, type `2024/25` and press Enter at the minutes prompt. One club spell represents one player at one club during that season.
2. Choose 6 to see the pool, then 2 to compare Mohamed Salah with Bukayo Saka. All distances and z-scores use the eligible players from that season.
3. Choose 4, accept both model defaults and enter `900`. Compare the same players again. The pool and its averages change, so ranks and distances can change too.
4. Choose 5 and accept `dev`. In `src/ingestion.py`, `resolve_spell` matches each label by name and birth year, preferring the original club and rejecting ties. `reconcile` maps both sides of each pair, reports unavailable players and keeps pairs with two eligible matches. Both historical benchmarks use these same functions. Review roles before interpreting old seasons with current labels.
5. Choose 7 then P to restore the original Phase 1 settings. The partial 2025/26 season in the list uses exact minutes, while Phase 1 uses rounded reported 90s.

### main.py

| Function | Role |
| --- | --- |
| show | Formats tables and handles empty results. |
| pick_player | Accepts partial names, offers a numbered shortlist for ambiguous matches and allows Enter to cancel. |
| search | Collects a query, result count and position preference, then displays ranked recommendations. |
| compare | Shows the directed rank, distance, group totals and all feature contributions. |
| inspect_player | Displays context, per-90 numbers, z-scores and active multipliers. |
| season_pool | Cleans one season, previews eligible counts and builds features if at least two spells meet the chosen cutoff. |
| change_season | Accepts a number or season label, preserves the metric and weights when switching seasons, or restores Phase 1 with P. Enter cancels. |
| configure | Rebuilds the table and engine with the chosen metric, profile, custom importance and minimum playing time. Invalid settings leave the old model active. |
| benchmark | Reads the chosen label split and compares the current engine with uniform Euclidean on the same population. |
| main | Starts the default engine, loads season data on the first use of option 7 and routes menu actions until exit. Option 6 groups eligible records by league and position. |

### Notebook, tests and repository files

The [notebook](../notebooks/similarity_experiments.ipynb) now locates the repository from either working directory, imports shared groups and metrics, and explicitly requests uniform weights for historical baselines. Its original eight research pairs are defined in the notebook. The [benchmark](../benchmarks/phase1.py) reads the development rows from the CSV instead. PCA, feature pruning and experimental extensions remain research tools.

The old print-only scripts are replaced by assertions. Run `python -m unittest discover -v` from the root. [tests/__init__.py](../tests/__init__.py) supplies sample(), a six-row synthetic fixture. [test_data.py](../tests/test_data.py) checks rates, eligibility, duplicate IDs and invalid input. [test_weighting.py](../tests/test_weighting.py) checks group budgets, column order and rejected settings. [test_similarity.py](../tests/test_similarity.py) checks names, small candidate pools, the old filtering failure and all three distance formulas. [test_evaluation.py](../tests/test_evaluation.py) checks known metric values, unavailable players and empty splits.

[README.md](../README.md) records the results and current layout. The Git ignore rules keep the raw CSV private and allow the validation template to be tracked. No dependency changes are needed.

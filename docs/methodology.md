# How FootyAttributeScout measures similarity

[Project overview](../README.md) · [Implementation guide](implementation.md) · [Development benchmark](phase1-benchmark.md) · [Held-out report](phase1-held-out.md)

The Phase 1 question was whether a short list of statistical neighbours would include a player nominated for a similar football role. We used labelled comparisons to choose between distance measures. The numerical player profiles themselves come entirely from the local statistics.

## Input and eligibility

The local merged FBref-style file has 2,176 rows and 267 columns across the Bundesliga, Premier League, La Liga, Ligue 1 and Serie A. The precise source, season, download date and reuse terms have yet to be verified. The file is excluded from Git. Reproducing the exact ranks requires the same snapshot and row order.

Place a compatible CSV at `data/raw/players_data.csv`. The loader expects `Player`, `Squad`, `Comp`, `Pos`, `Age` and `90s` plus the following totals. Names and suffixes match [config.py](../src/config.py). Supply counts or cumulative expected values so that dividing by playing time produces rates.

| Group | Columns | Examples of what the group captures |
|---|---|---|
| Finishing (4) | `npxG`, `Sh`, `SoT`, `Att Pen` | Shot volume, quality of chances and touches in the attacking box |
| Creation (5) | `xAG`, `SCA`, `KP`, `PPA`, `CrsPA` | Chances created and deliveries into the box |
| Progression (4) | `PrgP`, `PrgC`, `Succ`, `PrgR` | Advancing the ball and receiving progressive passes |
| Defending (7) | `Tkl`, `Int_stats_misc`, `Clr`, `Blocks_stats_defense`, `Recov`, `Won`, `Def Pen` | Tackles, recoveries, aerial wins and defensive-box touches |
| Volume (3) | `Cmp`, `Carries`, `Touches` | Involvement on the ball |

[Preprocessing](../src/data.py) uses the player and club together as the ID. Duplicate IDs fail validation. The first position code is primary, so `MF,FW` qualifies for a midfielder search. The default excludes primary goalkeepers and players below 3.0 recorded 90s. The 1,044 eligible rows comprise 452 defenders, 353 midfielders and 239 forwards. Missing ages or invalid numerical counts on eligible rows require correction.

## From rates to ranks

For each feature, divide the total by the recorded number of 90s. For example, 12 shots in four full-match equivalents give 3 shots per 90. Fit `StandardScaler` to the eligible population and convert each rate to a z-score. A one-unit gap then corresponds to one population standard deviation for a nonconstant feature. Changing the eligibility threshold refits the scaler. A position filter only restricts candidates.

Let $g$ denote a group of $n_g$ features, $W_g$ its importance and $\Delta z_j$ the difference between two players on feature $j$. Balanced weighting sets every $W_g$ to 1. Custom weights change those values. Uniform weighting uses unscaled z-scores, equivalent to setting $W_g=n_g$.

### Euclidean

$$
d_E(A,B)=\sqrt{\sum_g \frac{W_g}{n_g}\sum_{j\in g}(\Delta z_j)^2}
$$

The [weighting module](../src/weighting.py) multiplies each coordinate by $\sqrt{W_g/n_g}$ before distance calculation. Squaring this multiplier gives the coefficient in the formula. Seven defending features therefore share the same total coefficient as three volume features under balanced weighting. Actual contributions depend on the observed gaps.

### Manhattan

$$
d_M(A,B)=\sum_g \frac{W_g}{n_g}\sum_{j\in g}|\Delta z_j|
$$

Absolute gaps add directly, so the multiplier is $W_g/n_g$. A gap twice as large contributes twice as much, compared with four times as much to squared Euclidean distance.

### Cosine

For weighted profiles $x$ and $y$ using the Euclidean multipliers, cosine distance is

$$
d_C(A,B)=1-\frac{x\cdot y}{\lVert x\rVert_2\lVert y\rVert_2}
$$

Cosine compares patterns of above- and below-average involvement. Scaling a whole nonzero weighted vector by a positive constant leaves its direction unchanged. A zero vector has no direction. Search assigns it distance 1 and the explanation screen directs the user to Euclidean.

[Search](../src/similarity.py) removes the query, optionally limits candidates by primary position and orders exact distances from smallest to largest. Ties keep input order. Compare ranks across models because the distance scales differ. A pair has the same distance in either direction, but its rank can change with the query.

## Why Saka ranked 185th for Salah

Choose menu option 2 with Mohamed Salah first and Bukayo Saka second. The player order matters. Both were listed as forwards, and their attacking-box touches were nearly identical at 4.714 and 4.737 per 90.

| Snapshot measure | Salah | Saka |
|---|---:|---:|
| Minutes | 629 | 346 |
| Recorded 90s | 7.0 | 3.8 |
| Successful take-ons / attempts | 1 / 8 | 9 / 22 |
| Successful dribbles per 90 | 0.143 | 2.368 |
| Shot-creating actions per 90 | 2.429 | 4.737 |
| Blocks per 90 | 0.429 | 1.579 |

The dribbling gap was 3.164 standard deviations. As one of four progression features, it contributed approximately $(3.164/2)^2=2.50$ of the total 5.59 squared Euclidean distance. Shot-creating actions and blocks contributed another 10.7% and 10.1% respectively.

| Balanced distance | Rank among 1,043 alternatives | Rank among 238 forwards | Dribbling share of separation |
|---|---:|---:|---:|
| Euclidean | 185 | 86 | 44.8% |
| Manhattan | 102 | 61 | 21.1% |
| Cosine | 70 | 54 | 42.8% |

The share refers to squared Euclidean distance, Manhattan distance or cosine distance respectively. Cosine contributions use half the squared gap between corresponding unit-vector coordinates. The percentage describes a single pair. A ranking also depends on all other candidates.

In the exploratory ablation, zeroing only successful dribbles while leaving the other multipliers unchanged moved Saka to 49th. Removing the whole progression group moved him to 80th. Neither result justifies deleting a useful winger attribute based on one pair. The short samples leave uncertainty about how representative the measured take-ons are.

## How the evidence developed

1. **Exploration.** The [notebook](../notebooks/similarity_experiments.ipynb) used eight illustrative pairs and one noise seed. Eleven principal components retained 90% of variance but only 66% of original top-five neighbours. Removing two highly correlated features retained 83% of neighbours and worsened the median similar rank from 26.5 to 36.5 under uniform Euclidean. We kept all 23 features. Balanced Euclidean reached a median of 17 on the four similar examples.
2. **Development.** The [six-model comparison](phase1-benchmark.md) used 21 similar pairs and 21 different pairs. Both cosine variants found seven similar targets in ten. Balanced cosine had the lower median rank and advanced to the final comparison with the existing default.
3. **Held-out evaluation.** The [reserved comparisons](phase1-held-out.md) included nine similar and nine different pairs. Both finalists found only Huijsen for Cubarsí in ten. Balanced Euclidean ranked seven of nine positives closer, so we kept the existing default. Only these two finalists were tested.

## Reproducing the comparison

Use the same snapshot, [pair file](../data/validation/player_pairs.csv), minimum of three 90s, global scaling and unrestricted retrieval. From the project root with the environment activated, run `python -m benchmarks.phase1` to compare all six configurations on development data.

For Phase 1 results, start a fresh session or choose 7 then P. The console’s option 5 always uses **uniform Euclidean** as its reference. For the two balanced finalists, compare the **current** column across two separate runs. Option 4 selects metric 1 for Euclidean or 2 for cosine, profile 1 for balanced and threshold 3. Selecting `test` in option 5 replays the archived evaluation. Count similar rows ranked 10 or better for Hit@10, which the console does not display directly.

| Measure | Interpretation |
|---|---|
| Hit@K | Fraction of similar targets ranked at most K. Every other returned player is unjudged for that query unless separately labelled. |
| MRR | Mean of 1/rank over valid similar pairs. Results near the top receive the most credit. |
| Median rank | Lower is better for similar targets and higher for different targets. Report the two labels separately. |
| Same position at five | Mean share of unrestricted neighbours matching the query’s primary position. |
| Stability at five | Mean neighbour overlap after adding Gaussian noise with standard deviation 0.3 to z-scores before weighting, averaged over seeds 0 to 9. |
| Volume gap | Mean absolute difference in the average z-score of touches, carries and passes completed. |
| Reference overlap | Mean fraction of shared top-five names with uniform Euclidean, ignoring order. |

Only pair-based scores change when selecting a different label split for the same model. The 36 test player IDs are distinct from the development IDs, but they remain part of the search population and contribute to global scaling. Future model selection needs new independent judgements. The Phase 1 test results are now known.

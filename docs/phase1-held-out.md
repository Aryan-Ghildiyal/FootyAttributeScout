# Phase 1 held-out evaluation

**Decision for 27 December 2026** — Retain balanced Euclidean as the default. Balanced cosine did not reproduce its development advantage on shortlists. Keep it available for exploration. Neither model reliably recovered the particular players nominated by the reviewer.

## Protocol

The [development benchmark](phase1-benchmark.md) selected balanced cosine for comparison with the existing balanced Euclidean default. Both used the same 23 globally standardised features and group budgets. The minimum playing time was three 90s. Each query ranked all 1,043 other eligible players without a position filter.

The 18 directed test pairs contained 36 distinct player IDs, none shared with development labels. All resolved. Nine were similar (three per primary position), four were different within a position and five were different across positions. Labels were held out from model selection. These players still contributed to the shared population used for scaling and retrieval. This tests new judgements on a known roster, not future seasons.

## Results

| Measure | Euclidean dev | Cosine dev | Euclidean test | Cosine test |
|---|---:|---:|---:|---:|
| Similar hits in five | 3/21 | 5/21 | 1/9 | 1/9 |
| Similar hits in ten | 5/21 | 7/21 | 1/9 | 1/9 |
| Mean reciprocal rank | 0.11313 | 0.13621 | 0.04875 | 0.04588 |
| Similar median rank, lower is better | 86 | 44 | 58 | 94 |
| Different median rank, higher is better | 700 | 691 | 493 | 533 |
| Different within position, median | 655 | 501 | 408.5 | 377.5 |
| Different across positions, median | 819.5 | 769.5 | 767 | 680 |

Both models found Huijsen third for Cubarsí. No other positive target ranked above 35th. That one pair supplied about 76% of Euclidean and 81% of cosine reciprocal-rank totals. Each hit moves the test rate by 11.1 percentage points. The other recommendations are unlabelled, so a miss says only that the nominated player was absent.

Euclidean ranked seven similar targets closer, cosine one, with one tie. A better median can coexist with weaker shortlist performance because moving a target from 94 to 52 still leaves it outside the first ten. The two splits contain different players, so changes between splits cannot establish overfitting by themselves.

Neither model returned a labelled different target in the first ten. Goretzka for De Jong came closest at 20 and 18. Cosine's higher overall median for different pairs reverses in both subgroups. The pooled median depends on the ordering of all nine values. Euclidean placed six of nine different targets farther away.

## Individual ranks

| Query | Target | Label | Balanced Euclidean | Balanced cosine |
|---|---|---|---:|---:|
| Pau Cubarsí (Barcelona) | Dean Huijsen (Real Madrid) | similar | 3 | 3 |
| Lucas Digne (Aston Villa) | Angeliño (Roma) | similar | 35 | 54 |
| Jonathan Tah (Bayern Munich) | Matthijs de Ligt (Manchester Utd) | similar | 180 | 192 |
| Alexis Mac Allister (Liverpool) | Youri Tielemans (Aston Villa) | similar | 52 | 94 |
| Joelinton (Newcastle Utd) | Andre-Frank Zambo Anguissa (Napoli) | similar | 312 | 319 |
| Morgan Gibbs-White (Nott'ham Forest) | Mikkel Damsgaard (Brentford) | similar | 465 | 461 |
| Karim Adeyemi (Dortmund) | Anthony Elanga (Newcastle Utd) | similar | 176 | 192 |
| Marcus Thuram (Inter) | Hugo Ekitike (Liverpool) | similar | 58 | 68 |
| Mason Greenwood (Marseille) | Ritsu Doan (Eint Frankfurt) | similar | 42 | 50 |
| Sven Botman (Newcastle Utd) | Daniel Muñoz (Crystal Palace) | different | 493 | 533 |
| Arda Güler (Real Madrid) | Marten de Roon (Atalanta) | different | 353 | 381 |
| Frenkie de Jong (Barcelona) | Leon Goretzka (Bayern Munich) | different | 20 | 18 |
| Mohammed Kudus (Tottenham) | Rasmus Højlund (Napoli) | different | 464 | 374 |
| Christian Pulisic (Milan) | Joachim Andersen (Fulham) | different | 767 | 680 |
| Ryan Gravenberch (Liverpool) | Moise Kean (Fiorentina) | different | 1015 | 932 |
| Marc Guéhi (Crystal Palace) | Dominik Szoboszlai (Liverpool) | different | 415 | 454 |
| Bernardo Silva (Manchester City) | Willi Orban (RB Leipzig) | different | 923 | 811 |
| Marcus Rashford (Barcelona) | Boubacar Kamara (Aston Villa) | different | 714 | 650 |

## Reading the misses

The following observations come from the unchanged Euclidean feature explanations. Percentages describe shares of squared distance for that pair. They do not measure how many ranking positions a feature caused.

- **Gibbs-White and Damsgaard** were labelled as creative passers. Blocks per 90 were 0.98 and 3.48, accounting for 30.6% of the gap. Progressive passes were 7.87 and 4.13, with 8.36 and 3.04 progressive passes received. Both defensive activity and progression differed over samples of 6.1 and 4.6 full matches.
- **Joelinton and Anguissa** differed in carries (20.68 versus 38.89 per 90), interceptions (1.59 versus 0.37) and touches (39.77 versus 62.96). Together they account for 43.3% of the gap. Their shared physical role does not establish equal involvement.
- **De Jong and Goretzka** were labelled different for deep carrying versus late box runs. The current features measure aggregate actions and box touches but do not directly measure the timing of those runs. The low ranks warrant a role-specific review.

## Next steps

Archive these ranks as the Phase 1 result. Use development pairs for further experiments. Compare role-specific features and opportunity-adjusted rates against the same default, and check stability on longer samples. Collect a fresh independent set of judgements before the next final evaluation. Reusing these labels to select changes would make them development evidence.

# 2024/25 development benchmark

**Keep balanced Euclidean as the reference for the next experiment.** It led on mean reciprocal rank (MRR) and tied uniform Euclidean for top-five hits. Uniform Manhattan found one additional target in ten. With only 20 similar targets, that one example changes the hit rate by five percentage points. No configuration led across all measures.

## Cohort and matching

The [benchmark](../benchmarks/season_2024_25.py) uses the [historical loader](multiseason.md) and the original development judgements. It fits the scaler separately to each season and searches every other eligible outfield club spell, without filtering by position. The 2024/25 search uses 270 exact minutes and 23 per-90 features. It has 2,040 observations and 2,039 alternatives per query.

- Of 42 development pairs, 40 resolved in both seasons. There are 20 similar and 20 different pairs. We excluded Rodri → Nico Williams because the Manchester City midfielder played 73 minutes, and Watkins → Gyökeres because the target was absent. No test labels were scored.
- Source identities come from the original roster, including Anthony Gordon at 269 minutes (3.0 rounded 90s). We matched name and birth year and preferred the original club when present. For example, Paris and Genoa each list a Vitinha born in 2000. We retained the Paris midfielder. Ten players matched at different clubs. Ambiguous matches without a unique club match are excluded.
- The football judgements were made for the partial-season project. Roles can change. For example, Tchouaméni is listed primarily as a defender in 2024/25. Position summaries use the historical primary codes, even if the original pair notes differ. Multiple club spells may represent the same person.

## Shortlist results

Each hit is one nominated similar player retrieved. Ranks start at one. Lower similar ranks and higher different ranks are desirable. No configuration retrieved a nominated different player in ten.

| Model | Hits at 5 | Hits at 10 | MRR | Similar median | Different median |
|---|---:|---:|---:|---:|---:|
| EU · Uniform Euclidean | 2/20 | 5/20 | .06301 | 89.5 | 1,404 |
| EB · Balanced Euclidean | 2/20 | 5/20 | .06527 | 96 | 1,382.5 |
| CU · Uniform cosine | 1/20 | 4/20 | .05474 | 54.5 | 1,244 |
| CB · Balanced cosine | 1/20 | 5/20 | .04859 | 64.5 | 1,236.5 |
| MU · Uniform Manhattan | 1/20 | 6/20 | .05078 | 95 | 1,482.5 |
| MB · Balanced Manhattan | 1/20 | 5/20 | .04829 | 79.5 | 1,493.5 |

The two balanced Euclidean top-five hits were Haaland → Lewandowski and Salah → Saka, both third. Those two targets supplied about 51% of its reciprocal-rank sum. Uniform Manhattan retained all five of its top-ten hits and added Kimmich → Çalhanoğlu at eighth. Uniform cosine had the lowest median similar rank but only four top-ten hits.

## Statistical diagnostics

These measures cover all 2,040 queries. Stability averages top-five overlap under Gaussian noise of standard deviation 0.3 before weighting, seeds 0–9. The volume gap measures differences in average standardised involvement. Overlap compares each model with uniform Euclidean.

| Model | Same position at 5 | Stability at 5 | Volume gap | Overlap at 5 |
|---|---:|---:|---:|---:|
| EU | 81.39% | 38.91% | .276 | 100% |
| EB | 81.44% | 37.55% | .227 | 79.52% |
| CU | 81.15% | 39.29% | .329 | 59.55% |
| CB | 81.46% | 37.79% | .303 | 55.98% |
| MU | 81.63% | 32.53% | .233 | 67.41% |
| MB | 81.39% | 30.30% | .175 | 55.79% |

## Did more data resolve the defender problem?

Median similar rank by query position, with the same unrestricted search for each query.

| Model | Defenders (7) | Midfielders (7) | Forwards (6) |
|---|---:|---:|---:|
| EU | 228 | 82 | 7 |
| EB | 131 | 104 | 7 |
| CU | 116 | 59 | 10.5 |
| CB | 86 | 103 | 10 |
| MU | 136 | 89 | 8.5 |
| MB | 150 | 121 | 7.5 |

No defender target reached ten. The closest was Grimaldo for Dimarco at 16 with uniform cosine. Dumfries for Hakimi ranked between 813 and 1,021. Investigate centre-backs and wide defenders separately before assigning position-specific weights.

## Comparison on the same 40 pairs

The [Phase 1 report](phase1-benchmark.md) used 42 pairs. Here the partial 2025/26 figures were recomputed on the 40 matched pairs with the original rounded 90s policy and 1,043 alternatives. The larger pool makes fixed shortlists more selective. Dividing the median rank by the number of alternatives puts both ranks on a common scale.

| Balanced Euclidean | Partial 2025/26 | Full 2024/25 |
|---|---:|---:|
| Hits at five | 3/20 | 2/20 |
| Hits at ten | 5/20 | 5/20 |
| MRR | .11462 | .06527 |
| Similar median rank | 93 | 96 |
| Median rank as share of pool | 8.92% | 4.71% |
| Same position at five | 75.34% | 81.44% |
| Stability at five | 45.94% | 37.55% |

Fourteen of 20 similar targets improved relative to pool size. Salah → Saka moved from 185 to 3, and Guirassy → Schick from 160 to 7. Caicedo → Adams moved from 1 to 104 and Wood → Sørloth from 75 to 922. Season, club context, candidate density and rate calculation all vary. This comparison cannot isolate the effect of minutes alone.

## Next experiment

Test 270, 450, 900, 1,350 and 1,800 minutes on 2024/25 using exact minutes throughout. The eligible pools contain 2,040, 1,827, 1,450, 1,069 and 761 spells respectively. Among the 40 aligned pairs, the counts retaining both players are 40, 40, 36, 31 and 23. Only 13 similar pairs survive the strictest cutoff. Report both available-pair results and a fixed common cohort, with pool-adjusted ranks. Start with 270 versus 450 because coverage is unchanged. Keep the application default fixed during this research.

## Reproduce

Run `python -m benchmarks.season_2024_25` from the repository root with the project environment active and both raw CSVs in place. The script writes four local CSVs under `outputs/season_2024_25/` with identity links, individual ranks for both seasons, historical metrics and matched Phase 1 metrics. All generated files are ignored by Git. No processed export is required.

## Historical ranks

| Query | Target | Label | EU | EB | CU | CB | MU | MB |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Erling Haaland (Manchester City) | Robert Lewandowski (Barcelona) | similar | 3 | 3 | 7 | 9 | 7 | 7 |
| Erling Haaland (Manchester City) | Declan Rice (Arsenal) | different | 892 | 968 | 1083 | 1154 | 1062 | 1167 |
| Virgil van Dijk (Liverpool) | Gabriel Magalhães (Arsenal) | similar | 118 | 95 | 116 | 82 | 101 | 72 |
| Achraf Hakimi (Paris S-G) | Denzel Dumfries (Inter) | similar | 870 | 918 | 967 | 1021 | 843 | 813 |
| Pedri (Barcelona) | Vitinha (Paris S-G) | similar | 7 | 8 | 12 | 11 | 7 | 9 |
| Casemiro (Manchester Utd) | João Palhinha (Bayern Munich) | similar | 237 | 198 | 185 | 124 | 249 | 195 |
| Mohamed Salah (Liverpool) | Bukayo Saka (Arsenal) | similar | 7 | 3 | 11 | 10 | 10 | 8 |
| Serhou Guirassy (Dortmund) | Patrik Schick (Leverkusen) | similar | 4 | 7 | 3 | 4 | 5 | 5 |
| William Saliba (Arsenal) | Nuno Mendes (Paris S-G) | different | 1330 | 1222 | 954 | 777 | 1350 | 1222 |
| Bruno Fernandes (Manchester Utd) | João Palhinha (Bayern Munich) | different | 1118 | 925 | 991 | 776 | 1027 | 793 |
| Harry Kane (Bayern Munich) | Jules Koundé (Barcelona) | different | 1147 | 1401 | 1216 | 1310 | 1119 | 1338 |
| Federico Dimarco (Inter) | Álex Grimaldo (Leverkusen) | similar | 21 | 39 | 16 | 18 | 39 | 79 |
| Alessandro Bastoni (Inter) | Nico Schlotterbeck (Dortmund) | similar | 228 | 131 | 47 | 40 | 134 | 80 |
| Ibrahima Konaté (Liverpool) | Dayot Upamecano (Bayern Munich) | similar | 884 | 993 | 294 | 217 | 607 | 709 |
| Pedro Porro (Tottenham) | Kieran Trippier (Newcastle Utd) | similar | 253 | 265 | 160 | 116 | 190 | 211 |
| James Tarkowski (Everton) | Nikola Milenković (Nott'ham Forest) | similar | 97 | 97 | 112 | 86 | 136 | 150 |
| Moisés Caicedo (Chelsea) | Tyler Adams (Bournemouth) | similar | 82 | 104 | 59 | 106 | 89 | 121 |
| Joshua Kimmich (Bayern Munich) | Hakan Çalhanoğlu (Inter) | similar | 12 | 12 | 7 | 9 | 8 | 12 |
| Federico Valverde (Real Madrid) | Nicolò Barella (Inter) | similar | 324 | 220 | 115 | 103 | 280 | 172 |
| Florian Wirtz (Leverkusen) | Dani Olmo (Barcelona) | similar | 26 | 28 | 33 | 31 | 36 | 34 |
| Martín Zubimendi (Real Sociedad) | Stanislav Lobotka (Napoli) | similar | 208 | 183 | 328 | 214 | 184 | 173 |
| Lamine Yamal (Barcelona) | Michael Olise (Bayern Munich) | similar | 7 | 7 | 10 | 10 | 6 | 6 |
| Vinicius Júnior (Real Madrid) | Bradley Barcola (Paris S-G) | similar | 42 | 43 | 50 | 47 | 40 | 37 |
| Chris Wood (Nott'ham Forest) | Alexander Sørloth (Atlético Madrid) | similar | 777 | 922 | 194 | 216 | 357 | 431 |
| Francesco Acerbi (Inter) | David Raum (RB Leipzig) | different | 1305 | 1244 | 1186 | 1103 | 1248 | 1183 |
| Gleison Bremer (Juventus) | Raoul Bellanova (Atalanta) | different | 1341 | 1267 | 1450 | 1318 | 1311 | 1269 |
| Lewis Dunk (Brighton) | Destiny Udogie (Tottenham) | different | 709 | 573 | 682 | 601 | 797 | 679 |
| Eberechi Eze (Crystal Palace) | Aurélien Tchouaméni (Real Madrid) | different | 1726 | 1819 | 1689 | 1633 | 1832 | 1922 |
| Kevin De Bruyne (Manchester City) | Idrissa Gana Gueye (Everton) | different | 1553 | 1471 | 1526 | 1597 | 1648 | 1639 |
| Scott McTominay (Napoli) | Adam Wharton (Crystal Palace) | different | 1467 | 1421 | 1110 | 1174 | 1684 | 1642 |
| Jack Grealish (Manchester City) | Jean-Philippe Mateta (Crystal Palace) | different | 1085 | 1235 | 945 | 1003 | 1275 | 1568 |
| Kaoru Mitoma (Brighton) | Benjamin Šeško (RB Leipzig) | different | 544 | 481 | 523 | 479 | 630 | 573 |
| Gonçalo Ramos (Paris S-G) | Noni Madueke (Chelsea) | different | 264 | 272 | 269 | 282 | 334 | 346 |
| Rúben Dias (Manchester City) | Kylian Mbappé (Real Madrid) | different | 2030 | 2030 | 1272 | 1248 | 2036 | 2036 |
| Micky van de Ven (Tottenham) | Phil Foden (Manchester City) | different | 1637 | 1483 | 1464 | 1316 | 1747 | 1617 |
| Lautaro Martínez (Inter) | Granit Xhaka (Leverkusen) | different | 1955 | 1999 | 1440 | 1548 | 1719 | 1939 |
| Sandro Tonali (Newcastle Utd) | Anthony Gordon (Newcastle Utd) | different | 1489 | 1551 | 1284 | 1422 | 1615 | 1630 |
| Luka Modrić (Real Madrid) | Dan Burn (Newcastle Utd) | different | 1641 | 1364 | 1464 | 1225 | 1692 | 1419 |
| Raphinha (Barcelona) | Cristian Romero (Tottenham) | different | 1703 | 1741 | 1336 | 1248 | 1924 | 1953 |
| Marc Cucurella (Chelsea) | Julián Álvarez (Atlético Madrid) | different | 1725 | 1691 | 1962 | 1959 | 1825 | 1778 |

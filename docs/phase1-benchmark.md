# FootyAttributeScout • Phase 1 benchmark

27 December 2026 | Development split

**Development decision** ? Balanced cosine advanced to the [held-out comparison](phase1-held-out.md) against balanced Euclidean. The final decision retained balanced Euclidean. Both cosine variants retrieved exactly the same targets at five and ten. Balanced cosine has the better median rank, while uniform cosine is more stable.

## Method

All six configurations used 1,044 eligible outfield players, at least three 90s, 23 globally standardised per-90 features and unrestricted retrieval. Each query ranks 1,043 alternatives. All 42 development labels resolved. There are 21 similar pairs (seven per position) and 21 different pairs (11 within position and 10 across positions). The 18 test labels were excluded from scoring. Players from those rows can still occur in the common search population.

I prioritised finding the nominated similar player in a shortlist of five or ten. For ties I looked at typical rank and reciprocal rank. This is an exploratory selection rule. Other returned players are unlabelled, so these hit rates cannot tell us what fraction of all recommendations are good.

## Shortlist quality

U means uniform and B means balanced. The first letter identifies Euclidean, cosine or Manhattan. The ranks below are medians. Lower is better for similar pairs and higher for different pairs. MRR averages 1/rank over similar pairs.

| Model | Hits at 5 | Hits at 10 | MRR | Similar | Different | Different within position | Different across positions |
|---|---:|---:|---:|---:|---:|---:|---:|
| EU | 4 | 6 | .11916 | 108 | 712 | 661 | 770.5 |
| EB | 3 | 5 | .11313 | 86 | 700 | 655 | 819.5 |
| CU | 5 | 7 | .13535 | 65 | 687 | 530 | 768 |
| CB | 5 | 7 | .13621 | 44 | 691 | 501 | 769.5 |
| MU | 3 | 5 | .11246 | 63 | 726 | 630 | 831 |
| MB | 3 | 5 | .10874 | 54 | 739 | 568 | 835.5 |

Each hit column is out of 21. One extra hit shifts the rate by 4.76 percentage points. Balanced cosine ranked eight similar targets higher than uniform cosine, eight lower and five identically. Its MRR lead is below 0.001. Compared with balanced Euclidean, balanced cosine improved 11, worsened seven and tied three. Van Dijk → Gabriel and Watkins → Gyökeres account for both extra top-ten hits. No labelled different pair entered any model’s top ten.

## Behaviour across all players

| Model | Same position at 5 | Stability at 5 | Volume gap | Overlap with EU at 5 |
|---|---:|---:|---:|---:|
| EU | 75.25% | 47.36% | .335 | 100% |
| EB | 75.34% | 45.94% | .276 | 79.96% |
| CU | 74.79% | 49.80% | .406 | 59.67% |
| CB | 74.12% | 48.06% | .373 | 55.96% |
| MU | 75.84% | 40.29% | .285 | 67.74% |
| MB | 76.09% | 37.70% | .209 | 55.84% |

Stability measures the mean fraction of neighbours retained after adding Gaussian noise with standard deviation 0.3 to z-scores before weighting, using seeds 0–9. Volume gap measures the average absolute difference in mean standardised touches, completed passes and carries. Reference overlap measures agreement with uniform Euclidean. Treat position agreement and overlap as diagnostics.

Balanced Manhattan has the smallest involvement gap and highest median rank for different pairs, but retains fewer than two of five neighbours on average under noise. Balanced cosine retains about 2.4. Its larger volume gap and lower median separation for different players within the same position are reasons to keep the Euclidean comparison available.

## Position breakdown and follow-up

Median rank among seven similar pairs per position, with unrestricted retrieval throughout.

| Position | EU | EB | CU | CB | MU | MB |
|---|---:|---:|---:|---:|---:|---:|
| Defenders | 150 | 101 | 115 | 103 | 175 | 213 |
| Midfielders | 120 | 86 | 31 | 36 | 63 | 48 |
| Forwards | 12 | 12 | 9 | 10 | 18 | 17 |

Balanced cosine finds one defender, two midfielders and four forwards in its top ten. No model retrieves a nominated defender at five. These are small groups and the broad position categories contain different numbers of players.

The held-out comparison used the same player population, eligibility rules and shortlist metrics. Repeat the development benchmark on full-season statistics before making broader scouting claims.

Start Phase 2 with Hakimi → Dumfries and Porro → Trippier. Compare their group contributions, playing time and opportunities to cross or carry. Use Van Dijk → Gabriel as a successful defender comparison. Check whether centre-backs and wide defenders need different features.

## Reproduce

From the project root with the environment activated, run `python -m benchmarks.phase1`. It uses the local raw CSV and development split, prints metrics and all pair ranks, and leaves the application settings and labels unchanged.

## All development ranks

| Query | Target | Label | Positions | EU | EB | CU | CB | MU | MB |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Erling Haaland (Manchester City) | Robert Lewandowski (Barcelona) | similar | FW → FW | 2 | 2 | 2 | 2 | 2 | 2 |
| Erling Haaland (Manchester City) | Declan Rice (Arsenal) | different | FW → MF | 726 | 837 | 789 | 819 | 837 | 906 |
| Virgil van Dijk (Liverpool) | Gabriel Magalhães (Arsenal) | similar | DF → DF | 10 | 13 | 8 | 7 | 12 | 18 |
| Achraf Hakimi (Paris S-G) | Denzel Dumfries (Inter) | similar | DF → DF | 412 | 496 | 512 | 541 | 324 | 366 |
| Pedri (Barcelona) | Vitinha (Paris S-G) | similar | MF → MF | 3 | 6 | 3 | 3 | 4 | 7 |
| Casemiro (Manchester Utd) | João Palhinha (Tottenham) | similar | MF → MF | 182 | 123 | 127 | 146 | 63 | 48 |
| Mohamed Salah (Liverpool) | Bukayo Saka (Arsenal) | similar | FW → FW | 196 | 185 | 79 | 70 | 112 | 102 |
| Serhou Guirassy (Dortmund) | Patrik Schick (Leverkusen) | similar | FW → FW | 150 | 160 | 157 | 165 | 112 | 124 |
| William Saliba (Arsenal) | Nuno Mendes (Paris S-G) | different | DF → DF | 590 | 467 | 389 | 315 | 576 | 482 |
| Bruno Fernandes (Manchester Utd) | João Palhinha (Tottenham) | different | MF → MF | 710 | 655 | 793 | 810 | 630 | 568 |
| Harry Kane (Bayern Munich) | Jules Koundé (Barcelona) | different | FW → DF | 682 | 786 | 685 | 669 | 696 | 816 |
| Rodri (Manchester City) | Nico Williams (Athletic Club) | different | MF → FW | 1033 | 1031 | 642 | 628 | 1034 | 1035 |
| Federico Dimarco (Inter) | Álex Grimaldo (Leverkusen) | similar | DF → DF | 76 | 100 | 80 | 103 | 136 | 217 |
| Alessandro Bastoni (Inter) | Nico Schlotterbeck (Dortmund) | similar | DF → DF | 150 | 101 | 115 | 97 | 175 | 119 |
| Ibrahima Konaté (Liverpool) | Dayot Upamecano (Bayern Munich) | similar | DF → DF | 272 | 280 | 196 | 137 | 203 | 213 |
| Pedro Porro (Tottenham) | Kieran Trippier (Newcastle Utd) | similar | DF → DF | 259 | 305 | 91 | 67 | 248 | 280 |
| James Tarkowski (Everton) | Nikola Milenković (Nott'ham Forest) | similar | DF → DF | 108 | 85 | 127 | 105 | 61 | 54 |
| Moisés Caicedo (Chelsea) | Tyler Adams (Bournemouth) | similar | MF → MF | 1 | 1 | 1 | 1 | 1 | 1 |
| Joshua Kimmich (Bayern Munich) | Hakan Çalhanoğlu (Inter) | similar | MF → MF | 28 | 26 | 30 | 36 | 22 | 28 |
| Federico Valverde (Real Madrid) | Nicolò Barella (Inter) | similar | MF → MF | 399 | 332 | 31 | 36 | 429 | 375 |
| Florian Wirtz (Liverpool) | Dani Olmo (Barcelona) | similar | MF → MF | 188 | 183 | 47 | 44 | 79 | 88 |
| Martín Zubimendi (Arsenal) | Stanislav Lobotka (Napoli) | similar | MF → MF | 120 | 86 | 75 | 37 | 133 | 106 |
| Lamine Yamal (Barcelona) | Michael Olise (Bayern Munich) | similar | FW → FW | 6 | 6 | 9 | 10 | 7 | 6 |
| Vinicius Júnior (Real Madrid) | Bradley Barcola (Paris S-G) | similar | FW → FW | 5 | 4 | 4 | 4 | 6 | 5 |
| Ollie Watkins (Aston Villa) | Viktor Gyökeres (Arsenal) | similar | FW → FW | 12 | 12 | 3 | 3 | 18 | 17 |
| Chris Wood (Nott'ham Forest) | Alexander Sørloth (Atlético Madrid) | similar | FW → FW | 92 | 75 | 65 | 68 | 50 | 52 |
| Francesco Acerbi (Inter) | David Raum (RB Leipzig) | different | DF → DF | 712 | 641 | 492 | 448 | 568 | 489 |
| Gleison Bremer (Juventus) | Raoul Bellanova (Atalanta) | different | DF → DF | 661 | 669 | 782 | 816 | 726 | 692 |
| Lewis Dunk (Brighton) | Destiny Udogie (Tottenham) | different | DF → DF | 624 | 613 | 530 | 501 | 580 | 535 |
| Eberechi Eze (Arsenal) | Aurélien Tchouaméni (Real Madrid) | different | MF → MF | 654 | 663 | 693 | 691 | 712 | 739 |
| Kevin De Bruyne (Napoli) | Idrissa Gana Gueye (Everton) | different | MF → MF | 353 | 298 | 495 | 470 | 292 | 245 |
| Scott McTominay (Napoli) | Adam Wharton (Crystal Palace) | different | MF → MF | 766 | 775 | 692 | 702 | 766 | 736 |
| Jack Grealish (Everton) | Jean-Philippe Mateta (Crystal Palace) | different | FW → FW | 837 | 868 | 609 | 582 | 916 | 981 |
| Kaoru Mitoma (Brighton) | Benjamin Šeško (Manchester Utd) | different | FW → FW | 526 | 518 | 292 | 255 | 502 | 526 |
| Gonçalo Ramos (Paris S-G) | Noni Madueke (Arsenal) | different | FW → FW | 822 | 836 | 297 | 324 | 736 | 785 |
| Rúben Dias (Manchester City) | Kylian Mbappé (Real Madrid) | different | DF → FW | 1039 | 1040 | 940 | 901 | 1041 | 1041 |
| Micky van de Ven (Tottenham) | Phil Foden (Manchester City) | different | DF → MF | 592 | 544 | 583 | 533 | 622 | 546 |
| Lautaro Martínez (Inter) | Granit Xhaka (Sunderland) | different | FW → MF | 673 | 688 | 783 | 805 | 775 | 778 |
| Sandro Tonali (Newcastle Utd) | Anthony Gordon (Newcastle Utd) | different | MF → FW | 944 | 956 | 753 | 777 | 968 | 979 |
| Luka Modrić (Milan) | Dan Burn (Newcastle Utd) | different | MF → DF | 723 | 700 | 796 | 762 | 715 | 688 |
| Raphinha (Barcelona) | Cristian Romero (Tottenham) | different | FW → DF | 852 | 849 | 981 | 900 | 864 | 855 |
| Marc Cucurella (Chelsea) | Julián Álvarez (Atlético Madrid) | different | DF → FW | 815 | 802 | 687 | 696 | 825 | 808 |

# V4 B-form read test (ATLAS-only, verified)

Decks: atlas/V4/BTEST/SONOS/{300,77}/BTEST_SONOS_<T>K.in (uploaded copies identical to the repo), run in the V4 SONOS folders,
LOADing the V4 initial/PGM/ERS .str. B form = the three header "material ... semiconductor" lines before every LOAD, then the
three "material ... insulator" lines after it.

Result: B does NOT remove the V4 read shift. BTEST reads = V4 in-run reads (Id within 2.2e-4 at 300 K, identical at 77 K),
not the V3 static reads:

| T | state | VT 1e-9 A BTEST | V4 | V3 static (correct) |
|---|---|---|---|---|
| 300 K | initial | 0.2458 | 0.2458 | 0.2458 |
| 300 K | PGM | 3.4685 | 3.4685 | 3.0681 |
| 300 K | ERS | 1.3165 | 1.3165 | 1.3148 |
| 77 K | initial | 0.6557 | 0.6557 | 0.6557 |
| 77 K | PGM | 2.4588 | 2.4588 | 2.2745 |
| 77 K | ERS | 1.6691 | 1.6691 | 1.6588 |

Max gm and netcharge equal in all three. So in a run whose header has the stack as semiconductors, only the first LOAD + switch
reads correctly (C2); every later LOAD of a charged state gets the shift, with or without switching the stack back.
The verified form is an insulator-header run (V3 SONOS_READ, three LOADs, both temperatures).
Script: cmp_btest.py <upload folder> <results/atlas>.

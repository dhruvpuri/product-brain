# Run dev4

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 1 / 1 | 2670 | 0.007 | 39.5 |
| changed | 1 / 1 | 13622 | 0.02 | 95.3 |
| docs_vs_app | 1 / 1 | 7614 | 0.014 | 67.4 |
| multi_source | 0 / 2 | 3994 | 0.008 | 42.4 |
| try_only | 2 / 2 | 6482 | 0.009 | 64.2 |
| unknown | 1 / 1 | 2456 | 0.007 | 25.0 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 19 | 5609 | 0.010 | 51.4 |
| Q06 | multi_source | no | answered |  | yes | 6 | 2379 | 0.007 | 33.4 |
| Q14 | as_of_r1 | yes | answered |  | no | 8 | 2670 | 0.007 | 39.5 |
| Q19 | changed | yes | answered |  | no | 27 | 13622 | 0.020 | 95.3 |
| Q25 | docs_vs_app | yes | answered |  | no | 23 | 7614 | 0.014 | 67.4 |
| Q28 | try_only | yes | answered |  | no | 14 | 9359 | 0.010 | 88.1 |
| Q30 | try_only | yes | answered |  | no | 12 | 3606 | 0.008 | 40.4 |
| Q40 | unknown | yes | unknown |  | no | 9 | 2456 | 0.007 | 25.0 |

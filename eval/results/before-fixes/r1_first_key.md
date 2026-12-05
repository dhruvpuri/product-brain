# Run r1

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 4 / 7 | 3948 | 0.008 | 30.1 |
| docs_vs_app | 5 / 6 | 6988 | 0.013 | 45.3 |
| multi_source | 4 / 7 | 5167 | 0.01 | 39.1 |
| try_only | 10 / 12 | 6434 | 0.012 | 55.8 |
| unknown | 5 / 6 | 5082 | 0.012 | 35.3 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 18 | 10860 | 0.017 | 64.7 |
| Q02 | multi_source | yes | answered |  | no | 8 | 3847 | 0.006 | 23.7 |
| Q03 | multi_source | yes | answered |  | no | 9 | 2904 | 0.005 | 23.6 |
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 16 | 6571 | 0.010 | 73.3 |
| Q05 | multi_source | no | answered | unknown names are silently ignored | no | 9 | 2714 | 0.007 | 22.8 |
| Q06 | multi_source | yes | answered |  | no | 9 | 2921 | 0.007 | 23.5 |
| Q07 | multi_source | no | needs_human |  | no | 25 | 6352 | 0.014 | 41.9 |
| Q08 | as_of_r1 | no | answered |  | yes | 9 | 5542 | 0.009 | 39.8 |
| Q09 | as_of_r1 | no | answered | label create/delete in archived repo also allowed | no | 9 | 4234 | 0.011 | 32.3 |
| Q10 | as_of_r1 | yes | answered |  | no | 11 | 5495 | 0.011 | 36.6 |
| Q11 | as_of_r1 | no | answered |  | yes | 9 | 4718 | 0.009 | 35.1 |
| Q12 | as_of_r1 | yes | answered |  | no | 4 | 1497 | 0.004 | 14.4 |
| Q13 | as_of_r1 | yes | answered |  | no | 6 | 2348 | 0.005 | 20.6 |
| Q14 | as_of_r1 | yes | answered |  | no | 9 | 3802 | 0.009 | 32.0 |
| Q22 | docs_vs_app | yes | answered |  | no | 11 | 4488 | 0.011 | 30.6 |
| Q23 | docs_vs_app | yes | answered |  | no | 20 | 10842 | 0.017 | 68.1 |
| Q24 | docs_vs_app | yes | answered |  | no | 21 | 10274 | 0.017 | 62.5 |
| Q25 | docs_vs_app | yes | answered |  | no | 14 | 5102 | 0.009 | 35.0 |
| Q26 | docs_vs_app | yes | answered |  | no | 6 | 3481 | 0.008 | 24.6 |
| Q27 | docs_vs_app | no | answered | v28.4.0: 500 | yes | 12 | 7742 | 0.017 | 51.1 |
| Q29 | try_only | no | answered | all issues returned | yes | 12 | 5980 | 0.009 | 36.9 |
| Q30 | try_only | yes | answered |  | no | 14 | 5427 | 0.011 | 35.0 |
| Q31 | try_only | yes | answered |  | no | 16 | 9082 | 0.016 | 53.2 |
| Q32 | try_only | yes | answered |  | no | 14 | 5080 | 0.009 | 32.7 |
| Q33 | try_only | yes | answered |  | no | 7 | 2820 | 0.006 | 22.9 |
| Q34 | try_only | yes | answered |  | no | 8 | 3567 | 0.008 | 24.8 |
| Q35 | try_only | yes | answered |  | no | 15 | 5370 | 0.013 | 36.9 |
| Q36 | try_only | yes | answered |  | no | 9 | 3872 | 0.008 | 28.1 |
| Q37 | try_only | yes | answered |  | no | 16 | 8953 | 0.016 | 52.3 |
| Q38 | unknown | yes | unknown |  | no | 11 | 3354 | 0.009 | 24.7 |
| Q39 | unknown | yes | unknown |  | no | 28 | 9147 | 0.018 | 57.5 |
| Q40 | unknown | yes | unknown |  | no | 18 | 4897 | 0.015 | 39.0 |
| Q41 | unknown | yes | unknown |  | no | 12 | 3588 | 0.010 | 27.2 |
| Q42 | unknown | no | answered |  | no | 22 | 8736 | 0.017 | 52.9 |
| Q43 | unknown | yes | unknown |  | no | 5 | 772 | 0.004 | 10.7 |
| Q44 | try_only | yes | answered |  | no | 22 | 9046 | 0.017 | 194.3 |
| Q45 | try_only | yes | answered |  | no | 16 | 8879 | 0.015 | 94.7 |
| Q46 | try_only | no | answered | the New Label button is not shown | no | 19 | 9136 | 0.017 | 57.3 |

# Run r2-learned

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 2612 | 0.005 | 20.9 |
| changed | 4 / 7 | 9547 | 0.014 | 64.8 |
| docs_vs_app | 6 / 6 | 4875 | 0.01 | 33.7 |
| multi_source | 6 / 7 | 4505 | 0.009 | 30.8 |
| try_only | 11 / 13 | 4142 | 0.008 | 32.4 |
| unknown | 5 / 6 | 4030 | 0.011 | 30.0 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 16 | 7084 | 0.013 | 48.4 |
| Q02 | multi_source | yes | answered |  | no | 9 | 3666 | 0.006 | 26.8 |
| Q03 | multi_source | yes | answered |  | no | 8 | 2508 | 0.005 | 17.8 |
| Q04 | multi_source | yes | answered |  | no | 10 | 3964 | 0.008 | 24.6 |
| Q05 | multi_source | yes | answered |  | no | 9 | 3774 | 0.008 | 26.0 |
| Q06 | multi_source | no | answered | short form expanded (abc -> aabbcc) and lowercased | yes | 14 | 5108 | 0.009 | 35.9 |
| Q07 | multi_source | yes | needs_human |  | no | 23 | 5433 | 0.014 | 36.2 |
| Q08 | as_of_r1 | yes | answered |  | no | 11 | 7431 | 0.011 | 47.0 |
| Q09 | as_of_r1 | yes | answered |  | no | 7 | 2186 | 0.007 | 21.2 |
| Q10 | as_of_r1 | yes | answered |  | no | 5 | 1585 | 0.004 | 15.6 |
| Q11 | as_of_r1 | no | answered | deleted only when repository id equals organization id (otherwise kept) | owner check compares ids of different kinds | yes | 4 | 2413 | 0.005 | 17.9 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 1644 | 0.004 | 15.3 |
| Q13 | as_of_r1 | yes | answered |  | no | 5 | 1869 | 0.005 | 15.3 |
| Q14 | as_of_r1 | yes | answered |  | no | 5 | 1154 | 0.002 | 13.8 |
| Q15 | changed | yes | answered |  | no | 13 | 6466 | 0.011 | 42.1 |
| Q16 | changed | no | answered |  | yes | 15 | 12036 | 0.019 | 69.4 |
| Q17 | changed | no | answered | v28.0.0: org label deleted (when repository id equals organization id) | yes | 11 | 5119 | 0.011 | 35.3 |
| Q18 | changed | no | answered | reading still works in v28.4.0 | no | 13 | 9456 | 0.015 | 53.7 |
| Q19 | changed | yes | answered |  | no | 11 | 8118 | 0.013 | 50.8 |
| Q20 | changed | yes | answered |  | no | 12 | 5178 | 0.007 | 38.3 |
| Q21 | changed | yes | answered |  | no | 28 | 20459 | 0.026 | 164.0 |
| Q22 | docs_vs_app | yes | answered |  | no | 8 | 3276 | 0.005 | 27.4 |
| Q23 | docs_vs_app | yes | answered |  | no | 12 | 4973 | 0.012 | 34.1 |
| Q24 | docs_vs_app | yes | answered |  | no | 13 | 5727 | 0.012 | 35.5 |
| Q25 | docs_vs_app | yes | answered |  | no | 11 | 4048 | 0.009 | 28.6 |
| Q26 | docs_vs_app | yes | answered |  | no | 9 | 4691 | 0.009 | 35.5 |
| Q27 | docs_vs_app | yes | answered |  | no | 10 | 6536 | 0.011 | 40.9 |
| Q28 | try_only | yes | answered |  | no | 9 | 5368 | 0.006 | 38.2 |
| Q29 | try_only | yes | answered |  | no | 8 | 3662 | 0.008 | 25.2 |
| Q30 | try_only | yes | answered |  | no | 8 | 3047 | 0.006 | 21.5 |
| Q31 | try_only | no | answered | 200 with empty list | no | 15 | 7572 | 0.012 | 51.1 |
| Q32 | try_only | yes | answered |  | no | 6 | 2205 | 0.007 | 17.4 |
| Q33 | try_only | yes | answered |  | no | 14 | 7431 | 0.016 | 61.1 |
| Q34 | try_only | yes | answered |  | no | 10 | 3598 | 0.008 | 28.3 |
| Q35 | try_only | yes | answered |  | no | 10 | 2521 | 0.005 | 19.8 |
| Q36 | try_only | yes | answered |  | no | 7 | 2914 | 0.005 | 19.4 |
| Q37 | try_only | yes | answered |  | no | 10 | 4761 | 0.008 | 33.8 |
| Q38 | unknown | yes | unknown |  | no | 8 | 2490 | 0.010 | 19.7 |
| Q39 | unknown | yes | unknown |  | no | 22 | 6833 | 0.015 | 50.0 |
| Q40 | unknown | yes | unknown |  | no | 10 | 2348 | 0.009 | 20.3 |
| Q41 | unknown | yes | unknown |  | no | 18 | 3815 | 0.011 | 27.8 |
| Q42 | unknown | no | answered |  | no | 15 | 7751 | 0.016 | 50.2 |
| Q43 | unknown | yes | unknown |  | no | 6 | 946 | 0.004 | 12.0 |
| Q44 | try_only | yes | answered |  | no | 10 | 2886 | 0.009 | 37.5 |
| Q45 | try_only | yes | answered |  | no | 12 | 4205 | 0.009 | 37.7 |
| Q46 | try_only | no | answered | no Edit or Delete on the labels | the page only lists the labels (read-only) | no | 10 | 3675 | 0.007 | 30.8 |

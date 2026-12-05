# Run r2-learned

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 5 / 7 | 2784 | 0.006 | 30.8 |
| changed | 3 / 7 | 9384 | 0.016 | 75.1 |
| docs_vs_app | 4 / 6 | 4428 | 0.01 | 40.3 |
| multi_source | 6 / 7 | 4069 | 0.009 | 34.8 |
| try_only | 12 / 13 | 4452 | 0.01 | 40.6 |
| unknown | 4 / 6 | 2984 | 0.009 | 24.4 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | no | answered | web list and repository issue API: all labels (AND) | no | 13 | 4710 | 0.009 | 36.6 |
| Q02 | multi_source | yes | answered |  | no | 8 | 3220 | 0.007 | 27.8 |
| Q03 | multi_source | yes | answered |  | no | 14 | 5215 | 0.014 | 39.5 |
| Q04 | multi_source | yes | answered |  | no | 7 | 3331 | 0.007 | 27.3 |
| Q05 | multi_source | yes | answered |  | no | 10 | 3676 | 0.009 | 34.7 |
| Q06 | multi_source | yes | answered |  | no | 12 | 4532 | 0.007 | 43.8 |
| Q07 | multi_source | yes | needs_human |  | no | 11 | 3800 | 0.010 | 34.0 |
| Q08 | as_of_r1 | yes | answered |  | no | 12 | 4318 | 0.009 | 40.9 |
| Q09 | as_of_r1 | no | answered |  | yes | 6 | 2345 | 0.007 | 29.3 |
| Q10 | as_of_r1 | yes | answered |  | no | 13 | 5805 | 0.011 | 60.4 |
| Q11 | as_of_r1 | no | answered | deleted only when repository id equals organization id (otherwise kept) | owner check compares ids of different kinds | yes | 4 | 2022 | 0.004 | 21.4 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 1773 | 0.004 | 19.8 |
| Q13 | as_of_r1 | yes | answered |  | no | 7 | 1932 | 0.003 | 24.2 |
| Q14 | as_of_r1 | yes | answered |  | no | 5 | 1292 | 0.002 | 19.7 |
| Q15 | changed | yes | answered |  | no | 9 | 6604 | 0.010 | 55.5 |
| Q16 | changed | no | answered | v28.0.0: repository label deleted | yes | 16 | 8875 | 0.018 | 67.1 |
| Q17 | changed | no | answered |  | yes | 9 | 5766 | 0.007 | 47.6 |
| Q18 | changed | yes | answered |  | no | 17 | 7834 | 0.012 | 55.9 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 28 | 12732 | 0.026 | 90.0 |
| Q20 | changed | no | answered | repository not created in either | no | 9 | 3581 | 0.007 | 34.1 |
| Q21 | changed | yes | answered |  | no | 29 | 20297 | 0.033 | 175.6 |
| Q22 | docs_vs_app | yes | answered |  | no | 16 | 5152 | 0.014 | 48.2 |
| Q23 | docs_vs_app | no | answered | no error | no | 9 | 3853 | 0.009 | 35.5 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both | no | 15 | 4502 | 0.010 | 45.1 |
| Q25 | docs_vs_app | yes | answered |  | no | 7 | 3555 | 0.009 | 31.9 |
| Q26 | docs_vs_app | yes | answered |  | no | 9 | 3427 | 0.007 | 31.5 |
| Q27 | docs_vs_app | yes | answered |  | no | 12 | 6082 | 0.012 | 49.4 |
| Q28 | try_only | yes | answered |  | no | 10 | 6467 | 0.010 | 59.2 |
| Q29 | try_only | yes | answered |  | no | 9 | 3645 | 0.005 | 32.4 |
| Q30 | try_only | yes | answered |  | no | 10 | 3336 | 0.007 | 42.0 |
| Q31 | try_only | yes | answered |  | no | 21 | 8346 | 0.018 | 64.1 |
| Q32 | try_only | yes | answered |  | no | 9 | 3718 | 0.007 | 32.8 |
| Q33 | try_only | no | answered | both labels attached | yes | 10 | 4769 | 0.012 | 40.4 |
| Q34 | try_only | yes | answered |  | no | 8 | 4701 | 0.010 | 39.2 |
| Q35 | try_only | yes | answered |  | no | 12 | 3159 | 0.008 | 32.0 |
| Q36 | try_only | yes | answered |  | no | 10 | 3856 | 0.007 | 33.6 |
| Q37 | try_only | yes | answered |  | no | 10 | 3207 | 0.009 | 32.3 |
| Q38 | unknown | yes | unknown |  | no | 13 | 4157 | 0.014 | 27.7 |
| Q39 | unknown | yes | unknown |  | no | 10 | 3869 | 0.011 | 27.7 |
| Q40 | unknown | yes | unknown |  | no | 9 | 1931 | 0.007 | 16.9 |
| Q41 | unknown | no | needs_human |  | no | 10 | 3577 | 0.008 | 36.6 |
| Q42 | unknown | no | needs_human |  | no | 12 | 3260 | 0.009 | 24.2 |
| Q43 | unknown | yes | unknown |  | no | 5 | 1109 | 0.005 | 13.4 |
| Q44 | try_only | yes | answered |  | no | 8 | 3115 | 0.007 | 28.1 |
| Q45 | try_only | yes | answered |  | no | 9 | 3477 | 0.010 | 34.9 |
| Q46 | try_only | yes | answered |  | no | 20 | 6075 | 0.015 | 56.9 |

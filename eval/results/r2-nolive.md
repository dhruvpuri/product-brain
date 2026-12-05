# Run r2-nolive

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 4252 | 0.008 | 36.8 |
| changed | 4 / 7 | 8434 | 0.014 | 62.1 |
| docs_vs_app | 5 / 6 | 6814 | 0.011 | 52.4 |
| multi_source | 6 / 7 | 5072 | 0.009 | 41.2 |
| try_only | 9 / 13 | 6048 | 0.01 | 49.2 |
| unknown | 3 / 6 | 3935 | 0.009 | 30.3 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 24 | 9992 | 0.017 | 65.7 |
| Q02 | multi_source | yes | answered |  | no | 6 | 1907 | 0.004 | 21.1 |
| Q03 | multi_source | yes | answered |  | no | 9 | 2732 | 0.008 | 26.2 |
| Q04 | multi_source | yes | answered |  | no | 18 | 8726 | 0.012 | 64.4 |
| Q05 | multi_source | yes | answered |  | no | 6 | 3502 | 0.005 | 31.0 |
| Q06 | multi_source | yes | answered |  | no | 9 | 3169 | 0.006 | 32.4 |
| Q07 | multi_source | no | answered |  | no | 14 | 5479 | 0.011 | 47.7 |
| Q08 | as_of_r1 | yes | answered |  | no | 11 | 5113 | 0.008 | 38.8 |
| Q09 | as_of_r1 | yes | answered |  | no | 11 | 6402 | 0.012 | 46.2 |
| Q10 | as_of_r1 | no | answered | repository not created | no | 10 | 4642 | 0.008 | 43.1 |
| Q11 | as_of_r1 | yes | answered |  | no | 10 | 4325 | 0.010 | 35.9 |
| Q12 | as_of_r1 | yes | answered |  | no | 10 | 2351 | 0.005 | 24.7 |
| Q13 | as_of_r1 | yes | answered |  | no | 6 | 3657 | 0.005 | 38.5 |
| Q14 | as_of_r1 | yes | answered |  | no | 7 | 3277 | 0.007 | 30.3 |
| Q15 | changed | yes | answered |  | no | 10 | 6675 | 0.012 | 54.0 |
| Q16 | changed | yes | answered |  | no | 12 | 8123 | 0.014 | 61.5 |
| Q17 | changed | no | answered | v28.0.0: org label deleted (when repository id equals organization id) | yes | 15 | 7140 | 0.010 | 50.8 |
| Q18 | changed | yes | answered |  | no | 20 | 13636 | 0.022 | 87.8 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 18 | 9534 | 0.016 | 65.3 |
| Q20 | changed | no | answered | repository not created in either | no | 16 | 6149 | 0.009 | 56.8 |
| Q21 | changed | yes | answered |  | no | 12 | 7782 | 0.014 | 58.6 |
| Q22 | docs_vs_app | yes | answered |  | no | 12 | 4900 | 0.007 | 41.7 |
| Q23 | docs_vs_app | yes | answered |  | no | 19 | 7928 | 0.010 | 50.9 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both; enforced only when labels are added or replaced on an existing issue | no | 12 | 6123 | 0.010 | 47.1 |
| Q25 | docs_vs_app | yes | answered |  | no | 13 | 5830 | 0.009 | 48.0 |
| Q26 | docs_vs_app | yes | answered |  | no | 16 | 6383 | 0.009 | 56.9 |
| Q27 | docs_vs_app | yes | answered |  | no | 27 | 9717 | 0.021 | 69.7 |
| Q28 | try_only | yes | answered |  | no | 12 | 5592 | 0.008 | 46.4 |
| Q29 | try_only | yes | answered |  | no | 12 | 6283 | 0.010 | 56.5 |
| Q30 | try_only | yes | answered |  | no | 14 | 5549 | 0.010 | 44.3 |
| Q31 | try_only | no | answered | 200 with empty list | no | 15 | 6822 | 0.010 | 48.1 |
| Q32 | try_only | no | answered | nothing added, 200 | no | 11 | 4541 | 0.011 | 37.6 |
| Q33 | try_only | no | answered | both labels attached | yes | 9 | 5220 | 0.008 | 40.3 |
| Q34 | try_only | yes | answered |  | no | 9 | 4464 | 0.007 | 34.0 |
| Q35 | try_only | yes | answered |  | no | 14 | 4520 | 0.009 | 40.7 |
| Q36 | try_only | no | answered | all issues returned | no | 7 | 2637 | 0.003 | 28.5 |
| Q37 | try_only | yes | answered |  | no | 22 | 8470 | 0.015 | 72.7 |
| Q38 | unknown | no | needs_human |  | no | 11 | 5794 | 0.011 | 43.2 |
| Q39 | unknown | no | answered |  | no | 20 | 7591 | 0.013 | 55.8 |
| Q40 | unknown | yes | unknown |  | no | 16 | 3253 | 0.008 | 25.6 |
| Q41 | unknown | yes | unknown |  | no | 8 | 2472 | 0.007 | 19.3 |
| Q42 | unknown | no | needs_human |  | no | 15 | 3684 | 0.013 | 26.7 |
| Q43 | unknown | yes | unknown |  | no | 4 | 818 | 0.004 | 11.4 |
| Q44 | try_only | yes | answered |  | no | 18 | 5808 | 0.012 | 47.3 |
| Q45 | try_only | yes | answered |  | no | 20 | 11548 | 0.016 | 82.7 |
| Q46 | try_only | yes | answered |  | no | 14 | 7174 | 0.013 | 60.3 |

# Run r2-nograph

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 4195 | 0.007 | 41.2 |
| changed | 3 / 7 | 6930 | 0.011 | 50.8 |
| docs_vs_app | 5 / 6 | 6822 | 0.012 | 54.2 |
| multi_source | 6 / 7 | 6484 | 0.011 | 53.5 |
| try_only | 12 / 13 | 6816 | 0.011 | 53.8 |
| unknown | 4 / 6 | 4756 | 0.01 | 34.3 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 25 | 10310 | 0.018 | 79.0 |
| Q02 | multi_source | yes | answered |  | no | 11 | 3962 | 0.006 | 33.8 |
| Q03 | multi_source | yes | answered |  | no | 16 | 5113 | 0.007 | 42.5 |
| Q04 | multi_source | yes | answered |  | no | 19 | 6507 | 0.012 | 50.0 |
| Q05 | multi_source | yes | answered |  | no | 10 | 4267 | 0.006 | 36.1 |
| Q06 | multi_source | yes | answered |  | no | 10 | 3600 | 0.006 | 38.8 |
| Q07 | multi_source | no | answered |  | no | 31 | 11631 | 0.019 | 94.4 |
| Q08 | as_of_r1 | yes | answered |  | no | 14 | 6432 | 0.010 | 53.6 |
| Q09 | as_of_r1 | yes | answered |  | no | 12 | 4984 | 0.010 | 48.6 |
| Q10 | as_of_r1 | yes | answered |  | no | 12 | 6815 | 0.010 | 61.0 |
| Q11 | as_of_r1 | no | answered | deleted only when repository id equals organization id (otherwise kept) | owner check compares ids of different kinds | yes | 7 | 3434 | 0.006 | 38.9 |
| Q12 | as_of_r1 | yes | answered |  | no | 6 | 1542 | 0.003 | 19.4 |
| Q13 | as_of_r1 | yes | answered |  | no | 7 | 2748 | 0.006 | 30.9 |
| Q14 | as_of_r1 | yes | answered |  | no | 12 | 3410 | 0.006 | 36.2 |
| Q15 | changed | yes | answered |  | no | 10 | 5040 | 0.009 | 41.2 |
| Q16 | changed | no | answered | v28.0.0: repository label deleted | yes | 13 | 5589 | 0.010 | 42.0 |
| Q17 | changed | no | answered |  | yes | 7 | 4148 | 0.006 | 35.9 |
| Q18 | changed | yes | answered |  | no | 21 | 9997 | 0.014 | 69.3 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 25 | 11439 | 0.016 | 74.8 |
| Q20 | changed | no | answered | repository not created in either | no | 13 | 5504 | 0.008 | 41.8 |
| Q21 | changed | yes | answered |  | no | 12 | 6793 | 0.011 | 50.9 |
| Q22 | docs_vs_app | yes | answered |  | no | 14 | 5077 | 0.008 | 48.8 |
| Q23 | docs_vs_app | yes | answered |  | no | 11 | 6336 | 0.010 | 48.9 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both; turning on Exclusive later does not clean up; enforced only when labels are added or replaced on an existing issue | yes | 16 | 7925 | 0.018 | 58.6 |
| Q25 | docs_vs_app | yes | answered |  | no | 26 | 8714 | 0.014 | 66.5 |
| Q26 | docs_vs_app | yes | answered |  | no | 13 | 4858 | 0.007 | 42.0 |
| Q27 | docs_vs_app | yes | answered |  | no | 15 | 8024 | 0.013 | 60.7 |
| Q28 | try_only | yes | answered |  | no | 10 | 5944 | 0.007 | 51.9 |
| Q29 | try_only | yes | answered |  | no | 26 | 9445 | 0.014 | 73.6 |
| Q30 | try_only | yes | answered |  | no | 10 | 4649 | 0.009 | 41.2 |
| Q31 | try_only | yes | answered |  | no | 19 | 7569 | 0.011 | 61.7 |
| Q32 | try_only | yes | answered |  | no | 13 | 4501 | 0.007 | 41.1 |
| Q33 | try_only | no | answered | both labels attached | yes | 20 | 5412 | 0.011 | 47.2 |
| Q34 | try_only | yes | answered |  | no | 13 | 6845 | 0.008 | 52.7 |
| Q35 | try_only | yes | answered |  | no | 13 | 4750 | 0.006 | 40.1 |
| Q36 | try_only | yes | answered |  | no | 12 | 4743 | 0.009 | 43.0 |
| Q37 | try_only | yes | answered |  | no | 11 | 4661 | 0.010 | 40.5 |
| Q38 | unknown | yes | unknown |  | no | 10 | 4037 | 0.009 | 30.2 |
| Q39 | unknown | yes | unknown |  | no | 23 | 6329 | 0.012 | 42.0 |
| Q40 | unknown | yes | unknown |  | no | 15 | 3525 | 0.007 | 26.2 |
| Q41 | unknown | no | needs_human |  | no | 7 | 2093 | 0.007 | 20.5 |
| Q42 | unknown | no | answered |  | no | 25 | 11496 | 0.020 | 72.4 |
| Q43 | unknown | yes | unknown |  | no | 5 | 1056 | 0.005 | 14.4 |
| Q44 | try_only | yes | answered |  | no | 25 | 6481 | 0.009 | 48.5 |
| Q45 | try_only | yes | answered |  | no | 20 | 16783 | 0.024 | 110.8 |
| Q46 | try_only | yes | answered |  | no | 14 | 6821 | 0.012 | 46.8 |

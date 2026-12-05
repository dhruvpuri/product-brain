# Run r2-second

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 7 / 7 | 3253 | 0.006 | 32.4 |
| changed | 5 / 7 | 6119 | 0.009 | 50.3 |
| docs_vs_app | 5 / 6 | 4764 | 0.011 | 43.2 |
| multi_source | 5 / 7 | 4096 | 0.009 | 36.7 |
| try_only | 12 / 13 | 3783 | 0.008 | 42.4 |
| unknown | 4 / 6 | 3032 | 0.008 | 26.7 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 16 | 11176 | 0.017 | 92.8 |
| Q02 | multi_source | yes | answered |  | no | 10 | 5050 | 0.010 | 35.9 |
| Q03 | multi_source | yes | answered |  | no | 9 | 2721 | 0.008 | 27.7 |
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 8 | 2845 | 0.007 | 27.5 |
| Q05 | multi_source | yes | answered |  | no | 6 | 2160 | 0.008 | 25.6 |
| Q06 | multi_source | no | answered | short form expanded (abc -> aabbcc) and lowercased | no | 7 | 2177 | 0.004 | 25.6 |
| Q07 | multi_source | yes | needs_human |  | no | 9 | 2540 | 0.007 | 21.8 |
| Q08 | as_of_r1 | yes | answered |  | no | 8 | 1840 | 0.005 | 25.2 |
| Q09 | as_of_r1 | yes | answered |  | no | 18 | 8036 | 0.012 | 69.1 |
| Q10 | as_of_r1 | yes | answered |  | no | 11 | 5001 | 0.012 | 45.8 |
| Q11 | as_of_r1 | yes | answered |  | no | 5 | 3142 | 0.005 | 27.6 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 1442 | 0.003 | 19.1 |
| Q13 | as_of_r1 | yes | answered |  | no | 5 | 2199 | 0.005 | 23.5 |
| Q14 | as_of_r1 | yes | answered |  | no | 4 | 1114 | 0.003 | 16.2 |
| Q15 | changed | yes | answered |  | no | 7 | 3192 | 0.006 | 31.5 |
| Q16 | changed | no | answered | v28.0.0: repository label deleted | yes | 12 | 7401 | 0.010 | 50.0 |
| Q17 | changed | no | answered | v28.0.0: org label deleted (when repository id equals organization id) | yes | 10 | 5566 | 0.008 | 47.5 |
| Q18 | changed | yes | answered |  | no | 17 | 8483 | 0.011 | 77.6 |
| Q19 | changed | yes | answered |  | no | 7 | 6007 | 0.011 | 45.8 |
| Q20 | changed | yes | answered |  | no | 8 | 3703 | 0.005 | 32.6 |
| Q21 | changed | yes | answered |  | no | 10 | 8484 | 0.012 | 66.9 |
| Q22 | docs_vs_app | yes | answered |  | no | 12 | 5745 | 0.010 | 50.7 |
| Q23 | docs_vs_app | yes | answered |  | no | 8 | 3491 | 0.007 | 38.8 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both | no | 12 | 3364 | 0.016 | 33.3 |
| Q25 | docs_vs_app | yes | answered |  | no | 8 | 2594 | 0.007 | 36.2 |
| Q26 | docs_vs_app | yes | answered |  | no | 10 | 3946 | 0.009 | 33.0 |
| Q27 | docs_vs_app | yes | answered |  | no | 18 | 9444 | 0.019 | 67.3 |
| Q28 | try_only | yes | answered |  | no | 4 | 2593 | 0.004 | 30.4 |
| Q29 | try_only | yes | answered |  | no | 7 | 3804 | 0.007 | 33.9 |
| Q30 | try_only | yes | answered |  | no | 11 | 3249 | 0.008 | 30.8 |
| Q31 | try_only | yes | answered |  | no | 16 | 7182 | 0.012 | 54.3 |
| Q32 | try_only | yes | answered |  | no | 7 | 2892 | 0.006 | 26.6 |
| Q33 | try_only | no | answered | both labels attached | yes | 7 | 3290 | 0.007 | 33.4 |
| Q34 | try_only | yes | answered |  | no | 8 | 3313 | 0.006 | 31.3 |
| Q35 | try_only | yes | answered |  | no | 9 | 2521 | 0.007 | 31.4 |
| Q36 | try_only | yes | answered |  | no | 9 | 3321 | 0.008 | 27.3 |
| Q37 | try_only | yes | answered |  | no | 5 | 2183 | 0.005 | 24.1 |
| Q38 | unknown | no | needs_human |  | no | 5 | 1862 | 0.005 | 24.6 |
| Q39 | unknown | yes | unknown |  | no | 17 | 4938 | 0.011 | 38.5 |
| Q40 | unknown | yes | unknown |  | no | 5 | 1565 | 0.004 | 15.1 |
| Q41 | unknown | no | needs_human |  | no | 12 | 3148 | 0.010 | 34.9 |
| Q42 | unknown | yes | unknown |  | no | 18 | 5806 | 0.014 | 36.0 |
| Q43 | unknown | yes | unknown |  | no | 4 | 874 | 0.005 | 11.3 |
| Q44 | try_only | yes | answered |  | no | 20 | 7286 | 0.013 | 148.2 |
| Q45 | try_only | yes | answered |  | no | 8 | 3302 | 0.009 | 40.7 |
| Q46 | try_only | yes | answered |  | no | 10 | 4239 | 0.009 | 38.3 |

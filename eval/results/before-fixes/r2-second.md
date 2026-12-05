# Run r2-second

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 5 / 7 | 3547 | 0.006 | 27.9 |
| changed | 5 / 7 | 6678 | 0.012 | 46.4 |
| docs_vs_app | 5 / 6 | 3980 | 0.008 | 27.3 |
| multi_source | 7 / 7 | 3242 | 0.008 | 23.8 |
| try_only | 13 / 13 | 3835 | 0.008 | 32.6 |
| unknown | 6 / 6 | 3178 | 0.008 | 24.1 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 9 | 2812 | 0.006 | 22.1 |
| Q02 | multi_source | yes | answered |  | no | 10 | 3275 | 0.007 | 23.9 |
| Q03 | multi_source | yes | answered |  | no | 10 | 2480 | 0.009 | 21.8 |
| Q04 | multi_source | yes | answered |  | no | 14 | 5970 | 0.011 | 36.0 |
| Q05 | multi_source | yes | answered |  | no | 7 | 2232 | 0.005 | 17.9 |
| Q06 | multi_source | yes | answered |  | no | 6 | 2517 | 0.006 | 19.1 |
| Q07 | multi_source | yes | needs_human |  | no | 12 | 3408 | 0.012 | 25.7 |
| Q08 | as_of_r1 | yes | answered |  | no | 9 | 4245 | 0.007 | 32.0 |
| Q09 | as_of_r1 | yes | answered |  | no | 11 | 4263 | 0.006 | 31.0 |
| Q10 | as_of_r1 | no | answered | label template "Nope" not found | no | 8 | 4374 | 0.006 | 37.7 |
| Q11 | as_of_r1 | no | answered |  | yes | 9 | 4731 | 0.006 | 31.0 |
| Q12 | as_of_r1 | yes | answered |  | no | 6 | 2046 | 0.005 | 17.8 |
| Q13 | as_of_r1 | yes | answered |  | no | 6 | 2729 | 0.005 | 22.5 |
| Q14 | as_of_r1 | yes | answered |  | no | 9 | 2444 | 0.006 | 23.6 |
| Q15 | changed | yes | answered |  | no | 7 | 5036 | 0.010 | 30.9 |
| Q16 | changed | yes | answered |  | no | 10 | 4802 | 0.007 | 29.5 |
| Q17 | changed | no | answered |  | yes | 12 | 5631 | 0.011 | 35.6 |
| Q18 | changed | no | answered | reading still works in v28.4.0 | no | 12 | 6376 | 0.008 | 41.0 |
| Q19 | changed | yes | answered |  | no | 13 | 6883 | 0.015 | 39.9 |
| Q20 | changed | yes | answered |  | no | 13 | 5696 | 0.008 | 39.6 |
| Q21 | changed | yes | answered |  | no | 19 | 12325 | 0.021 | 108.2 |
| Q22 | docs_vs_app | yes | answered |  | no | 8 | 2030 | 0.006 | 17.7 |
| Q23 | docs_vs_app | yes | answered |  | no | 10 | 3933 | 0.007 | 25.8 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both | no | 6 | 3251 | 0.010 | 25.3 |
| Q25 | docs_vs_app | yes | answered |  | no | 11 | 3919 | 0.008 | 25.9 |
| Q26 | docs_vs_app | yes | answered |  | no | 11 | 5402 | 0.011 | 33.6 |
| Q27 | docs_vs_app | yes | answered |  | no | 8 | 5346 | 0.010 | 35.8 |
| Q28 | try_only | yes | answered |  | no | 5 | 3230 | 0.005 | 22.5 |
| Q29 | try_only | yes | answered |  | no | 12 | 5020 | 0.008 | 35.6 |
| Q30 | try_only | yes | answered |  | no | 7 | 1924 | 0.005 | 16.7 |
| Q31 | try_only | yes | answered |  | no | 18 | 5604 | 0.010 | 37.9 |
| Q32 | try_only | yes | answered |  | no | 9 | 3069 | 0.006 | 20.3 |
| Q33 | try_only | yes | answered |  | no | 7 | 2421 | 0.006 | 18.7 |
| Q34 | try_only | yes | answered |  | no | 7 | 2821 | 0.006 | 20.4 |
| Q35 | try_only | yes | answered |  | no | 7 | 1866 | 0.004 | 15.5 |
| Q36 | try_only | yes | answered |  | no | 12 | 5284 | 0.008 | 33.2 |
| Q37 | try_only | yes | answered |  | no | 11 | 3259 | 0.008 | 22.2 |
| Q38 | unknown | yes | unknown |  | no | 6 | 2040 | 0.005 | 15.3 |
| Q39 | unknown | yes | unknown |  | no | 17 | 6877 | 0.015 | 52.5 |
| Q40 | unknown | yes | unknown |  | no | 5 | 1202 | 0.004 | 12.3 |
| Q41 | unknown | yes | unknown |  | no | 7 | 2124 | 0.005 | 17.4 |
| Q42 | unknown | yes | unknown |  | no | 17 | 5901 | 0.014 | 36.1 |
| Q43 | unknown | yes | unknown |  | no | 4 | 924 | 0.003 | 10.7 |
| Q44 | try_only | yes | answered |  | no | 18 | 7503 | 0.015 | 124.8 |
| Q45 | try_only | yes | answered |  | no | 8 | 3710 | 0.009 | 29.7 |
| Q46 | try_only | yes | answered |  | no | 12 | 4146 | 0.009 | 26.2 |

# Run r2c

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 4526 | 0.008 | 43.1 |
| changed | 5 / 7 | 9114 | 0.013 | 81.8 |
| docs_vs_app | 5 / 6 | 7030 | 0.013 | 55.0 |
| multi_source | 4 / 7 | 5885 | 0.01 | 51.3 |
| try_only | 10 / 13 | 5256 | 0.009 | 49.2 |
| unknown | 4 / 6 | 4060 | 0.01 | 33.5 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 25 | 14928 | 0.019 | 94.6 |
| Q02 | multi_source | no | answered | scope is the part before the last "/" | no | 11 | 3015 | 0.005 | 31.5 |
| Q03 | multi_source | yes | answered |  | no | 11 | 4111 | 0.007 | 31.7 |
| Q04 | multi_source | yes | answered |  | no | 13 | 4392 | 0.010 | 77.3 |
| Q05 | multi_source | yes | answered |  | no | 12 | 5398 | 0.009 | 45.3 |
| Q06 | multi_source | no | answered | short form expanded (abc -> aabbcc) and lowercased | no | 10 | 3547 | 0.006 | 32.3 |
| Q07 | multi_source | no | answered |  | no | 13 | 5804 | 0.012 | 46.5 |
| Q08 | as_of_r1 | yes | answered |  | no | 8 | 4080 | 0.007 | 37.8 |
| Q09 | as_of_r1 | yes | answered |  | no | 17 | 9885 | 0.017 | 79.8 |
| Q10 | as_of_r1 | yes | answered |  | no | 11 | 6032 | 0.011 | 52.6 |
| Q11 | as_of_r1 | no | answered |  | yes | 6 | 3516 | 0.007 | 33.0 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 1588 | 0.004 | 21.7 |
| Q13 | as_of_r1 | yes | answered |  | no | 9 | 3310 | 0.004 | 40.8 |
| Q14 | as_of_r1 | yes | answered |  | no | 8 | 3268 | 0.007 | 36.1 |
| Q15 | changed | yes | answered |  | no | 13 | 9722 | 0.012 | 77.1 |
| Q16 | changed | no | answered |  | yes | 12 | 7671 | 0.010 | 56.5 |
| Q17 | changed | no | answered | v28.0.0: org label deleted (when repository id equals organization id) | yes | 10 | 5906 | 0.008 | 54.6 |
| Q18 | changed | yes | answered |  | no | 6 | 4232 | 0.008 | 38.2 |
| Q19 | changed | yes | answered |  | no | 22 | 9987 | 0.017 | 82.8 |
| Q20 | changed | yes | answered |  | no | 13 | 5510 | 0.010 | 45.1 |
| Q21 | changed | yes | answered |  | no | 24 | 20769 | 0.026 | 218.0 |
| Q22 | docs_vs_app | yes | answered |  | no | 13 | 5785 | 0.011 | 47.5 |
| Q23 | docs_vs_app | yes | answered |  | no | 18 | 9633 | 0.018 | 76.7 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both | no | 13 | 5391 | 0.010 | 47.5 |
| Q25 | docs_vs_app | yes | answered |  | no | 12 | 5049 | 0.011 | 47.6 |
| Q26 | docs_vs_app | yes | answered |  | no | 13 | 8068 | 0.013 | 56.7 |
| Q27 | docs_vs_app | yes | answered |  | no | 22 | 8255 | 0.014 | 54.1 |
| Q28 | try_only | yes | answered |  | no | 12 | 5858 | 0.008 | 50.8 |
| Q29 | try_only | yes | answered |  | no | 13 | 7701 | 0.011 | 60.0 |
| Q30 | try_only | yes | answered |  | no | 17 | 4844 | 0.009 | 37.6 |
| Q31 | try_only | no | answered | 200 with empty list | no | 21 | 9923 | 0.015 | 72.0 |
| Q32 | try_only | yes | answered |  | no | 13 | 5243 | 0.011 | 42.6 |
| Q33 | try_only | no | answered | both labels attached | yes | 6 | 1727 | 0.004 | 20.9 |
| Q34 | try_only | yes | answered |  | no | 9 | 3942 | 0.009 | 32.2 |
| Q35 | try_only | yes | answered |  | no | 14 | 4276 | 0.009 | 38.3 |
| Q36 | try_only | no | answered | all issues returned | no | 7 | 1743 | 0.004 | 23.3 |
| Q37 | try_only | yes | answered |  | no | 12 | 7756 | 0.011 | 65.8 |
| Q38 | unknown | yes | unknown |  | no | 11 | 3760 | 0.011 | 27.7 |
| Q39 | unknown | yes | unknown |  | no | 25 | 6740 | 0.013 | 48.4 |
| Q40 | unknown | yes | unknown |  | no | 15 | 3010 | 0.010 | 26.7 |
| Q41 | unknown | no | needs_human |  | no | 10 | 3285 | 0.008 | 34.1 |
| Q42 | unknown | no | answered |  | no | 13 | 6779 | 0.013 | 52.0 |
| Q43 | unknown | yes | unknown |  | no | 4 | 786 | 0.003 | 11.9 |
| Q44 | try_only | yes | answered |  | no | 14 | 6883 | 0.013 | 108.9 |
| Q45 | try_only | yes | answered |  | no | 10 | 4428 | 0.009 | 48.2 |
| Q46 | try_only | yes | answered |  | no | 11 | 4000 | 0.010 | 39.6 |

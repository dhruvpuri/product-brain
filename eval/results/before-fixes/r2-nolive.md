# Run r2-nolive

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 4073 | 0.007 | 29.3 |
| changed | 4 / 7 | 10424 | 0.016 | 63.9 |
| docs_vs_app | 6 / 6 | 7434 | 0.014 | 48.7 |
| multi_source | 6 / 7 | 5897 | 0.011 | 38.0 |
| try_only | 8 / 13 | 5864 | 0.01 | 38.2 |
| unknown | 4 / 6 | 4107 | 0.01 | 29.4 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 20 | 10771 | 0.019 | 63.6 |
| Q02 | multi_source | yes | answered |  | no | 7 | 4574 | 0.006 | 26.9 |
| Q03 | multi_source | yes | answered |  | no | 10 | 4056 | 0.010 | 29.5 |
| Q04 | multi_source | yes | answered |  | no | 21 | 8119 | 0.012 | 49.1 |
| Q05 | multi_source | yes | answered |  | no | 9 | 2520 | 0.006 | 20.2 |
| Q06 | multi_source | yes | answered |  | no | 12 | 4821 | 0.008 | 34.1 |
| Q07 | multi_source | no | answered |  | no | 23 | 6419 | 0.016 | 42.6 |
| Q08 | as_of_r1 | yes | answered |  | no | 10 | 4859 | 0.006 | 32.9 |
| Q09 | as_of_r1 | yes | answered |  | no | 13 | 5996 | 0.011 | 38.6 |
| Q10 | as_of_r1 | yes | answered |  | no | 10 | 4489 | 0.009 | 32.9 |
| Q11 | as_of_r1 | no | answered |  | yes | 5 | 3648 | 0.006 | 26.0 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 2225 | 0.004 | 17.0 |
| Q13 | as_of_r1 | yes | answered |  | no | 7 | 2621 | 0.006 | 22.5 |
| Q14 | as_of_r1 | yes | answered |  | no | 11 | 4671 | 0.008 | 35.3 |
| Q15 | changed | yes | answered |  | no | 9 | 4191 | 0.007 | 30.3 |
| Q16 | changed | no | answered |  | yes | 10 | 8205 | 0.010 | 48.8 |
| Q17 | changed | no | answered |  | yes | 12 | 8773 | 0.012 | 48.5 |
| Q18 | changed | yes | answered |  | no | 19 | 12143 | 0.018 | 72.7 |
| Q19 | changed | yes | answered |  | no | 40 | 15778 | 0.027 | 89.4 |
| Q20 | changed | no | answered | repository not created in either | no | 12 | 4871 | 0.009 | 34.6 |
| Q21 | changed | yes | answered |  | no | 30 | 19006 | 0.031 | 122.8 |
| Q22 | docs_vs_app | yes | answered |  | no | 14 | 7632 | 0.010 | 48.1 |
| Q23 | docs_vs_app | yes | answered |  | no | 18 | 9311 | 0.013 | 57.2 |
| Q24 | docs_vs_app | yes | answered |  | no | 24 | 8230 | 0.020 | 55.6 |
| Q25 | docs_vs_app | yes | answered |  | no | 18 | 6042 | 0.012 | 42.3 |
| Q26 | docs_vs_app | yes | answered |  | no | 14 | 5898 | 0.010 | 37.6 |
| Q27 | docs_vs_app | yes | answered |  | no | 23 | 7493 | 0.016 | 51.3 |
| Q28 | try_only | yes | answered |  | no | 14 | 5150 | 0.008 | 32.3 |
| Q29 | try_only | yes | answered |  | no | 14 | 3913 | 0.008 | 27.2 |
| Q30 | try_only | yes | answered |  | no | 16 | 5894 | 0.010 | 37.8 |
| Q31 | try_only | no | answered | 200 with empty list | yes | 15 | 7770 | 0.011 | 45.4 |
| Q32 | try_only | no | answered | nothing added, 200 | no | 12 | 4180 | 0.007 | 28.8 |
| Q33 | try_only | no | answered | both labels attached | yes | 11 | 7951 | 0.011 | 45.8 |
| Q34 | try_only | yes | answered |  | no | 9 | 3503 | 0.006 | 22.2 |
| Q35 | try_only | yes | answered |  | no | 18 | 5401 | 0.009 | 36.0 |
| Q36 | try_only | no | answered | all issues returned | no | 10 | 3546 | 0.007 | 27.3 |
| Q37 | try_only | yes | answered |  | no | 13 | 5444 | 0.012 | 38.9 |
| Q38 | unknown | yes | unknown |  | no | 9 | 2841 | 0.009 | 20.7 |
| Q39 | unknown | yes | unknown |  | no | 24 | 6843 | 0.015 | 44.7 |
| Q40 | unknown | yes | unknown |  | no | 17 | 4096 | 0.010 | 33.3 |
| Q41 | unknown | no | needs_human |  | no | 12 | 4000 | 0.008 | 27.5 |
| Q42 | unknown | no | answered |  | no | 12 | 5957 | 0.012 | 38.6 |
| Q43 | unknown | yes | unknown |  | no | 6 | 905 | 0.003 | 11.6 |
| Q44 | try_only | yes | answered |  | no | 23 | 5946 | 0.013 | 44.6 |
| Q45 | try_only | yes | answered |  | no | 32 | 9558 | 0.016 | 60.8 |
| Q46 | try_only | no | answered | no Edit or Delete on the labels | the page only lists the labels (read-only) | no | 14 | 7976 | 0.012 | 49.9 |

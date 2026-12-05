# Run r2-nograph

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 3885 | 0.007 | 28.4 |
| changed | 4 / 7 | 10203 | 0.016 | 66.8 |
| docs_vs_app | 6 / 6 | 6872 | 0.011 | 46.6 |
| multi_source | 6 / 7 | 5993 | 0.011 | 38.9 |
| try_only | 11 / 13 | 7039 | 0.011 | 56.0 |
| unknown | 3 / 6 | 5047 | 0.011 | 36.5 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 19 | 9470 | 0.016 | 57.2 |
| Q02 | multi_source | yes | answered |  | no | 12 | 3731 | 0.006 | 24.3 |
| Q03 | multi_source | yes | answered |  | no | 8 | 2610 | 0.005 | 18.7 |
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 22 | 8737 | 0.016 | 57.5 |
| Q05 | multi_source | yes | answered |  | no | 18 | 6689 | 0.009 | 43.8 |
| Q06 | multi_source | yes | answered |  | no | 7 | 2818 | 0.005 | 20.0 |
| Q07 | multi_source | yes | needs_human |  | no | 27 | 7893 | 0.018 | 50.8 |
| Q08 | as_of_r1 | yes | answered |  | no | 16 | 5902 | 0.009 | 39.6 |
| Q09 | as_of_r1 | yes | answered |  | no | 8 | 4540 | 0.009 | 32.1 |
| Q10 | as_of_r1 | yes | answered |  | no | 9 | 4107 | 0.007 | 30.2 |
| Q11 | as_of_r1 | no | answered |  | yes | 8 | 4681 | 0.006 | 31.1 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 2323 | 0.004 | 18.1 |
| Q13 | as_of_r1 | yes | answered |  | no | 8 | 2853 | 0.004 | 22.4 |
| Q14 | as_of_r1 | yes | answered |  | no | 9 | 2792 | 0.007 | 25.4 |
| Q15 | changed | yes | answered |  | no | 19 | 12645 | 0.020 | 81.3 |
| Q16 | changed | yes | answered |  | no | 12 | 7386 | 0.010 | 53.5 |
| Q17 | changed | no | answered |  | yes | 10 | 5417 | 0.007 | 32.5 |
| Q18 | changed | yes | answered |  | no | 15 | 12050 | 0.018 | 73.5 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 14 | 10660 | 0.016 | 63.2 |
| Q20 | changed | no | answered | repository not created in either | no | 16 | 6298 | 0.016 | 54.7 |
| Q21 | changed | yes | answered |  | no | 17 | 16965 | 0.025 | 108.8 |
| Q22 | docs_vs_app | yes | answered |  | no | 21 | 5520 | 0.009 | 40.2 |
| Q23 | docs_vs_app | yes | answered |  | no | 16 | 9980 | 0.012 | 62.6 |
| Q24 | docs_vs_app | yes | answered |  | no | 19 | 7745 | 0.013 | 52.6 |
| Q25 | docs_vs_app | yes | answered |  | no | 18 | 6609 | 0.014 | 49.1 |
| Q26 | docs_vs_app | yes | answered |  | no | 15 | 5468 | 0.008 | 34.2 |
| Q27 | docs_vs_app | yes | answered |  | no | 14 | 5909 | 0.012 | 40.8 |
| Q28 | try_only | yes | answered |  | no | 10 | 6345 | 0.009 | 42.9 |
| Q29 | try_only | yes | answered |  | no | 15 | 6135 | 0.008 | 41.5 |
| Q30 | try_only | yes | answered |  | no | 20 | 5268 | 0.009 | 40.8 |
| Q31 | try_only | yes | answered |  | no | 18 | 7532 | 0.013 | 49.4 |
| Q32 | try_only | yes | answered |  | no | 12 | 5389 | 0.008 | 39.7 |
| Q33 | try_only | no | answered | both labels attached | yes | 27 | 9957 | 0.015 | 65.8 |
| Q34 | try_only | yes | answered |  | no | 10 | 5633 | 0.008 | 35.7 |
| Q35 | try_only | yes | answered |  | no | 16 | 5422 | 0.010 | 43.7 |
| Q36 | try_only | yes | answered |  | no | 13 | 3873 | 0.006 | 32.3 |
| Q37 | try_only | yes | answered |  | no | 23 | 7402 | 0.013 | 50.7 |
| Q38 | unknown | no | needs_human |  | no | 12 | 6831 | 0.015 | 43.0 |
| Q39 | unknown | yes | unknown |  | no | 25 | 7396 | 0.014 | 56.7 |
| Q40 | unknown | yes | unknown |  | no | 12 | 3111 | 0.009 | 23.9 |
| Q41 | unknown | no | needs_human |  | no | 12 | 3868 | 0.010 | 33.5 |
| Q42 | unknown | no | answered |  | no | 20 | 8038 | 0.013 | 49.9 |
| Q43 | unknown | yes | unknown |  | no | 6 | 1040 | 0.003 | 12.2 |
| Q44 | try_only | no | answered |  | yes | 22 | 9103 | 0.014 | 151.8 |
| Q45 | try_only | yes | answered |  | no | 19 | 10600 | 0.017 | 72.5 |
| Q46 | try_only | yes | answered |  | no | 18 | 8848 | 0.015 | 60.8 |

# Run r2a

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 7 / 7 | 4265 | 0.008 | 39.1 |
| changed | 3 / 7 | 8021 | 0.012 | 61.2 |
| docs_vs_app | 5 / 6 | 5489 | 0.011 | 46.9 |
| multi_source | 4 / 7 | 5711 | 0.011 | 50.7 |
| try_only | 12 / 13 | 5254 | 0.01 | 53.4 |
| unknown | 4 / 6 | 3737 | 0.01 | 31.3 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 23 | 13754 | 0.024 | 86.1 |
| Q02 | multi_source | yes | answered |  | no | 7 | 2746 | 0.005 | 29.4 |
| Q03 | multi_source | yes | answered |  | no | 10 | 4776 | 0.008 | 41.5 |
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 14 | 6375 | 0.014 | 76.5 |
| Q05 | multi_source | yes | answered |  | no | 13 | 5797 | 0.008 | 47.5 |
| Q06 | multi_source | no | answered | names like "red" rejected (422) | no | 5 | 1812 | 0.004 | 28.0 |
| Q07 | multi_source | no | answered |  | no | 17 | 4716 | 0.013 | 46.1 |
| Q08 | as_of_r1 | yes | answered |  | no | 11 | 4119 | 0.008 | 35.7 |
| Q09 | as_of_r1 | yes | answered |  | no | 9 | 4702 | 0.011 | 45.0 |
| Q10 | as_of_r1 | yes | answered |  | no | 14 | 6928 | 0.013 | 59.3 |
| Q11 | as_of_r1 | yes | answered |  | no | 7 | 4477 | 0.006 | 39.4 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 2965 | 0.006 | 26.6 |
| Q13 | as_of_r1 | yes | answered |  | no | 8 | 4538 | 0.007 | 39.0 |
| Q14 | as_of_r1 | yes | answered |  | no | 7 | 2125 | 0.005 | 28.5 |
| Q15 | changed | yes | answered |  | no | 12 | 6884 | 0.012 | 53.7 |
| Q16 | changed | no | answered | v28.0.0: repository label deleted | yes | 13 | 7685 | 0.011 | 54.3 |
| Q17 | changed | no | answered | v28.0.0: org label deleted (when repository id equals organization id) | yes | 7 | 6203 | 0.007 | 51.7 |
| Q18 | changed | yes | answered |  | no | 17 | 9023 | 0.015 | 64.3 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 23 | 11248 | 0.019 | 82.7 |
| Q20 | changed | no | answered | repository not created in either | yes | 13 | 6992 | 0.010 | 55.5 |
| Q21 | changed | yes | answered |  | no | 11 | 8114 | 0.009 | 66.5 |
| Q22 | docs_vs_app | yes | answered |  | no | 9 | 3723 | 0.006 | 36.1 |
| Q23 | docs_vs_app | yes | answered |  | no | 11 | 6165 | 0.010 | 50.9 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both | no | 14 | 6872 | 0.014 | 58.5 |
| Q25 | docs_vs_app | yes | answered |  | no | 11 | 4211 | 0.008 | 41.5 |
| Q26 | docs_vs_app | yes | answered |  | no | 10 | 4399 | 0.010 | 33.5 |
| Q27 | docs_vs_app | yes | answered |  | no | 17 | 7562 | 0.017 | 61.2 |
| Q28 | try_only | yes | answered |  | no | 15 | 5887 | 0.009 | 61.2 |
| Q29 | try_only | yes | answered |  | no | 12 | 4941 | 0.010 | 47.7 |
| Q30 | try_only | yes | answered |  | no | 10 | 3176 | 0.007 | 30.8 |
| Q31 | try_only | yes | answered |  | no | 14 | 5533 | 0.009 | 45.0 |
| Q32 | try_only | yes | answered |  | no | 11 | 4733 | 0.009 | 40.8 |
| Q33 | try_only | no | answered | both labels attached | yes | 9 | 3825 | 0.007 | 39.4 |
| Q34 | try_only | yes | answered |  | no | 7 | 4075 | 0.007 | 33.7 |
| Q35 | try_only | yes | answered |  | no | 13 | 3571 | 0.008 | 35.7 |
| Q36 | try_only | yes | answered |  | no | 8 | 3453 | 0.008 | 37.9 |
| Q37 | try_only | yes | answered |  | no | 10 | 3890 | 0.010 | 35.7 |
| Q38 | unknown | yes | unknown |  | no | 9 | 4061 | 0.008 | 28.0 |
| Q39 | unknown | yes | unknown |  | no | 15 | 5743 | 0.012 | 41.2 |
| Q40 | unknown | yes | unknown |  | no | 9 | 2533 | 0.012 | 26.0 |
| Q41 | unknown | no | needs_human |  | no | 11 | 3344 | 0.011 | 34.4 |
| Q42 | unknown | no | answered |  | no | 17 | 5980 | 0.014 | 46.7 |
| Q43 | unknown | yes | unknown |  | no | 4 | 763 | 0.003 | 11.3 |
| Q44 | try_only | yes | answered |  | no | 19 | 6536 | 0.015 | 63.4 |
| Q45 | try_only | yes | answered |  | no | 19 | 9894 | 0.019 | 152.6 |
| Q46 | try_only | yes | answered |  | no | 14 | 8787 | 0.016 | 70.4 |

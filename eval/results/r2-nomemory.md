# Run r2-nomemory

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 4437 | 0.007 | 42.1 |
| changed | 4 / 7 | 8249 | 0.013 | 65.9 |
| docs_vs_app | 5 / 6 | 7282 | 0.013 | 58.2 |
| multi_source | 5 / 7 | 4345 | 0.007 | 39.3 |
| try_only | 11 / 13 | 6895 | 0.011 | 74.8 |
| unknown | 3 / 6 | 5395 | 0.011 | 40.4 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 14 | 5793 | 0.009 | 40.4 |
| Q02 | multi_source | yes | answered |  | no | 11 | 4499 | 0.006 | 37.6 |
| Q03 | multi_source | yes | answered |  | no | 10 | 2709 | 0.005 | 28.9 |
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 10 | 6347 | 0.009 | 54.1 |
| Q05 | multi_source | yes | answered |  | no | 12 | 4057 | 0.007 | 37.7 |
| Q06 | multi_source | yes | answered |  | no | 10 | 3531 | 0.007 | 40.4 |
| Q07 | multi_source | no | answered |  | no | 11 | 3480 | 0.009 | 36.1 |
| Q08 | as_of_r1 | yes | answered |  | no | 15 | 5266 | 0.007 | 48.8 |
| Q09 | as_of_r1 | yes | answered |  | no | 12 | 6877 | 0.012 | 59.6 |
| Q10 | as_of_r1 | yes | answered |  | no | 13 | 6496 | 0.011 | 50.1 |
| Q11 | as_of_r1 | no | answered | deleted only when repository id equals organization id (otherwise kept) | owner check compares ids of different kinds | yes | 8 | 4207 | 0.006 | 40.9 |
| Q12 | as_of_r1 | yes | answered |  | no | 5 | 2015 | 0.006 | 23.9 |
| Q13 | as_of_r1 | yes | answered |  | no | 6 | 4413 | 0.006 | 48.5 |
| Q14 | as_of_r1 | yes | answered |  | no | 6 | 1786 | 0.003 | 23.1 |
| Q15 | changed | yes | answered |  | no | 10 | 5028 | 0.008 | 45.6 |
| Q16 | changed | yes | answered |  | no | 14 | 9832 | 0.014 | 67.0 |
| Q17 | changed | no | answered |  | yes | 10 | 6663 | 0.011 | 55.2 |
| Q18 | changed | yes | answered |  | no | 15 | 9886 | 0.014 | 89.1 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 21 | 10223 | 0.021 | 68.5 |
| Q20 | changed | no | answered | repository not created in either | no | 17 | 7010 | 0.011 | 66.8 |
| Q21 | changed | yes | answered |  | no | 17 | 9101 | 0.013 | 69.1 |
| Q22 | docs_vs_app | yes | answered |  | no | 17 | 9676 | 0.016 | 63.5 |
| Q23 | docs_vs_app | yes | answered |  | no | 17 | 10495 | 0.017 | 70.6 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both | no | 12 | 5190 | 0.011 | 53.6 |
| Q25 | docs_vs_app | yes | answered |  | no | 18 | 7603 | 0.010 | 53.8 |
| Q26 | docs_vs_app | yes | answered |  | no | 12 | 3655 | 0.006 | 43.7 |
| Q27 | docs_vs_app | yes | answered |  | no | 23 | 7072 | 0.019 | 64.1 |
| Q28 | try_only | yes | answered |  | no | 13 | 7651 | 0.011 | 66.2 |
| Q29 | try_only | yes | answered |  | no | 20 | 9431 | 0.013 | 65.0 |
| Q30 | try_only | yes | answered |  | no | 18 | 5363 | 0.010 | 43.8 |
| Q31 | try_only | yes | answered |  | no | 16 | 6929 | 0.010 | 63.1 |
| Q32 | try_only | yes | answered |  | no | 11 | 5632 | 0.009 | 49.5 |
| Q33 | try_only | no | answered | both labels attached | yes | 11 | 7171 | 0.009 | 53.3 |
| Q34 | try_only | yes | answered |  | no | 7 | 3609 | 0.007 | 32.8 |
| Q35 | try_only | yes | answered |  | no | 16 | 3954 | 0.008 | 34.0 |
| Q36 | try_only | yes | answered |  | no | 11 | 5496 | 0.008 | 45.9 |
| Q37 | try_only | yes | answered |  | no | 21 | 5862 | 0.013 | 55.1 |
| Q38 | unknown | no | needs_human |  | no | 11 | 6133 | 0.011 | 46.8 |
| Q39 | unknown | yes | unknown |  | no | 16 | 6230 | 0.012 | 46.0 |
| Q40 | unknown | yes | unknown |  | no | 9 | 2835 | 0.007 | 22.5 |
| Q41 | unknown | no | needs_human |  | no | 13 | 5161 | 0.011 | 40.3 |
| Q42 | unknown | no | answered |  | no | 27 | 11116 | 0.023 | 76.3 |
| Q43 | unknown | yes | unknown |  | no | 6 | 897 | 0.004 | 10.7 |
| Q44 | try_only | yes | answered |  | no | 27 | 10095 | 0.021 | 173.3 |
| Q45 | try_only | yes | answered |  | no | 24 | 13459 | 0.018 | 247.9 |
| Q46 | try_only | no | answered | no Edit or Delete on the labels | the page only lists the labels (read-only) | no | 15 | 4988 | 0.010 | 42.2 |

# Run r2b

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 4605 | 0.008 | 42.7 |
| changed | 5 / 7 | 7382 | 0.011 | 65.3 |
| docs_vs_app | 5 / 6 | 6427 | 0.011 | 50.6 |
| multi_source | 3 / 7 | 3956 | 0.007 | 37.0 |
| try_only | 10 / 13 | 5314 | 0.01 | 44.8 |
| unknown | 3 / 6 | 3671 | 0.009 | 35.0 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 11 | 9371 | 0.012 | 63.2 |
| Q02 | multi_source | no | answered | JUDGE FAILED | no | 7 | 2956 | 0.004 | 27.3 |
| Q03 | multi_source | yes | answered |  | no | 8 | 1995 | 0.006 | 26.7 |
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 10 | 4073 | 0.006 | 41.1 |
| Q05 | multi_source | yes | answered |  | no | 9 | 2752 | 0.007 | 28.0 |
| Q06 | multi_source | no | answered | short form expanded (abc -> aabbcc) and lowercased | no | 7 | 2091 | 0.005 | 26.5 |
| Q07 | multi_source | no | answered |  | no | 9 | 4453 | 0.008 | 46.5 |
| Q08 | as_of_r1 | yes | answered |  | no | 13 | 6068 | 0.008 | 50.2 |
| Q09 | as_of_r1 | yes | answered |  | no | 18 | 9027 | 0.017 | 75.1 |
| Q10 | as_of_r1 | yes | answered |  | no | 12 | 5028 | 0.009 | 47.0 |
| Q11 | as_of_r1 | no | answered | deleted only when repository id equals organization id (otherwise kept) | owner check compares ids of different kinds | yes | 10 | 5599 | 0.007 | 47.0 |
| Q12 | as_of_r1 | yes | answered |  | no | 6 | 1979 | 0.004 | 20.7 |
| Q13 | as_of_r1 | yes | answered |  | no | 7 | 2350 | 0.004 | 31.3 |
| Q14 | as_of_r1 | yes | answered |  | no | 8 | 2182 | 0.003 | 27.3 |
| Q15 | changed | yes | answered |  | no | 11 | 7379 | 0.013 | 66.3 |
| Q16 | changed | yes | answered |  | no | 10 | 5261 | 0.007 | 42.2 |
| Q17 | changed | yes | answered |  | no | 8 | 5517 | 0.006 | 40.5 |
| Q18 | changed | yes | answered |  | no | 9 | 6768 | 0.010 | 47.0 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 18 | 9047 | 0.016 | 65.6 |
| Q20 | changed | no | answered | repository not created in either | no | 15 | 6714 | 0.012 | 47.9 |
| Q21 | changed | yes | answered |  | no | 17 | 10991 | 0.014 | 147.8 |
| Q22 | docs_vs_app | yes | answered |  | no | 13 | 6192 | 0.010 | 59.5 |
| Q23 | docs_vs_app | yes | answered |  | no | 12 | 8439 | 0.014 | 57.7 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both | no | 12 | 6029 | 0.011 | 43.0 |
| Q25 | docs_vs_app | yes | answered |  | no | 14 | 4868 | 0.007 | 39.2 |
| Q26 | docs_vs_app | yes | answered |  | no | 12 | 3874 | 0.007 | 39.1 |
| Q27 | docs_vs_app | yes | answered |  | no | 21 | 9160 | 0.016 | 64.9 |
| Q28 | try_only | yes | answered |  | no | 9 | 4805 | 0.007 | 47.9 |
| Q29 | try_only | yes | answered |  | no | 11 | 5799 | 0.010 | 46.5 |
| Q30 | try_only | yes | answered |  | no | 16 | 5097 | 0.010 | 41.9 |
| Q31 | try_only | no | answered | 200 with empty list | no | 10 | 6286 | 0.011 | 52.7 |
| Q32 | try_only | yes | answered |  | no | 11 | 5930 | 0.009 | 45.0 |
| Q33 | try_only | no | answered | both labels attached | yes | 8 | 3028 | 0.006 | 28.5 |
| Q34 | try_only | yes | answered |  | no | 7 | 3375 | 0.006 | 27.7 |
| Q35 | try_only | yes | answered |  | no | 14 | 5858 | 0.012 | 48.2 |
| Q36 | try_only | no | answered | all issues returned | no | 10 | 4600 | 0.009 | 44.8 |
| Q37 | try_only | yes | answered |  | no | 12 | 5392 | 0.009 | 43.8 |
| Q38 | unknown | no | needs_human |  | no | 5 | 1881 | 0.005 | 21.1 |
| Q39 | unknown | yes | unknown |  | no | 17 | 6439 | 0.015 | 53.0 |
| Q40 | unknown | yes | unknown |  | no | 8 | 2633 | 0.008 | 23.4 |
| Q41 | unknown | no | needs_human |  | no | 10 | 3022 | 0.009 | 30.0 |
| Q42 | unknown | no | answered |  | no | 17 | 7223 | 0.014 | 70.2 |
| Q43 | unknown | yes | unknown |  | no | 4 | 826 | 0.004 | 12.1 |
| Q44 | try_only | yes | answered |  | no | 15 | 5998 | 0.014 | 52.2 |
| Q45 | try_only | yes | answered |  | no | 12 | 4796 | 0.012 | 45.9 |
| Q46 | try_only | yes | answered |  | no | 15 | 8116 | 0.015 | 56.9 |

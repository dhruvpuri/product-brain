# Run r2-nomemory

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 6 / 7 | 5296 | 0.009 | 39.7 |
| changed | 3 / 7 | 10018 | 0.016 | 62.6 |
| docs_vs_app | 5 / 6 | 7179 | 0.013 | 47.8 |
| multi_source | 6 / 7 | 4776 | 0.009 | 33.5 |
| try_only | 9 / 13 | 5338 | 0.009 | 40.1 |
| unknown | 5 / 6 | 4907 | 0.012 | 35.9 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | multi_source | yes | answered |  | no | 17 | 9687 | 0.019 | 59.5 |
| Q02 | multi_source | yes | answered |  | no | 9 | 5958 | 0.007 | 34.6 |
| Q03 | multi_source | yes | answered |  | no | 8 | 2413 | 0.007 | 19.9 |
| Q04 | multi_source | no | answered | Advanced: Priority/Reviewed/Status exclusive, Kind not exclusive | no | 11 | 4469 | 0.009 | 35.3 |
| Q05 | multi_source | yes | answered |  | no | 8 | 2427 | 0.005 | 20.2 |
| Q06 | multi_source | yes | answered |  | no | 14 | 5256 | 0.009 | 41.9 |
| Q07 | multi_source | yes | needs_human |  | no | 13 | 3224 | 0.007 | 23.0 |
| Q08 | as_of_r1 | yes | answered |  | no | 12 | 7056 | 0.008 | 51.4 |
| Q09 | as_of_r1 | yes | answered |  | no | 19 | 9333 | 0.019 | 67.2 |
| Q10 | as_of_r1 | yes | answered |  | no | 10 | 5263 | 0.013 | 39.9 |
| Q11 | as_of_r1 | no | answered |  | yes | 9 | 5628 | 0.006 | 40.7 |
| Q12 | as_of_r1 | yes | answered |  | no | 4 | 1782 | 0.004 | 15.7 |
| Q13 | as_of_r1 | yes | answered |  | no | 7 | 4342 | 0.008 | 32.5 |
| Q14 | as_of_r1 | yes | answered |  | no | 8 | 3670 | 0.007 | 30.6 |
| Q15 | changed | yes | answered |  | no | 11 | 6780 | 0.012 | 46.4 |
| Q16 | changed | yes | answered |  | no | 11 | 7139 | 0.008 | 45.9 |
| Q17 | changed | no | answered |  | yes | 15 | 7409 | 0.012 | 51.2 |
| Q18 | changed | no | answered | reading still works in v28.4.0 | no | 14 | 14016 | 0.019 | 81.2 |
| Q19 | changed | no | answered | v28.0.0: create 201 / delete 204 | no | 27 | 12197 | 0.021 | 68.8 |
| Q20 | changed | no | answered | repository not created in either | no | 25 | 12560 | 0.025 | 78.7 |
| Q21 | changed | yes | answered |  | no | 13 | 10026 | 0.013 | 66.0 |
| Q22 | docs_vs_app | yes | answered |  | no | 22 | 11429 | 0.019 | 73.0 |
| Q23 | docs_vs_app | yes | answered |  | no | 15 | 7583 | 0.012 | 48.4 |
| Q24 | docs_vs_app | no | answered | creating an issue with both labels keeps both; enforced only when labels are added or replaced on an existing issue | no | 11 | 5705 | 0.009 | 34.6 |
| Q25 | docs_vs_app | yes | answered |  | no | 16 | 5769 | 0.012 | 39.6 |
| Q26 | docs_vs_app | yes | answered |  | no | 8 | 4797 | 0.008 | 34.0 |
| Q27 | docs_vs_app | yes | answered |  | no | 16 | 7792 | 0.016 | 57.4 |
| Q28 | try_only | yes | answered |  | no | 10 | 6669 | 0.009 | 45.5 |
| Q29 | try_only | yes | answered |  | no | 11 | 4450 | 0.007 | 28.8 |
| Q30 | try_only | yes | answered |  | no | 17 | 6292 | 0.009 | 41.1 |
| Q31 | try_only | no | answered | existing labels removed; 200 with empty list | no | 13 | 7636 | 0.010 | 45.1 |
| Q32 | try_only | no | answered | nothing added, 200 | no | 6 | 2910 | 0.007 | 21.5 |
| Q33 | try_only | no | answered | both labels attached | yes | 6 | 1909 | 0.004 | 16.3 |
| Q34 | try_only | yes | answered |  | no | 9 | 3363 | 0.007 | 24.9 |
| Q35 | try_only | yes | answered |  | no | 13 | 3868 | 0.008 | 27.5 |
| Q36 | try_only | yes | answered |  | no | 9 | 3238 | 0.005 | 25.4 |
| Q37 | try_only | yes | answered |  | no | 19 | 6150 | 0.010 | 42.3 |
| Q38 | unknown | yes | unknown |  | no | 15 | 4948 | 0.013 | 34.4 |
| Q39 | unknown | yes | unknown |  | no | 27 | 7661 | 0.016 | 58.8 |
| Q40 | unknown | yes | unknown |  | no | 17 | 3539 | 0.009 | 27.2 |
| Q41 | unknown | yes | unknown |  | no | 12 | 3877 | 0.009 | 30.2 |
| Q42 | unknown | no | needs_human |  | no | 18 | 8189 | 0.018 | 52.3 |
| Q43 | unknown | yes | unknown |  | no | 6 | 1229 | 0.004 | 12.5 |
| Q44 | try_only | no | answered | JUDGE FAILED | no | 25 | 8136 | 0.012 | 67.4 |
| Q45 | try_only | yes | answered |  | no | 16 | 6563 | 0.010 | 84.2 |
| Q46 | try_only | yes | answered |  | no | 19 | 8208 | 0.013 | 50.9 |

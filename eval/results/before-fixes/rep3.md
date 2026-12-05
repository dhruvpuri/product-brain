# Run rep3

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 1 / 1 | 3605 | 0.006 | 28.0 |
| changed | 1 / 1 | 9754 | 0.014 | 55.0 |
| docs_vs_app | 1 / 1 | 8331 | 0.013 | 50.9 |
| multi_source | 1 / 1 | 2796 | 0.005 | 20.7 |
| try_only | 1 / 1 | 6248 | 0.01 | 44.0 |
| unknown | 0 / 1 | 3692 | 0.009 | 28.8 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q02 | multi_source | yes | answered |  | no | 7 | 2796 | 0.005 | 20.7 |
| Q13 | as_of_r1 | yes | answered |  | no | 7 | 3605 | 0.006 | 28.0 |
| Q18 | changed | yes | answered |  | no | 14 | 9754 | 0.014 | 55.0 |
| Q22 | docs_vs_app | yes | answered |  | no | 13 | 8331 | 0.013 | 50.9 |
| Q33 | try_only | yes | answered |  | no | 15 | 6248 | 0.010 | 44.0 |
| Q41 | unknown | no | needs_human |  | no | 12 | 3692 | 0.009 | 28.8 |

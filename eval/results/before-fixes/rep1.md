# Run rep1

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 1 / 1 | 2734 | 0.005 | 23.6 |
| changed | 0 / 1 | 11592 | 0.019 | 75.5 |
| docs_vs_app | 1 / 1 | 9982 | 0.017 | 64.5 |
| multi_source | 1 / 1 | 3401 | 0.005 | 24.1 |
| try_only | 0 / 1 | 4754 | 0.01 | 36.5 |
| unknown | 0 / 1 | 2941 | 0.01 | 26.8 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q02 | multi_source | yes | answered |  | no | 8 | 3401 | 0.005 | 24.1 |
| Q13 | as_of_r1 | yes | answered |  | no | 7 | 2734 | 0.005 | 23.6 |
| Q18 | changed | no | answered | reading still works in v28.4.0 | no | 24 | 11592 | 0.019 | 75.5 |
| Q22 | docs_vs_app | yes | answered |  | no | 18 | 9982 | 0.017 | 64.5 |
| Q33 | try_only | no | answered | both labels attached | yes | 9 | 4754 | 0.010 | 36.5 |
| Q41 | unknown | no | needs_human |  | no | 11 | 2941 | 0.010 | 26.8 |

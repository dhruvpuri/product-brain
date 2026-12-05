# Run rep2

| kind | correct / total | mean output tokens | mean cost USD | mean seconds |
|---|---|---|---|---|
| as_of_r1 | 1 / 1 | 4792 | 0.007 | 31.7 |
| changed | 1 / 1 | 9585 | 0.016 | 56.8 |
| docs_vs_app | 1 / 1 | 10893 | 0.015 | 62.8 |
| multi_source | 1 / 1 | 4163 | 0.007 | 26.6 |
| try_only | 0 / 1 | 2865 | 0.006 | 21.7 |
| unknown | 0 / 1 | 6886 | 0.014 | 44.2 |

| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |
|---|---|---|---|---|---|---|---|---|---|
| Q02 | multi_source | yes | answered |  | no | 8 | 4163 | 0.007 | 26.6 |
| Q13 | as_of_r1 | yes | answered |  | no | 8 | 4792 | 0.007 | 31.7 |
| Q18 | changed | yes | answered |  | no | 17 | 9585 | 0.016 | 56.8 |
| Q22 | docs_vs_app | yes | answered |  | no | 20 | 10893 | 0.015 | 62.8 |
| Q33 | try_only | no | answered | both labels attached | yes | 8 | 2865 | 0.006 | 21.7 |
| Q41 | unknown | no | needs_human |  | no | 22 | 6886 | 0.014 | 44.2 |

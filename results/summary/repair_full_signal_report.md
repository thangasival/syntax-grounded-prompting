# Second Pilot Signal Report

## Track-level summary

| task_type   | prompt_strategy           |   n |   pass_at_1 |   parse_success |   avg_structural_conformance |   avg_missing_nodes |   avg_total_tokens |
|:------------|:--------------------------|----:|------------:|----------------:|-----------------------------:|--------------------:|-------------------:|
| python      | sgp_observable_repair     | 596 |    0.526846 |        0.979866 |                     0.972028 |            0.186242 |           1113.28  |
| python      | sgp_repair                | 597 |    0.552764 |        0.979899 |                   nan        |            0        |            682.459 |
| python      | structured_cot_repair     | 594 |    0.525253 |        0.979798 |                   nan        |            0        |            802.485 |
| python      | vanilla_repair            | 613 |    0.486134 |        0.982055 |                   nan        |            0        |            716.189 |
| sql         | sql_sgp_observable_repair | 112 |    0.205357 |        1        |                     1        |            0        |            726.482 |
| sql         | sql_sgp_repair            | 111 |    0.135135 |        1        |                   nan        |            0        |            581.099 |
| sql         | sql_structured_cot_repair | 163 |    0.245399 |        0.932515 |                   nan        |            0        |            490.092 |
| sql         | sql_vanilla_repair        | 130 |    0.107692 |        1        |                   nan        |            0        |            385.215 |


## Dataset/model-level summary

| task_type   | dataset       | model_run_name    | prompt_strategy           |   n |   pass_at_1 |   parse_success |   avg_structural_conformance |   avg_missing_nodes |   avg_required_nodes |   avg_total_tokens |
|:------------|:--------------|:------------------|:--------------------------|----:|------------:|----------------:|-----------------------------:|--------------------:|---------------------:|-------------------:|
| python      | humaneval     | anthropic_haiku45 | sgp_observable_repair     |  16 |   0.5625    |        1        |                     0.922563 |           0.6875    |              8.625   |           1777.88  |
| python      | humaneval     | anthropic_haiku45 | sgp_repair                |   9 |   0.666667  |        1        |                   nan        |           0         |              0       |           1105.67  |
| python      | humaneval     | anthropic_haiku45 | structured_cot_repair     |   7 |   0.428571  |        0.857143 |                   nan        |           0         |              0       |           1109     |
| python      | humaneval     | anthropic_haiku45 | vanilla_repair            |   8 |   0.625     |        1        |                   nan        |           0         |              0       |            995.5   |
| python      | humaneval     | anthropic_sonnet5 | sgp_observable_repair     |   4 |   1         |        1        |                     0.958333 |           0.25      |              7.5     |           1858.25  |
| python      | humaneval     | anthropic_sonnet5 | sgp_repair                |   4 |   1         |        1        |                   nan        |           0         |              0       |           1195.75  |
| python      | humaneval     | anthropic_sonnet5 | structured_cot_repair     |   3 |   0.666667  |        1        |                   nan        |           0         |              0       |           2094.33  |
| python      | humaneval     | openai_gpt54mini  | sgp_observable_repair     |  14 |   0.214286  |        1        |                     0.985714 |           0.0714286 |              6.21429 |            839.286 |
| python      | humaneval     | openai_gpt54mini  | sgp_repair                |  18 |   0.5       |        1        |                   nan        |           0         |              0       |            583.111 |
| python      | humaneval     | openai_gpt54mini  | structured_cot_repair     |  16 |   0.5       |        1        |                   nan        |           0         |              0       |            599.438 |
| python      | humaneval     | openai_gpt54mini  | vanilla_repair            |  19 |   0.473684  |        1        |                   nan        |           0         |              0       |            559.474 |
| python      | mbpp          | anthropic_haiku45 | sgp_observable_repair     | 219 |   0.452055  |        0.96347  |                     0.971656 |           0.187215  |              7.24201 |           1380.67  |
| python      | mbpp          | anthropic_haiku45 | sgp_repair                | 217 |   0.451613  |        0.967742 |                   nan        |           0         |              0       |            747.143 |
| python      | mbpp          | anthropic_haiku45 | structured_cot_repair     | 222 |   0.5       |        0.968468 |                   nan        |           0         |              0       |           1022.78  |
| python      | mbpp          | anthropic_haiku45 | vanilla_repair            | 220 |   0.522727  |        0.968182 |                   nan        |           0         |              0       |            962.248 |
| python      | mbpp          | anthropic_sonnet5 | sgp_observable_repair     | 119 |   0.756303  |        0.966387 |                     0.967695 |           0.218487  |              5.95798 |           1537.84  |
| python      | mbpp          | anthropic_sonnet5 | sgp_repair                | 119 |   0.756303  |        0.957983 |                   nan        |           0         |              0       |           1026.59  |
| python      | mbpp          | anthropic_sonnet5 | structured_cot_repair     | 105 |   0.771429  |        0.961905 |                   nan        |           0         |              0       |           1100.63  |
| python      | mbpp          | anthropic_sonnet5 | vanilla_repair            | 118 |   0.79661   |        0.966102 |                   nan        |           0         |              0       |            864.452 |
| python      | mbpp          | openai_gpt54mini  | sgp_observable_repair     | 224 |   0.486607  |        1        |                     0.977204 |           0.138393  |              6.41964 |            598.603 |
| python      | mbpp          | openai_gpt54mini  | sgp_repair                | 230 |   0.534783  |        1        |                   nan        |           0         |              0       |            433.622 |
| python      | mbpp          | openai_gpt54mini  | structured_cot_repair     | 241 |   0.443983  |        1        |                   nan        |           0         |              0       |            466.116 |
| python      | mbpp          | openai_gpt54mini  | vanilla_repair            | 248 |   0.302419  |        1        |                   nan        |           0         |              0       |            438.109 |
| sql         | sql_synthetic | anthropic_haiku45 | sql_sgp_observable_repair |  34 |   0         |        1        |                     1        |           0         |              4.88235 |            620     |
| sql         | sql_synthetic | anthropic_haiku45 | sql_sgp_repair            |  40 |   0.025     |        1        |                   nan        |           0         |              0       |            644.775 |
| sql         | sql_synthetic | anthropic_haiku45 | sql_structured_cot_repair |  60 |   0.233333  |        0.816667 |                   nan        |           0         |              0       |            479.2   |
| sql         | sql_synthetic | anthropic_haiku45 | sql_vanilla_repair        |  42 |   0.0238095 |        1        |                   nan        |           0         |              0       |            341.143 |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_sgp_observable_repair |  60 |   0.383333  |        1        |                     1        |           0         |              4.48333 |            877.883 |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_sgp_repair            |  49 |   0.265306  |        1        |                   nan        |           0         |              0       |            652.286 |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_structured_cot_repair |  63 |   0.396825  |        1        |                   nan        |           0         |              0       |            594.54  |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_vanilla_repair        |  48 |   0.25      |        1        |                   nan        |           0         |              0       |            504.125 |
| sql         | sql_synthetic | openai_gpt54mini  | sql_sgp_observable_repair |  18 |   0         |        1        |                     1        |           0         |              4.33333 |            422.944 |
| sql         | sql_synthetic | openai_gpt54mini  | sql_sgp_repair            |  22 |   0.0454545 |        1        |                   nan        |           0         |              0       |            306.773 |
| sql         | sql_synthetic | openai_gpt54mini  | sql_structured_cot_repair |  40 |   0.025     |        1        |                   nan        |           0         |              0       |            341.925 |
| sql         | sql_synthetic | openai_gpt54mini  | sql_vanilla_repair        |  40 |   0.025     |        1        |                   nan        |           0         |              0       |            288.8   |


## Decision checks


### python


### sql



## Recommendation rules

- Proceed to full JAIR-scale run if SGP-observable improves either Pass@1, structural conformance, repairability, or error-type reduction on harder tasks.

- Do not proceed if SGP only adds tokens without improving correctness, structure, or repair. Revise prompt first.

- Keep UI out of the main paper unless its structured JSON scores are cleaner than Python/SQL results.

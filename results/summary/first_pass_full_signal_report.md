# Second Pilot Signal Report

## Track-level summary

| task_type   | prompt_strategy    |    n |   pass_at_1 |   parse_success |   avg_structural_conformance |   avg_missing_nodes |   avg_total_tokens |
|:------------|:-------------------|-----:|------------:|----------------:|-----------------------------:|--------------------:|-------------------:|
| python      | self_planning      | 1773 |    0.654822 |        0.999436 |                   nan        |           0         |            350.012 |
| python      | sgp                | 1773 |    0.663283 |        1        |                   nan        |           0         |            443.325 |
| python      | sgp_observable     | 1773 |    0.663847 |        0.999436 |                     0.949877 |           0.345742  |            503.619 |
| python      | structured_cot     | 1773 |    0.664975 |        0.999436 |                   nan        |           0         |            386.091 |
| python      | vanilla            | 1773 |    0.654258 |        0.999436 |                   nan        |           0         |            334.624 |
| sql         | sql_sgp            |  360 |    0.691667 |        0.997222 |                   nan        |           0         |            333.097 |
| sql         | sql_sgp_observable |  360 |    0.688889 |        1        |                     0.990456 |           0.0527778 |            365.589 |
| sql         | sql_structured_cot |  360 |    0.547222 |        0.922222 |                   nan        |           0         |            339.431 |
| sql         | sql_vanilla        |  360 |    0.638889 |        1        |                   nan        |           0         |            245.586 |


## Dataset/model-level summary

| task_type   | dataset       | model_run_name    | prompt_strategy    |   n |   pass_at_1 |   parse_success |   avg_structural_conformance |   avg_missing_nodes |   avg_required_nodes |   avg_total_tokens |
|:------------|:--------------|:------------------|:-------------------|----:|------------:|----------------:|-----------------------------:|--------------------:|---------------------:|-------------------:|
| python      | humaneval     | anthropic_haiku45 | self_planning      | 164 |    0.963415 |        1        |                   nan        |          0          |              0       |            503.555 |
| python      | humaneval     | anthropic_haiku45 | sgp                | 164 |    0.945122 |        1        |                   nan        |          0          |              0       |            605.476 |
| python      | humaneval     | anthropic_haiku45 | sgp_observable     | 164 |    0.902439 |        1        |                     0.940172 |          0.493902   |              8.07927 |            716.402 |
| python      | humaneval     | anthropic_haiku45 | structured_cot     | 164 |    0.957317 |        1        |                   nan        |          0          |              0       |            488.409 |
| python      | humaneval     | anthropic_haiku45 | vanilla            | 164 |    0.95122  |        1        |                   nan        |          0          |              0       |            470.427 |
| python      | humaneval     | anthropic_sonnet5 | self_planning      | 164 |    0.987805 |        1        |                   nan        |          0          |              0       |            453.976 |
| python      | humaneval     | anthropic_sonnet5 | sgp                | 164 |    0.97561  |        1        |                   nan        |          0          |              0       |            651.085 |
| python      | humaneval     | anthropic_sonnet5 | sgp_observable     | 164 |    0.97561  |        1        |                     0.959277 |          0.310976   |              7.73171 |            706.146 |
| python      | humaneval     | anthropic_sonnet5 | structured_cot     | 164 |    0.981707 |        1        |                   nan        |          0          |              0       |            496.293 |
| python      | humaneval     | anthropic_sonnet5 | vanilla            | 164 |    1        |        1        |                   nan        |          0          |              0       |            417.793 |
| python      | humaneval     | openai_gpt54mini  | self_planning      | 164 |    0.902439 |        1        |                   nan        |          0          |              0       |            311.817 |
| python      | humaneval     | openai_gpt54mini  | sgp                | 164 |    0.890244 |        1        |                   nan        |          0          |              0       |            414.884 |
| python      | humaneval     | openai_gpt54mini  | sgp_observable     | 164 |    0.914634 |        1        |                     0.954094 |          0.27439    |              6.2561  |            404.396 |
| python      | humaneval     | openai_gpt54mini  | structured_cot     | 164 |    0.902439 |        1        |                   nan        |          0          |              0       |            328.433 |
| python      | humaneval     | openai_gpt54mini  | vanilla            | 164 |    0.884146 |        1        |                   nan        |          0          |              0       |            293.5   |
| python      | mbpp          | anthropic_haiku45 | self_planning      | 427 |    0.487119 |        1        |                   nan        |          0          |              0       |            425.356 |
| python      | mbpp          | anthropic_haiku45 | sgp                | 427 |    0.491803 |        1        |                   nan        |          0          |              0       |            423.766 |
| python      | mbpp          | anthropic_haiku45 | sgp_observable     | 427 |    0.487119 |        1        |                     0.966204 |          0.248244   |              7.30211 |            507.719 |
| python      | mbpp          | anthropic_haiku45 | structured_cot     | 427 |    0.480094 |        1        |                   nan        |          0          |              0       |            470.169 |
| python      | mbpp          | anthropic_haiku45 | vanilla            | 427 |    0.484778 |        0.997658 |                   nan        |          0          |              0       |            406.351 |
| python      | mbpp          | anthropic_sonnet5 | self_planning      | 427 |    0.735363 |        0.997658 |                   nan        |          0          |              0       |            342.81  |
| python      | mbpp          | anthropic_sonnet5 | sgp                | 427 |    0.721311 |        1        |                   nan        |          0          |              0       |            492.276 |
| python      | mbpp          | anthropic_sonnet5 | sgp_observable     | 427 |    0.721311 |        0.997658 |                     0.946139 |          0.379391   |              7.04684 |            589.288 |
| python      | mbpp          | anthropic_sonnet5 | structured_cot     | 427 |    0.754098 |        1        |                   nan        |          0          |              0       |            408.41  |
| python      | mbpp          | anthropic_sonnet5 | vanilla            | 427 |    0.723653 |        1        |                   nan        |          0          |              0       |            306.593 |
| python      | mbpp          | openai_gpt54mini  | self_planning      | 427 |    0.400468 |        1        |                   nan        |          0          |              0       |            197.639 |
| python      | mbpp          | openai_gpt54mini  | sgp                | 427 |    0.461358 |        1        |                   nan        |          0          |              0       |            282.782 |
| python      | mbpp          | openai_gpt54mini  | sgp_observable     | 427 |    0.47541  |        1        |                     0.935838 |          0.393443   |              6.37002 |            292.447 |
| python      | mbpp          | openai_gpt54mini  | structured_cot     | 427 |    0.435597 |        0.997658 |                   nan        |          0          |              0       |            220.215 |
| python      | mbpp          | openai_gpt54mini  | vanilla            | 427 |    0.419204 |        1        |                   nan        |          0          |              0       |            222.621 |
| sql         | sql_synthetic | anthropic_haiku45 | sql_sgp            | 120 |    0.666667 |        1        |                   nan        |          0          |              0       |            298.508 |
| sql         | sql_synthetic | anthropic_haiku45 | sql_sgp_observable | 120 |    0.716667 |        1        |                     0.973036 |          0.15       |              4.3     |            329.125 |
| sql         | sql_synthetic | anthropic_haiku45 | sql_structured_cot | 120 |    0.5      |        0.766667 |                   nan        |          0          |              0       |            408.625 |
| sql         | sql_synthetic | anthropic_haiku45 | sql_vanilla        | 120 |    0.65     |        1        |                   nan        |          0          |              0       |            227.392 |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_sgp            | 120 |    0.591667 |        0.991667 |                   nan        |          0          |              0       |            450.083 |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_sgp_observable | 120 |    0.5      |        1        |                     0.998333 |          0.00833333 |              4.04167 |            509.925 |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_structured_cot | 120 |    0.475    |        1        |                   nan        |          0          |              0       |            384.458 |
| sql         | sql_synthetic | anthropic_sonnet5 | sql_vanilla        | 120 |    0.6      |        1        |                   nan        |          0          |              0       |            318.783 |
| sql         | sql_synthetic | openai_gpt54mini  | sql_sgp            | 120 |    0.816667 |        1        |                   nan        |          0          |              0       |            250.7   |
| sql         | sql_synthetic | openai_gpt54mini  | sql_sgp_observable | 120 |    0.85     |        1        |                     1        |          0          |              4.01667 |            257.717 |
| sql         | sql_synthetic | openai_gpt54mini  | sql_structured_cot | 120 |    0.666667 |        1        |                   nan        |          0          |              0       |            225.208 |
| sql         | sql_synthetic | openai_gpt54mini  | sql_vanilla        | 120 |    0.666667 |        1        |                   nan        |          0          |              0       |            190.583 |


## Decision checks


### python

- SGP-like vs vanilla Pass@1 delta: 1.0 percentage points.
- SGP-like vs vanilla parse-success delta: 0.0 percentage points.
- SGP-like structural conformance: 95.0%.
- SGP-like average missing required nodes: 0.35.

### sql

- SGP-like vs vanilla Pass@1 delta: 5.0 percentage points.
- SGP-like vs vanilla parse-success delta: 0.0 percentage points.
- SGP-like structural conformance: 99.0%.
- SGP-like average missing required nodes: 0.05.


## Recommendation rules

- Proceed to full JAIR-scale run if SGP-observable improves either Pass@1, structural conformance, repairability, or error-type reduction on harder tasks.

- Do not proceed if SGP only adds tokens without improving correctness, structure, or repair. Revise prompt first.

- Keep UI out of the main paper unless its structured JSON scores are cleaner than Python/SQL results.

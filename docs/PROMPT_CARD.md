# Prompt Card

## Prompt families

- `vanilla`: direct code or SQL generation.
- `structured_cot`: structured reasoning before code/query output.
- `self_planning`: planning before implementation.
- `sgp`: syntax-grounded prompt with expected structural scaffold.
- `sgp_observable`: syntax-grounded prompt requiring observable structural sections.
- repair variants: one-shot repair prompts using failed output and test/error feedback.

## Output extraction

The evaluator extracts code or SQL from fenced blocks, `CODE:`/`SQL:` sections, or raw generated text. Extraction rules are implemented in `src/sgp/extract.py`.

## Structural conformance

For observable SGP variants, required structural elements are compared to extracted code/query structure. The structural score is reported separately from execution correctness.

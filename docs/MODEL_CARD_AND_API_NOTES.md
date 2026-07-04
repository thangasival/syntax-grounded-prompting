# Model and API Notes

## Providers

The pipeline supports OpenAI and Anthropic provider adapters through environment variables:

- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`

## Model configuration

Exact model IDs are stored in `configs/models.yaml` during an experiment. A safe public template is provided in `configs/models.example.yaml`.

## Reproducibility caveat

Hosted LLMs can change over time. Report model IDs, API dates, sampling settings, and any provider-side API failures. Re-running the experiment later may not produce bit-identical outputs.

## Secret handling

Never commit `.env`, API keys, request headers, billing metadata, or full provider account logs.

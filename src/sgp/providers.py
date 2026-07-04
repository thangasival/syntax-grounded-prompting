from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

try:
    from tenacity import retry, stop_after_attempt, wait_exponential
except ImportError:  # Allows dry-run before installing requirements.
    def retry(*args, **kwargs):
        def decorator(fn):
            return fn
        return decorator
    def stop_after_attempt(*args, **kwargs):
        return None
    def wait_exponential(*args, **kwargs):
        return None

SYSTEM_PROMPT = (
    "You are a careful code-generation model participating in a controlled research experiment. "
    "Follow the user's requested output format exactly."
)


@dataclass
class GenerationResult:
    text: str
    provider: str
    model: str
    latency_seconds: float
    raw: dict[str, Any]


class ProviderError(RuntimeError):
    pass


class BaseProvider:
    def generate(self, prompt: str, model_cfg: dict[str, Any]) -> GenerationResult:
        raise NotImplementedError


class DryRunProvider(BaseProvider):
    def generate(self, prompt: str, model_cfg: dict[str, Any]) -> GenerationResult:
        if 'UI_SPEC:' in prompt or 'screen specification' in prompt.lower():
            text = (
                'UI_SPEC:\n'
                '{"screen_name": "Dry Run Screen", "screen_purpose": "Validate logging only", '
                '"components": ["TextInput", "Button", "ErrorMessage"], '
                '"layout": {"type": "single_column"}, '
                '"user_actions": ["submit"], '
                '"validation_rules": ["required fields"], '
                '"interaction_states": ["default", "loading", "error"], '
                '"accessibility": ["labels", "keyboard_navigation", "error_feedback"]}'
            )
        elif 'SQL_PLAN:' in prompt:
            text = 'SQL_PLAN:\n- SELECT\n\nSQL:\nSELECT 1;'
        elif 'SQL:' in prompt or 'SQL query' in prompt:
            text = 'SQL:\nSELECT 1;'
        elif 'AST_PLAN:' in prompt:
            text = (
                "AST_PLAN:\n"
                "- FunctionDef\n"
                "- arguments\n"
                "- Return\n\n"
                "CODE:\n```python\n"
                "def placeholder_function(*args, **kwargs):\n"
                "    # dry-run placeholder; not intended to pass tests\n"
                "    return None\n"
                "```"
            )
        else:
            text = (
                "def placeholder_function(*args, **kwargs):\n"
                "    # dry-run placeholder; not intended to pass tests\n"
                "    return None\n"
            )
        return GenerationResult(text=text, provider='dry_run', model=model_cfg.get('model', 'dry_run'), latency_seconds=0.0, raw={})


class OpenAIProvider(BaseProvider):
    @retry(wait=wait_exponential(multiplier=1, min=1, max=30), stop=stop_after_attempt(4))
    def generate(self, prompt: str, model_cfg: dict[str, Any]) -> GenerationResult:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ProviderError('Install openai package.') from exc

        api_key = os.getenv(model_cfg.get('api_key_env', 'OPENAI_API_KEY'))
        if not api_key:
            raise ProviderError(f"Missing API key env var: {model_cfg.get('api_key_env', 'OPENAI_API_KEY')}")

        client = OpenAI(api_key=api_key)
        start = time.time()
        kwargs: dict[str, Any] = {
            'model': model_cfg['model'],
            'input': [
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': prompt},
            ],
            'max_output_tokens': int(model_cfg.get('max_output_tokens', 2048)),
        }
        # Some latest OpenAI reasoning models ignore or restrict temperature/top_p.
        if model_cfg.get('temperature') is not None:
            kwargs['temperature'] = float(model_cfg.get('temperature'))
        if model_cfg.get('top_p') is not None:
            kwargs['top_p'] = float(model_cfg.get('top_p'))

        resp = client.responses.create(**kwargs)
        latency = time.time() - start
        text = getattr(resp, 'output_text', '') or ''
        raw = resp.model_dump() if hasattr(resp, 'model_dump') else {}
        return GenerationResult(text=text, provider='openai', model=model_cfg['model'], latency_seconds=latency, raw=raw)


class AnthropicProvider(BaseProvider):
    @retry(wait=wait_exponential(multiplier=1, min=1, max=30), stop=stop_after_attempt(4))
    def generate(self, prompt: str, model_cfg: dict[str, Any]) -> GenerationResult:
        try:
            from anthropic import Anthropic
        except ImportError as exc:
            raise ProviderError('Install anthropic package.') from exc

        api_key = os.getenv(model_cfg.get('api_key_env', 'ANTHROPIC_API_KEY'))
        if not api_key:
            raise ProviderError(f"Missing API key env var: {model_cfg.get('api_key_env', 'ANTHROPIC_API_KEY')}")

        client = Anthropic(api_key=api_key)
        start = time.time()
        kwargs: dict[str, Any] = {
            'model': model_cfg['model'],
            'system': SYSTEM_PROMPT,
            'messages': [{'role': 'user', 'content': prompt}],
            'max_tokens': int(model_cfg.get('max_output_tokens', 2048)),
        }
        # Sampling controls are model-dependent (some current Claude models reject
        # temperature/top_p outright), so an absent YAML key must mean "do not send
        # this API parameter" rather than fall back to a default value.
        if model_cfg.get('temperature') is not None:
            kwargs['temperature'] = float(model_cfg['temperature'])
        if model_cfg.get('top_p') is not None:
            kwargs['top_p'] = float(model_cfg['top_p'])

        resp = client.messages.create(**kwargs)
        latency = time.time() - start
        parts = []
        for block in getattr(resp, 'content', []) or []:
            if getattr(block, 'type', None) == 'text':
                parts.append(getattr(block, 'text', ''))
        raw = resp.model_dump() if hasattr(resp, 'model_dump') else {}
        return GenerationResult(text='\n'.join(parts), provider='anthropic', model=model_cfg['model'], latency_seconds=latency, raw=raw)


def provider_for(model_cfg: dict[str, Any], dry_run: bool = False) -> BaseProvider:
    if dry_run:
        return DryRunProvider()
    provider = model_cfg.get('provider')
    if provider == 'openai':
        return OpenAIProvider()
    if provider == 'anthropic':
        return AnthropicProvider()
    raise ProviderError(f"Unsupported provider: {provider}")

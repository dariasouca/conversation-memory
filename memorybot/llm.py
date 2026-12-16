"""Talking to the model.

The rest of the code only uses two methods, so the model or provider can be
swapped in one place:

  chat(system, messages) -> str     a normal reply
  json(system, prompt, schema) -> dict   a reply in a fixed JSON shape

FakeLLM gives valid but empty answers, so the whole pipeline can be tested
without an API key and without spending money.
"""

import json
import os

ANSWER_MODEL = os.environ.get("MEMORYBOT_ANSWER_MODEL", "claude-opus-5-5")
# CONNECT and UPDATE are small, simple jobs (see DESIGN.md, "Cost").
HELPER_MODEL = os.environ.get("MEMORYBOT_HELPER_MODEL", "claude-haiku-5-5")

# Models that support server-side fallback when a request is declined.
FALLBACK_MODELS = {"claude-opus-5-5", "claude-opus-5", "claude-fable-5-1", "claude-fable-5-2", "claude-sonnet-5-5"}


class ModelError(RuntimeError):
    pass


class ClaudeLLM:
    def __init__(self, model: str, effort: str | None = None, client=None):
        import anthropic

        self.model = model
        self.effort = effort
        # The key is read from MEMORY_API_KEY or MEMORYBOT_API_KEY if set,
        # otherwise from ANTHROPIC_API_KEY.
        key = os.environ.get("MEMORY_API_KEY") or os.environ.get("MEMORYBOT_API_KEY") or None
        self.client = client or anthropic.Anthropic(api_key=key)

    def chat(self, system: str, messages: list[dict]) -> str:
        return self._create(system=system, messages=messages)

    def json(self, system: str, prompt: str, schema: dict) -> dict:
        text = self._create(
            system=system,
            messages=[{"role": "user", "content": prompt}],
            format={"type": "json_schema", "schema": schema},
        )
        return json.loads(text)

    def _create(self, system: str, messages: list[dict], format: dict | None = None) -> str:
        output_config = {}
        if self.effort:
            output_config["effort"] = self.effort
        if format:
            output_config["format"] = format
        request = dict(model=self.model, max_tokens=16000, system=system, messages=messages)
        if output_config:
            request["output_config"] = output_config

        if self.model in FALLBACK_MODELS:
            response = self.client.beta.messages.create(
                betas=["server-side-fallback-2026-07-01"], fallbacks="default", **request
            )
        else:
            response = self.client.messages.create(**request)

        if response.stop_reason == "refusal":
            raise ModelError(f"The model declined this request ({self.model}).")
        if response.stop_reason == "max_tokens":
            raise ModelError(f"The reply was cut off at max_tokens ({self.model}).")
        return "".join(block.text for block in response.content if block.type == "text")


class FakeLLM:
    """Stands in for a real model in tests and dry runs."""

    def __init__(self, reply: str = "(fake reply)"):
        self.reply = reply
        self.calls: list[str] = []  # which method was called, for tests

    def chat(self, system: str, messages: list[dict]) -> str:
        self.calls.append("chat")
        return self.reply

    def json(self, system: str, prompt: str, schema: dict) -> dict:
        self.calls.append("json")
        return _empty_from_schema(schema)


def _empty_from_schema(schema: dict):
    """The smallest value that matches a JSON schema: [] for lists, first enum option, etc."""
    kind = schema.get("type")
    if "enum" in schema:
        return schema["enum"][0]
    if kind == "object":
        return {key: _empty_from_schema(sub) for key, sub in schema["properties"].items()}
    return {"array": [], "string": "", "boolean": False, "integer": 0, "number": 0}[kind]

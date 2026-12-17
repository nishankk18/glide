"""OpenAI-compatible Chat Completions streaming: Ollama, LM Studio, vLLM, any
server that speaks /v1/chat/completions. OpenRouter subclasses this."""

from __future__ import annotations

import httpx

from typing import AsyncIterator, Sequence
from urllib.parse import urlsplit

from ..commands import model_space
from ..config import _is_loopback
from ..redact import redact
from ._http import sse_json
from .base import Frame, Message, ProviderError, StreamTiming, ToolSpec

OLLAMA_PORT = 11434
# Thinking off on Ollama. /v1/chat/completions reads `reasoning_effort`
# ("none" turns thinking off; GPT-OSS maps it to "low"); the native /api/chat
# reads `think`. Ollama ignores fields it does not know, so both are sent and
# whichever this Ollama version reads takes effect.
OLLAMA_THINK_OFF = {"reasoning_effort": "none", "think": False}


def build_payload(model: str, messages: list[Message], images: Sequence[Frame], max_tokens: int) -> dict:
    out: list[dict] = [{"role": m.role, "content": m.content} for m in messages]
    if images:
        if not out or out[-1]["role"] != "user":
            out.append({"role": "user", "content": ""})
        text = out[-1]["content"]
        parts: list[dict] = [{"type": "image_url", "image_url": {"url": f.data_url()}} for f in images]
        if text:
            parts.append({"type": "text", "text": text})
        out[-1]["content"] = parts
    return {
        "model": model,
        "messages": out,
        "stream": True,
        "max_tokens": max_tokens,
        "temperature": 0.2,
        "stream_options": {"include_usage": True},
    }


class OpenAICompatibleProvider:
    supports_images = True
    supports_audio_in = False
    vendor = "openai-compatible"

    def __init__(
        self, model: str, api_key: str | None, base_url: str, vendor: str | None = None, think_off: bool = False
    ):
        if vendor:
            self.vendor = vendor
        # Ollama thinking models spend seconds thinking before the first
        # command line; off unless config keeps it on (is_ollama, create).
        self.think_off = think_off
        self.model = model
        self.name = f"{self.vendor}:{model}"
        self._key = api_key
        self.base_url = base_url
        self.timing = StreamTiming()
        # One endpoint, many vendors' models: Gemini models (e.g. OpenRouter's
        # google/gemini-*) point on a 0-1000 grid, the rest in pixels.
        self.coordinate_space = model_space(model)

    def headers(self) -> dict[str, str]:
        h = {"content-type": "application/json"}
        if self._key:
            h["authorization"] = f"Bearer {self._key}"
        return h

    def payload(self, messages: list[Message], images: Sequence[Frame], max_tokens: int) -> dict:
        p = build_payload(self.model, messages, images, max_tokens)
        if self.think_off:
            p.update(OLLAMA_THINK_OFF)
        if self.vendor in ("ollama", "lmstudio", "vllm"):
            # A model on this computer: the same screen should get the same
            # plan. With some randomness a 27B model now and then wrote blind
            # pixel clicks where it otherwise named the element.
            p["temperature"] = 0
        return p

    async def stream(
        self,
        messages: list[Message],
        *,
        images: Sequence[Frame] = (),
        tools: Sequence[ToolSpec] = (),
        max_tokens: int = 800,
    ) -> AsyncIterator[str]:
        if not self.base_url:
            raise ProviderError(f"no base URL for {self.vendor}")
        self.timing = StreamTiming()
        try:
            async for ev in sse_json(
                f"{self.base_url}/chat/completions",
                headers=self.headers(),
                payload=self.payload(messages, images, max_tokens),
                timing=self.timing,
                base_url=self.base_url,
            ):
                if "error" in ev:
                    err = ev["error"]
                    msg = err.get("message", "") if isinstance(err, dict) else str(err)
                    raise ProviderError(f"{self.vendor} error: {redact(msg)[:200]}")
                for choice in ev.get("choices") or []:
                    text = (choice.get("delta") or {}).get("content")
                    if text:
                        self.timing.mark_token()
                        yield text
                usage = ev.get("usage")
                if usage:
                    self.timing.input_tokens = usage.get("prompt_tokens")
                    self.timing.output_tokens = usage.get("completion_tokens")
        except httpx.ConnectError as exc:
            # A model server on this computer that is not running: say that, not "ConnectError".
            if self.vendor == "ollama":
                raise ProviderError(
                    f"Ollama is not running at {self.base_url}. Open the Ollama app or run `ollama serve`, then try again."
                ) from exc
            raise ProviderError(
                f"nothing answers at {self.base_url} ({self.vendor}). Start that server, then try again."
            ) from exc
        self.timing.mark_done()


def is_ollama(vendor: str, base_url: str) -> bool:
    """The `ollama:` spec, or any compatible spec at Ollama's port on this Mac."""
    if vendor == "ollama":
        return True
    try:
        parts = urlsplit(base_url)
        return parts.port == OLLAMA_PORT and _is_loopback(parts.hostname)
    except ValueError:
        return False


def _prime_file(model: str, data_dir: str):
    from pathlib import Path

    return Path(data_dir) / ("prime-" + "".join(c if c.isalnum() else "-" for c in model) + ".txt")


def remember_prompt(model: str, prompt: str, data_dir: str) -> None:
    """Save the planner instructions last sent to a local model, so the next
    start can read them into the model before the first request."""
    f = _prime_file(model, data_dir)
    try:
        if not f.exists() or f.read_text() != prompt:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(prompt)
    except OSError:
        pass


async def keep_warm(model: str, base_url: str, data_dir: str = "", every: float = 240.0, post=None) -> None:
    """Keep an Ollama model loaded while the brain runs: Ollama unloads an idle
    model after 5 minutes, and the next request then waits 15 to 20 seconds
    for the reload. An empty generate call loads it and resets that timer.
    Once, at start, the saved planner instructions are read into the model:
    a freshly loaded model otherwise spends about 12 seconds on them during
    the first request. Failures are ignored: the real request reports a
    stopped Ollama."""
    import asyncio

    import httpx

    root = base_url.rstrip("/").removesuffix("/v1")

    async def _post(prime: str = ""):
        async with httpx.AsyncClient(timeout=120) as c:
            await c.post(f"{root}/api/generate", json={"model": model, "keep_alive": "10m"})
            if prime:
                body = {
                    "model": model,
                    "messages": [{"role": "system", "content": prime}, {"role": "user", "content": "ok"}],
                    "max_tokens": 1,
                    "temperature": 0,
                    **OLLAMA_THINK_OFF,
                }
                await c.post(f"{root}/v1/chat/completions", json=body)

    prime = ""
    if data_dir:
        try:
            prime = _prime_file(model, data_dir).read_text()
        except OSError:
            pass
    while True:
        try:
            await (post(prime) if post else _post(prime))
        except Exception:  # noqa: BLE001
            pass
        prime = ""
        await asyncio.sleep(every)


def create(model: str, config, vendor: str = "openai-compatible") -> OpenAICompatibleProvider:
    key_vendor = vendor if vendor in config.key_envs else "openai-compatible"
    base_url = config.base_url(vendor)
    think_off = is_ollama(vendor, base_url) and not config.ollama_think(model)
    return OpenAICompatibleProvider(model, config.api_key(key_vendor), base_url, vendor=vendor, think_off=think_off)

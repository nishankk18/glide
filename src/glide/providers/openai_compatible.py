"""OpenAI-compatible Chat Completions streaming: Ollama, LM Studio, vLLM, any
server that speaks /v1/chat/completions. OpenRouter subclasses this."""

from __future__ import annotations

import base64
import json

import httpx

from typing import AsyncIterator, Sequence
from urllib.parse import urlsplit

from ..commands import model_space
from ..config import _is_loopback
from ..redact import redact
from . import _http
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


OLLAMA_NUM_BATCH = 64


class _NoNativeAPI(Exception):
    """The server at an ollama: address has no /api/chat."""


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
        self.native = True  # Ollama: use its own API until an address turns out not to have it
        self.model = model
        self.name = f"{self.vendor}:{model}"
        self._key = api_key
        self.base_url = base_url
        self.timing = StreamTiming()
        # One endpoint, many vendors' models: Gemini models (e.g. OpenRouter's
        # google/gemini-*) point on a 0-1000 grid, the rest in pixels.
        self.coordinate_space = model_space(model)

    async def _ollama_native(self, messages: list[Message], images: Sequence[Frame], max_tokens: int):
        """Ollama's own /api/chat. The compatible endpoint cannot set
        `num_batch`, and with its default of 512 every request re-reads the
        last few hundred tokens of the cached prompt: about 4 s on a 27B
        model before the first word, whatever changed. With a small batch
        that falls to about half a second."""
        url = self.base_url.removesuffix("/v1") + "/api/chat"
        msgs: list[dict] = [{"role": m.role, "content": m.content} for m in messages]
        if images:
            if not msgs or msgs[-1]["role"] != "user":
                msgs.append({"role": "user", "content": ""})
            msgs[-1]["images"] = [base64.b64encode(f.jpeg).decode("ascii") for f in images]
        body: dict = {
            "model": self.model,
            "messages": msgs,
            "stream": True,
            "options": {"num_predict": max_tokens, "temperature": 0.2, "num_batch": OLLAMA_NUM_BATCH},
        }
        if self.think_off:
            body["think"] = False
        async with _http.client(self.base_url).stream("POST", url, headers=self.headers(), json=body) as resp:
            self.timing.mark_headers()
            if resp.status_code in (404, 405):
                await resp.aread()
                raise _NoNativeAPI
            if resp.status_code >= 400:
                detail = (await resp.aread()).decode("utf-8", "replace")
                try:
                    detail = str(json.loads(detail).get("error", detail))
                except (ValueError, AttributeError):
                    pass
                raise ProviderError(f"ollama error: {redact(detail)[:200]}")
            answered = False
            async for line in resp.aiter_lines():
                if not line.strip():
                    continue
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                answered = True
                if ev.get("error"):
                    raise ProviderError(f"ollama error: {redact(str(ev['error']))[:200]}")
                text = (ev.get("message") or {}).get("content")
                if text:
                    self.timing.mark_token()
                    yield text
                if ev.get("done"):
                    self.timing.input_tokens = ev.get("prompt_eval_count")
                    self.timing.output_tokens = ev.get("eval_count")
            if not answered:
                raise _NoNativeAPI  # some other server at this address: it did not speak Ollama's format

    def headers(self) -> dict[str, str]:
        h = {"content-type": "application/json"}
        if self._key:
            h["authorization"] = f"Bearer {self._key}"
        return h

    def payload(self, messages: list[Message], images: Sequence[Frame], max_tokens: int) -> dict:
        p = build_payload(self.model, messages, images, max_tokens)
        if self.think_off:
            p.update(OLLAMA_THINK_OFF)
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
        if self.vendor == "ollama" and self.native:
            try:
                async for text in self._ollama_native(messages, images, max_tokens):
                    yield text
                self.timing.mark_done()
                return
            except _NoNativeAPI:
                self.native = False  # not Ollama's own API at this address: the compatible one below
            except httpx.ConnectError as exc:
                raise ProviderError(
                    f"Ollama is not running at {self.base_url}. Open the Ollama app or run `ollama serve`, "
                    "then try again."
                ) from exc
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


def create(model: str, config, vendor: str = "openai-compatible") -> OpenAICompatibleProvider:
    key_vendor = vendor if vendor in config.key_envs else "openai-compatible"
    base_url = config.base_url(vendor)
    think_off = is_ollama(vendor, base_url) and not config.ollama_think(model)
    return OpenAICompatibleProvider(model, config.api_key(key_vendor), base_url, vendor=vendor, think_off=think_off)

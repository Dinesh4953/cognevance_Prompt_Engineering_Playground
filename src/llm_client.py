"""Multi-provider LLM client with Groq, Gemini, OpenAI-compatible, and Demo fallback."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    """Configuration for LLM generation requests."""

    provider: str = "groq"
    model: str = "openai/gpt-oss-20b"
    temperature: float = 0.7
    max_tokens: int = 1024
    top_p: float = 0.95
    system_instruction: str = "You are a helpful, accurate, and concise AI assistant."


@dataclass
class LLMResponse:
    """Standardized response object returned by all providers."""

    text: str
    provider: str
    model: str
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    is_demo: bool = False
    error: str | None = None


DEFAULT_MODELS: dict[str, list[str]] = {
    "groq": [
        "openai/gpt-oss-20b",
        "openai/gpt-oss-120b",
        "qwen/qwen3.8-27b",
    ],
    "gemini": [
        "gemini-2.0-flash",
        "gemini-1.5-flash",
        "gemini-1.5-pro",
    ],
    "openai": [
        "gpt-4o-mini",
        "gpt-4o",
        "gpt-4.1-mini",
    ],
    "demo": [
        "demo-simulator-v1",
    ],
}


def estimate_tokens(text: str) -> int:
    """Rough word-to-token estimator when API usage metadata is unavailable."""
    if not text:
        return 0
    return max(1, int(len(text.split()) * 1.35))


def _available_provider() -> str:
    """Detect the first configured provider from environment variables."""
    preferred = os.getenv("LLM_PROVIDER", "").strip().lower()
    key_map = {
        "groq": "GROQ_API_KEY",
        "gemini": "GEMINI_API_KEY",
        "openai": "OPENAI_API_KEY",
    }
    if preferred in key_map and os.getenv(key_map[preferred]):
        return preferred
    for prov, env_name in key_map.items():
        if os.getenv(env_name):
            return prov
    return "demo"


def _demo_response(prompt: str, config: LLMConfig, technique_hint: str = "") -> str:
    """Generate a deterministic, realistic demo response when no API key is set."""
    lower = prompt.lower()
    sys_note = (
        f"[System role active: {config.system_instruction[:90]}]"
        if config.system_instruction
        else ""
    )
    if "step by step" in lower or "chain-of-thought" in lower or technique_hint == "chain_of_thought":
        return (
            f"{sys_note}\n"
            "Step 1: Identify the core objective and constraints in the prompt.\n"
            "Step 2: Break the problem into verifiable sub-components.\n"
            "Step 3: Synthesize the intermediate findings into a clear conclusion.\n\n"
            f"Final Answer (T={config.temperature}, max_tokens={config.max_tokens}): "
            "Structured reasoning complete. Connect a live API key in .env for real LLM output."
        ).strip()
    if "json" in lower:
        return (
            '{\n  "status": "demo_mode",\n'
            f'  "temperature": {config.temperature},\n'
            '  "summary": "Simulated structured response (set GROQ_API_KEY/GEMINI_API_KEY for live inference)."\n}'
        )
    if "def " in lower or "python" in lower or "code" in lower or "sql" in lower:
        return (
            "```python\n"
            "def solve_task(data: list[str]) -> list[str]:\n"
            '    """Demo generated helper function."""\n'
            "    return [item.strip() for item in data if item and item.strip()]\n"
            "```\n"
            f"_Demo output generated with temperature={config.temperature}, max_tokens={config.max_tokens}._"
        )
    return (
        f"[Demo Simulator | model={config.model} | T={config.temperature}]\n"
        f"{sys_note}\n"
        "Prompt received successfully. Configure `GROQ_API_KEY`, `GEMINI_API_KEY`, or "
        "`OPENAI_API_KEY` in `.env` (or the UI sidebar) to run live model inference."
    ).strip()


class LLMClient:
    """Unified client supporting Groq, Gemini, OpenAI-compatible APIs, and Demo mode."""

    def __init__(self, api_key: str | None = None, base_url: str | None = None) -> None:
        self.override_api_key = api_key
        self.override_base_url = base_url

    def _call_openai_compatible(
        self,
        url: str,
        api_key: str,
        prompt: str,
        config: LLMConfig,
    ) -> dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        messages = []
        if config.system_instruction.strip():
            messages.append({"role": "system", "content": config.system_instruction.strip()})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": config.model,
            "messages": messages,
            "temperature": float(config.temperature),
            "max_tokens": int(config.max_tokens),
            "top_p": float(config.top_p),
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=45)
        resp.raise_for_status()
        return resp.json()

    def _call_gemini(self, api_key: str, prompt: str, config: LLMConfig) -> dict[str, Any]:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{config.model}:generateContent?key={api_key}"
        )
        payload: dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": float(config.temperature),
                "maxOutputTokens": int(config.max_tokens),
                "topP": float(config.top_p),
            },
        }
        if config.system_instruction.strip():
            payload["systemInstruction"] = {
                "parts": [{"text": config.system_instruction.strip()}]
            }
        resp = requests.post(url, json=payload, timeout=45)
        resp.raise_for_status()
        return resp.json()

    def generate(
        self,
        prompt: str,
        config: LLMConfig | None = None,
        technique_hint: str = "",
    ) -> LLMResponse:
        """Execute a prompt against the configured provider with automatic safe fallback."""
        cfg = config or LLMConfig(provider=_available_provider())
        provider = (cfg.provider or _available_provider()).lower()
        start = time.perf_counter()

        if provider == "demo":
            text = _demo_response(prompt, cfg, technique_hint=technique_hint)
            elapsed = (time.perf_counter() - start) * 1000
            pt = estimate_tokens(cfg.system_instruction + " " + prompt)
            ct = estimate_tokens(text)
            return LLMResponse(
                text=text,
                provider="demo",
                model=cfg.model or "demo-simulator-v1",
                latency_ms=round(elapsed, 2),
                prompt_tokens=pt,
                completion_tokens=ct,
                total_tokens=pt + ct,
                is_demo=True,
            )

        try:
            if provider == "groq":
                api_key = self.override_api_key or os.getenv("GROQ_API_KEY", "")
                if not api_key:
                    raise ValueError("GROQ_API_KEY is not set.")
                data = self._call_openai_compatible(
                    "https://api.groq.com/openai/v1/chat/completions",
                    api_key,
                    prompt,
                    cfg,
                )
                msg = data["choices"][0]["message"]
                text = (msg.get("content") or msg.get("reasoning") or "").strip()
                usage = data.get("usage", {})
                pt = int(usage.get("prompt_tokens", estimate_tokens(prompt)))
                ct = int(usage.get("completion_tokens", estimate_tokens(text)))
            elif provider == "openai":
                api_key = self.override_api_key or os.getenv("OPENAI_API_KEY", "")
                if not api_key:
                    raise ValueError("OPENAI_API_KEY is not set.")
                base = (
                    self.override_base_url
                    or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
                ).rstrip("/")
                data = self._call_openai_compatible(
                    f"{base}/chat/completions",
                    api_key,
                    prompt,
                    cfg,
                )
                text = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                pt = int(usage.get("prompt_tokens", estimate_tokens(prompt)))
                ct = int(usage.get("completion_tokens", estimate_tokens(text)))
            elif provider == "gemini":
                api_key = self.override_api_key or os.getenv("GEMINI_API_KEY", "")
                if not api_key:
                    raise ValueError("GEMINI_API_KEY is not set.")
                data = self._call_gemini(api_key, prompt, cfg)
                candidates = data.get("candidates", [])
                text = (
                    candidates[0]["content"]["parts"][0]["text"]
                    if candidates
                    else "No candidate returned."
                )
                usage = data.get("usageMetadata", {})
                pt = int(usage.get("promptTokenCount", estimate_tokens(prompt)))
                ct = int(usage.get("candidatesTokenCount", estimate_tokens(text)))
            else:
                raise ValueError(f"Unsupported provider: {provider}")

            elapsed = (time.perf_counter() - start) * 1000
            return LLMResponse(
                text=text.strip(),
                provider=provider,
                model=cfg.model,
                latency_ms=round(elapsed, 2),
                prompt_tokens=pt,
                completion_tokens=ct,
                total_tokens=pt + ct,
                is_demo=False,
            )
        except Exception as exc:  # noqa: BLE001
            elapsed = (time.perf_counter() - start) * 1000
            fallback = _demo_response(prompt, cfg, technique_hint=technique_hint)
            pt = estimate_tokens(prompt)
            ct = estimate_tokens(fallback)
            return LLMResponse(
                text=fallback,
                provider=f"{provider} (fallback->demo)",
                model=cfg.model,
                latency_ms=round(elapsed, 2),
                prompt_tokens=pt,
                completion_tokens=ct,
                total_tokens=pt + ct,
                is_demo=True,
                error=str(exc),
            )

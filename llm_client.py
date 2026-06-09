"""OpenAI-compatible LLM client for Script Flow Agent.

This module intentionally uses the standard Chat Completions style HTTP API
instead of a provider-specific SDK. It makes the demo easy to connect to
OpenAI, DeepSeek, Kimi/Moonshot, Qwen, Zhipu, Ollama-compatible proxies, or a
private OpenAI-compatible gateway.

No API key is stored in code. Keys should be passed from Streamlit secrets,
`.env`, environment variables, or the password input in the sidebar.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()


PROVIDER_PRESETS: Dict[str, Dict[str, str]] = {
    "OpenAI": {
        "base_url": "https://api.openai.com/v1",
        "env_key": "OPENAI_API_KEY",
        "model": "gpt-4o-mini",
        "help": "OpenAI 官方 API，兼容 /chat/completions。",
    },
    "DeepSeek": {
        "base_url": "https://api.deepseek.com/v1",
        "env_key": "DEEPSEEK_API_KEY",
        "model": "deepseek-chat",
        "help": "DeepSeek OpenAI-compatible API。",
    },
    "Kimi / Moonshot": {
        "base_url": "https://api.moonshot.cn/v1",
        "env_key": "MOONSHOT_API_KEY",
        "model": "moonshot-v1-8k",
        "help": "Kimi / Moonshot OpenAI-compatible API。",
    },
    "Qwen / DashScope Compatible": {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "env_key": "DASHSCOPE_API_KEY",
        "model": "qwen-plus",
        "help": "通义千问 DashScope 兼容模式。",
    },
    "Custom OpenAI-compatible": {
        "base_url": "http://localhost:8000/v1",
        "env_key": "OPENAI_COMPATIBLE_API_KEY",
        "model": "your-model-name",
        "help": "自定义 OpenAI-compatible 服务，例如私有网关、本地代理或模型服务。",
    },
}


@dataclass
class LLMConfig:
    """Runtime configuration for an OpenAI-compatible chat completion call."""

    enabled: bool = False
    provider: str = "OpenAI"
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 12000
    timeout: int = 120
    use_json_response_format: bool = True
    fallback_to_local: bool = True

    @property
    def chat_completions_url(self) -> str:
        return self.base_url.rstrip("/") + "/chat/completions"


def get_preset(provider: str) -> Dict[str, str]:
    """Return provider preset. Unknown providers fall back to Custom."""
    return PROVIDER_PRESETS.get(provider, PROVIDER_PRESETS["Custom OpenAI-compatible"])


def resolve_api_key(provider: str, ui_api_key: str | None = None) -> str:
    """Resolve API key from sidebar input, Streamlit secrets, or env vars.

    Streamlit secrets are read lazily because this module should also work in
    normal Python scripts and tests where Streamlit may not be initialized.
    """
    if ui_api_key and ui_api_key.strip():
        return ui_api_key.strip()

    env_key = get_preset(provider)["env_key"]

    try:
        import streamlit as st  # type: ignore

        secrets_key = st.secrets.get(env_key, "") if hasattr(st, "secrets") else ""
        if secrets_key:
            return str(secrets_key)
    except Exception:
        # Streamlit secrets are optional; falling back to environment variables
        # keeps CLI tests and local scripts simple.
        pass

    return os.getenv(env_key, "")


def call_openai_compatible_chat(messages: List[Dict[str, str]], config: LLMConfig) -> str:
    """Call an OpenAI-compatible /chat/completions endpoint and return content.

    Some providers do not fully support `response_format`. The client first
    tries JSON mode when requested, then retries once without it if the server
    rejects the parameter.
    """
    if not config.api_key:
        raise RuntimeError("缺少 API Key。请在侧边栏输入，或在 .env / 环境变量 / Streamlit secrets 中配置。")

    headers = {
        "Authorization": f"Bearer {config.api_key}",
        "Content-Type": "application/json",
    }
    payload: Dict[str, Any] = {
        "model": config.model,
        "messages": messages,
        "temperature": config.temperature,
        "max_tokens": config.max_tokens,
    }
    if config.use_json_response_format:
        payload["response_format"] = {"type": "json_object"}

    response = requests.post(
        config.chat_completions_url,
        headers=headers,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        timeout=config.timeout,
    )

    if response.status_code >= 400 and "response_format" in payload:
        # Retry once for providers that expose OpenAI-compatible chat but do not
        # implement JSON response_format.
        payload.pop("response_format", None)
        response = requests.post(
            config.chat_completions_url,
            headers=headers,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            timeout=config.timeout,
        )

    if response.status_code >= 400:
        error_text = response.text[:1200]
        raise RuntimeError(f"LLM API 请求失败：HTTP {response.status_code}，响应：{error_text}")

    try:
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as exc:
        raise RuntimeError(f"无法解析 LLM API 响应：{exc}；原始响应：{response.text[:1200]}") from exc

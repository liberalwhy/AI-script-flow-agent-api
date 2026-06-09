"""LLM-powered generation for Script Flow Agent.

The function in this module mirrors the local generator interface: it receives a
`ScriptInput` and returns a `WorkflowReport`. This keeps the Streamlit UI and
Markdown renderer unchanged whether the report is generated locally or by a
large model.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from llm_client import LLMConfig, call_openai_compatible_chat
from models import ScriptInput, WorkflowReport, workflow_report_from_dict
from prompt_templates import build_llm_messages


class LLMGenerationError(RuntimeError):
    """Raised when the LLM call or JSON normalization fails."""


def _strip_code_fence(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json|JSON|text)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    return stripped.strip()


def _extract_json_object(text: str) -> Dict[str, Any]:
    """Parse JSON object from model output.

    The prompt asks the model to output strict JSON. This helper adds a small
    tolerance layer for code fences or explanatory text before/after JSON.
    """
    cleaned = _strip_code_fence(text)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", cleaned)
        if not match:
            raise LLMGenerationError("模型没有返回可解析的 JSON 对象。")
        parsed = json.loads(match.group(0))

    if not isinstance(parsed, dict):
        raise LLMGenerationError("模型返回的 JSON 顶层不是对象。")
    return parsed


def generate_workflow_report_with_llm(user_input: ScriptInput, config: LLMConfig) -> WorkflowReport:
    """Generate a structured WorkflowReport with an OpenAI-compatible LLM."""
    messages: List[Dict[str, str]] = build_llm_messages(user_input.to_dict())
    content = call_openai_compatible_chat(messages, config)
    raw_report = _extract_json_object(content)

    try:
        return workflow_report_from_dict(raw_report)
    except Exception as exc:
        raise LLMGenerationError(f"模型返回 JSON 结构不符合报告格式：{exc}") from exc

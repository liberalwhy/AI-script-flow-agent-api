"""Data models for Script Flow Agent.

The current version uses dataclasses so the demo can run locally without
extra dependencies. If you later need stricter validation, these models can be
migrated to Pydantic or JSON Schema with minimal changes to the app layer.
"""

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class ScriptInput:
    """User input collected from the Streamlit form."""

    project_name: str
    story_synopsis: str
    genre: str
    content_type: str
    protagonist: str
    antagonist: str
    core_hooks: List[str]
    emotional_tone: str
    episode_count: int
    episode_duration: str
    target_audience: str
    reference_style: str
    forbidden_content: str
    focus_areas: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @property
    def core_hooks_text(self) -> str:
        if isinstance(self.core_hooks, list):
            return "、".join([item for item in self.core_hooks if item])
        return str(self.core_hooks)


@dataclass
class WorkflowReport:
    """Structured output returned by the local generator.

    Each field maps to one delivery module in the final Markdown report.
    """

    project_summary: List[Dict[str, str]] = field(default_factory=list)
    story_core: Dict[str, str] = field(default_factory=dict)
    character_relations: List[Dict[str, str]] = field(default_factory=list)
    conflict_breakdown: Dict[str, Any] = field(default_factory=dict)
    trope_analysis: Dict[str, Any] = field(default_factory=dict)
    adaptation_plans: List[Dict[str, Any]] = field(default_factory=list)
    episode_script: Dict[str, Any] = field(default_factory=dict)
    storyboard_prompts: List[Dict[str, str]] = field(default_factory=list)
    production_sop: List[Dict[str, Any]] = field(default_factory=list)
    quality_checklist: List[str] = field(default_factory=list)
    iteration_suggestions: Dict[str, List[str]] = field(default_factory=dict)
    reusable_prompt_templates: List[Dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _as_list_of_dicts(value: Any) -> List[Dict[str, Any]]:
    if isinstance(value, list):
        return [item if isinstance(item, dict) else {"内容": str(item)} for item in value]
    if isinstance(value, dict):
        return [value]
    return []


def _as_dict(value: Any) -> Dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {}


def _as_list_of_strings(value: Any) -> List[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str):
        return [line.strip("- ；;，, ") for line in value.splitlines() if line.strip()]
    return []


def _normalize_episode_script(value: Any) -> Dict[str, Any]:
    script = _as_dict(value)
    scene_rows = script.get("分场剧本", [])
    normalized_scenes: List[Dict[str, Any]] = []
    if isinstance(scene_rows, list):
        for row in scene_rows:
            if not isinstance(row, dict):
                continue
            scene = dict(row)
            scene["对白"] = _as_list_of_strings(scene.get("对白", []))
            normalized_scenes.append(scene)
    script["场景列表"] = _as_list_of_strings(script.get("场景列表", []))
    script["分场剧本"] = normalized_scenes
    return script


def _normalize_iteration_suggestions(value: Any) -> Dict[str, List[str]]:
    data = _as_dict(value)
    normalized: Dict[str, List[str]] = {}
    for key, items in data.items():
        normalized[str(key)] = _as_list_of_strings(items)
    return normalized


def workflow_report_from_dict(data: Dict[str, Any]) -> WorkflowReport:
    """Create WorkflowReport from raw dict returned by an LLM.

    The LLM is instructed to return a strict schema, but this normalizer keeps
    the app resilient to small format variations such as strings where lists are
    expected. Missing modules fall back to empty values rather than crashing.
    """
    return WorkflowReport(
        project_summary=_as_list_of_dicts(data.get("project_summary", [])),
        story_core={str(k): str(v) for k, v in _as_dict(data.get("story_core", {})).items()},
        character_relations=_as_list_of_dicts(data.get("character_relations", [])),
        conflict_breakdown=_as_dict(data.get("conflict_breakdown", {})),
        trope_analysis=_as_dict(data.get("trope_analysis", {})),
        adaptation_plans=_as_list_of_dicts(data.get("adaptation_plans", [])),
        episode_script=_normalize_episode_script(data.get("episode_script", {})),
        storyboard_prompts=_as_list_of_dicts(data.get("storyboard_prompts", [])),
        production_sop=_as_list_of_dicts(data.get("production_sop", [])),
        quality_checklist=_as_list_of_strings(data.get("quality_checklist", [])),
        iteration_suggestions=_normalize_iteration_suggestions(data.get("iteration_suggestions", {})),
        reusable_prompt_templates=_as_list_of_dicts(data.get("reusable_prompt_templates", [])),
    )

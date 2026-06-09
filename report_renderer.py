"""Markdown rendering utilities for Script Flow Agent."""

from __future__ import annotations

from typing import Any, Dict, Iterable, List

from models import ScriptInput, WorkflowReport


def _escape_table_text(value: Any) -> str:
    """Escape text for Markdown table cells."""
    text = str(value).replace("\n", "<br>")
    return text.replace("|", "\\|")


def markdown_table(rows: List[Dict[str, Any]], headers: List[str] | None = None) -> str:
    if not rows:
        return ""
    headers = headers or list(rows[0].keys())
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(_escape_table_text(row.get(header, "")) for header in headers) + " |")
    return "\n".join(lines)


def bullet_list(items: Iterable[Any]) -> str:
    return "\n".join(f"- {item}" for item in items)


def numbered_list(items: Iterable[Any]) -> str:
    return "\n".join(f"{index}. {item}" for index, item in enumerate(items, start=1))


def render_project_summary(report: WorkflowReport) -> str:
    return "## 一、项目信息摘要\n\n" + markdown_table(report.project_summary, ["项目", "内容"])


def render_story_core(report: WorkflowReport) -> str:
    rows = [{"模块": key, "内容": value} for key, value in report.story_core.items()]
    return "## 二、故事核心设定\n\n" + markdown_table(rows, ["模块", "内容"])


def render_character_relations(report: WorkflowReport) -> str:
    return "## 三、主角与人物关系\n\n" + markdown_table(
        report.character_relations,
        ["角色", "人设定位", "与主角关系", "戏剧功能", "可强化方向"],
    )


def render_conflict_breakdown(report: WorkflowReport) -> str:
    lines = ["## 四、爽点与冲突拆解"]
    for key, value in report.conflict_breakdown.items():
        lines.append(f"\n### {key}")
        if isinstance(value, list):
            lines.append(bullet_list(value))
        else:
            lines.append(str(value))
    return "\n".join(lines)


def render_trope_analysis(report: WorkflowReport) -> str:
    trope = report.trope_analysis
    lines = ["## 五、短剧 / 漫剧内容套路分析"]
    lines.append(f"\n**匹配题材：** {trope.get('匹配题材', '')}")
    lines.append("\n### 题材关键词")
    lines.append(bullet_list(trope.get("题材关键词", [])))
    lines.append("\n### 套路路径")
    lines.append(numbered_list(trope.get("套路路径", [])))
    lines.append("\n### 内容节奏建议")
    lines.append(bullet_list(trope.get("内容节奏建议", [])))
    lines.append("\n### 适合可视化的场景")
    lines.append(str(trope.get("适合可视化的场景", "")))
    return "\n".join(lines)


def render_adaptation_plans(report: WorkflowReport) -> str:
    lines = ["## 六、3 套剧情改编方案"]
    for plan in report.adaptation_plans:
        lines.append(f"\n### {plan.get('方案名称', '')}")
        for key in ["适合方向", "核心冲突", "主角推进方式", "爽点设计", "优点", "风险", "适合 AI 参与的环节"]:
            lines.append(f"**{key}：** {plan.get(key, '')}")
        lines.append("\n**前 3 集剧情简介：**")
        lines.append(numbered_list(plan.get("前 3 集剧情简介", [])))
    return "\n".join(lines)


def render_episode_script(report: WorkflowReport) -> str:
    script = report.episode_script
    lines = ["## 七、单集完整剧本示例"]
    for key in ["集数标题", "本集目标", "本集核心冲突", "本集爽点", "本集结尾钩子"]:
        lines.append(f"\n**{key}：** {script.get(key, '')}")
    lines.append("\n### 场景列表")
    lines.append(bullet_list(script.get("场景列表", [])))
    lines.append("\n### 分场剧本")
    for scene in script.get("分场剧本", []):
        lines.append(f"\n#### {scene.get('场景', '')}")
        for key in ["人物", "画面", "动作", "情绪", "镜头建议", "转场", "备注"]:
            lines.append(f"**{key}：** {scene.get(key, '')}")
        lines.append("**对白：**")
        lines.append(bullet_list(scene.get("对白", [])))
    return "\n".join(lines)


def render_storyboard_prompts(report: WorkflowReport) -> str:
    return "## 八、分镜与画面 Prompt\n\n" + markdown_table(
        report.storyboard_prompts,
        ["镜头编号", "场景", "画面描述", "镜头语言", "AI画面Prompt", "AI视频Prompt", "备注"],
    )


def render_production_sop(report: WorkflowReport) -> str:
    return "## 九、AI 剧本生产 SOP\n\n" + markdown_table(
        report.production_sop,
        ["阶段", "目标", "输入", "操作步骤", "输出物", "注意事项", "适合 AI 处理的部分", "需要人工审核的部分"],
    )


def render_quality_checklist(report: WorkflowReport) -> str:
    lines = ["## 十、内容质检清单"]
    lines.extend([f"- [ ] {item}" for item in report.quality_checklist])
    return "\n".join(lines)


def render_iteration_suggestions(report: WorkflowReport) -> str:
    lines = ["## 十一、后续迭代建议"]
    for key, items in report.iteration_suggestions.items():
        lines.append(f"\n### {key}")
        lines.append(bullet_list(items))
    return "\n".join(lines)


def render_reusable_prompt_templates(report: WorkflowReport) -> str:
    lines = ["## 十二、可复用 Prompt 模板"]
    for item in report.reusable_prompt_templates:
        lines.append(f"\n### {item.get('名称', '')}")
        lines.append("```text")
        lines.append(item.get("模板", ""))
        lines.append("```")
    return "\n".join(lines)


def render_full_report(user_input: ScriptInput, report: WorkflowReport, generation_mode: str = "本地模板模式") -> str:
    """Render all modules into one Markdown document."""
    sections = [
        f"# {user_input.project_name or 'Script Flow Agent'}｜AI短剧/漫剧剧本创作流程文档",
        "",
        f"> 本文档由 Script Flow Agent 生成，生成方式：{generation_mode}。用于模拟 AIGC 内容团队的剧本创作流程交付。",
        "",
        render_project_summary(report),
        render_story_core(report),
        render_character_relations(report),
        render_conflict_breakdown(report),
        render_trope_analysis(report),
        render_adaptation_plans(report),
        render_episode_script(report),
        render_storyboard_prompts(report),
        render_production_sop(report),
        render_quality_checklist(report),
        render_iteration_suggestions(report),
        render_reusable_prompt_templates(report),
    ]
    return "\n\n".join(sections)

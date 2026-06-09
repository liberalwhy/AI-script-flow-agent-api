"""Prompt templates for local-to-LLM upgrade.

The project can run in two modes:
1. Local template mode: deterministic rule + template generation.
2. LLM API mode: OpenAI-compatible chat completion returns structured JSON.

This file centralizes the system prompt, user prompt, and JSON output contract
so API providers can be swapped without changing the Streamlit UI.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List


SYSTEM_PROMPT = """
你是一个服务于 AIGC 内容团队的短剧/漫剧剧本创作流程 Agent。
你的任务不是随意创作一段故事，而是把用户输入的故事创意拆解成可执行的内容生产工作流。
输出需要接近真实内容团队交付文档，包括剧情大纲、人设关系、爽点冲突、改编方案、单集剧本、分镜 Prompt、生产 SOP 和质检清单。

写作要求：
1. 使用中文。
2. 专业、清晰、可执行，像内容策划/编剧团队内部交付文档。
3. 不要使用“作为 AI 语言模型”等聊天式表达。
4. 不要过度夸张，不要堆砌空泛词。
5. 注意合规，不生成低俗、过度血腥、违法美化、真实品牌侵权等内容。
6. 保持人物动机、剧情因果和情绪推进一致。
7. 输出结构必须稳定，方便渲染为 Markdown、Word、PDF 或飞书文档。
8. 严格输出 JSON 对象，不要输出 Markdown，不要添加 JSON 之外的解释。
""".strip()


OUTPUT_JSON_SCHEMA: Dict[str, Any] = {
    "project_summary": [
        {"项目": "项目名称", "内容": "项目内容"}
    ],
    "story_core": {
        "世界观 / 故事背景": "...",
        "主线目标": "...",
        "主角初始困境": "...",
        "主角成长方向": "...",
        "主要矛盾": "...",
        "主要情绪驱动": "...",
        "适合短剧/漫剧化的原因": "...",
    },
    "character_relations": [
        {"角色": "主角", "人设定位": "...", "与主角关系": "...", "戏剧功能": "...", "可强化方向": "..."}
    ],
    "conflict_breakdown": {
        "核心爽点": ["..."],
        "前置压迫": "...",
        "爆发节点": "...",
        "打脸方式": "...",
        "反转设计": "...",
        "集尾钩子": "...",
        "付费点 / 追更点": "...",
        "适合 AI 生成的部分": ["..."],
        "需要人工把控的部分": ["..."],
    },
    "trope_analysis": {
        "匹配题材": "...",
        "题材关键词": ["..."],
        "套路路径": ["..."],
        "内容节奏建议": ["..."],
        "适合可视化的场景": "...",
    },
    "adaptation_plans": [
        {
            "方案名称": "方案 A：强爽点逆袭版",
            "适合方向": "...",
            "核心冲突": "...",
            "主角推进方式": "...",
            "爽点设计": "...",
            "前 3 集剧情简介": ["第 1 集...", "第 2 集...", "第 3 集..."],
            "优点": "...",
            "风险": "...",
            "适合 AI 参与的环节": "...",
        }
    ],
    "episode_script": {
        "集数标题": "第 1 集：...",
        "本集目标": "...",
        "本集核心冲突": "...",
        "本集爽点": "...",
        "本集结尾钩子": "...",
        "场景列表": ["..."],
        "分场剧本": [
            {
                "场景": "场景 1：地点 / 时间",
                "人物": "...",
                "画面": "...",
                "动作": "...",
                "对白": ["角色：短句对白", "角色：短句对白"],
                "情绪": "...",
                "镜头建议": "...",
                "转场": "...",
                "备注": "...",
            }
        ],
    },
    "storyboard_prompts": [
        {
            "镜头编号": "S01",
            "场景": "...",
            "画面描述": "...",
            "镜头语言": "...",
            "AI画面Prompt": "...",
            "AI视频Prompt": "...",
            "备注": "...",
        }
    ],
    "production_sop": [
        {
            "阶段": "1. 输入材料准备",
            "目标": "...",
            "输入": "...",
            "操作步骤": "...",
            "输出物": "...",
            "注意事项": "...",
            "适合 AI 处理的部分": "...",
            "需要人工审核的部分": "...",
        }
    ],
    "quality_checklist": ["开头 3 秒是否有强冲突或悬念"],
    "iteration_suggestions": {
        "剧情方向建议": ["..."],
        "人物关系强化建议": ["..."],
        "爽点增强建议": ["..."],
        "漫剧化建议": ["..."],
        "AI 生成流程优化建议": ["..."],
        "可沉淀为模板的内容": ["..."],
        "下一步可以继续生成的材料": ["..."],
    },
    "reusable_prompt_templates": [
        {
            "名称": "故事梗概 → 短剧大纲 Prompt",
            "模板": "包含角色设定、任务目标、输入字段、输出格式、质量要求、禁忌事项的完整 Prompt。",
        }
    ],
}


USER_PROMPT_TEMPLATE = """
请基于以下输入，为项目生成一份 AI 短剧/漫剧剧本创作流程文档。

【项目名称】
{project_name}

【原始故事梗概】
{story_synopsis}

【目标题材】
{genre}

【内容类型】
{content_type}

【主角人设】
{protagonist}

【反派 / 阻碍设定】
{antagonist}

【核心爽点】
{core_hooks}

【情绪基调】
{emotional_tone}

【目标集数】
{episode_count}

【单集时长】
{episode_duration}

【目标受众】
{target_audience}

【参考风格】
{reference_style}

【禁忌 / 不能出现的内容】
{forbidden_content}

【需要重点强化的部分】
{focus_areas}

必须生成以下 12 个模块：
一、项目信息摘要
二、故事核心设定
三、主角与人物关系
四、爽点与冲突拆解
五、短剧 / 漫剧内容套路分析
六、3 套剧情改编方案
七、单集完整剧本示例
八、分镜与画面 Prompt
九、AI 剧本生产 SOP
十、内容质检清单
十一、后续迭代建议
十二、可复用 Prompt 模板

质量要求：
1. 项目信息摘要必须适合用表格展示。
2. 3 套改编方案必须有明显差异，不能只是换词。
3. 第 1 集剧本适合 1-3 分钟短剧，开头 3 秒必须有冲突或悬念，每一场都推动情节，结尾留钩子。
4. 分镜 Prompt 必须包含人物一致性、服装一致性、场景一致性、镜头语言、光线 / 色调、负面 Prompt。
5. SOP 要覆盖输入材料准备、类型判断、人设关系、爽点拆解、分集大纲、单集剧本、人工修改、分镜 Prompt、画面/视频生成、质检、复盘沉淀。
6. 质检清单必须是可勾选事项，不需要包含 "[ ]"，渲染器会自动添加。
7. Prompt 模板必须包含角色设定、任务目标、输入字段、输出格式、质量要求、禁忌事项，不能只写一句话。
8. 不要输出低俗、过度血腥、违法美化、真实品牌侵权、价值观负面的内容。

请严格返回一个 JSON 对象，键名和数据结构必须匹配下面的结构示例。不要使用 Markdown 代码块，不要输出 JSON 以外的解释：
{output_schema}
""".strip()


OUTPUT_STRUCTURE_TEMPLATE = OUTPUT_JSON_SCHEMA


def build_user_prompt(payload: Dict[str, Any]) -> str:
    """Build a user prompt from structured input for API calls."""
    data = dict(payload)
    core_hooks = data.get("core_hooks", "")
    if isinstance(core_hooks, list):
        data["core_hooks"] = "、".join(str(item) for item in core_hooks)
    data["output_schema"] = json.dumps(OUTPUT_JSON_SCHEMA, ensure_ascii=False, indent=2)
    return USER_PROMPT_TEMPLATE.format(**data)


def build_llm_messages(payload: Dict[str, Any]) -> List[Dict[str, str]]:
    """Build OpenAI-compatible messages payload."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_user_prompt(payload)},
    ]

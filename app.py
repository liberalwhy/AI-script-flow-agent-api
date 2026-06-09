"""Streamlit application for Script Flow Agent."""

from __future__ import annotations

import streamlit as st

from llm_client import LLMConfig, PROVIDER_PRESETS, get_preset, resolve_api_key
from llm_generator import generate_workflow_report_with_llm
from local_generator import generate_workflow_report
from models import ScriptInput, WorkflowReport
from report_renderer import (
    render_adaptation_plans,
    render_character_relations,
    render_conflict_breakdown,
    render_episode_script,
    render_full_report,
    render_iteration_suggestions,
    render_production_sop,
    render_project_summary,
    render_quality_checklist,
    render_reusable_prompt_templates,
    render_story_core,
    render_storyboard_prompts,
    render_trope_analysis,
)


st.set_page_config(
    page_title="Script Flow Agent｜AI短剧/漫剧剧本创作流程助手",
    page_icon="🎬",
    layout="wide",
)


GENRE_OPTIONS = [
    "都市逆袭 / 重生",
    "都市逆袭",
    "赘婿",
    "战神",
    "神豪",
    "系统流",
    "玄幻升级",
    "末世",
    "生存",
    "悬疑",
    "甜宠",
    "古风权谋",
]

CONTENT_TYPE_OPTIONS = ["短剧", "漫剧", "短视频剧情", "网文改编", "互动剧本"]
EMOTIONAL_TONE_OPTIONS = ["压迫后爆发、爽感强、节奏快", "爽感", "压迫感", "热血", "轻喜", "悬疑", "甜虐", "燃", "暗黑"]
DURATION_OPTIONS = ["1 分钟", "2 分钟", "3 分钟", "5 分钟"]
AUDIENCE_OPTIONS = ["男频短剧用户", "短剧用户", "漫剧用户", "下沉市场用户", "年轻女性用户", "网文用户", "泛娱乐用户"]
HOOK_OPTIONS = ["重生", "打脸", "商业逆袭", "身份反转", "亲情压迫", "复仇", "资源争夺", "金手指", "升级", "救赎", "情感拉扯", "悬疑反转"]


DEFAULTS = {
    "project_name": "《重生后我不再低头》",
    "story_synopsis": "男主上一世被亲人和合伙人背叛，事业破产，母亲病重也无人相助。意外重生回到项目签约前一天，他决定不再忍让，利用前世记忆避开陷阱，夺回资源，揭穿反派，并重新建立自己的商业版图。",
    "genre": "都市逆袭 / 重生",
    "content_type": "短剧",
    "protagonist": "男主原本性格隐忍，被家人和合伙人长期压制；重生后变得冷静、果断，懂商业判断，有前世记忆但不能直接暴露。",
    "antagonist": "合伙人表面讲义气，实际想吞掉项目；家族亲戚看不起男主，并试图逼他让出资源；女主一开始误解男主，后续逐渐发现真相。",
    "core_hooks": ["重生", "打脸", "商业逆袭", "身份反转", "亲情压迫", "复仇", "资源争夺"],
    "emotional_tone": "压迫后爆发、爽感强、节奏快",
    "episode_count": 24,
    "episode_duration": "2 分钟",
    "target_audience": "男频短剧用户",
    "reference_style": "强冲突、前三秒有钩子、每集结尾有悬念，不模仿具体作品。",
    "forbidden_content": "不出现过度血腥、低俗、违法美化、真实品牌名，不使用具体平台受限内容。",
    "focus_areas": "前三秒钩子、主角逆袭动机、反派压迫感、集尾悬念、人物关系冲突。",
}


def build_llm_config_panel() -> LLMConfig:
    """Render sidebar generation-mode controls and return runtime config."""
    st.sidebar.header("生成模式")
    mode = st.sidebar.radio(
        "选择生成方式",
        ["本地模板模式", "大模型 API 模式"],
        help="本地模板模式无需 API Key；大模型 API 模式使用 OpenAI-compatible /chat/completions 接口。",
    )

    if mode == "本地模板模式":
        st.sidebar.info("当前使用本地规则 + 模板生成，不会调用外部 API。")
        return LLMConfig(enabled=False)

    provider_names = list(PROVIDER_PRESETS.keys())
    provider = st.sidebar.selectbox("API 服务商", provider_names)
    preset = get_preset(provider)
    st.sidebar.caption(preset["help"])

    api_key_input = st.sidebar.text_input(
        "API Key",
        value="",
        type="password",
        help=f"可直接输入，也可以在 .env / 环境变量 / Streamlit secrets 中配置 {preset['env_key']}。",
    )
    resolved_api_key = resolve_api_key(provider, api_key_input)

    if resolved_api_key:
        st.sidebar.success(f"已检测到 API Key（{preset['env_key']} 或侧边栏输入）。")
    else:
        st.sidebar.warning(f"未检测到 API Key。请配置 {preset['env_key']} 或在上方输入。")

    base_url = st.sidebar.text_input("Base URL", value=preset["base_url"])
    model = st.sidebar.text_input("模型名称", value=preset["model"])
    temperature = st.sidebar.slider("Temperature", min_value=0.0, max_value=1.5, value=0.7, step=0.1)
    max_tokens = st.sidebar.number_input("Max tokens", min_value=1024, max_value=64000, value=12000, step=1024)
    timeout = st.sidebar.number_input("请求超时（秒）", min_value=10, max_value=600, value=120, step=10)
    use_json_response_format = st.sidebar.checkbox(
        "优先使用 JSON response_format",
        value=True,
        help="部分兼容服务不支持该参数，客户端会自动重试一次。",
    )
    fallback_to_local = st.sidebar.checkbox(
        "API 失败时自动回退到本地模板",
        value=True,
        help="适合作品集演示，避免网络或额度问题导致页面不可用。",
    )

    st.sidebar.markdown(
        f"""
**环境变量示例**
```bash
{preset['env_key']}=你的APIKey
```
"""
    )

    return LLMConfig(
        enabled=True,
        provider=provider,
        api_key=resolved_api_key,
        base_url=base_url.strip(),
        model=model.strip(),
        temperature=float(temperature),
        max_tokens=int(max_tokens),
        timeout=int(timeout),
        use_json_response_format=bool(use_json_response_format),
        fallback_to_local=bool(fallback_to_local),
    )


def build_input_form() -> ScriptInput | None:
    """Render input form and return ScriptInput when submitted."""
    with st.form("script_flow_form"):
        col_left, col_right = st.columns(2)

        with col_left:
            project_name = st.text_input("项目名称", value=DEFAULTS["project_name"])
            genre = st.selectbox("目标题材", GENRE_OPTIONS, index=GENRE_OPTIONS.index(DEFAULTS["genre"]))
            content_type = st.selectbox("内容类型", CONTENT_TYPE_OPTIONS, index=CONTENT_TYPE_OPTIONS.index(DEFAULTS["content_type"]))
            emotional_tone = st.selectbox("情绪基调", EMOTIONAL_TONE_OPTIONS, index=0)
            episode_count = st.number_input("目标集数", min_value=1, max_value=200, value=DEFAULTS["episode_count"], step=1)
            episode_duration = st.selectbox("单集时长", DURATION_OPTIONS, index=DURATION_OPTIONS.index(DEFAULTS["episode_duration"]))
            target_audience = st.selectbox("目标受众", AUDIENCE_OPTIONS, index=AUDIENCE_OPTIONS.index(DEFAULTS["target_audience"]))
            core_hooks = st.multiselect("核心爽点", HOOK_OPTIONS, default=DEFAULTS["core_hooks"])

        with col_right:
            story_synopsis = st.text_area("原始故事梗概", value=DEFAULTS["story_synopsis"], height=150)
            protagonist = st.text_area("主角人设", value=DEFAULTS["protagonist"], height=110)
            antagonist = st.text_area("反派 / 阻碍设定", value=DEFAULTS["antagonist"], height=110)
            reference_style = st.text_area("参考风格", value=DEFAULTS["reference_style"], height=80)
            forbidden_content = st.text_area("禁忌 / 不能出现的内容", value=DEFAULTS["forbidden_content"], height=80)
            focus_areas = st.text_area("需要重点强化的部分", value=DEFAULTS["focus_areas"], height=80)

        submitted = st.form_submit_button("生成剧本工作流文档", use_container_width=True)

    if not submitted:
        return None

    missing_fields = []
    if not project_name.strip():
        missing_fields.append("项目名称")
    if not story_synopsis.strip():
        missing_fields.append("原始故事梗概")
    if not protagonist.strip():
        missing_fields.append("主角人设")
    if not antagonist.strip():
        missing_fields.append("反派 / 阻碍设定")
    if not core_hooks:
        missing_fields.append("核心爽点")

    if missing_fields:
        st.warning("请补充核心字段：" + "、".join(missing_fields))
        return None

    return ScriptInput(
        project_name=project_name.strip(),
        story_synopsis=story_synopsis.strip(),
        genre=genre,
        content_type=content_type,
        protagonist=protagonist.strip(),
        antagonist=antagonist.strip(),
        core_hooks=core_hooks,
        emotional_tone=emotional_tone,
        episode_count=int(episode_count),
        episode_duration=episode_duration,
        target_audience=target_audience,
        reference_style=reference_style.strip(),
        forbidden_content=forbidden_content.strip(),
        focus_areas=focus_areas.strip(),
    )


def generate_report(user_input: ScriptInput, llm_config: LLMConfig) -> tuple[WorkflowReport, str]:
    """Generate report with selected mode and return report plus mode label."""
    if not llm_config.enabled:
        return generate_workflow_report(user_input), "本地模板模式"

    if not llm_config.api_key:
        if llm_config.fallback_to_local:
            st.warning("未检测到 API Key，已自动回退到本地模板模式。")
            return generate_workflow_report(user_input), "本地模板模式（API Key 缺失后回退）"
        st.error("大模型 API 模式需要 API Key。请在侧边栏输入，或配置 .env / 环境变量 / Streamlit secrets。")
        st.stop()

    try:
        with st.spinner("正在调用大模型生成结构化剧本工作流文档……"):
            report = generate_workflow_report_with_llm(user_input, llm_config)
        return report, f"大模型 API 模式｜{llm_config.provider}｜{llm_config.model}"
    except Exception as exc:
        if llm_config.fallback_to_local:
            st.warning(f"API 调用或结构解析失败，已自动回退到本地模板模式。错误信息：{exc}")
            return generate_workflow_report(user_input), "本地模板模式（API 失败后回退）"
        st.error(f"API 调用或结构解析失败：{exc}")
        st.stop()


def render_output(user_input: ScriptInput, llm_config: LLMConfig) -> None:
    """Generate report and render tabbed output."""
    report, generation_mode = generate_report(user_input, llm_config)
    markdown_report = render_full_report(user_input, report, generation_mode=generation_mode)

    if generation_mode.startswith("大模型 API 模式"):
        st.success(f"已通过 {generation_mode} 生成剧本工作流文档。")
    else:
        st.success(f"已生成剧本工作流文档。当前生成方式：{generation_mode}。")

    st.subheader("结果概览")
    metric_cols = st.columns(5)
    metric_cols[0].metric("生成方式", "API" if generation_mode.startswith("大模型") else "本地")
    metric_cols[1].metric("内容类型", user_input.content_type)
    metric_cols[2].metric("目标题材", user_input.genre)
    metric_cols[3].metric("目标集数", f"{user_input.episode_count} 集")
    metric_cols[4].metric("单集时长", user_input.episode_duration)

    tabs = st.tabs([
        "项目摘要",
        "人设与冲突",
        "剧情方案",
        "单集剧本",
        "分镜 Prompt",
        "SOP 与质检",
        "可复用 Prompt",
    ])

    with tabs[0]:
        st.markdown(render_project_summary(report))
        st.markdown(render_story_core(report))
        st.markdown(render_trope_analysis(report))

    with tabs[1]:
        st.markdown(render_character_relations(report))
        st.markdown(render_conflict_breakdown(report))

    with tabs[2]:
        st.markdown(render_adaptation_plans(report))

    with tabs[3]:
        st.markdown(render_episode_script(report))

    with tabs[4]:
        st.markdown(render_storyboard_prompts(report))

    with tabs[5]:
        st.markdown(render_production_sop(report))
        st.markdown(render_quality_checklist(report))
        st.markdown(render_iteration_suggestions(report))

    with tabs[6]:
        st.markdown(render_reusable_prompt_templates(report))

    st.subheader("完整剧本工作流文档")
    st.markdown(markdown_report)

    st.download_button(
        label="下载 Markdown 文档",
        data=markdown_report.encode("utf-8"),
        file_name="script_flow_agent_report.md",
        mime="text/markdown",
        use_container_width=True,
    )


with st.sidebar:
    st.header("Script Flow Agent")
    st.caption("AI短剧/漫剧剧本创作流程助手")
    st.markdown(
        """
**项目说明**  
用于模拟 AIGC 内容团队中的 AI 剧本创作流程，把故事创意拆解为可交付的剧本工作流文档。

**当前版本**  
支持本地模板模式与 OpenAI-compatible 大模型 API 模式。

**后续可扩展**  
RAG / 案例库 / 分镜表导出 / 合规检查 / 多集连续性检查。
"""
    )

llm_config = build_llm_config_panel()

st.title("Script Flow Agent｜AI短剧/漫剧剧本创作流程助手")
st.write(
    "本工具用于模拟 AIGC 内容团队中的 AI 剧本创作流程。用户输入故事梗概、人物设定、目标题材和爽点要求后，系统会自动生成剧情大纲、人设关系、冲突钩子、短剧/漫剧改编方案、单集剧本、分镜画面 Prompt、生产 SOP 和内容质检清单。"
)

st.info("流程：输入故事设定 → 选择本地模板或大模型 API → 匹配题材套路 → 拆解爽点冲突 → 生成剧情方案 → 生成单集剧本 → 生成分镜 Prompt → 输出 SOP 与质检清单。")

st.subheader("输入表单区")
form_input = build_input_form()

if form_input:
    st.divider()
    render_output(form_input, llm_config)
else:
    st.divider()
    st.subheader("项目说明与后续扩展方向")
    st.markdown(
        """
- 本地模板模式无需 API Key，适合求职作品集演示和离线展示。
- 大模型 API 模式支持 OpenAI / DeepSeek / Kimi / Qwen / 自定义 OpenAI-compatible 接口。
- 代码通过 `llm_client.py`、`llm_generator.py` 和 `prompt_templates.py` 拆分 API 调用、结构解析和 Prompt 模板，方便后续替换模型或接入 RAG。
- 后续可以增加题材套路知识库、爆款案例库、分集大纲连续性检查、分镜表导出和内容合规模块。
"""
    )

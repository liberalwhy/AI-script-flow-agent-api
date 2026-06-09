# Script Flow Agent｜AI短剧/漫剧剧本创作流程助手

Script Flow Agent 是一个 **AI 短剧/漫剧剧本创作流程 Demo**，用于模拟 AIGC 内容团队如何把故事创意拆解为剧情大纲、人设关系、冲突钩子、单集剧本、分镜 Prompt、生产 SOP 和质检清单。

这个版本支持两种生成方式：

1. **本地模板模式**：无需 API Key，使用本地规则 + 模板生成，适合离线作品集展示。
2. **大模型 API 模式**：支持 OpenAI / DeepSeek / Kimi / Qwen / 自定义 OpenAI-compatible 接口，通过大模型生成结构化 JSON，再渲染成 Markdown 交付文档。

项目重点展示的不是“AI 随便写一段故事”，而是如何把短剧/漫剧内容生产流程拆解成可复用、可培训、可交付的 AI 工作流。

---

## 一、项目定位

Script Flow Agent 是一个 AI 短剧/漫剧剧本创作流程 Demo，用于模拟 AIGC 内容团队如何把故事创意拆解为：

- 剧情大纲
- 人设关系
- 爽点与冲突钩子
- 3 套剧情改编方案
- 单集完整剧本
- 分镜画面 Prompt
- AI 剧本生产 SOP
- 内容质检清单
- 后续迭代建议
- 可复用 Prompt 模板

它可以作为求职作品集中的内容方法论展示，也可以作为后续接入大模型 API、题材知识库、爆款案例库的原型。

---

## 二、项目不是做什么

这个项目不是完整的剧本创作平台，不是影视工业级工具，也不是直接替代编剧的工具。

当前版本虽然已经支持大模型 API 接入，但仍然是一个作品集 Demo 和流程原型：

- 不内置任何真实 API Key
- 不承诺生成结果可以直接进入影视工业制作
- 不替代编剧、责编、内容运营和法务合规审核
- 不做具体平台规则判断，只提供通用合规提醒

---

## 三、项目真正展示什么

这个项目不是单纯生成剧情文案，也不是普通聊天式 AI 回答，而是把短剧/漫剧内容生产中的故事设定、人设关系、爽点冲突、单集剧本、分镜 Prompt、生产 SOP 和质检流程拆解成可复用、可培训、可交付的 AI 工作流 Demo。

它展示的能力包括：

1. 如何把故事创意拆成内容团队可执行的生产流程。
2. 如何把网文、短剧、漫剧的内容套路整理成模板。
3. 如何让 AI 输出接近真实业务交付，而不是普通聊天回答。
4. 如何为编剧、内容运营、分镜、美术、AI 视频团队提供统一框架。
5. 如何模拟 AI 在短剧/漫剧内容生产中的应用方式。
6. 如何把大模型输出约束为结构化 JSON，再转成稳定的 Markdown 交付文档。

---

## 四、适用场景

- AIGC 内容运营作品集
- AI 剧本创作流程演示
- 短剧 / 漫剧内容方法论梳理
- 剧情大纲生成
- 人设关系梳理
- 爽点和冲突拆解
- 单集剧本初稿
- 分镜 Prompt 生成
- 内容质检清单
- AI 剧本生产 SOP
- 大模型 API 接入演示

---

## 五、功能模块

用户在页面输入以下字段：

- 项目名称
- 原始故事梗概
- 目标题材
- 内容类型
- 主角人设
- 反派 / 阻碍设定
- 核心爽点
- 情绪基调
- 目标集数
- 单集时长
- 目标受众
- 参考风格
- 禁忌 / 不能出现的内容
- 需要重点强化的部分

系统会生成 12 个输出模块：

1. 项目信息摘要
2. 故事核心设定
3. 主角与人物关系
4. 爽点与冲突拆解
5. 短剧 / 漫剧内容套路分析
6. 3 套剧情改编方案
7. 单集完整剧本示例
8. 分镜与画面 Prompt
9. AI 剧本生产 SOP
10. 内容质检清单
11. 后续迭代建议
12. 可复用 Prompt 模板

---

## 六、项目结构

```text
script-flow-agent/
├── app.py
├── models.py
├── local_generator.py
├── llm_client.py
├── llm_generator.py
├── prompt_templates.py
├── report_renderer.py
├── requirements.txt
├── README.md
├── sample_input.md
├── .env.example
└── .gitignore
```

### 文件说明

- `app.py`：Streamlit 主应用，负责页面展示、输入表单、生成按钮、结果展示、生成模式选择和 Markdown 下载。
- `models.py`：定义输入数据结构、输出模块结构，以及把大模型 JSON 转换成 `WorkflowReport` 的兼容函数。
- `local_generator.py`：本地规则 + 模板生成逻辑，无 API Key 也可以运行。
- `llm_client.py`：通用 OpenAI-compatible API 客户端，负责读取 API Key、拼接 `/chat/completions` 请求和处理响应。
- `llm_generator.py`：大模型生成入口，负责调用 LLM、解析 JSON、转成结构化报告。
- `prompt_templates.py`：大模型系统提示词、用户提示词和 JSON 输出结构模板。
- `report_renderer.py`：把结构化生成结果渲染为 Markdown 文档。
- `requirements.txt`：项目依赖。
- `.env.example`：API Key 环境变量示例，不包含真实 Key。
- `sample_input.md`：示例输入和面试演示说明。
- `.gitignore`：忽略缓存、环境变量、虚拟环境和系统文件。

---

## 七、本地运行方式

### 1. 进入项目目录

```bash
cd script-flow-agent
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

如果 `pip` 不可用，可以使用：

```bash
python -m pip install -r requirements.txt
```

### 3. 启动 Streamlit

```bash
streamlit run app.py
```

如果 `streamlit` 命令不可用，可以使用：

```bash
python -m streamlit run app.py
```

### 4. 打开浏览器

启动后，浏览器会自动打开本地地址。常见地址为：

```text
http://localhost:8501
```

---

## 八、如何使用大模型 API 模式

### 方式 A：在页面侧边栏直接输入 API Key

1. 启动项目。
2. 在侧边栏选择 **大模型 API 模式**。
3. 选择服务商，例如 OpenAI、DeepSeek、Kimi / Moonshot、Qwen 或 Custom OpenAI-compatible。
4. 输入 API Key。
5. 检查 Base URL 和模型名称。
6. 点击主页面的 **生成剧本工作流文档**。

### 方式 B：使用 `.env` 文件

复制示例文件：

```bash
cp .env.example .env
```

在 `.env` 中填写需要使用的 Key，例如：

```bash
OPENAI_API_KEY=sk-your-openai-api-key
DEEPSEEK_API_KEY=sk-your-deepseek-api-key
MOONSHOT_API_KEY=sk-your-moonshot-api-key
DASHSCOPE_API_KEY=sk-your-dashscope-api-key
OPENAI_COMPATIBLE_API_KEY=sk-your-custom-api-key
```

然后重启 Streamlit：

```bash
streamlit run app.py
```

### 方式 C：使用系统环境变量

macOS / Linux：

```bash
export OPENAI_API_KEY="sk-your-openai-api-key"
streamlit run app.py
```

Windows PowerShell：

```powershell
$env:OPENAI_API_KEY="sk-your-openai-api-key"
streamlit run app.py
```

### 方式 D：使用 Streamlit secrets

创建 `.streamlit/secrets.toml`：

```toml
OPENAI_API_KEY = "sk-your-openai-api-key"
DEEPSEEK_API_KEY = "sk-your-deepseek-api-key"
MOONSHOT_API_KEY = "sk-your-moonshot-api-key"
DASHSCOPE_API_KEY = "sk-your-dashscope-api-key"
OPENAI_COMPATIBLE_API_KEY = "sk-your-custom-api-key"
```

`.streamlit/secrets.toml` 已在 `.gitignore` 中忽略，不要提交到 Git。

---

## 九、支持的 API 配置

默认预设在 `llm_client.py` 中：

| 服务商 | 默认 Base URL | 默认模型 | 环境变量 |
| --- | --- | --- | --- |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` | `OPENAI_API_KEY` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | `DEEPSEEK_API_KEY` |
| Kimi / Moonshot | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` | `MOONSHOT_API_KEY` |
| Qwen / DashScope Compatible | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` | `DASHSCOPE_API_KEY` |
| Custom OpenAI-compatible | `http://localhost:8000/v1` | `your-model-name` | `OPENAI_COMPATIBLE_API_KEY` |

模型名称和 Base URL 都可以在侧边栏修改。不同平台的模型名称可能变化，请以你当前账号后台或平台文档为准。

---

## 十、API 接入实现思路

项目使用“结构化生成”方式接入大模型：

1. `app.py` 收集用户输入和 API 配置。
2. `prompt_templates.py` 将输入字段组装成系统提示词 + 用户提示词，并要求模型返回固定 JSON。
3. `llm_client.py` 调用 OpenAI-compatible `/chat/completions` 接口。
4. `llm_generator.py` 解析模型返回的 JSON。
5. `models.py` 将 JSON 标准化为 `WorkflowReport`。
6. `report_renderer.py` 把结构化结果渲染为页面 Tabs 和完整 Markdown。

为了作品集演示稳定性，默认开启 **API 失败时自动回退到本地模板**。如果网络异常、额度不足、Key 错误或模型没有返回合规 JSON，页面仍然可以输出本地模板版结果。

---

## 十一、Demo 价值

这个项目展示的是如何把 AIGC 剧本创作流程拆解成输入字段、内容套路、生成模块、Prompt 模板、质检清单和 SOP 沉淀，而不是单纯让 AI 写一段剧情。

对于求职作品集，它可以体现以下能力：

- 对短剧 / 漫剧内容生产流程的理解
- 对内容套路、爽点节奏和用户情绪的拆解能力
- 将创意工作拆成标准化流程的产品思维
- 将 AI 用于内容生产辅助，而不是简单替代创作
- 大模型 API 接入、错误回退和结构化解析能力
- 结构化输出和交付文档意识
- 后续接入 RAG、案例库和合规检查模块的工程扩展思路

---

## 十二、当前版本说明

当前版本支持：

- 本地模板模式
- 大模型 API 模式
- OpenAI-compatible Chat Completions 风格接口
- API Key 通过侧边栏、`.env`、系统环境变量或 Streamlit secrets 读取
- JSON 输出约束
- API 失败自动回退
- Markdown 下载

代码中没有写入任何真实 API Key。

---

## 十三、后续可扩展方向

- 接入 OpenAI / DeepSeek / Kimi 等大模型 API 的流式输出
- 增加 JSON Schema / Pydantic 严格校验
- 增加网文套路知识库 / RAG
- 增加爆款短剧案例库
- 增加男频 / 女频 / 甜宠 / 悬疑等题材模板
- 增加角色一致性卡片
- 增加分集大纲自动生成
- 增加多集剧本连续性检查
- 增加分镜表导出
- 增加 Word / PDF / 飞书文档导出
- 增加 AI 图像 / 视频工具 Prompt 适配
- 增加内容合规检查模块
- 增加成本统计和 Token 使用量展示
- 增加模型输出版本对比

---

## 十四、建议的面试展示方式

面试时可以这样介绍：

> 这个项目是我针对 AIGC 内容运营岗位做的一个 AI 剧本创作流程 Demo。它不是简单让 AI 写故事，而是把短剧/漫剧生产中常见的“故事输入、人设关系、爽点拆解、剧情方案、单集剧本、分镜 Prompt、生产 SOP、质检清单”整理成一个标准化工作流。第一版支持本地模板模式，保证没有 API Key 也能展示；升级版接入了 OpenAI-compatible 大模型接口，可以用 OpenAI、DeepSeek、Kimi 或自定义模型生成结构化 JSON，再渲染成可下载的 Markdown 交付文档。这个项目可以帮助内容团队更快完成剧本初稿、分镜提示词和流程文档，也方便后续沉淀为 Prompt 模板、题材套路库和内容生产 SOP。

---

## 十五、许可说明

本项目为作品集 Demo，可根据个人求职展示需要继续修改和扩展。

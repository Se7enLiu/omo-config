# OpenCode & Oh My OpenCode 使用指南

> 整理时间：2026-03-18 | 参考来源：知乎专栏、阿里云开发者社区、本地配置文件

---

## 目录

1. [升级与检验](#1-升级与检验)
2. [可用模型列表](#2-可用模型列表)
3. [opencode-antigravity-auth 插件](#3-opencode-antigravity-auth-插件)
4. [验证模型是否可用](#4-验证模型是否可用)
5. [oh-my-opencode 配置详解](#5-oh-my-opencode-配置详解)

---

## 1. 升级与检验

### 1.1 升级 OpenCode 本体

```bash
opencode upgrade
```

### 1.2 升级 Oh My OpenCode 插件

```bash
bun update -g oh-my-opencode
```

### 1.3 环境诊断（详细模式）

```bash
bunx oh-my-opencode doctor --verbose
```

> 若出现 `comment-checker` 缺失提示，执行：
> ```bash
> bun install -g @code-yeongyu/comment-checker
> ```

---

## 2. 可用模型列表

### 刷新并查看所有可用模型

```bash
opencode models --refresh
```

模型来自 [Models.dev](https://models.dev)，支持 75+ 个 LLM 提供商，包括：

| 提供商前缀 | 说明 |
|-----------|------|
| `google/` | Google 原生 API（Gemini 系列）|
| `anthropic/` | Anthropic 原生 API（Claude 系列）|
| `openai/` | OpenAI 原生 API（GPT 系列）|
| `github-copilot/` | GitHub Copilot 提供的模型 |
| `google/antigravity-*` | Antigravity 内部配额通道（免费）|

---

## 3. opencode-antigravity-auth 插件

> 参考：[知乎 - OpenCode 必备插件：用 Google 账号免费薅 Gemini 羊毛](https://zhuanlan.zhihu.com/p/2013981407727338539)

### 3.1 插件作用

`opencode-antigravity-auth` 通过模拟 Google 内部 **Antigravity IDE** 环境，获取免费的 AI 模型额度，无需绑定付费 API Key。

**支持的免费模型（通过 Antigravity 通道）：**

- `google/antigravity-gemini-3.1-pro`
- `google/antigravity-claude-opus-4-5-thinking`
- `google/antigravity-claude-opus-4-6-thinking`
- `google/antigravity-claude-sonnet-*` 等

### 3.2 核心特性

| 特性 | 说明 |
|------|------|
| Google OAuth 认证 | 使用 Google 账号登录，无需 API Key |
| 双配额池 | Antigravity 额度 + Gemini CLI 额度，自动切换 |
| 多账号轮换 | 可配置多个 Google 账号，防止单账号限速 |
| Thinking Mode | 支持低/中/高三档推理深度（`-thinking` 后缀模型）|

### 3.3 安装与配置

```bash
# 1. 登录认证（选择 Google OAuth）
opencode auth login

# 2.（可选）设置 Google AI Studio API Key
export GOOGLE_GENERATIVE_AI_API_KEY="your_key_here"

# 3.（中国大陆用户）配置代理
export https_proxy=http://127.0.0.1:7890
```

### 3.4 ⚠️ 风险提示

> **注意**：使用此插件违反 Google 服务条款（ToS），存在账号被封禁或 Shadow Ban 的风险，请自行评估。

---

## 4. 验证模型是否可用

```bash
opencode run "hello" --model google/antigravity-claude-opus-4-6-thinking
```

**验证思路：**
- 返回正常响应 → 模型可用，Antigravity 通道正常
- 返回认证错误 → 检查 `opencode auth login` 状态
- 返回限速/配额错误 → 尝试切换账号或使用备用模型

---

## 5. oh-my-opencode 配置详解

> 参考：
> - 本地配置文件：`C:\Users\sliu53\.config\opencode\oh-my-opencode.json`
> - [知乎 - Oh My OpenCode 和伙伴们：一支会写代码的 AI 小队](https://zhuanlan.zhihu.com/p/2003479014812169331)
> - [阿里云 - Oh My OpenCode实战指南：打造你的AgentTeam](https://developer.aliyun.com/article/1715256)

### 5.1 核心哲学：打破厂商锁定

Oh My OpenCode 不是"Claude Code 增强版"，而是多模型智能体编排系统：

> **Anthropic 想锁定你，OpenAI 想锁定你。Oh My OpenCode 不玩这个游戏。**

核心优势：
- **多模型编排**：Claude 做编排，GPT 做深度推理，Gemini 做前端，Haiku 做快速任务
- **并行执行**：同时启动 5+ 个智能体，研究、实现、验证同步进行
- **意图门控**：先理解真正需求，再路由到合适智能体
- **哈希锚定编辑**：LINE#ID 内容哈希验证，Grok Code Fast 1 成功率从 6.7% 提升到 68.3%
- **技能嵌入 MCP**：每个技能自带 MCP 服务器，上下文窗口保持清爽

### 5.2 三层架构总览

```
┌─────────────────────────────────────────────────────────┐
│                  Planning Layer（规划层）                  │
│         Prometheus（战略规划）Metis（顾问）Momus（审查）     │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                 Execution Layer（执行层）                  │
│               Atlas（指挥官，只协调不写代码）                │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                  Worker Layer（工作者层）                   │
│   Sisyphus-Junior | Oracle | Explore | Librarian         │
│   Frontend-UI-UX  | Hephaestus | Multimodal-Looker       │
└─────────────────────────────────────────────────────────┘
```

---

### 5.3 智能体详细配置

#### 🎭 规划层

| 智能体 | 角色 | 当前模型 | 说明 |
|--------|------|----------|------|
| **prometheus** | 战略规划师 | `google/antigravity-claude-opus-4-5-thinking` | 澄清需求、验证计划、复杂任务分解；按 Tab 进入；从 Sisyphus 调用 `@plan "任务"` |
| **metis** | 预分析规划顾问 | `github-copilot/claude-sonnet-4.5` | Planning 前分析与风险评估（只读），由 Prometheus 自动调用；识别隐藏需求、模糊点、AI 过度工程倾向 |
| **momus** | 计划审查员 | `github-copilot/gpt-5.2` | 对计划进行合理性检查；需通过4项标准：清晰度、验证性、上下文、大局观 |

#### ⚙️ 执行层

| 智能体 | 角色 | 当前模型 | 说明 |
|--------|------|----------|------|
| **atlas** | 指挥官 | `github-copilot/claude-sonnet-4.5` | 全生命周期管理，任务路由，不写代码只做协调；通过 `/start-work` 触发 |

#### 👷 工作者层

| 智能体 | 角色 | 当前模型 | 说明 |
|--------|------|----------|------|
| **sisyphus** | 主编排器（卷王组长） | `github-copilot/claude-opus-4.6` | 拆任务、分工、改代码、重构、盯全流程，并行派活。temperature=0.1（确定性）|
| **sisyphus-junior** | 任务执行器 | `github-copilot/claude-opus-4.6` | 专注执行，不能再委派；必须通过 LSP 诊断才算完成；不能修改计划文件 |
| **hephaestus** | 深度自主工程师 | `github-copilot/gpt-5.2-codex` | 深度架构推理、复杂调试推理链；仅推荐 OpenAI Codex 系列模型 |
| **oracle** | 架构顾问（只读） | `github-copilot/gpt-5.2-codex` | 架构决策、代码审查、复杂问题诊断，不写代码 |
| **librarian** | 文档检索员（只读） | `github-copilot/claude-haiku-4.5` | 文档/README/API 手册/GitHub 仓库搜索，大长度上下文模型 |
| **explore** | 代码库探索（只读） | `github-copilot/grok-code-fast-1` | grep 上下文感知搜索，快速代码库探索 |
| **frontend-ui-ux-engineer** | 前端/视觉工程师 | `google/antigravity-gemini-3.1-pro` | 视觉/前端/GUI 专责 |
| **document-writer** | 文档写作 | `github-copilot/claude-haiku-4.5` | 文档生成与写作 |
| **multimodal-looker** | 多模态分析（只读） | `google/antigravity-gemini-3.1-pro` | PDF/图片分析，视觉多模态专责 |

---

### 5.4 任务类别（Categories）

类别是"革命性的"：用语义描述任务类型，而非绑定特定模型名，实现跨厂商无缝切换。

| 类别名 | 当前模型 | 适用场景 |
|--------|----------|----------|
| `visual-engineering` | `google/antigravity-gemini-3.1-pro` | 视觉/前端/GUI 任务 |
| `ultrabrain` | `github-copilot/gpt-5.2-codex` | 超大脑，极复杂推理（更激进）|
| `deep` | `github-copilot/gpt-5.2-codex` (medium) | 深度执行，长周期任务 |
| `artistry` | `google/antigravity-gemini-3.1-pro` (max) | 高度创意或艺术任务、新颖想法 |
| `quick` | `github-copilot/claude-haiku-4.5` | 快速小活，轻量任务 |
| `writing` | `github-copilot/claude-haiku-4.5` | 文本/写作任务 |
| `unspecified-low` | `github-copilot/claude-sonnet-4.5` | 未明确需求的低档任务，低精力 |
| `unspecified-high` | `github-copilot/claude-opus-4.5` (max) | 未明确需求的高档任务，高精力 |

---

### 5.5 工作模式实战

#### 🦥 Ultrawork 模式（懒惰模式）——推荐默认使用

```
ulw <你的任务描述>
# 或
ultrawork <你的任务描述>
```

智能体自动完成：探索代码库 → 研究模式 → 实现功能 → 诊断验证 → 持续工作直到完成。

**适用场景：**
- 你不想解释完整上下文
- 复杂但范围明确的任务
- 想让智能体自己决策

#### 🎯 Prometheus 精确模式

```bash
# 方法1：在 Sisyphus 中按 Tab
# 方法2：输入
@plan "你的任务描述"

# 确认计划后启动执行
/start-work
```

**适用场景：** 多天项目、生产关键变更、复杂重构、需要决策文档轨迹。

#### 🔧 Hephaestus 深度工匠模式

专门切换到 Hephaestus 智能体，用于：
- 深度架构设计（如：设计新插件系统、单体拆微服务）
- 复杂调试推理链（如：追踪多文件内存泄漏）
- 跨领域知识综合（如：Rust 核心 + TypeScript 前端集成）

#### 📊 决策流程

```
是快速修复或简单任务？
└─ 是 → 直接提示
└─ 否 → 解释完整上下文很麻烦？
         └─ 是 → 输入 "ulw" 让智能体搞定
         └─ 否 → 需要精确可验证的执行？
                  └─ 是 → @plan → Prometheus 规划 → /start-work
                  └─ 否 → 就用 "ulw"
```

---

### 5.6 模型提供商优先级

```
Native (anthropic/, openai/, google/)
  > Kimi for Coding
    > GitHub Copilot
      > Venice
        > OpenCode Zen
          > Z.ai Coding Plan
```

**Claude 优化智能体（如 Sisyphus）的模型选择优先级：**
```
Claude (Opus/Sonnet) > GPT（如智能体有双重提示）> Claude 类（Kimi K2.5, GLM 5）
```

> ⚠️ **Sisyphus 是 Claude 优化智能体，不要用 GPT 替换，性能会严重下降！**

**GPT 原生智能体（如 Hephaestus/Oracle）的模型选择优先级：**
```
GPT (5.3-codex, 5.2) > Claude Opus（不错回退）> Gemini（可接受）
```

---

### 5.7 Atlas 智慧积累机制

```
.sisyphus/notepads/{plan-name}/
├── learnings.md    # 模式、约定、成功方法
├── decisions.md    # 架构选择和理由
├── issues.md       # 问题、阻塞、坑
├── verification.md # 测试结果、验证结果
└── problems.md     # 未解决问题、技术债
```

每个任务后提取学习并传递给后续子智能体，防止重复错误。

---

### 5.8 故障排除

| 问题 | 解决方案 |
|------|----------|
| 切换到 Prometheus 但什么都没发生 | 正常，Prometheus 默认进入面试模式，回答问题后说"make it a plan" |
| `/start-work` 提示"找不到活动计划" | 先用 Prometheus 创建计划；或删除 `.sisyphus/boulder.json` 重试 |
| 在 Atlas 中想切换回正常模式 | 输入 `exit` 或开始新会话 |
| 应该用 Hephaestus 还是 `ulw`？ | 大多数情况用 `ulw`，只有需要 GPT-5.3 Codex 深度推理时才切换到 Hephaestus |
| doctor 报告 comment-checker 缺失 | `bun install -g @code-yeongyu/comment-checker` |

---

### 5.9 当前完整配置（`oh-my-opencode.json`）
>可以参照oh-my-opencode的src\shared\model-requirements.ts
```json
{
  "$schema": "https://raw.githubusercontent.com/code-yeongyu/oh-my-opencode/master/assets/oh-my-opencode.schema.json",
  "google_auth": false,
  "agents": {
    "sisyphus":             { "model": "github-copilot/claude-opus-4.6",            "temperature": 0.1 },
    "atlas":                { "model": "github-copilot/claude-sonnet-4.5" },
    "prometheus":           { "model": "google/antigravity-claude-opus-4-5-thinking" },
    "metis":                { "model": "github-copilot/claude-sonnet-4.5" },
    "momus":                { "model": "github-copilot/gpt-5.2" },
    "hephaestus":           { "model": "github-copilot/gpt-5.2-codex" },
    "sisyphus-junior":      { "model": "github-copilot/claude-opus-4.6",            "temperature": 0.1 },
    "oracle":               { "model": "github-copilot/gpt-5.2-codex" },
    "librarian":            { "model": "github-copilot/claude-haiku-4.5" },
    "explore":              { "model": "github-copilot/grok-code-fast-1" },
    "frontend-ui-ux-engineer": { "model": "google/antigravity-gemini-3.1-pro" },
    "document-writer":      { "model": "github-copilot/claude-haiku-4.5" },
    "multimodal-looker":    { "model": "google/antigravity-gemini-3.1-pro" }
  },
  "categories": {
    "visual-engineering":   { "model": "google/antigravity-gemini-3.1-pro" },
    "ultrabrain":           { "model": "github-copilot/gpt-5.2-codex" },
    "deep":                 { "model": "github-copilot/gpt-5.2-codex",             "variant": "medium" },
    "artistry":             { "model": "google/antigravity-gemini-3.1-pro",         "variant": "max" },
    "quick":                { "model": "github-copilot/claude-haiku-4.5" },
    "unspecified-low":      { "model": "github-copilot/claude-sonnet-4.5" },
    "unspecified-high":     { "model": "github-copilot/claude-opus-4.5",            "variant": "max" },
    "writing":              { "model": "github-copilot/claude-haiku-4.5" }
  }
}
```

---

## 快速参考卡

```bash
# 升级
opencode upgrade && bun update -g oh-my-opencode

# 诊断
bunx oh-my-opencode doctor --verbose

# 查看模型
opencode models --refresh

# 验证模型
opencode run "hello" --model google/antigravity-claude-opus-4-6-thinking

# Ultrawork 快速任务
ulw 修复所有 TypeScript 类型错误

# 精确任务
@plan "重构用户认证模块" → /start-work
```

## 其他工具与服务

---

### Claude Code Router

通过路由层使用 Claude，支持多提供商切换。

**安装：**

```bash
npm install -g @anthropic-ai/claude-code
npm install -g @musistudio/claude-code-router
```

**常用命令：**

| 命令 | 说明 |
|------|------|
| `ccr status` | 查看路由状态 |
| `ccr restart` | 重启路由服务 |
| `ccr code` | 启动 Claude Code（经路由）|
| `ccr ui` | 打开 Web UI 界面 |

---

### CC Club

通过 GitHub 账号（`gliusheng@gmail.com`）登录使用 Claude。

| 项目 | 值 |
|------|-----|
| 官网 | [claude-code.club](https://www.claude-code.club/) |
| API Base URL | `https://claude-code.club/api` |
| API Key | `cr_d7970483bd17dd18efd292f98643a9a3a6b9040a88e1953b6343aa8cda44a7b6` |

---

### 推理时代（AIHubMix）

| 项目 | 值 |
|------|-----|
| 账号 | `gliusheng@gmail.com` |
| API Base URL | `https://aihubmix.com/v1` |
| API Key | `sk-aQ8p5iNiNXwhm1D8282a1706FeF0414dAd0eC487E9D92936` |

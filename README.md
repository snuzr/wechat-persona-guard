# WeChat Persona Guard

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-blue.svg)](#环境要求)
[![WeChat](https://img.shields.io/badge/WeChat-PC%204.x-07C160.svg)](#环境要求)
[![MCP](https://img.shields.io/badge/MCP-Windows--MCP%20v3.1-purple.svg)](#环境要求)
[![Python](https://img.shields.io/badge/Python-3.10%2B-yellow.svg)](#辅助脚本)

一个专为 **Google Antigravity**（及兼容 [`SKILL.md`](./SKILL.md) 的智能体框架）打造的 **PC 微信 4.x（`Weixin.exe`）角色扮演优先（RP-Ready）自动/辅助回复与双引擎防漏监测 Skill**，基于 **Enhanced Windows-MCP v3.1** 构建。

它一方面通过 **启动只读扫描 → 用户选定目标 → 发送前标题三重校验（`target_lock`）** 杜绝回错人、误发群聊的风险；另一方面通过 **OCR 快检 + 位移/间距异常检测 + 视觉防漏兜底（阅后即删）** 解决 PC 微信 4.x 容易漏掉短句、标点、表情包与红点的痛点，并内置完整的 **世界观 / 情绪压力计 / OOC 防护 / 剧情记忆** 角色扮演引擎与 6 套即用预设。

> [English README](./README_EN.md) | [English Detailed Guide](./references/en-usage-guide.md)

## 核心特性

### 1. 角色扮演优先引擎（`persona.roleplay`）

- **世界观与关系矩阵**：支持配置 `worldview`（世界观背景）、`relationship_to_owner`（与本尊关系）、`relationship_to_target`（与对话对象关系）以及 `plot_hooks`（剧情钩子）。
- **叙事与动作描写控制**：`narration_style` 支持 `dialogue_only`（纯对白）、`subtle_action`（轻量动作提示）、`theatrical`（剧场化描写），并由 `stage_direction_limit`（`0..5` 整数，默认 `1`）限制单条回复最多包含几处括号/舞台动作描写，防止微信聊天变成冗长小说。
- **OOC 防护（`ooc_guard`）**：支持 `enabled`、`strictness`（`low`/`medium`/`high`）与 `forbidden_meta_phrases`，在角色扮演模式下拦截出戏的元语言；同时明确 **`identity_policy.disclose_ai` 在被直问身份或合规场景下优先级高于 `ooc_guard`**，兼顾沉浸感与诚实透明。
- **动态情绪与压力计（`emotion_state`）**：内置 `initial_mood`、`mood_axis`、`memory_notes_per_session`（会话级剧情记忆条数）与 `pressure_meter`（`threshold_to_hint` / `threshold_to_shift` / `decay_on_calm_turn`），实现自然的情绪递进、副人格压迫切换与平静回合回落。
- **按联系人覆盖人格**：通过 `per_contact_overrides` 对不同联系人切换不同预设或关闭副人格（例如对 `示例同事` 使用冷静秘书，对 `示例好友A` 使用幽默搭子）。

### 2. 启动扫描、目标选择与防回错锁（`target_lock`）

- **启动先只读扫描**：启动后首先只读扫描左侧会话列表，生成带编号的候选联系人表格，自动标记并排除系统账号（如公众号、服务号、微信支付）与免打扰灰点会话。
- **用户显式确认目标**：严格等待用户输入编号或名称确认目标（`allowed_contacts` / `selection_mode: "interactive"` / `lock_single_contact`），未确认前**绝不发送任何消息**。
- **每次发送前标题强校验**：每次调用 `SendToWindow` 前都会读取顶部聊天标题区域（`header_region_rel: [0.35, 0.0, 0.85, 0.12]`），按 `exact` / `contains` / `fuzzy` 模式比对当前目标联系人。若不匹配，仅按 `switch_and_reverify` 尝试切回并复核一次；仍不一致则立即触发 **`TARGET_MISMATCH_LOCK`** 停机告警。

### 3. 双引擎防漏监测（告别漏消息）

- **引擎 1（毫秒级 OCR 快检）**：零图片 Token 消耗扫描窗口，同步追踪**右侧新增文本**、**已有气泡 `Y` 坐标上移**、**相邻气泡纵向间距异常（`> 90px`）**、**左侧预览文本变动**与**“对方正在输入…”**提速信号（`typing_boost`）。
- **引擎 2（视觉防漏兜底）**：在 OCR 出现异常信号，或每 `N` 轮常态监测定期执行带标尺截图核验，准确辨识未读红点、白/绿气泡方向、表情包、图片与极短文字。
- **阅后即删零残留**：所有 `media_*.png` 临时截图在核验完成后立即删除，磁盘零残留。
- **自适应动态频率**：活跃/输入期 **2s**、常态 **6s**、空闲退避至 **15s / 30s**，兼顾秒回与额度控制。

### 4. 6 套开箱即用 RP 预设

所有预设均位于 [`./presets/`](./presets/) 目录，可直接加载或作为二创模板：

| 预设 ID | 定位与风格 | 副人格 / 压力机制 | 适用场景 |
| :--- | :--- | :--- | :--- |
| `dual-detective` | 冷静高智商推理搭档 | 开启（压力触发锋芒副人格） | 悬疑感 RP、熟人趣味博弈 |
| `calm-secretary` | 冷静专业职场秘书 | 关闭 | 工作沟通、礼貌待回、拟稿辅助 |
| `warm-companion` | 温柔元气日常搭子 | 关闭 | 日常闲聊、情绪陪伴、晚间轻对话 |
| `witty-friend` | 幽默调皮损友 | 关闭（可选开启） | 熟人吐槽、轻松接梗 |
| `minimal-safe` | 极简安全占位模板 | 关闭 | 首次演练、自定义人格起步 |
| `tsundere-scholar` | 傲娇博学学者（`theatrical`, `limit: 2`） | 开启（触发直率护短模式） | 学院/奇幻 RP、反差萌互动 |

### 5. 全链路安全与隐私护栏

- **多运行模式**：`auto_reply`（自动托管）、`draft_only`（仅拟稿）、`alert_only`（仅提醒）、`proactive_chat`（主动破冰），并支持 `dry_run` 无风险演练。
- **精细过滤与时段控制**：白名单 / 黑名单、系统账号与免打扰灰点过滤、群聊仅 `@` 回复、生效时段（`active_hours`）。
- **防失控与敏感接管**：防机器人互刷上限、防复读窗口、拟人化延迟抖动、敏感操作（转账/红包/验证码/借款/通话）礼貌延后并通知本尊、急停词（`/stop`、`停止托管`、`暂停分身`）、MCP 错误停机码。
- **环境与隐私零污染**：自动恢复剪贴板、光标与窗口焦点；默认不落盘聊天记录；[`./scripts/install_skill.ps1`](./scripts/install_skill.ps1) 仅复制 Skill 文件，**绝不修改 PowerShell `$PROFILE`**。

## 架构概览

```mermaid
flowchart TD
    A["启动: 加载配置与预设并定位唯一 Weixin.exe hwnd"] --> B["初始只读扫描左侧会话列表 (过滤系统账号与免打扰灰点)"]
    B --> C["输出编号候选表并等待用户选定目标 (target_lock)"]
    C --> D["锁定会话目标 (allowed_contacts / lock_single_contact)"]
    D --> E["双引擎监测: OCR 快检 (Y位移 / >90px间距 / 预览 / 正在输入)"]
    E --> F{"异常信号或第 N 轮定期检查?"}
    F -- 否 --> E
    F -- 是 --> G["视觉兜底核验 (红点 / 气泡方向 / 表情包) 并立即删除 media_*.png"]
    G --> H{"检测到目标新消息?"}
    H -- 否 --> E
    H -- 是 --> I["安全护栏检查 (急停词 / 禁聊 / 敏感操作 / 频控)"]
    I -- 拦截 --> J["礼貌延后 / 提醒本尊 / 暂停托管"]
    I -- 放行 --> K["RP 引擎: 世界观 / 压力计 / 情绪状态 / 剧情记忆 / OOC 防护"]
    K --> L{"dry_run 或 draft_only?"}
    L -- 是 --> M["仅在终端输出拟定回复"]
    L -- 否 --> N["发送前标题强校验 (header_region_rel)"]
    N -- 不匹配 --> O["switch_and_reverify 切回并复核 (最多 1 次)"]
    O -- 仍不匹配 --> P["立即停机并告警: TARGET_MISMATCH_LOCK"]
    N -- 匹配 --> Q["SendToWindow 发送并恢复剪贴板/光标/焦点"]
    O -- 复核匹配 --> Q
    Q --> R["切入 2s 活跃期并更新会话情绪/压力状态"]
    R --> E
```

## 目录结构

```text
wechat-persona-guard/
├── SKILL.md                             # 核心 Skill 指令（工作流与行为约束）
├── README.md                            # 中文 GitHub 主页与完整使用指南
├── README_EN.md                         # 英文 GitHub 主页与完整使用指南
├── LICENSE                              # MIT 开源协议
├── .gitignore                           # 排除本地私有配置、截图与日志
├── config/
│   ├── config.example.json              # 全量配置模板（含 target_lock 与 persona.roleplay）
│   └── config.schema.json               # JSON Schema 校验定义
├── presets/
│   ├── dual-detective.json              # 预设 1：高智商双人格侦探
│   ├── calm-secretary.json              # 预设 2：冷静专业职场秘书
│   ├── warm-companion.json              # 预设 3：温柔元气日常搭子
│   ├── witty-friend.json                # 预设 4：幽默调皮损友
│   ├── minimal-safe.json                # 预设 5：极简安全占位
│   └── tsundere-scholar.json            # 预设 6：嘴硬心软学院派学者
├── references/
│   ├── configuration-guide.md           # 配置项逐项详解（中文）
│   ├── persona-design.md                # RP 人格、压力计与情绪状态设计指南
│   ├── target-lock-workflow.md          # 启动扫描、目标锁定与防回错流程详解
│   ├── dual-engine-detection.md         # 双引擎防漏与标题区域校验原理
│   ├── safety-and-troubleshooting.md    # 合规护栏、停机码与排错指南
│   └── en-usage-guide.md                # 英文完整使用与 RP 配置指南
├── examples/
│   ├── start-prompts.md                 # 中英文一键启动提示词集合
│   └── scenario-walkthrough.md          # 脱敏完整运行演示（扫描/压力计/拦截误发）
└── scripts/
    ├── validate_config.py               # 零依赖配置/预设校验与隐私自检脚本
    ├── cleanup_screenshots.py           # 残留临时截图安全清理脚本
    └── install_skill.ps1                # 一键安装脚本（绝不改动 $PROFILE）
```

## 环境要求

- **操作系统**：Windows 10 / 11
- **目标客户端**：PC 微信 4.x（`Weixin.exe`，保持窗口可见、未最小化且未与当前终端产生管理员权限隔离）
- **桌面 MCP**：[windows-computer-use-pro / Enhanced Windows-MCP v3.1](https://github.com/Sensrey/windows-computer-use-pro)（需提供 `ListWindows`、`InspectWindow`、`SendToWindow`、`BatchActions`）
- **可选脚本环境**：Python 3.10+（仅标准库，零第三方依赖，用于运行 [`validate_config.py`](./scripts/validate_config.py) 与 [`cleanup_screenshots.py`](./scripts/cleanup_screenshots.py)）

## 安装与快速开始

### 第 1 步：安装 Skill

使用 [`./scripts/install_skill.ps1`](./scripts/install_skill.ps1)（仅复制文件，自动排除 `*.local.json`、`media_*.png`、`.git` 与日志，**绝不修改 PowerShell `$PROFILE`**）：

```powershell
# 安装到当前工作区 .agents/skills/wechat-persona-guard
.\scripts\install_skill.ps1 -Scope workspace

# 或安装到全局 ~/.gemini/config/skills/wechat-persona-guard
.\scripts\install_skill.ps1 -Scope global

# 若目录已存在且需要覆盖安装
.\scripts\install_skill.ps1 -Scope workspace -Force
```

也可以手动将本仓库目录复制到 `.agents/skills/wechat-persona-guard` 或 `~/.gemini/config/skills/wechat-persona-guard`。

### 第 2 步：创建并校验个人配置

```powershell
Copy-Item .\config\config.example.json .\config\config.local.json
# 按需编辑 config.local.json（已在 .gitignore 中忽略，避免误传真实联系人信息）
python .\scripts\validate_config.py .\config\config.local.json --presets .\presets
```

### 第 3 步：安全启动（推荐先用 `dry_run`）

在 Antigravity 对话中发送启动指令（更多模板见 [`./examples/start-prompts.md`](./examples/start-prompts.md)）：

- **演练模式 + 启动扫描确认**：
  > 使用 `wechat-persona-guard` 技能，加载 `config.local.json` 并开启 `dry_run`。先执行左侧会话只读扫描并列出编号表，等我选定目标后再开始 10 分钟监测（只汇报拟定回复，不实际发送）。
- **单联系人锁定 + 角色扮演**：
  > 使用 `wechat-persona-guard` 技能，采用 `tsundere-scholar` 预设，开启 `lock_single_contact`；先扫描联系人并让我选定唯一目标，运行 20 分钟，开启双引擎防漏与发送前标题校验。

## 启动扫描与防回错锁演示

在启用 `target_lock` 后，Skill 会严格按 **扫描 → 选择 → 锁定 → 发送前校验** 四步运行（详见 [`./references/target-lock-workflow.md`](./references/target-lock-workflow.md) 与 [`./examples/scenario-walkthrough.md`](./examples/scenario-walkthrough.md)）：

1. **只读扫描左侧列表**，过滤系统账号与免打扰灰点，输出编号候选表（以下为脱敏示例）：

| 编号 | 会话名称（脱敏示例） | 类型 | 状态 | 是否候选 |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `示例好友A` | 私聊 | 未读红点 (1) | ✅ 可选 |
| 2 | `示例同事` | 私聊 | 正常 | ✅ 可选 |
| 3 | `示例群聊` | 群聊 | 免打扰灰点 | ⛔ 默认排除 |
| - | `微信支付` / `公众号` | 系统 | 系统账号 | ⛔ 自动忽略 |

2. **等待用户回复确认**（如：“选 1” 或 “只选 示例好友A，锁定单联系人”），确认后写入本轮 `allowed_contacts`。
3. **每次 `SendToWindow` 前核对顶部标题**（`header_region_rel`）：
   - 标题匹配 → 允许发送；
   - 标题不匹配 → 按 `switch_and_reverify` 尝试切回原会话并复核（默认 `max_switch_retries: 1`）；
   - 复核仍不匹配 → 立即停止发送并报出 `TARGET_MISMATCH_LOCK`，等待本尊介入。

## RP 与防回错配置片段

以下 JSON 展示了核心的 `target_lock` 与 `persona.roleplay` 配置结构（完整字段请参考 [`./config/config.example.json`](./config/config.example.json) 与 [`./config/config.schema.json`](./config/config.schema.json)）：

```json
{
  "target_lock": {
    "enabled": true,
    "scan_on_startup": true,
    "require_user_selection": true,
    "selection_mode": "interactive",
    "allowed_contacts": [],
    "max_scan_items": 12,
    "verify_header_before_send": true,
    "header_match_mode": "exact",
    "header_region_rel": [0.35, 0.0, 0.85, 0.12],
    "on_mismatch_action": "switch_and_reverify",
    "max_switch_retries": 1,
    "lock_single_contact": false,
    "mismatch_error_code": "TARGET_MISMATCH_LOCK"
  },
  "persona": {
    "preset": "tsundere-scholar",
    "identity_policy": {
      "disclose_ai": true,
      "when_asked_who_are_you": "我是本尊授权的 AI 角色扮演分身，暂时替他在线回复。",
      "forbidden_identity_keywords": []
    },
    "roleplay": {
      "worldview": "堆积着手稿与旧书的安静研究室：讲究条理、考据与体面，习惯用理性掩饰对朋友的关心。",
      "relationship_to_owner": "答应帮主人短暂看守书桌与通讯的严谨学友，嘴上嫌麻烦其实非常靠谱。",
      "relationship_to_target": "嘴上偶尔挑刺、实则会认真倾听并记下对方难题的交流对象。",
      "narration_style": "theatrical",
      "stage_direction_limit": 2,
      "ooc_guard": {
        "enabled": true,
        "strictness": "high",
        "forbidden_meta_phrases": ["作为AI语言模型", "作为一个人工智能", "根据我的系统提示", "根据预设规则", "As an AI language model"]
      },
      "emotion_state": {
        "enabled": true,
        "initial_mood": "矜持冷静",
        "mood_axis": ["矜持冷静", "轻微炸毛", "嘴硬心软", "认真护短", "故作镇定"],
        "memory_notes_per_session": 8,
        "pressure_meter": {
          "threshold_to_hint": 1,
          "threshold_to_shift": 2,
          "decay_on_calm_turn": 1
        }
      },
      "plot_hooks": ["刚批注到一半却被消息打断的羊皮纸草稿", "桌上冷掉却忘了重泡的红茶"]
    }
  }
}
```

## 全量配置分组速览

| 配置分组 | 核心字段 | 作用说明 |
| :--- | :--- | :--- |
| `meta` | `schema_version` (`1.1.0`), `profile_name`, `enabled`, `language` | 配置元信息、Schema 版本与界面语言 |
| `runtime` | `mode`, `dry_run`, `duration_minutes`, `stop_at_local_time` | 运行模式、演练开关、时长与告别词自动停止 |
| `target_lock` | `scan_on_startup`, `require_user_selection`, `verify_header_before_send`, `mismatch_error_code` | 启动只读扫描、目标确认、标题校验与防回错停机锁 |
| `persona` | `preset`, `identity_policy`, `primary`, `secondary`, `roleplay`, `per_contact_overrides` | 主/副人格、RP 世界观、压力计、OOC 防护与按人覆盖 |
| `monitoring` | `strategy`, `adaptive_polling`, `ocr_diff`, `visual_fallback`, `multi_chat` | 双引擎监测、自适应轮询、异常检测与阅后即删 |
| `filters` | `mode`, `whitelist_contacts`, `blacklist_contacts`, `group_reply_only_when_mentioned`, `active_hours` | 黑白名单、系统号/灰点过滤、群 `@` 与生效时段 |
| `reply` | `max_chars`, `max_bubbles_per_reply`, `reply_delay_ms_range`, `anti_repeat_window`, `proactive_icebreaker` | 回复长度、连发限制、拟人延迟与主动破冰 |
| `safety` | `blocked_topics`, `never_auto_handle`, `kill_switch_keywords`, `anti_spam`, `stop_on_mcp_errors` | 合规红线、敏感操作接管、急停词与错误停机 |
| `privacy` | `auto_delete_screenshots`, `persist_chat_logs`, `clipboard_restore`, `cursor_and_focus_restore` | 零截图残留、日志脱敏、剪贴板与焦点还原 |
| `window` | `process_name`, `input_box_rel`, `chat_split_rel_x`, `bubble_direction_split_rel_x`, `submit_key` | 微信窗口匹配与分辨率无关的相对比例坐标 |

## 辅助脚本

全部脚本位于 [`./scripts/`](./scripts/)，无需安装第三方 Python 包：

```powershell
# 1. 校验主配置、全部 RP 预设，并扫描仓库隐私/残留截图
python .\scripts\validate_config.py .\config\config.example.json --presets .\presets --audit-repo .

# 2. 预览（--dry-run）或实际清理残留的 media_*.png 临时截图
python .\scripts\cleanup_screenshots.py --path . --recursive --dry-run
python .\scripts\cleanup_screenshots.py --path . --recursive

# 3. 安装 Skill 到 workspace 或 global 目录（绝不修改 $PROFILE）
.\scripts\install_skill.ps1 -Scope workspace
.\scripts\install_skill.ps1 -Scope global -Force
```

## 文档导航

| 文档 | 说明 |
| :--- | :--- |
| [SKILL.md](./SKILL.md) | 核心 Skill 定义、五步工作流与执行准则 |
| [config/config.example.json](./config/config.example.json) | 完整可编辑的配置模板 |
| [config/config.schema.json](./config/config.schema.json) | JSON Schema 校验规范 |
| [presets/](./presets/) | 6 套开箱即用的 RP 人格预设目录 |
| [references/configuration-guide.md](./references/configuration-guide.md) | 全配置分组与参数逐项说明 |
| [references/persona-design.md](./references/persona-design.md) | 角色扮演、情绪压力计与 OOC 防护设计指南 |
| [references/target-lock-workflow.md](./references/target-lock-workflow.md) | 启动扫描、目标锁定与防回错三重校验详解 |
| [references/dual-engine-detection.md](./references/dual-engine-detection.md) | OCR + 视觉兜底与标题区域检测原理 |
| [references/safety-and-troubleshooting.md](./references/safety-and-troubleshooting.md) | 安全护栏、`TARGET_MISMATCH_LOCK` 与常见问题排错 |
| [references/en-usage-guide.md](./references/en-usage-guide.md) | 英文版完整使用与 RP 自定义指南 |
| [examples/start-prompts.md](./examples/start-prompts.md) | 中英文常用一键启动话术 |
| [examples/scenario-walkthrough.md](./examples/scenario-walkthrough.md) | 脱敏完整运行流程演练 |
| [scripts/validate_config.py](./scripts/validate_config.py) | 配置校验、预设校验与隐私自检脚本 |
| [scripts/cleanup_screenshots.py](./scripts/cleanup_screenshots.py) | 临时截图安全清理脚本 |
| [scripts/install_skill.ps1](./scripts/install_skill.ps1) | 一键安装脚本 |
| [README_EN.md](./README_EN.md) | 英文 GitHub 主页说明 |
| [LICENSE](./LICENSE) | MIT 开源许可证 |

## 常见问题（FAQ）

**Q1：为什么启用 `ooc_guard` 后，还要保留 `identity_policy.disclose_ai`？**  
两者解决不同场景：`ooc_guard` 负责在双方知情的 RP 娱乐中减少破坏沉浸感的元语言（如“作为大语言模型”）；`identity_policy` 控制被对方认真追问真实身份时是否诚实披露 AI 身份以及避免暴露内部设定词。建议在非纯熟人剧场场景保持诚实披露。

**Q2：触发 `TARGET_MISMATCH_LOCK` 后怎么办？**  
说明发送前检测到的聊天标题与用户锁定的目标不一致，且一次 `switch_and_reverify` 仍未恢复一致。这是刻意设计的防误发熔断机制：请先在微信手动切回正确会话、检查 `header_region_rel` 是否适配当前窗口尺寸，再重新启动监测。

**Q3：为什么一定要先只读扫描并让用户选联系人？**  
PC 微信 4.x 窗口左侧列表常混有免打扰群聊、工作群和系统服务号。强制先扫描、排除干扰项并由用户明确确认目标，可以从源头避免误回敏感会话或群聊社死。

**Q4：微信窗口拖动或缩放后，坐标会失效吗？**  
默认 `input_box_rel`、`chat_split_rel_x`、`bubble_direction_split_rel_x` 与 `header_region_rel` 均使用相对窗口矩形的 `0..1` 比例值，拖动或常规缩放后仍可正常换算。若极端窄屏导致标题被截断，可将 `header_match_mode` 设为 `contains` 并适当微调比例。

**Q5：真的不会在磁盘留下聊天截图吗？**  
默认 `privacy.auto_delete_screenshots: true`，每次视觉核验结束后会立即删除 `media_*.png`。若因异常中断怀疑有残留，可随时执行 `python .\scripts\cleanup_screenshots.py --path . --recursive --dry-run` 检查并清理。

## 隐私与免责声明

1. **严禁提交真实隐私数据**：发布或分享前请勿提交 `config.local.json`、真实联系人姓名、真实群聊名称、手机号、邮箱、微信截图或聊天记录。仓库自带的 `.gitignore` 与 `validate_config.py --audit-repo` 可协助排查。
2. **合法与知情使用**：请仅在对方知情或双方友好娱乐的场景下启用自动回复与角色扮演；严禁用于消息轰炸、骚扰、冒充他人欺诈或处理转账、验证码等敏感事务。
3. **风险自担**：桌面自动化控制微信客户端可能涉及软件服务条款限制，请使用者自行评估并承担相关风险。

## License

本项目采用 [MIT License](./LICENSE) 开源协议。

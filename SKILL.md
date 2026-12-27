---
name: wechat-persona-guard
description: >-
  Use this skill when the user asks to take over PC WeChat (Weixin.exe) with
  Enhanced Windows-MCP (windows-mcp) for automated or assisted replies, deep
  roleplay (RP) personas (worldview, emotion/pressure meter, OOC guard, plot
  hooks, dual-persona or tsundere-scholar presets), startup contact scan with
  user selection and triple-check target-lock anti-misreply, dual-engine OCR +
  visual anti-miss monitoring with automatic screenshot deletion, or configuring
  WeChat hosting safety guardrails.
---

# WeChat Persona Guard（微信双引擎托管、深度 RP 与防误回锁 Skill）

基于 `windows-mcp`（Enhanced Windows-MCP v3.1）的 PC 微信 4.x 智能托管工作流。通过 **启动只读扫描 + 用户点选目标 + 发前抬头三重校验防误回锁（`target_lock`）**、**OCR 快检 + 视觉防漏兜底（阅后即删）** 以及 **深度角色扮演引擎（`persona.roleplay`）**，在确保安全可控、零错发与零磁盘残留的前提下，实现高沉浸感、高可靠性的消息值守与 RP 互动。

> [!IMPORTANT]
> 本 Skill **严禁**用于消息轰炸、骚扰、诈骗或绕过平台风控；绝不修改用户 PowerShell 配置（`$PROFILE`）；默认开启启动扫列表点选目标、发前抬头防误回锁、截图阅后即删与敏感操作人工接管。

## 目录导航（按需读取）

- 主文档：[README.md](./README.md) ｜ [README_EN.md](./README_EN.md)
- 配置模板：[config/config.example.json](./config/config.example.json)（校验模式：[config/config.schema.json](./config/config.schema.json)）
- 6 套 RP 预设：[presets/](./presets/)（`dual-detective` / `calm-secretary` / `warm-companion` / `witty-friend` / `minimal-safe` / `tsundere-scholar`）
- 详细参数文档：[references/configuration-guide.md](./references/configuration-guide.md)
- RP 人格设计指南：[references/persona-design.md](./references/persona-design.md)
- 防误回锁工作流：[references/target-lock-workflow.md](./references/target-lock-workflow.md)
- 双引擎防漏原理：[references/dual-engine-detection.md](./references/dual-engine-detection.md)
- 安全护栏与排错：[references/safety-and-troubleshooting.md](./references/safety-and-troubleshooting.md)
- 英文完整指南：[references/en-usage-guide.md](./references/en-usage-guide.md)
- 启动话术与脱敏演练：[examples/start-prompts.md](./examples/start-prompts.md)、[examples/scenario-walkthrough.md](./examples/scenario-walkthrough.md)
- 辅助脚本：[scripts/validate_config.py](./scripts/validate_config.py)、[scripts/cleanup_screenshots.py](./scripts/cleanup_screenshots.py)、[scripts/install_skill.ps1](./scripts/install_skill.ps1)

## 执行工作流（强制 5 步）

> [!CAUTION]
> **未经 Step 2 扫描与目标确认，严禁向任何联系人发送消息；每次 `SendToWindow` 前必须通过 Step 4 三重防误回校验，否则立即停发并报告 `TARGET_MISMATCH_LOCK`。**

### Step 1：加载配置/预设与定位唯一微信窗口

1. 检查用户是否提供了本地配置文件（如 `config/config.local.json`）或在对话中直接指定了参数；未指定时以 [config/config.example.json](./config/config.example.json) 为基线。
2. 如用户选择了预设人格，加载 `presets/<preset>.json`（含 `roleplay`、`identity_policy`、`primary`、`secondary`）并合并用户覆盖项（如 `owner_display_name`、`forbidden_identity_keywords`、`when_asked_who_are_you`、`target_lock.allowed_contacts`、`duration_minutes`）。
3. 落盘配置可执行校验，确认 `target_lock` 与 `persona.roleplay` 合法且无隐私泄露：
   ```powershell
   python ./scripts/validate_config.py ./config/config.local.json
   ```
4. 调用 `ListWindows(filter_text="微信")` 获取 `Weixin.exe` 的唯一 `hwnd:<id>` 与 `rect=[left, top, right, bottom]`。若存在多个同名窗口、`handle_override` 不匹配或 `UIPI_BLOCKED`，立即停止并汇报。
5. 按相对比例计算窗口关键区域（窗口移动或缩放后必须重新计算，禁止写死像素）：
   - 左右分界：`split_x = left + width * window.chat_split_rel_x`（默认 `0.35`）
   - 会话抬头核验框：`target_lock.header_region_rel`（默认 `[0.35, 0.0, 0.85, 0.12]`）
   - 输入框点击点：`[left + width * window.input_box_rel[0], top + height * window.input_box_rel[1]]`（默认 `[0.60, 0.88]`）
   - 我方/对方气泡方向参考分界：`left + width * window.bubble_direction_split_rel_x`（默认 `0.62`）

### Step 2：启动只读扫描左侧会话列表 & 用户选择目标联系人

1. 当 `target_lock.enabled=true` 且 `target_lock.scan_on_startup=true` 时，**在发送任何消息前**执行一次**只读**扫描：
   - 调用 `InspectWindow(window="hwnd:<id>", view="ocr")` 读取左侧区域（`x < split_x`），最多采集 `target_lock.max_scan_items`（默认 `12`）条可见会话。
   - 若 OCR 对红点/灰点（免打扰）或群聊图标有歧义，辅以一次 `InspectWindow(window="hwnd:<id>", view="image", overlay="ruler")`，用 `read_file` 识别完毕后**立即删除**该 `media_*.png` 临时截图。
2. 按规则标记候选状态：
   - 命中 `filters.ignore_system_accounts`（如 `公众号`、`服务号`、`微信团队`、`文件传输助手`）→ 标为 `排除（系统账号）`；
   - 命中 `filters.blacklist_contacts` → 标为 `排除（黑名单）`；
   - 仅有免打扰灰点且 `monitoring.multi_chat.ignore_muted_grey_dot=true` → 标为 `排除（免打扰灰点）`；
   - 其余可见好友/群聊按顺序编号为 `1..N`。
3. 向用户输出**编号候选表**（严格使用脱敏备注，不持久化聊天记录）：
   | 编号 | 会话名称 | 类型 | 状态/未读标记 | 默认判定 |
   | --- | --- | --- | --- | --- |
   | 1 | 示例好友A | 私聊 | 🔴 红点未读 | 可选 |
   | 2 | 示例同事 | 私聊 | 已读 | 可选 |
   | 3 | 示例群聊 | 群聊 | ⚪ 灰点免打扰 | 排除 |
4. **等待用户明确选择目标**：
   - 若 `target_lock.selection_mode="interactive"`（默认）或 `target_lock.require_user_selection=true`：**必须等待用户回复**选择单个编号、多个编号或确认清单，写入本轮会话的 `target_lock.allowed_contacts`（并决定是否启用 `lock_single_contact=true`）。
   - 若 `target_lock.selection_mode="configured"` 且 `allowed_contacts` 非空：仍须在回复前把已锁定清单展示给用户核对一次，确认无误再进入监测循环。
   - 用户确认前，**严禁调用 `SendToWindow`**，也不得擅自切换聊天发送开场白。

### Step 3：双引擎监测、会话抬头读取与 RP 情绪/压力状态追踪

详细检测原理见 [references/dual-engine-detection.md](./references/dual-engine-detection.md)，RP 设计范式见 [references/persona-design.md](./references/persona-design.md)。

1. **引擎 1：OCR 毫秒级快检 + 抬头读取**
   - 调用 `InspectWindow(window="hwnd:<id>", view="ocr")`。
   - **读取右侧顶部抬头区域 `target_lock.header_region_rel`**，记录当前打开的会话名 `current_header`。
   - 忽略系统账号、黑名单以及不在 `target_lock.allowed_contacts` 中的联系人。
   - 检查四类异常信号：右侧出现新文本行（对方气泡区）、已有气泡 `Y` 坐标上移（`>= y_shift_threshold_px`）、相邻气泡间距异常（`> detect_gap_anomaly_px`，默认 `90px`）、左侧列表预览变化/可疑孤立字符/“对方正在输入…”。
2. **引擎 2：视觉防漏兜底（阅后即删）**
   - 触发条件：OCR 异常或歧义、疑似表情包/图片、**抬头文字识别不清**，或连续 `periodic_every_n_normal_rounds`（默认 `3`）轮常态 OCR 无变化。
   - 调用 `InspectWindow(window="hwnd:<id>", view="image", overlay="ruler")` 核验红点/灰点、白绿气泡方向及抬头名称，读取完毕后**立刻 `Remove-Item -Force` 删除临时截图**。
3. **多会话切换约束**：仅当 `lock_single_contact=false` 且 `multi_chat.auto_switch_unread=true` 时，才允许点击**已选入 `allowed_contacts` 且带红点**的会话条目。
4. **RP 状态机与情绪/压力追踪（`persona.roleplay`）**：
   - 维护轻量会话态：`current_mood`（初始 `emotion_state.initial_mood`，沿 `mood_axis` 演进）、`pressure_score`（初始 `0`）、`session_memory_notes`（最多保留 `memory_notes_per_session` 条非敏感剧情要点）、`active_persona`（`primary` / `secondary`）。
   - **压力计推进**：每轮收到质疑、催促、挑衅或 `secondary.trigger_keywords` 时累加压力：
     - `pressure_score >= threshold_to_hint` → 进入 `level_1_hint`（轻微流露锋芒/反差）；
     - `pressure_score >= threshold_to_shift`（且 `secondary.enabled=true`）→ 切至 `secondary`（如锋芒副人格或直率护短模式），严格保持合规与无辱骂；
     - 对方语气缓和、转移话题或致歉 → 按 `decay_on_calm_turn` 衰减，归零并满足 `cooldown_turns` 后平稳切回 `primary`。
   - **叙事风格与动作限制**：按 `narration_style`（`dialogue_only` / `subtle_action` / `theatrical`）生成对白，括号/舞台动作总数不得超过 `stage_direction_limit`，可自然衔接 `plot_hooks` 增强沉浸感。
   - **OOC 护栏与诚实披露**：平时遵守 `ooc_guard.forbidden_meta_phrases` 不主动出戏（避免“作为AI语言模型”等打破氛围的套话）；**但当对方直接询问身份（“你是谁/是不是真人”）或触发安全/合规边界时，`persona.identity_policy`（`disclose_ai` 与 `when_asked_who_are_you`）优先级高于 `ooc_guard`**，必须诚实回应，且绝不输出 `forbidden_identity_keywords`。
5. **自适应动态频率调度（使用 `schedule`）**：
   - “正在输入…” / 刚收到或刚回复 → `active_interval_sec`（`2s`）；常态 → `normal_interval_sec`（`6s`）；连续无变化 → 退避至 `idle_interval_sec`（`15s`）/ `deep_idle_interval_sec`（`30s`）。

### Step 4：安全决策与发前三重防误回校验（`target_lock`）

完整流程图与边界说明见 [references/target-lock-workflow.md](./references/target-lock-workflow.md)。

1. **安全前置拦截**：
   - 命中 `safety.kill_switch_keywords`（如 `/stop`、`停止托管`）→ 立即停机；
   - 命中敏感事项（转账、红包、借款、验证码、隐私、加好友、通话、重要承诺）→ 按 `handoff_action` 礼貌延后并提醒本尊；
   - 命中 `blocked_topics` 或违背 `standing_principles` → 礼貌跳过。
2. **演练与草稿模式**：若 `runtime.dry_run=true` 或 `mode="draft_only"`，仅在终端输出拟定回复、`current_mood`、`pressure_score` 与校验状态，**不调用 `SendToWindow`**；若 `mode="alert_only"`，仅汇报未读摘要。
3. **发前三重 Target Lock 校验（当 `target_lock.enabled=true` 且 `verify_header_before_send=true`）**：
   - **第 1 重（抬头核验）**：读取当前右侧聊天抬头区域 `header_region_rel` 的文字（必要时用一次视觉核验并删图），按 `header_match_mode`（`exact` / `contains` / `fuzzy`）对比本次拟回复的 `target_contact`。
   - **第 2 重（不匹配自愈重试）**：若抬头与 `target_contact` 不符：
     - 若 `on_mismatch_action="switch_and_reverify"` 且已重试次数 `< max_switch_retries`（默认 `1`），点击左侧列表中 `target_contact` 对应条目，重新读取抬头并复核；
     - 若 `on_mismatch_action="pause_and_alert"`，或已耗尽重试次数 → 跳至第 3 重立即熔断。
   - **第 3 重（终局硬门禁）**：确认 (a) 抬头严格匹配 `target_contact`，(b) `target_contact` 属于本轮 `allowed_contacts` 且不在黑名单/系统账号内，(c) 若 `lock_single_contact=true` 则与唯一锁定对象一致。任一不满足，**禁止调用 `SendToWindow`**，立即以错误码 **`TARGET_MISMATCH_LOCK`**（或配置项 `target_lock.mismatch_error_code`）暂停发送并告警用户！
4. **执行发送与只读复核**：
   - 遵守 `reply.max_chars`、`reply.max_bubbles_per_reply`（默认 `1`）、`max_consecutive_auto_replies` 与 `safety.anti_spam`。
   - 调用：
     ```text
     SendToWindow(
       window="hwnd:<id>",
       loc=[input_x, input_y],
       text="<回复内容>",
       submit_key="Return",
       submit_unverified=true,
       restore_cursor=true,
       restore_focus=true,
       operation_id="<unique_id>"
     )
     ```
   - 遇 `UIPI_BLOCKED`、`AMBIGUOUS_TARGET`、`MODAL_BLOCKED`、`CONTROL_DISABLED`、`FOCUS_LOST`、`OCR_OCCLUDED`、`TARGET_MISMATCH_LOCK` → 立即停写并汇报。
   - 遇 `SUBMITTED_UNVERIFIED` / `PASTE_UNVERIFIED` / `INVOKE_DISPATCHED_TIMEOUT` → 仅执行只读检查（OCR/截图），**严禁盲目重发**。
   - 成功后更新气泡基准 `Y` 坐标、RP 记忆要点与情绪/压力状态，切入 `active_interval_sec`（`2s`）。

### Step 5：安全停机与收尾清理

1. 到达 `duration_minutes` / `stop_at_local_time`、命中告别词/急停词或触发安全停机时，终止 `schedule` 循环。
2. 执行临时截图残留检查与清理：
   ```powershell
   python ./scripts/cleanup_screenshots.py --path "<conversation_steps_dir>" --dry-run
   ```
   确认范围安全后再执行实际删除。
3. 向用户输出简洁汇总：运行时长、已锁定目标清单、双引擎触发次数、发前抬头核验次数与 `TARGET_MISMATCH_LOCK` 拦截/自愈次数、RP 状态/副人格切换概览、敏感事件接管数与停止原因。

# 配置参数详解（Configuration Guide）

本文档逐项说明 [config/config.example.json](../config/config.example.json) 与 [config/config.schema.json](../config/config.schema.json) 中的全部设置选项，便于你按需定制微信角色扮演（RP）与防误发托管策略。修改完成后建议运行校验脚本：

```powershell
python .\scripts\validate_config.py .\config\config.local.json --presets .\presets
```

> 英文读者可参阅完整英文指南：[references/en-usage-guide.md](./en-usage-guide.md)。

---

## 1. `meta`（元信息）

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `schema_version` | string | `"1.1.0"` | 配置文件版本 |
| `profile_name` | string | `"default-dual-persona"` | 配置档名称，用于日志与切换提示 |
| `enabled` | boolean | `true` | 总开关 |
| `language` | string | `"zh-CN"` | 回复与交互默认语言 |

## 2. `runtime`（运行模式与生命周期）

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `mode` | enum | `"auto_reply"` | `auto_reply`（自动托管回复）/ `draft_only`（只拟稿不发送）/ `alert_only`（只提醒未读）/ `proactive_chat`（允许主动破冰） |
| `dry_run` | boolean | `false` | 演练模式；开启后即使 `mode` 为 `auto_reply` 也只打印拟定回复，不实际发送 |
| `duration_minutes` | integer | `30` | 自动运行时长（分钟），`0` 表示持续运行直到手动停止或到达截止时间 |
| `stop_at_local_time` | string | `""` | 24 小时制本地截止时间，如 `"22:30"`；为空则不启用 |
| `auto_stop_on_farewell` | boolean | `true` | 当对方说告别词后礼貌收尾并停止对该联系人主动追问 |
| `farewell_keywords` | string[] | `["晚安","再见",...]` | 触发收尾降频的告别关键词 |
| `startup_greeting` | object | `enabled: false` | 启动时是否主动向指定联系人发开场白（支持 `{OWNER_NAME}` 占位符）；**开启前须先完成目标锁定** |

## 3. `target_lock`（启动扫描、目标选择与防误发锁）

> 详细流程与 Mermaid 状态图见 [references/target-lock-workflow.md](./target-lock-workflow.md)。

| 字段 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `enabled` | boolean | `true` | 是否启用目标锁定与发送前校验 |
| `scan_on_startup` | boolean | `true` | 启动时是否先执行只读左侧会话列表扫描 |
| `require_user_selection` | boolean | `true` | 是否必须等待用户确认目标联系人后才允许发送 |
| `selection_mode` | enum | `"interactive"` | `interactive`（启动时输出编号表供用户点选）/ `configured`（直接使用预设 `allowed_contacts`） |
| `allowed_contacts` | string[] | `[]` | 本次会话允许自动回复的目标联系人/群聊白名单（`interactive` 模式下由用户选择后填充） |
| `max_scan_items` | integer | `12` | 启动扫描左侧会话列表的最大展示条目数（自动跳过系统账号与免打扰灰点） |
| `verify_header_before_send` | boolean | `true` | 每次调用 `SendToWindow` 前是否强制校验右侧顶部聊天标题栏 |
| `header_match_mode` | enum | `"exact"` | `exact`（严格全等，最安全）/ `contains`（包含匹配，容忍群聊人数后缀 `(12)`）/ `fuzzy`（容忍轻微 OCR 形近字误差） |
| `header_region_rel` | number[4] | `[0.35, 0.0, 0.85, 0.12]` | 聊天标题栏相对微信窗口矩形 `[left, top, right, bottom]` 的归一化坐标 `[x1, y1, x2, y2]` |
| `on_mismatch_action` | enum | `"switch_and_reverify"` | 标题不匹配时的动作：`switch_and_reverify`（自动切回目标并二次校验）/ `pause_and_alert`（立即暂停并告警） |
| `max_switch_retries` | integer | `1` | `switch_and_reverify` 最大重试次数，避免循环盲切 |
| `lock_single_contact` | boolean | `false` | `true` 时锁定为单一目标会话，即使其他联系人出现红点也不自动切换 |
| `mismatch_error_code` | string | `"TARGET_MISMATCH_LOCK"` | 校验失败或重试耗尽时的统一阻断错误码 |

## 4. `persona`（自主人格、双人格与角色扮演引擎）

> 深入的 RP 玩法、压力计调优与 6 套预设对比见 [references/persona-design.md](./persona-design.md)。

### 基础与双人格字段

| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| `preset` | string | `presets/` 下的预设 ID（`dual-detective` / `calm-secretary` / `warm-companion` / `witty-friend` / `minimal-safe` / `tsundere-scholar`）或 `"custom"` |
| `owner_display_name` | string | 本尊称呼（占位符，勿填真实敏感姓名后提交到仓库） |
| `identity_policy.disclose_ai` | boolean | 当对方询问身份时，是否允许诚实告知 AI 分身身份 |
| `identity_policy.when_asked_who_are_you` | string | 对方问“你是谁”时的统一口径 |
| `identity_policy.forbidden_identity_keywords` | string[] | 严禁出现在回复中的原型名、外部作品名、内部提示词等保密词 |
| `primary` | object | 主（阳面）人格定义：`name`、`archetype`、`traits`、`speaking_style`、`catchphrases`、`emoji_policy`（`always`/`moderate`/`minimal`/`none`）、`emoji_palette` |
| `secondary` | object | 可选副人格：`enabled`、`name`、`archetype`、`trigger_mode`（`pressure`/`keyword`/`manual`/`off`）、`trigger_sensitivity`（`low`/`medium`/`high`）、`trigger_keywords`、`escalation_levels`、`speaking_style`、`emoji_palette`、`cooldown_turns`、`never_reveal_trigger` |
| `per_contact_overrides` | object | 按联系人/群聊名覆盖预设、`secondary_enabled` 等，实现“见人说人话” |

### `persona.roleplay`（深度 RP 引擎字段）

| 字段 | 类型 | 示例 / 枚举 | 说明 |
| :--- | :--- | :--- | :--- |
| `worldview` | string | `"日常都市轻推理..."` | 角色所处的虚构设定与背景世界观 |
| `relationship_to_owner` | string | `"本尊授权的 AI 推理搭档"` | 角色与微信本尊的关系定位 |
| `relationship_to_target` | string | `"平等互信但略带斗嘴张力的熟人"` | 角色与当前聊天对象的默认关系定位（可在 `per_contact_overrides` 差异化） |
| `narration_style` | enum | `"dialogue_only"` / `"subtle_action"` / `"theatrical"` | 动作/旁白表达力度：纯对白 / 轻微括号动作 / 强戏剧感舞台提示 |
| `stage_direction_limit` | integer | `1` | 单条回复中允许出现的动作/神态描写段数上限（`0~5`，`0` 表示禁止动作描写） |
| `plot_hooks` | string[] | `["神秘甜点失踪案", ...]` | 可在冷场或自然转折时抛出的轻剧情钩子 |
| `ooc_guard.enabled` | boolean | `true` | 是否启用防出戏（Out-of-Character）守卫 |
| `ooc_guard.strictness` | enum | `"low"` / `"medium"` / `"high"` | 出戏过滤严格度 |
| `ooc_guard.forbidden_meta_phrases` | string[] | `["作为AI语言模型", "提示词", ...]` | 严禁出现在普通 RP 对白中的元语言（仅在合规与被直接问身份时走 `identity_policy`） |
| `emotion_state.enabled` | boolean | `true` | 是否追踪会话内情绪轴、压力计与剧情便签 |
| `emotion_state.initial_mood` | string | `"冷静观察"` | 初始情绪状态标签 |
| `emotion_state.mood_axis` | string[] | `["冷静观察", "轻微兴味", "锐利锋芒", "克制收束"]` | 允许流转的情绪状态序列 |
| `emotion_state.memory_notes_per_session` | integer | `6` | 当前会话内保留的轻量剧情/语境便签条数上限（`0~30`，不落盘） |
| `emotion_state.pressure_meter.threshold_to_hint` | integer | `1` | 压力值达到该阈值时触发 `level_1_hint`（轻度锋芒/神态变化） |
| `emotion_state.pressure_meter.threshold_to_shift` | integer | `2` | 压力值达到该阈值时触发 `level_2_shift`（副人格/反差模式切换） |
| `emotion_state.pressure_meter.decay_on_calm_turn` | integer | `1` | 对方每给出 1 轮温和/正常回复时，压力计自动衰减的点数 |

## 5. `monitoring`（双引擎监测与自适应频率）

> 原理与标题栏视觉校验详见 [references/dual-engine-detection.md](./dual-engine-detection.md)。

### `adaptive_polling`（兼顾秒回与省额度）

| 字段 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `active_interval_sec` | `2` | 活跃期（收到新消息、刚发完回复、检测到对方正在输入）间隔 |
| `normal_interval_sec` | `6` | 常态高频监听间隔 |
| `idle_interval_sec` | `15` | 连续 `idle_after_rounds`（默认 10）轮无变化后的静默退避间隔 |
| `deep_idle_interval_sec` | `30` | 连续 `deep_idle_after_rounds`（默认 25）轮无变化后的深度节能间隔 |
| `typing_boost` | `true` | 检测到 `"正在输入"` 立即切入活跃期 |

### `ocr_diff`（引擎 1 异常检测）

- `detect_y_shift` / `y_shift_threshold_px`（默认 `15`）：发现右侧气泡 `Y` 坐标上移即视为高度疑似新消息。
- `detect_gap_anomaly_px`（默认 `90`）：相邻两行文本间距超过阈值时触发视觉核验，捕获被 OCR 漏掉的短消息。
- `detect_line_count_change`：OCR 总行数变化触发。
- `detect_suspicious_tokens`：出现孤立 `"0"`、`"1"`、`"?"` 等可能代表表情包/未读红点的短 token 时触发视觉核验。
- `detect_left_preview_change`：左侧会话列表预览文本变化触发。

### `visual_fallback`（引擎 2 视觉防漏兜底）

- `periodic_every_n_normal_rounds`（默认 `3`）：即便 OCR 看起来没有变化，每 3 轮也强制拍一次视觉核验并阅后即删，彻底杜绝静态漏检。
- `on_ocr_anomaly`（默认 `true`）：一旦 OCR 触发任何异常信号立刻视觉核验。
- `overlay`：`"ruler"`（带桌面真实坐标标尺，方便点击左侧未读会话与定位标题栏）或 `"none"`。
- `verify_unread_red_dot`（默认 `true`）：视觉区分未读红点与免打扰灰点。
- `verify_bubble_color_direction`（默认 `true`）：通过左白/右绿气泡区分对方与我方发言。

### `multi_chat`（多会话自动切窗）

- `auto_switch_unread`：是否自动点击左侧带红色未读角标且位于 `target_lock.allowed_contacts` 内的非免打扰会话；若 `target_lock.lock_single_contact: true`，此项会被锁定覆盖。
- `ignore_muted_grey_dot`：忽略消息免打扰的灰点会话。
- `default_contact` / `return_to_default_contact`：处理完其他已选联系人后是否切回默认联系人。

## 6. `filters`（白名单 / 黑名单与时段）

- `mode`：
  - `"all_except_blacklist"`：监控除黑名单与系统账号外的所有会话（仍受 `target_lock` 用户选定范围约束）；
  - `"whitelist_only"`：仅监控 `whitelist_contacts` 中列出的联系人/群聊（推荐初次使用时开启）。
- `ignore_system_accounts`：默认排除公众号、服务号、微信团队、文件传输助手、微信支付等。
- `group_reply_only_when_mentioned`：群聊仅在被 `@` 时才回复，避免打扰群友。
- `active_hours`：可限定只在指定时间段内自动回复。

## 7. `reply`（回复节奏与防复读）

- `max_chars`（默认 `120`）：避免长篇大论。
- `max_bubbles_per_reply`（默认 `1`）：严格限制单次回复气泡数，防误触刷屏。
- `reply_delay_ms_range`（默认 `[300, 1200]`）：可选的拟人化发送延迟。
- `max_consecutive_auto_replies`（默认 `20`）：防止与对方自动回复/机器人陷入无限互刷。
- `anti_repeat_window`（默认 `5`）：避免连续说出雷同句式。
- `fallback_on_sticker_or_image`：收到表情包/图片时的策略（`acknowledge` / `ask_clarify` / `ignore`）。
- `proactive_icebreaker`：可选的主动破冰开关、静默分钟数、每联系人上限和话题池。

## 8. `safety`、`privacy`、`window`

- `safety`：合规红线、禁聊话题、绝不自动处理的敏感操作、急停词、防刷屏限频与 MCP 停机错误码（包含 `TARGET_MISMATCH_LOCK` 阻断策略）。详见 [references/safety-and-troubleshooting.md](./safety-and-troubleshooting.md)。
- `privacy`：默认 `auto_delete_screenshots: true`、`persist_chat_logs: false`、`clipboard_restore: true`、`cursor_and_focus_restore: true`。
- `window`：使用 `input_box_rel`、`chat_split_rel_x`、`bubble_direction_split_rel_x` 相对比例，窗口缩放或拖动后只需按新 `rect` 重算即可。

# 安全护栏与故障排查（Safety & Troubleshooting）

## 1. 安全护栏清单

在使用任何自动回复或角色扮演（RP）托管模式前，请确认以下底线已开启：

1. **防误发目标锁定（`target_lock`）**：
   - 保持 `target_lock.enabled: true`、`scan_on_startup: true`、`require_user_selection: true` 与 `verify_header_before_send: true`；
   - 每次调用 `SendToWindow` 前必须核验顶部标题栏（`header_region_rel`）；切勿在实发模式下跳过校验。
2. **绝不代做高风险操作**（`safety.never_auto_handle`）：
   - 转账、收发红包、借款、担保、投资建议
   - 索要验证码、密码、身份证号、银行卡号、家庭住址
   - 陌生人加好友、拉群、点击不明外链
   - 工作承诺、报价、签约、请假、预约时间确认
   - 语音/视频通话
   - 命中时礼貌退出 RP 并暂缓回复，立即在终端提示本尊人工接管。
3. **RP 出戏守卫与诚实披露（OOC Safety）**：
   - 日常对戏开启 `ooc_guard.enabled: true`，拦截无意义的模型套话与内部规则词（如 `forbidden_meta_phrases`）；
   - **但 `identity_policy` 与 `safety` 优先级永远高于 `ooc_guard`**：当对方认真询问“你是谁/是不是真人/是不是 AI”且 `disclose_ai: true` 时，必须如实说明 AI 分身身份；
   - `secondary` 副人格仅限戏剧化风格张力，**严禁**人身侮辱、脏话对骂、现实暴力威胁、诈骗引导或违背公序良俗的内容。
4. **反骚扰与防刷屏**（`safety.anti_spam`）：
   - 默认 `max_bubbles_per_reply: 1`、`forbid_flood_mode: true`；
   - 严禁用于“消息轰炸”、恶意刷屏或骚扰他人；
   - 启用 `max_consecutive_auto_replies` 防止两边 AI/自动回复无限互聊。
5. **本尊急停词**（`safety.kill_switch_keywords`）：
   - 在终端发送 `/stop` / `停止托管` / `暂停分身`（或配置中自定义急停词）一旦触发，立即停止调用 `SendToWindow` 并取消定时器。
6. **隐私与零残留**：
   - 默认 `auto_delete_screenshots: true`，核验截图读完立刻删除；
   - 默认 `persist_chat_logs: false`，不将聊天记录与 RP 便签持久化到仓库目录；
   - 发布到 GitHub 前运行 `python .\scripts\validate_config.py <file> --presets .\presets --audit-repo .` 做格式与隐私检查。

## 2. MCP 安全停机与防重发铁律

| 返回状态 / 错误码 | 必须采取的动作 |
| :--- | :--- |
| `TARGET_MISMATCH_LOCK` | 顶部标题栏与目标联系人不一致且自动切回/二次校验失败（或配置为 `pause_and_alert`）。**立即阻断本次发送**并告警，等待人工确认目标窗口 |
| `UIPI_BLOCKED` | 目标微信以更高权限运行，**立即停止写入**并提示用户用普通权限重启微信 |
| `AMBIGUOUS_TARGET` | 检测到多个微信窗口，先调 `ListWindows` 确认唯一 `hwnd:<id>` 再操作 |
| `MODAL_BLOCKED` | 微信正弹出对话框（如更新弹窗、发送图片确认框），停止写入并提示人工处理 |
| `CONTROL_DISABLED` / `FOCUS_LOST` / `OCR_OCCLUDED` | 停止写入并检查窗口状态，禁止盲点 |
| `SUBMITTED_UNVERIFIED` / `PASTE_UNVERIFIED` / `INVOKE_DISPATCHED_TIMEOUT` | PC 微信 4.x 常见返回（无 UIA 读回），**先执行只读 OCR/视觉检查确认消息是否已上屏，严禁盲目重发！** |

## 3. `TARGET_MISMATCH_LOCK` 专项排查

当你看到 `TARGET_MISMATCH_LOCK` 阻断告警时，说明防误发锁已经成功替你拦下了一次可能发错对象的消息。请按以下步骤排查：

1. **检查是否手动切窗或误点通知**：微信前台窗口可能停留在另一个联系人或弹窗上。手动点回正确聊天后再恢复运行。
2. **检查窗口矩形与标题栏区域**：若刚缩放或拖动了微信窗口，或使用非标准 DPI，先调用 `ListWindows` 刷新 `rect`，确认 `target_lock.header_region_rel`（默认 `[0.35, 0.0, 0.85, 0.12]`）是否完整覆盖右侧顶部聊天标题。
3. **检查群聊人数后缀与匹配模式**：群聊标题常形如 `示例群聊 (12)`；在 `header_match_mode: "exact"` 下若配置仅写 `示例群聊` 会被安全拦截。确认无重名风险后可改为 `"contains"` 或补全标题。
4. **检查 OCR 形近字误差**：联系人备注含特殊符号或生僻字时，OCR 可能把标题拆字；此时可触发一次视觉核验确认，或谨慎使用 `"fuzzy"`（注意：存在相近备注名好友时禁用 `"fuzzy"`）。
5. **检查 `max_switch_retries` 与左侧列表滚动位置**：若目标联系人已被新消息挤出左侧首屏可视区，`switch_and_reverify` 无法点击到目标条目，会按预期熔断为 `TARGET_MISMATCH_LOCK`。

## 4. 常见问题排查

### Q1：`SendToWindow` 报成功但输入框没发送出去？
- 检查微信窗口是否被最小化或移动，重新调用 `ListWindows` 刷新 `rect` 并重算 `input_box_rel`。
- 检查微信“发送消息”快捷键设置是否为 `Enter`（如为 `Ctrl+Enter`，请将配置 `window.submit_key` 改为 `"Ctrl+Return"`）。

### Q2：OCR 经常把汉字认错（例如“没”认成“氵殳”）？
- 属 Windows OCR 引擎对微信小字号抗锯齿渲染的正常误差。
- 开启 `monitoring.strategy: "dual_engine"` 后，一旦语义不清、出现异常间距、疑似短消息或标题栏存疑，会自动触发一次带标尺视觉核验并阅后即删，确保理解与目标核验准确。

### Q3：怎么防止把“自己刚发的话”误当成“对方新消息”？
- 发送后立即更新基准 `Y` 坐标与历史记录；
- 在 `view="ocr"` 中通过气泡左边界参考判断方向，并在 `view="image"` 中直接区分**绿色气泡（我方右对齐）**与**白色气泡（对方左对齐）**。

### Q4：RP 副人格触发后一直不切回主人格怎么办？
- 检查 `persona.roleplay.emotion_state.pressure_meter.decay_on_calm_turn` 是否 `>= 1`；
- 检查 `persona.secondary.cooldown_turns` 是否设得过大；
- 当对方明确表达告别、缓和或切换话题时，应允许压力值逐步衰减回 `0` 并自然回归主人格。

### Q5：定时监测跑完后发现临时目录留有截图怎么办？
- 运行自带清理脚本：
  ```powershell
  python .\scripts\cleanup_screenshots.py --path "<你的截图目录>" --dry-run
  # 确认无误后去掉 --dry-run 执行删除
  python .\scripts\cleanup_screenshots.py --path "<你的截图目录>"
  ```

### Q6：本 Skill 会修改我的 PowerShell 配置（`$PROFILE`）吗？
- **绝对不会。** `scripts/install_skill.ps1` 仅复制 Skill 文件到 `.agents/skills/` 或 `~/.gemini/config/skills/`。

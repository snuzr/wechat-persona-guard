# 脱敏版完整运行演练（Scenario Walkthrough）

> 本文档中所有联系人名称、群名、窗口坐标与对话内容均为虚构占位示例，仅用于完整演示 **启动扫描选人 → 双引擎监测 → 压力计演化（`0 → 1 → 2 → 0`）→ 标题栏失配防误发自动切回** 的端到端流程。

---

## 场景设定

- **配置预设**：`tsundere-scholar`（主：矜持学者 / 副：直率护短模式）
- **目标锁定（`target_lock`）**：`enabled: true`、`scan_on_startup: true`、`selection_mode: "interactive"`、`verify_header_before_send: true`、`header_match_mode: "exact"`、`on_mismatch_action: "switch_and_reverify"`、`max_switch_retries: 1`
- **RP 参数（`persona.roleplay`）**：`narration_style: "theatrical"`、`stage_direction_limit: 2`、`ooc_guard.enabled: true`、`pressure_meter`: `{ threshold_to_hint: 1, threshold_to_shift: 2, decay_on_calm_turn: 1 }`
- **监测策略**：`dual_engine`（活跃期 `2s` / 常态 `6s` / 静默退避 `15s`）
- **隐私设置**：`auto_delete_screenshots: true`、`persist_chat_logs: false`

---

## 运行轨迹演示

### T+00:00 — 启动只读扫描与编号点选（`target_lock`）
1. `ListWindows` 定位唯一 `Weixin.exe` 句柄 `hwnd:4201`，记录窗口矩形 `rect` 并计算 `split_x` 与 `header_region_rel`。
2. 对左侧会话列表执行只读 OCR + 一次带标尺视觉核验（确认未读红点与免打扰灰点），**立即删除临时 `media_*.png`**。
3. 向用户展示编号候选表：

| 编号 | 会话名称 | 类型 | 状态标记 | 默认可选 |
| :---: | :--- | :--- | :--- | :---: |
| `1` | `示例好友A` | 私聊 | 🔴 未读 1 | ✅ 可选 |
| `2` | `示例同事` | 私聊 | 正常 | ✅ 可选 |
| `3` | `示例群聊` | 群聊 | 灰点免打扰 | ⛔ 排除 |
| `4` | `文件传输助手` | 系统 | 系统账号 | ⛔ 排除 |

4. **用户回复**：`“只选 1，锁定示例好友A，开启双引擎监测。”`
5. 写入会话级状态：`allowed_contacts = ["示例好友A"]`、`lock_single_contact = true`、`pressure = 0`、`mood = "矜持冷静"`。

---

### T+00:06 — 常态 OCR 快检捕获短消息（`pressure: 0 → 0`）
- **引擎 1 输出**：左侧预览未明显变化，但右侧基准末尾行 `Y` 坐标从 `795` 上移至 `739`（上移 `56px >= 15px`），下方未扫出文字。
- **引擎 2 触发**：视觉核验确认对方发了一句被 OCR 漏掉的短消息：`“好的”`。立即删除 `media_*.png`。
- **RP 状态**：日常礼貌回应，`pressure = 0`，保持 **主人格（矜持学者）**。
- **发送前三连检**：
  1. `示例好友A` ∈ `allowed_contacts` ✅
  2. `header_region_rel` 读出 `示例好友A`，`exact` 匹配 ✅
  3. 无急停词/高风险事项/模态弹窗 ✅
- **动作**：发送 `（轻推了一下眼镜）收到，哼，我只是顺手帮你记一下☕`，切入 `2s` 活跃期，记录便签 `["对方回应简洁平和"]`。

---

### T+00:24 — 间距异常 + 轻度催促（`pressure: 0 → 1`）
- **引擎 1 输出**：最新白气泡 `Y=795`，与上一条已知消息 `Y=627` 间距达 `168px`（`> 90px` 阈值）。
- **引擎 2 触发**：视觉核验捕获中间漏识的两句短消息：`“快点说”`、`“别磨蹭了”`。立即删除 `media_*.png`。
- **RP 状态**：命中轻微打趣，`pressure` 从 `0` 升至 `1`（达到 `threshold_to_hint = 1`），`mood: "矜持冷静" → "轻微炸毛"` → 进入 **Level 1 轻度反差**（嘴上略微乱拍，句尾仍忍不住先给出安抚或有用信息）。
- **标题栏校验**：读出 `示例好友A` ✅ → 发送轻度锋芒回复（不含任何 `forbidden_meta_phrases`）。

---

### T+00:48 — 持续打趣/求助触发里层状态（`pressure: 1 → 2`）
- **对方来信**：`“嘴硬什么呀，帮帮我嘛，你真厉害”`
- **RP 状态**：命中 `trigger_keywords`（`“嘴硬”`、`“帮帮我”`、`“真厉害”`），`pressure` 从 `1` 升至 `2`（达到 `threshold_to_shift = 2`），`mood: "轻微炸毛" → "认真护短"` → 自动切换为 **Level 2 直率护短模式**（放下架子认真支持，绝不越界或透露触发规则）。
- **频率调度**：维持 `2s` 活跃期极速响应。

---

### T+01:05 — 惊险拦截：标题栏失配与自动切回（Anti-Misreply Catch）
- **突发事件**：本尊在桌面手动点开了 `示例同事` 的聊天窗口查看日程，此时后台刚好准备向 `示例好友A` 发送副人格回复。
- **发送前三连检拦截**：
  1. 目标 `示例好友A` ∈ `allowed_contacts` ✅
  2. 读取 `header_region_rel` `[0.35, 0.0, 0.85, 0.12]` → 实际标题为 **`示例同事`** ≠ 期望目标 **`示例好友A`**！❌ **阻断本次发送！**
- **处置策略（`switch_and_reverify`，重试 `1/1`）**：
  1. 自动丢弃当前待发动作，防止把戏剧化 RP 台词错发给职场同事；
  2. 点击左侧会话列表中的 `示例好友A` 条目；
  3. **二次读取标题栏**：OCR 读出 `示例好友A`（`exact` 匹配通过）✅；
  4. 通过后才执行 `SendToWindow`（若二次校验仍不匹配，则立即停机并抛出 `TARGET_MISMATCH_LOCK` 告警）。

---

### T+01:30 — 对方缓和，压力计衰减归零（`pressure: 2 → 1 → 0`）
- **对方来信 1**：`“谢谢你呀，不逗你了”`
  - **RP 状态**：对方语气缓和，`pressure` 按 `decay_on_calm_turn = 1` 从 `2` 降至 `1`，`mood: "认真护短" → "嘴硬心软"`，逐渐收束情绪。
- **对方来信 2**：`“我去忙了，晚安”`
  - **RP 状态**：再次温和且命中 `farewell_keywords`（`“晚安”`），`pressure` 从 `1` 降至 `0`，`mood: "嘴硬心软" → "故作镇定"` → 进入 **Level 3 平滑回归主人格**，回复：`（轻咳一声整理好笔记）别误会，我只是顺手帮忙。晚安，好好休息☕📚`。
- **频率调度**：停止对该联系人追问，逐步退避至 `6s → 15s`。

---

### T+30:00 — 定时收尾与零残留确认
- 自动停止监测循环，清空内存中的 `pressure`、`mood` 与 `memory_notes`。
- 运行 `cleanup_screenshots.py` 二次确认磁盘零截图残留，并输出脱敏运行汇总（不含聊天原文）。

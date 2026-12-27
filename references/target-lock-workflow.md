# 启动扫描、目标选择与防误发锁定流程（Target Lock Workflow）

在多会话微信窗口中，**最危险的故障不是“漏回一条消息”，而是“把 A 的私密 RP 回复错发到了 B 或工作群里”**。为此，`wechat-persona-guard` 引入了顶层 `target_lock` 状态机，在每次发送前强制执行 **“启动扫描 → 编号点选 → 会话锁定 → 发送前三连检 → `TARGET_MISMATCH_LOCK` 阻断”**。

---

## 1. 全链路流程图

```mermaid
flowchart TD
    A["Step 1: 加载配置并定位唯一 Weixin.exe hwnd"] --> B{"target_lock.scan_on_startup"}
    B -- "true" --> C["Step 2: 只读扫描左侧会话列表 (OCR + 视觉核验)"]
    C --> D["过滤系统账号与免打扰灰点，删临时截图"]
    D --> E{"selection_mode == interactive?"}
    E -- "是" --> F["输出编号候选表并等待用户确认"]
    F --> G["写入会话级 target_lock.allowed_contacts"]
    E -- "否 (configured)" --> G2["直接加载配置中的 allowed_contacts"]
    G2 --> G
    B -- "false" --> G2

    G --> H["Step 3: 双引擎监测 (OCR Diff + 标题栏读回 + RP 情绪追踪)"]
    H --> I{"是否收到 allowed_contacts 内的待回复消息?"}
    I -- "否 (系统/未选中/灰点)" --> H
    I -- "是" --> J["Step 4: 发送前三连检 (Triple-Check)"]

    J --> J1["Check 1: 目标在 allowed_contacts 且符合 lock_single_contact"]
    J1 --> J2["Check 2: 截取并解析右侧 header_region_rel 标题栏"]
    J2 --> K{"标题匹配目标? (exact / contains / fuzzy)"}
    K -- "是" --> J3["Check 3: 确认无模态弹窗/急停词/高风险接管项"]
    J3 --> L["执行 SendToWindow (随后只读确认，禁止盲重发)"]
    L --> H

    K -- "否 (标题不一致)" --> M{"on_mismatch_action"}
    M -- "pause_and_alert" --> X["立即阻断并抛出 TARGET_MISMATCH_LOCK，等待人工"]
    M -- "switch_and_reverify" --> N{"重试次数 < max_switch_retries?"}
    N -- "是" --> O["点击左侧目标会话并重新读取标题栏"]
    O --> J2
    N -- "否" --> X
```

---

## 2. 四个核心阶段拆解

### 阶段 A：启动只读扫描（Read-Only Startup Scan）
- 定位唯一的 `Weixin.exe` 句柄 `hwnd:<id>`（如出现多个窗口立即停止并提示 `AMBIGUOUS_TARGET`）。
- 只读取左侧会话列表（`X < chat_split_rel_x * w`），最多提取 `target_lock.max_scan_items`（默认 `12`）条可见会话。
- 自动标注并排除：
  - 系统账号（公众号、服务号、微信团队、文件传输助手、微信支付、订阅号消息、微信运动、腾讯新闻等）；
  - 免打扰灰点会话（当 `monitoring.multi_chat.ignore_muted_grey_dot: true` 时）；
  - 处于 `filters.blacklist_contacts` 的会话。
- 若使用视觉截图核验未读红点，**读完立刻删除临时 `media_*.png`**。

### 阶段 B：编号候选表与用户显式选择（Candidate Selection）

在 `selection_mode: "interactive"` 且 `require_user_selection: true` 时，Skill 会在任何发送动作之前向用户展示脱敏编号表（以下为虚构示例）：

| 编号 | 会话名称 | 类型 | 状态标记 | 是否可选 |
| :---: | :--- | :--- | :--- | :---: |
| `1` | `示例好友A` | 私聊 | 🔴 未读 1 | ✅ 可选 |
| `2` | `示例同事` | 私聊 | 正常 | ✅ 可选 |
| `3` | `示例群聊` | 群聊 | 灰点免打扰 | ⛔ 默认排除 |
| `4` | `文件传输助手` | 系统 | 系统账号 | ⛔ 默认排除 |

用户可以输入：
- **单选锁定**：例如 `"只选 1，并锁定单联系人"` → `allowed_contacts = ["示例好友A"]`，`lock_single_contact = true`；
- **多选允许**：例如 `"选 1 和 2"` → `allowed_contacts = ["示例好友A", "示例同事"]`，`lock_single_contact = false`；
- **仅演练**：例如 `"选 1，但先开启 dry_run"` → 只输出拟定回复不真正发送。

### 阶段 C：发送前三连检（Triple-Check Before `SendToWindow`）

在真正调用 `SendToWindow` 发送每一条消息前，必须按顺序通过三项检查：

1. **白名单与单锁校验**：目标会话必须位于 `target_lock.allowed_contacts` 内；若 `lock_single_contact: true`，目标还必须与当前锁定的唯一联系人完全一致。
2. **标题栏实时读回校验（`verify_header_before_send: true`）**：
   - 仅截取/读取微信窗口相对区域 `header_region_rel`（默认 `[0.35, 0.0, 0.85, 0.12]`）；
   - 将 OCR 或视觉读出的聊天窗口顶部标题与期望目标名按 `header_match_mode` 比对：
     - `exact`（默认，最安全）：去除首尾空白后完全相等；
     - `contains`：标题包含目标名（适合群聊标题带有 `（12）` 人数后缀的场景）；
     - `fuzzy`：允许少量 OCR 形近字差异（仅在标题经常因抗锯齿误识且确认无重名联系人时开启）。
3. **发送环境与安全终检**：确认未命中 `safety.kill_switch_keywords`、无 `MODAL_BLOCKED` 弹窗、未触发 `never_auto_handle` 高风险事项，且发送频率在 `anti_spam` 限额内。

### 阶段 D：失配处置与 `TARGET_MISMATCH_LOCK`

如果 Check 2 发现当前窗口顶部标题不是目标联系人（例如用户刚才手动点开了 `示例同事`，而后台正准备回复 `示例好友A`）：

- 当 `on_mismatch_action: "switch_and_reverify"`（默认）：
  1. **严禁直接发送！** 丢弃本次发送动作；
  2. 自动点击左侧已记录的 `示例好友A` 会话条目（最多重试 `max_switch_retries` 次，默认 `1`）；
  3. 切换完成后**重新读取** `header_region_rel` 标题栏并再次校验；
  4. 只有二次校验通过才允许发送；若仍不匹配，立即触发 `TARGET_MISMATCH_LOCK` 停机告警。
- 当 `on_mismatch_action: "pause_and_alert"`：
  - 不做自动切窗，直接暂停自动发送并输出 `TARGET_MISMATCH_LOCK`，等待本尊人工核查。

---

## 3. 配置字段速查

```json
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
}
```

> [!WARNING]
> **严禁为了省一步而把 `verify_header_before_send` 设为 `false`（除非你在纯演练 `dry_run: true`）。** 在 PC 微信 4.x 中，用户随时可能用鼠标切到别的窗口或点击新通知，标题栏读回是防止私密 RP 错发到工作群的最后一道硬防线。

---

## 4. 常见边界场景

| 场景 | 系统行为 |
| :--- | :--- |
| 微信标题栏把群聊显示为 `示例群聊 (18)` | 将 `header_match_mode` 设为 `"contains"`，或直接将完整标题放入 `allowed_contacts` |
| 存在两名备注非常相近的好友（如 `示例好友A` 与 `示例好友A2`） | 务必使用 `"exact"`，禁用 `"fuzzy"` |
| 启动时未找到任何有效聊天 | 输出空候选提示并停机，不执行盲点 |
| 窗口被缩放或拖到副屏 | 先调用 `ListWindows` 刷新 `rect`，再按 `header_region_rel` 重算标题栏像素范围 |
| 触发 `TARGET_MISMATCH_LOCK` 后如何恢复？ | 参阅 [references/safety-and-troubleshooting.md](./safety-and-troubleshooting.md) |

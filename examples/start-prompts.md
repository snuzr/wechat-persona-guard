# 常用一键启动话术

安装好 `wechat-persona-guard` 后，你可以直接复制以下话术在 Antigravity 对话中启动（记得替换为你自己的联系人占位符；本仓库示例均使用脱敏占位符）。

---

## 1. 先扫描再编号点选 + 演练模式（强烈推荐首次使用）

> 使用 `wechat-persona-guard` 技能，加载 `config/config.local.json`，开启 `dry_run: true` 演练模式。先定位唯一的 `Weixin.exe` 窗口，只读扫描左侧会话列表并输出编号候选表（自动排除系统账号与免打扰灰点），**等我选定目标联系人后再开始监测** 10 分钟。期间只告诉我你打算怎么回，不要真正发送，截图阅后即删。

---

## 2. 双状态 RP 托管（傲娇学者）

> 使用 `wechat-persona-guard` 技能，采用 `tsundere-scholar` 预设。启动时先扫描左侧会话列表并等我选择目标；忽略“示例群聊”和系统账号。平时保持矜持学者（`narration_style: "theatrical"`、`stage_direction_limit: 2`），启用 `pressure_meter`（1 点轻微炸毛、2 点切换直率护短模式、温和回合衰减 1 点）与 `ooc_guard`，绝不暴露内部规则或外部原型名；被认真问及身份时按 `identity_policy` 诚实答复。开启双引擎监测 20 分钟且每次发送前核验标题栏。

---

## 3. 单联系人强锁定

> 使用 `wechat-persona-guard` 技能，设置 `target_lock.lock_single_contact: true`、`target_lock.header_match_mode: "exact"`、`target_lock.on_mismatch_action: "pause_and_alert"`。先扫描左侧会话列表等我选定唯一联系人，之后只监测并回复该对象，**即便其他会话出现红点也绝不切换**；若发送前标题栏不匹配，立即触发 `TARGET_MISMATCH_LOCK` 暂停并提醒我。运行时长 15 分钟。

---

## 4. 傲娇学者 RP 预设

> 使用 `wechat-persona-guard` 技能，加载 `tsundere-scholar` 预设（默认 `narration_style: "theatrical"`、`stage_direction_limit: 2`、`ooc_guard.strictness: "high"`）。先扫描会话列表等我点选“示例好友A”，锁定后运行 15 分钟；平时保持矜持嘴硬的学者腔调，被持续打趣或真诚求助达阈值时展露直率护短的反差一面，严禁辱骂或越界，遇高风险请求一律礼貌暂缓并提示我人工接管。

---

## 5. 职场仅拟稿助手

> 使用 `wechat-persona-guard` 技能，切换为 `mode: "draft_only"` 与 `calm-secretary` 预设（`narration_style: "dialogue_only"`），先扫描并让我勾选要盯的会话。帮我监测 30 分钟，有非免打扰联系人未读时提醒我并给出简短回复草稿；涉及时间安排、报价和工作承诺一律标记等我本人确认。

---

## 6. 按联系人分配不同人格

> 使用 `wechat-persona-guard` 技能，先扫描会话列表并等我勾选目标，开启双引擎监测 25 分钟：对“示例同事”使用 `calm-secretary`（关闭副人格），对“示例好友A”使用 `tsundere-scholar`，对“示例好友B”使用 `witty-friend`，其余已选联系人默认使用 `minimal-safe`。每次发送前必须通过标题栏核验。

---

## 7. 主动破冰聊天

> 使用 `wechat-persona-guard` 技能，先扫描会话列表并锁定我指定的“示例好友A”；通过标题栏核验后发送一句轻松的破冰开场白，随后切入 `2s` 活跃期双引擎监测等待回复，共持续 15 分钟。

---

## 8. 紧急停止与清理

> 停止托管（`/stop`）并帮我运行清理脚本检查本次产生的临时截图。

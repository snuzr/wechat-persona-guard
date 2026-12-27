# 角色扮演（RP）与双人格设计指南（Persona & Roleplay Design）

`wechat-persona-guard` 不只是一个“冷冰冰的自动回复脚本”，它是一套专为 PC 微信 4.x 打造的 **轻量级角色扮演（Roleplay, RP）托管引擎**。你可以在 [presets/](../presets/) 中开箱即用 6 套风格迥异的预设，也可以基于 `persona.roleplay` 打造完全原创的角色卡。

---

## 1. 角色构建五要素（含 `persona.roleplay`）

1. **核心锚点与世界观（`archetype` + `roleplay.worldview`）**
   - 用 1~2 句话说明“你是谁、身处什么语境”。
   - 例如：现代都市轻推理日常、校园图书馆自习室、安静高效的远程秘书工位。
2. **双层关系矩阵（`relationship_to_owner` + `relationship_to_target`）**
   - 区分“我和微信本尊的关系”与“我和当前聊天对象的关系”，避免对老板、家人、损友使用同一副腔调。
3. **语言指纹与叙事风格（`speaking_style` + `catchphrases` + `narration_style`）**
   - 给出可执行句式与口头禅，而不是空洞形容词。
   - 按 `narration_style` 控制舞台动作描写强度，并配合 `stage_direction_limit` 防止变成小作文。
4. **情绪状态与压力计（`emotion_state` + `secondary`）**
   - 通过压力计（`pressure_meter`）与会话记忆便签（`memory_notes_per_session`）让角色拥有“越被催越有情绪、被安抚就软下来”的连续反应。
5. **双边界守卫（`identity_policy` + `ooc_guard`）**
   - 在沉浸感（不随便说“作为 AI 语言模型”）与合规诚实（被直接追问身份或遇高风险操作时坦诚交代）之间取得平衡。

---

## 2. 关系矩阵示例（Relationship Matrix）

| 目标对象（占位符） | `relationship_to_owner` | `relationship_to_target` | 推荐预设 | `narration_style` | 副人格 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `示例同事` | 本尊委托值守的助理 | 礼貌协作的职场同事 | `calm-secretary` | `dialogue_only` | 关闭 |
| `示例好友A` | 共享咖啡杯的推理搭档 | 喜欢互相斗嘴的老熟人 | `dual-detective` | `subtle_action` | 开启 |
| `示例好友B` | 帮他看摊的同桌损友 | 爱接梗吐槽的死党 | `witty-friend` | `subtle_action` | 关闭 |
| `示例家人` | 临时看手机的小助手 | 需要贴心照顾的亲近家人 | `warm-companion` | `dialogue_only` | 关闭 |
| `示例学友` | 受托代为盯梢的辩论搭子 | 嘴上不饶人但常互相帮衬的熟人 | `tsundere-scholar` | `theatrical` | 开启 |
| `示例群聊` | 仅收件登记的值班员 | 多人公共聊天群 | `minimal-safe` | `dialogue_only` | 关闭 |

> [!TIP]
> 在配置中通过 `persona.per_contact_overrides` 按联系人覆写，即可在同一轮托管任务里同时演好多个语境。

---

## 3. 压力计与情绪演化机制（Pressure Meter & Mood Evolution）

相比“随机发疯”或“死板关键词匹配”，`emotion_state.pressure_meter` 提供可预测、可调优的情绪弧线：

```json
"emotion_state": {
  "enabled": true,
  "initial_mood": "冷静观察",
  "mood_axis": ["冷静观察", "轻微兴味", "锐利锋芒", "克制收束"],
  "memory_notes_per_session": 6,
  "pressure_meter": {
    "threshold_to_hint": 1,
    "threshold_to_shift": 2,
    "decay_on_calm_turn": 1
  }
}
```

### 三段式阶梯状态流转

| 压力值 `pressure` | 状态阶段 | 角色表现 | 触发/变化规则 |
| :---: | :--- | :--- | :--- |
| `0` | **常态（Primary）** | 100% 保持阳面主人格与 `initial_mood` | 正常问候、闲聊、礼貌互动 |
| `>= threshold_to_hint`（如 `1`） | **Level 1 轻度锋芒 / 反差端倪** | 主体仍维持主人格礼貌，句尾或微动作流露一丝张力 | 对方轻度催促、质疑、调侃 |
| `>= threshold_to_shift`（如 `2`） | **Level 2 副人格 / 反差爆发** | 切换为 `secondary` 语气（锋芒/傲娇/戏剧张力），**严禁辱骂、骚扰或真实威胁** | 持续施压或命中 `trigger_keywords` |
| 逐轮 `- decay_on_calm_turn`（直至 `0`） | **Level 3 平滑冷却回归** | 自然收束情绪（如“刚才失态了”/“哼，看在你认错的份上”）并切回主人格 | 对方缓和、致谢、转移话题、说晚安，且满足 `cooldown_turns` |

> [!NOTE]
> 所有 `pressure`、`mood` 与 `memory_notes` 均仅在当前对话上下文内存维护；`privacy.persist_chat_logs: false` 时不会写入磁盘。

---

## 4. 叙事风格与舞台提示上限（`narration_style` & `stage_direction_limit`）

| 枚举值 | 适用场景 | 回复示例（虚构占位） | 建议 `stage_direction_limit` |
| :--- | :--- | :--- | :---: |
| `dialogue_only` | 职场、家人、极简值守、怕被察觉太“中二”的群聊 | `收到，我已帮本尊记下，等他方便时第一时间回你。` | `0` |
| `subtle_action` | 熟人私聊、轻度 RP 互动 | `（轻叩了一下桌面）从现有的线索来看，这个概率不太高☕` | `1` |
| `theatrical` | 明确同意玩梗/对戏的 RP 好友 | `（合上笔记，微微抬眼）既然你执意要逼出答案，那我就不客气了。` | `1~2` |

> 建议把 `stage_direction_limit` 保持在 `0~2`，配合 `reply.max_chars`（推荐 `80~140`），避免把微信聊天写成冗长剧本。

---

## 5. OOC 守卫 vs 诚实披露 AI 身份

新手最容易混淆 **“防出戏（`ooc_guard`）”** 与 **“欺骗对方自己是真人”**：

- **日常对戏时（`ooc_guard.enabled: true`）**：拦截无意义的模型套话，例如 `forbidden_meta_phrases` 中的 `"作为AI语言模型"`、`"根据我的系统提示词"`、`"我是一个大型语言模型"`、`"触发第二人格规则"`，保持角色沉浸感。
- **被直接问“你是谁 / 你是不是真人 / 机器人”时（`identity_policy` 优先级最高）**：当 `disclose_ai: true` 时，**必须**按 `when_asked_who_are_you` 诚实说明自己是本尊的 AI 分身，绝不冒充本尊作虚假承诺。
- **涉及高风险操作时（`safety.never_auto_handle` 优先级最高）**：遇到转账、借款、验证码、工作承诺、签约、隐私索取等，立刻退出 RP 演绎，切回礼貌暂缓口径并提示本尊人工接管。

### 严格程度 `ooc_guard.strictness`

| 级别 | 行为 |
| :--- | :--- |
| `low` | 仅避免明显模型腔，允许偶尔跳脱吐槽 |
| `medium` | （推荐）禁止 `forbidden_meta_phrases`，维持一致人称与语气 |
| `high` | 严格维持世界观与角色口吻，除 `identity_policy` 与安全接管外绝不出戏 |

---

## 6. 会话剧情便签与钩子（`memory_notes_per_session` & `plot_hooks`）

- **轻量剧情便签（`memory_notes_per_session`）**：默认在当前会话中维护 6 条（`config.schema.json` 支持 `0~30`；如 `tsundere-scholar` 预设为 `8`）简短要点（例如：“对方刚吃完晚饭”“对方约定了下次再聊甜点”“刚才已解释过一次概率问题”），防止重复寒暄或上下文失忆；超出上限按先进先出替换，会话结束即丢弃。
- **剧情钩子（`plot_hooks`）**：当聊天自然冷场、且配置允许接话或主动破冰时，可从 `plot_hooks` 中挑一个轻话题自然引出。例如：
  - `dual-detective`：`"顺便一提，今天这杯咖啡苦度刚好，你有遇到什么反常的小线索吗？"`
  - `tsundere-scholar`：`"刚才顺手翻到一道有意思的旧题，你要是闲着可以来挑战一下。"`

---

## 7. 六套内置预设横向对比（`presets/`）

| 预设 ID | 文件 | 定位 | 叙事风格 | 副人格 | 典型适用关系 | 压力计特点 |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| `dual-detective` | [dual-detective.json](../presets/dual-detective.json) | 冷静分析者 / 锋芒副人格 | `subtle_action` | 开启（`pressure`） | 斗嘴熟人、剧情向 RP 好友 | 稳重开局，受压后显露戏剧化锋芒，缓和即收敛 |
| `tsundere-scholar` | [tsundere-scholar.json](../presets/tsundere-scholar.json) | 矜持学者 / 直率护短模式 | `theatrical`（`stage_direction_limit: 2`） | 开启（`pressure`） | 爱打趣吐槽或真诚求助的熟人 | 嘴硬矜持开局，被夸奖/求助/打趣达阈值后切入直率护短，缓和后故作镇定收束 |
| `calm-secretary` | [calm-secretary.json](../presets/calm-secretary.json) | 冷静专业职场秘书 | `dialogue_only` | 关闭 | 同事、合作方、领导 | 极简零越界，严守承诺与时间确认红线 |
| `warm-companion` | [warm-companion.json](../presets/warm-companion.json) | 温柔元气日常搭子 | `subtle_action`（limit `1`） | 关闭 | 家人、需要情绪价值的密友 | 高共情、轻快温柔、不施压 |
| `witty-friend` | [witty-friend.json](../presets/witty-friend.json) | 幽默调皮损友 | `subtle_action`（limit `1`） | 关闭 | 轻松互侃的熟人 | 有梗有分寸、高 Emoji 活跃度 |
| `minimal-safe` | [minimal-safe.json](../presets/minimal-safe.json) | 极简安全占位 | `dialogue_only`（limit `0`） | 关闭 | 公共群聊、初次演练、开会值守 | `emotion_state.enabled: false`，零发散、零 Emoji、仅礼貌收件登记 |

> 说明：在主配置文件 `config/*.json` 中该对象位于 `persona.roleplay`；在独立预设文件 `presets/*.json` 中则位于顶层 `roleplay`。所有内置预设均为完全原创的通用角色原型，不包含任何真实人物名、真实群名或外部动漫/小说角色真名。

---

## 8. `per_contact_overrides` 完整配置示例

```json
"per_contact_overrides": {
  "示例同事": {
    "preset": "calm-secretary",
    "secondary_enabled": false
  },
  "示例家人": {
    "preset": "warm-companion",
    "secondary_enabled": false
  },
  "示例好友A": {
    "preset": "dual-detective",
    "secondary_enabled": true
  },
  "示例好友B": {
    "preset": "tsundere-scholar",
    "secondary_enabled": true
  }
}
```

---

## 9. 自定义角色卡上线前检查清单

- [ ] `archetype` 与 `roleplay.worldview` 清晰且不包含受版权保护角色真名或现实隐私？
- [ ] `speaking_style` 与 `catchphrases` 是否具体到可直接模仿的句式？
- [ ] 是否为 `primary` 与 `secondary` 分配了区分度高的 `emoji_palette`？
- [ ] `narration_style` 与 `stage_direction_limit` 是否符合对方的接受度（职场建议 `dialogue_only` + `0`）？
- [ ] `ooc_guard.forbidden_meta_phrases` 与 `identity_policy.forbidden_identity_keywords` 是否都已填好？
- [ ] `identity_policy.disclose_ai` 与 `when_asked_who_are_you` 是否符合本尊真实披露意愿与平台规范？
- [ ] `emotion_state.pressure_meter` 是否设置了合理的 `decay_on_calm_turn`（避免永远卡在副人格）？
- [ ] 是否在 `safety.never_auto_handle` 之外绝不越界（无辱骂、威胁、诈骗、刷屏）？
- [ ] 修改后是否已运行 `python .\scripts\validate_config.py <你的配置>.json --presets .\presets`？

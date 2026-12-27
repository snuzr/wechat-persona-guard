# WeChat Persona Guard

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-blue.svg)](#prerequisites)
[![WeChat](https://img.shields.io/badge/WeChat-PC%204.x-07C160.svg)](#prerequisites)
[![MCP](https://img.shields.io/badge/MCP-Windows--MCP%20v3.1-purple.svg)](#prerequisites)
[![Python](https://img.shields.io/badge/Python-3.10%2B-yellow.svg)](#helper-scripts)

A **roleplay-ready (RP-first) auto/assisted reply & dual-engine anti-miss monitoring Skill** for **PC WeChat 4.x (`Weixin.exe`)**, designed for **Google Antigravity** (and compatible [`SKILL.md`](./SKILL.md) agent frameworks) and powered by **Enhanced Windows-MCP v3.1**.

It combines two core breakthroughs: a **startup read-only scan → explicit user target selection → pre-send header verification lock (`target_lock`)** that stops accidental replies to the wrong chat, and a **dual-engine OCR + visual fallback pipeline with instant screenshot deletion** that catches short texts, punctuation, stickers, and unread red badges missed by OCR alone — paired with a rich **worldview / pressure meter / OOC guard / session plot memory** roleplay engine and 6 ready-to-use presets.

> [中文说明 (Chinese README)](./README.md) | [Detailed English Usage Guide](./references/en-usage-guide.md)

## Headline Features

### 1. Roleplay-First Engine (`persona.roleplay`)

- **Worldview & Relationship Matrix**: Define `worldview`, `relationship_to_owner`, `relationship_to_target`, and `plot_hooks` so every reply stays anchored in your chosen narrative setting.
- **Narration & Stage Direction Controls**: Choose `narration_style` (`dialogue_only`, `subtle_action`, or `theatrical`) and cap the number of parenthetical/stage action cues per reply with `stage_direction_limit` (`0..5` integer, default `1`) so chat replies stay natural instead of turning into wall-of-text novels.
- **OOC Guard (`ooc_guard`)**: Configure `enabled`, `strictness` (`low`/`medium`/`high`), and `forbidden_meta_phrases` to suppress immersion-breaking meta language. In direct identity inquiries or compliance cases, **`identity_policy.disclose_ai` takes priority over `ooc_guard`**, balancing immersion with honest disclosure.
- **Dynamic Emotion & Pressure Meter (`emotion_state`)**: Track `initial_mood`, `mood_axis`, `memory_notes_per_session`, and `pressure_meter` (`threshold_to_hint`, `threshold_to_shift`, `decay_on_calm_turn`) for believable tension buildup, persona shifts, and calm-turn cooldowns.
- **Per-Contact Persona Overrides**: Route different contacts to different presets or toggle secondary personas via `per_contact_overrides` (e.g., `calm-secretary` for `Demo Colleague`, `witty-friend` for `Demo Friend A`).

### 2. Initial Scan, Target Selection & Anti-Misreply Lock (`target_lock`)

- **Read-Only Startup Scan**: On startup, the skill scans the left chat pane read-only and prints a numbered candidate table, automatically flagging and excluding system accounts and muted grey-dot chats.
- **Explicit User Selection**: Waits for you to pick target contact(s) (`allowed_contacts`, `selection_mode: "interactive"`, or `lock_single_contact`). **Zero messages are sent before confirmation.**
- **Header Verification Before Every `SendToWindow`**: Reads the chat header region (`header_region_rel: [0.35, 0.0, 0.85, 0.12]`) using `exact`, `contains`, or `fuzzy` matching. On mismatch, it performs at most one `switch_and_reverify` attempt (`max_switch_retries: 1`); if verification still fails, it immediately halts and alerts with **`TARGET_MISMATCH_LOCK`**.

### 3. Dual-Engine Anti-Miss Monitoring

- **Engine 1 (Fast OCR Diff)**: Low-cost scans tracking new right-pane lines, **upward bubble `Y`-coordinate shifts**, **abnormal vertical gaps (`> 90px`)**, left-pane preview changes, and `"typing..."` boost signals (`typing_boost`).
- **Engine 2 (Visual Fallback & Zero Residue)**: Triggered by OCR anomalies or every `N` normal rounds to inspect unread red badges, white (incoming) vs. green (outgoing) bubbles, stickers, images, and ultra-short messages. Every temporary `media_*.png` file is deleted immediately after inspection.
- **Adaptive Dynamic Polling**: Switches to **2s** when active/typing, **6s** in normal mode, and backs off to **15s / 30s** during idle periods to conserve token quota.

### 4. 6 Ready-to-Use RP Presets

All presets live under [`./presets/`](./presets/) and can be used out of the box or customized:

| Preset ID | Archetype & Tone | Secondary / Pressure Shift | Best For |
| :--- | :--- | :--- | :--- |
| `dual-detective` | Calm, analytical detective partner | Enabled (pressure-triggered sharp shift) | Mystery RP, playful banter with friends |
| `calm-secretary` | Composed, professional assistant | Disabled | Work chats, polite holding replies, draft mode |
| `warm-companion` | Warm, upbeat everyday companion | Disabled | Casual chat, relaxed evening conversations |
| `witty-friend` | Humorous, playful close friend | Disabled (optional) | Jokes, memes, friendly teasing |
| `minimal-safe` | Minimal, safe starter template | Disabled | First dry-run, building custom personas |
| `tsundere-scholar` | Proud, soft-hearted academic (`theatrical`, `limit: 2`) | Enabled (protective-honest shift) | Campus/fantasy RP, high-contrast dynamics |

### 5. Full Safety & Privacy Guardrails

- **Multiple Modes**: `auto_reply`, `draft_only`, `alert_only`, `proactive_chat`, plus `dry_run` simulation mode.
- **Fine-Grained Filters**: Whitelists/blacklists, system-account and muted grey-dot exclusion, mention-only group replies, and `active_hours`.
- **Operational Guardrails**: Anti-loop caps, anti-repeat window, human-like reply jitter, sensitive-action handoff (payments, transfers, red packets, OTPs, loans, calls), kill-switch keywords (`/stop`, `停止托管`, `暂停分身`), and MCP stop-on-error codes.
- **Clean Environment**: Restores clipboard, cursor, and window focus; disables persistent chat logging by default; [`./scripts/install_skill.ps1`](./scripts/install_skill.ps1) only copies skill files and **never modifies PowerShell `$PROFILE`**.

## Architecture Overview

```mermaid
flowchart TD
    A["Startup: Load config/preset and locate unique Weixin.exe hwnd"] --> B["Initial read-only scan of left chat pane (exclude system and muted chats)"]
    B --> C["Print numbered contact table and wait for user selection (target_lock)"]
    C --> D["Lock target(s) (allowed_contacts / lock_single_contact)"]
    D --> E["Dual-engine monitor: Fast OCR diff (Y shift / >90px gap / preview / typing)"]
    E --> F{"OCR anomaly or Nth periodic round?"}
    F -- No --> E
    F -- Yes --> G["Visual fallback check (red dot / bubble side / sticker) then delete media_*.png"]
    G --> H{"New message from target?"}
    H -- No --> E
    H -- Yes --> I["Safety guardrails (kill switch / blocked topics / sensitive handoff / rate limit)"]
    I -- Block --> J["Polite defer / notify owner / pause"]
    I -- Allow --> K["RP Engine: worldview / pressure meter / mood / plot memory / OOC guard"]
    K --> L{"dry_run or draft_only?"}
    L -- Yes --> M["Print drafted reply to terminal only"]
    L -- No --> N["Pre-send header verification (header_region_rel)"]
    N -- Mismatch --> O["switch_and_reverify once (max_switch_retries: 1)"]
    O -- Still mismatched --> P["Halt immediately with TARGET_MISMATCH_LOCK"]
    N -- Match --> Q["SendToWindow and restore clipboard / cursor / focus"]
    O -- Match after switch --> Q
    Q --> R["Enter 2s active polling and update mood / pressure state"]
    R --> E
```

## Directory Structure

```text
wechat-persona-guard/
├── SKILL.md                             # Core skill instructions and workflow
├── README.md                            # Chinese GitHub homepage & full guide
├── README_EN.md                         # English GitHub homepage & full guide
├── LICENSE                              # MIT License
├── .gitignore                           # Excludes local configs, screenshots, and logs
├── config/
│   ├── config.example.json              # Full config template (target_lock + persona.roleplay)
│   └── config.schema.json               # JSON Schema validation definition
├── presets/
│   ├── dual-detective.json              # Preset 1: Dual-persona detective
│   ├── calm-secretary.json              # Preset 2: Calm professional secretary
│   ├── warm-companion.json              # Preset 3: Warm everyday companion
│   ├── witty-friend.json                # Preset 4: Witty playful friend
│   ├── minimal-safe.json                # Preset 5: Minimal safe starter
│   └── tsundere-scholar.json            # Preset 6: Tsundere academic scholar
├── references/
│   ├── configuration-guide.md           # Full config reference (Chinese)
│   ├── persona-design.md                # RP persona, pressure meter & OOC guide
│   ├── target-lock-workflow.md          # Startup scan, selection & target-lock flow
│   ├── dual-engine-detection.md         # Dual-engine OCR + header check internals
│   ├── safety-and-troubleshooting.md    # Guardrails, stop codes & troubleshooting
│   └── en-usage-guide.md                # Detailed English usage & RP guide
├── examples/
│   ├── start-prompts.md                 # Bilingual Zh/En starter prompts
│   └── scenario-walkthrough.md          # Sanitized end-to-end walkthrough
└── scripts/
    ├── validate_config.py               # Zero-dependency config/preset validator & privacy audit
    ├── cleanup_screenshots.py           # Safe cleanup for leftover media_*.png files
    └── install_skill.ps1                # One-command installer (never edits $PROFILE)
```

## Prerequisites

- **OS**: Windows 10 / 11
- **Target Client**: PC WeChat 4.x (`Weixin.exe`), visible on screen and running at the same privilege level (avoid UIPI mismatch)
- **Desktop MCP**: [windows-computer-use-pro / Enhanced Windows-MCP v3.1](https://github.com/Sensrey/windows-computer-use-pro) exposing `ListWindows`, `InspectWindow`, `SendToWindow`, and `BatchActions`
- **Optional Scripting**: Python 3.10+ (stdlib only, zero third-party packages) for [`validate_config.py`](./scripts/validate_config.py) and [`cleanup_screenshots.py`](./scripts/cleanup_screenshots.py)

## Installation & Quick Start

### 1. Install the Skill

Use [`./scripts/install_skill.ps1`](./scripts/install_skill.ps1). It only copies skill files, automatically skips `*.local.json`, `media_*.png`, `.git`, and logs, and **never modifies PowerShell `$PROFILE`**:

```powershell
# Workspace scope: .agents/skills/wechat-persona-guard
.\scripts\install_skill.ps1 -Scope workspace

# Global scope: ~/.gemini/config/skills/wechat-persona-guard
.\scripts\install_skill.ps1 -Scope global

# Overwrite an existing installation
.\scripts\install_skill.ps1 -Scope workspace -Force
```

You can also manually copy this directory into `.agents/skills/wechat-persona-guard` or `~/.gemini/config/skills/wechat-persona-guard`.

### 2. Create & Validate Your Local Config

```powershell
Copy-Item .\config\config.example.json .\config\config.local.json
# Edit config.local.json (already ignored by .gitignore so secrets stay local)
python .\scripts\validate_config.py .\config\config.local.json --presets .\presets
```

### 3. Start Safely (Dry-Run First)

Launch the skill from your Antigravity conversation (see [`./examples/start-prompts.md`](./examples/start-prompts.md) for more bilingual prompts):

- **Dry-run with startup scan**:
  > Use the `wechat-persona-guard` skill with `config.local.json` and `dry_run: true`. Perform the read-only left-pane scan, print the numbered contact table, and wait for my selection before running a 10-minute test monitor (draft only, never send).
- **Single-contact lock + roleplay**:
  > Use the `wechat-persona-guard` skill with the `tsundere-scholar` preset and `lock_single_contact: true`. Scan the chat list first, wait for me to select the single target, then monitor for 20 minutes with dual-engine detection and pre-send header verification enabled.

## Initial Scan & Target-Lock Walkthrough

With `target_lock` enabled, every session follows **Scan → Select → Lock → Verify Before Send** (full details in [`./references/target-lock-workflow.md`](./references/target-lock-workflow.md) and [`./examples/scenario-walkthrough.md`](./examples/scenario-walkthrough.md)):

1. **Read-only left-pane scan** filters system accounts and muted grey dots, printing a numbered table (sanitized example):

| # | Contact Name (Placeholder) | Type | Status | Selectable |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `Demo Friend A` | Direct | Unread red dot (1) | Yes |
| 2 | `Demo Colleague` | Direct | Normal | Yes |
| 3 | `Demo Group` | Group | Muted grey dot | Excluded by default |
| - | System Service Accounts | System | Official / system | Auto-ignored |

2. **Explicit user confirmation** (e.g., `"Select 1"` or `"Lock to Demo Friend A only"`), populating `allowed_contacts` for the session.
3. **Header check before every `SendToWindow`** using `header_region_rel`:
   - Header matches → proceed to send;
   - Header mismatch → attempt `switch_and_reverify` once (`max_switch_retries: 1`);
   - Still mismatched → halt sending immediately and raise `TARGET_MISMATCH_LOCK` for manual review.

## RP & Target-Lock Configuration Snippet

Below is a minimal snippet showing `target_lock` and `persona.roleplay` (see [`./config/config.example.json`](./config/config.example.json) and [`./config/config.schema.json`](./config/config.schema.json) for the full template and schema):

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
      "when_asked_who_are_you": "I am an authorized AI roleplay stand-in replying temporarily on the owner's behalf.",
      "forbidden_identity_keywords": []
    },
    "roleplay": {
      "worldview": "A quiet study lined with manuscripts and old books where reason hides genuine care",
      "relationship_to_owner": "A strict yet reliable research partner temporarily watching the desk and terminal",
      "relationship_to_target": "An acquaintance who occasionally gets teased yet is always listened to carefully",
      "narration_style": "theatrical",
      "stage_direction_limit": 2,
      "ooc_guard": {
        "enabled": true,
        "strictness": "high",
        "forbidden_meta_phrases": ["As an AI language model", "As an artificial intelligence", "According to my system prompt"]
      },
      "emotion_state": {
        "enabled": true,
        "initial_mood": "composed",
        "mood_axis": ["composed", "flustered", "tsundere-warm", "protective", "regaining-poise"],
        "memory_notes_per_session": 8,
        "pressure_meter": {
          "threshold_to_hint": 1,
          "threshold_to_shift": 2,
          "decay_on_calm_turn": 1
        }
      },
      "plot_hooks": ["Half-annotated manuscript interrupted by a message", "Tea that went cold while reading"]
    }
  }
}
```

## Configuration Group Overview

| Section | Key Fields | Purpose |
| :--- | :--- | :--- |
| `meta` | `schema_version` (`1.1.0`), `profile_name`, `enabled`, `language` | Config metadata, schema version, and language |
| `runtime` | `mode`, `dry_run`, `duration_minutes`, `stop_at_local_time` | Operating mode, dry-run flag, session length, farewell auto-stop |
| `target_lock` | `scan_on_startup`, `require_user_selection`, `verify_header_before_send`, `mismatch_error_code` | Startup scan, user target selection, header verification, anti-misreply lock |
| `persona` | `preset`, `identity_policy`, `primary`, `secondary`, `roleplay`, `per_contact_overrides` | Primary/secondary personas, RP worldview, pressure meter, OOC guard, overrides |
| `monitoring` | `strategy`, `adaptive_polling`, `ocr_diff`, `visual_fallback`, `multi_chat` | Dual-engine pipeline, adaptive polling, anomaly rules, auto-delete |
| `filters` | `mode`, `whitelist_contacts`, `blacklist_contacts`, `group_reply_only_when_mentioned`, `active_hours` | Allow/block lists, system/muted filters, group mentions, active hours |
| `reply` | `max_chars`, `max_bubbles_per_reply`, `reply_delay_ms_range`, `anti_repeat_window`, `proactive_icebreaker` | Length caps, bubble limits, jitter delays, anti-repeat, icebreakers |
| `safety` | `blocked_topics`, `never_auto_handle`, `kill_switch_keywords`, `anti_spam`, `stop_on_mcp_errors` | Compliance rules, sensitive handoff, kill switches, MCP error halts |
| `privacy` | `auto_delete_screenshots`, `persist_chat_logs`, `clipboard_restore`, `cursor_and_focus_restore` | Zero screenshot residue, redaction, clipboard and focus restore |
| `window` | `process_name`, `input_box_rel`, `chat_split_rel_x`, `bubble_direction_split_rel_x`, `submit_key` | Window matching and resolution-independent relative coordinates |

## Helper Scripts

All scripts live in [`./scripts/`](./scripts/) and require zero third-party Python dependencies:

```powershell
# 1. Validate main config, all 6 RP presets, and run privacy/screenshot audit
python .\scripts\validate_config.py .\config\config.example.json --presets .\presets --audit-repo .

# 2. Preview (--dry-run) or remove leftover media_*.png screenshots
python .\scripts\cleanup_screenshots.py --path . --recursive --dry-run
python .\scripts\cleanup_screenshots.py --path . --recursive

# 3. Install skill to workspace or global directory (never edits $PROFILE)
.\scripts\install_skill.ps1 -Scope workspace
.\scripts\install_skill.ps1 -Scope global -Force
```

## Documentation Index

| Path | Description |
| :--- | :--- |
| [SKILL.md](./SKILL.md) | Core skill definition, 5-step workflow, and execution rules |
| [config/config.example.json](./config/config.example.json) | Complete editable configuration template |
| [config/config.schema.json](./config/config.schema.json) | JSON Schema validation contract |
| [presets/](./presets/) | Directory containing all 6 ready-to-use RP presets |
| [references/configuration-guide.md](./references/configuration-guide.md) | Field-by-field configuration guide (Chinese) |
| [references/persona-design.md](./references/persona-design.md) | Roleplay design, pressure meter, and OOC guard guide |
| [references/target-lock-workflow.md](./references/target-lock-workflow.md) | Initial scan, target lock, and pre-send verification workflow |
| [references/dual-engine-detection.md](./references/dual-engine-detection.md) | Dual-engine OCR + visual fallback and header region detection |
| [references/safety-and-troubleshooting.md](./references/safety-and-troubleshooting.md) | Safety guardrails, `TARGET_MISMATCH_LOCK`, and troubleshooting |
| [references/en-usage-guide.md](./references/en-usage-guide.md) | Comprehensive English usage and RP configuration guide |
| [examples/start-prompts.md](./examples/start-prompts.md) | Ready-to-use bilingual Zh/En starter prompts |
| [examples/scenario-walkthrough.md](./examples/scenario-walkthrough.md) | Sanitized end-to-end scenario walkthrough |
| [scripts/validate_config.py](./scripts/validate_config.py) | Config/preset validator and repository privacy audit |
| [scripts/cleanup_screenshots.py](./scripts/cleanup_screenshots.py) | Safe temporary screenshot cleanup tool |
| [scripts/install_skill.ps1](./scripts/install_skill.ps1) | One-command PowerShell installer |
| [README.md](./README.md) | Chinese GitHub homepage |
| [LICENSE](./LICENSE) | MIT License |

## FAQ

**Q1: Why keep `identity_policy.disclose_ai` when `ooc_guard` is enabled?**  
They serve different purposes: `ooc_guard` reduces immersion-breaking meta phrasing during consensual RP sessions, while `identity_policy` governs honest AI disclosure and prevents leaking internal persona metadata when someone seriously asks who is replying. Keeping honest disclosure enabled is recommended outside explicitly consented RP scenarios.

**Q2: What should I do when `TARGET_MISMATCH_LOCK` fires?**  
It means the chat header read before `SendToWindow` did not match your locked contact even after one `switch_and_reverify` retry. This fail-safe prevents wrong-chat replies: manually switch WeChat back to the intended conversation, confirm `header_region_rel` covers the title area at your current window size, and restart the session.

**Q3: Why is the initial read-only scan mandatory?**  
WeChat's left pane often mixes direct chats, muted group chats, work threads, and system accounts. Scanning read-only first and requiring explicit user confirmation prevents accidental replies to sensitive or unintended conversations.

**Q4: Do coordinates break if I move or resize WeChat?**  
`input_box_rel`, `chat_split_rel_x`, `bubble_direction_split_rel_x`, and `header_region_rel` are all `0..1` ratios relative to the WeChat window rectangle, so moving or standard resizing stays accurate. On very narrow windows where titles truncate, switch `header_match_mode` to `"contains"` and fine-tune the ratios.

**Q5: Are screenshots really deleted immediately?**  
With `privacy.auto_delete_screenshots: true` (the default), every `media_*.png` file is removed right after visual verification. If a session is ever interrupted mid-check, run `python .\scripts\cleanup_screenshots.py --path . --recursive --dry-run` to inspect and clean leftovers.

## Privacy & Disclaimer

1. **Never commit personal data**: Do not commit `config.local.json`, real contact names, real group names, phone numbers, emails, chat logs, or screenshots. Use `.gitignore` and `validate_config.py --audit-repo` before pushing to GitHub.
2. **Consensual & responsible use**: Use automation and roleplay features only with informed participants or friendly entertainment contexts. Never use this project for spam, harassment, impersonation fraud, or financial/sensitive tasks.
3. **Use at your own risk**: Desktop automation interacting with WeChat may be subject to WeChat's Terms of Service. Users assume full responsibility for compliance and risk.

## License

This project is licensed under the [MIT License](./LICENSE).

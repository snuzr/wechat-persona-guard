# WeChat Persona Guard — Complete English Usage & Roleplay Guide

This guide walks international readers through installing, configuring, roleplay-customizing, and safely operating **WeChat Persona Guard** on PC WeChat 4.x (`Weixin.exe`) using Google Antigravity and Enhanced Windows-MCP v3.1.

> Chinese docs: [configuration-guide.md](./configuration-guide.md) · [persona-design.md](./persona-design.md) · [target-lock-workflow.md](./target-lock-workflow.md) · [dual-engine-detection.md](./dual-engine-detection.md) · [safety-and-troubleshooting.md](./safety-and-troubleshooting.md)

---

## 1. Prerequisites & Installation

### Requirements
- Windows 10/11 with **PC WeChat 4.x** (`Weixin.exe`) signed in and visible (not minimized)
- **Google Antigravity** with **Enhanced Windows-MCP v3.1** (`ListWindows`, `InspectWindow`, `SendToWindow`)
- **Python 3.10+** (standard library only; used by `scripts/validate_config.py` and `scripts/cleanup_screenshots.py`)
- WeChat "Send Message" shortcut set to `Enter` (or update `window.submit_key` to `"Ctrl+Return"`)

### Install the Skill
Copy this skill into your workspace or global Antigravity skills folder using the included script (never modifies PowerShell `$PROFILE`):

```powershell
# Project-local install (.agents/skills/wechat-persona-guard)
pwsh -File .\scripts\install_skill.ps1 -Scope Workspace

# Global install (~/.gemini/config/skills/wechat-persona-guard)
pwsh -File .\scripts\install_skill.ps1 -Scope Global
```

### Create & Validate Your Local Config
Never commit personal contacts to Git. Copy the template to `config/config.local.json` (already ignored by `.gitignore`):

```powershell
Copy-Item .\config\config.example.json .\config\config.local.json
python .\scripts\validate_config.py .\config\config.local.json --presets .\presets
```

Run a full repository audit (including preset validation) at any time:

```powershell
python .\scripts\validate_config.py .\config\config.example.json --presets .\presets --audit-repo .
```

---

## 2. Initial Scan, Contact Selection & Target Lock (`target_lock`)

The #1 risk in multi-chat automation is **sending a reply to the wrong conversation**. Every session enforces the `target_lock` workflow before any message can leave your machine:

1. **Locate Unique Window**: Calls `ListWindows` to bind a single `Weixin.exe` handle (`hwnd:<id>`). Multiple windows halt with `AMBIGUOUS_TARGET`.
2. **Read-Only Startup Scan**: Scans the left chat list (`max_scan_items`, default `12`) using OCR + visual fallback for red unread badges, immediately deleting any temp screenshot.
3. **Numbered Candidate Table**: Lists visible chats, marking system accounts (e.g., File Transfer, Official Accounts) and muted grey-dot chats as excluded by default.
4. **Explicit User Selection**: In `selection_mode: "interactive"`, the agent waits for you to pick target(s) by number (single lock or multi-select) before entering the monitoring loop.
5. **Triple-Check Before Every `SendToWindow`**:
   - Target is inside `allowed_contacts` (and matches the sole target when `lock_single_contact: true`).
   - Right-pane chat header inside `header_region_rel` (`[0.35, 0.0, 0.85, 0.12]`) matches the expected contact under `header_match_mode` (`exact` / `contains` / `fuzzy`).
   - No modal blocker, kill-switch keyword, or sensitive handoff trigger is active.
6. **Mismatch Protection (`TARGET_MISMATCH_LOCK`)**:
   - `on_mismatch_action: "switch_and_reverify"` (default) tries switching back to the target chat up to `max_switch_retries` (default `1`) and **re-verifies the header** before sending.
   - If still mismatched — or when set to `"pause_and_alert"` — sending halts immediately with error code `TARGET_MISMATCH_LOCK`.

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

> Full flow diagram: [target-lock-workflow.md](./target-lock-workflow.md).

---

## 3. Roleplay (RP) Customization & 6 Built-In Presets

### Built-In Presets (`presets/`)

| Preset ID | Archetype | Narration | Secondary Persona | Best For |
| :--- | :--- | :---: | :---: | :--- |
| `dual-detective` | Calm analyst / sharp hidden alter-ego | `subtle_action` | Yes (`pressure`) | Banter-friendly friends, light mystery RP |
| `tsundere-scholar` | Reserved scholar / candid-protective mode | `theatrical` (`limit: 2`) | Yes (`pressure`) | Teasing friends, playful RP |
| `calm-secretary` | Crisp, boundary-respecting assistant | `dialogue_only` | No | Colleagues, clients, meeting cover |
| `warm-companion` | Empathetic, upbeat chat buddy | `subtle_action` (`limit: 1`) | No | Family, close friends |
| `witty-friend` | Playful, respectful jokester | `subtle_action` (`limit: 1`) | No | Casual group banter |
| `minimal-safe` | Ultra-conservative acknowledgement (`emotion_state: false`) | `dialogue_only` (`limit: 0`) | No | First dry-runs, busy periods, public groups |

### Key `persona.roleplay` Controls

```json
"roleplay": {
  "worldview": "Modern everyday light-mystery coffee corner.",
  "relationship_to_owner": "Authorized AI partner keeping watch while the owner is away.",
  "relationship_to_target": "Trusted friend who enjoys playful debate.",
  "narration_style": "subtle_action",
  "stage_direction_limit": 1,
  "plot_hooks": ["Ask if anything unusual happened today"],
  "ooc_guard": {
    "enabled": true,
    "strictness": "medium",
    "forbidden_meta_phrases": ["As an AI language model", "system prompt", "trigger rule"]
  },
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
}
```

- **`narration_style`**: Choose `dialogue_only` (work/family), `subtle_action` (brief parenthetical cues), or `theatrical` (expressive RP with consented friends). Schema allows `stage_direction_limit` from `0` to `5` (`0~2` recommended).
- **`pressure_meter`**: Tracks conversational pressure in memory only.
  - `0`: Pure primary persona.
  - `>= threshold_to_hint`: Subtle edge / micro-cue (`level_1_hint`).
  - `>= threshold_to_shift`: Full secondary tone shift (`level_2_shift`) — still strictly polite against real harm, no slurs or threats.
  - Calm/farewell turns subtract `decay_on_calm_turn` until returning smoothly to `0` (`level_3_cooldown`).
- **OOC Guard vs. Honest AI Disclosure**: `ooc_guard` keeps everyday RP free of immersion-breaking filler phrases. However, `identity_policy` and `safety` always win: if someone directly asks who you are (with `disclose_ai: true`), answer honestly using `when_asked_who_are_you`, and on sensitive topics immediately exit RP for safe handoff.
- **Per-Contact Overrides**: Assign different presets per chat (e.g., `calm-secretary` for `Example Colleague`, `tsundere-scholar` for `Example Friend B`) via `persona.per_contact_overrides`.

---

## 4. Dual-Engine Anti-Miss Monitoring & Header Verification

Because PC WeChat 4.x uses custom-drawn UI without a full UIA text tree, pure OCR routinely misses short replies (`"ok"`, `"?"`), stickers, and red unread dots.

- **Engine 1 — Fast OCR Diff** (near-zero token cost):
  - Flags new right-pane lines, **Y-axis upward shifts** (`>= 15px`), **vertical gaps** (`> 90px` hiding missed short bubbles), left-pane preview updates, suspicious short tokens, and `"typing..."` indicators (triggers `2s` active polling).
- **Engine 2 — Visual Fallback + Auto-Delete**:
  - Fires on any OCR anomaly, every `periodic_every_n_normal_rounds` (default `3`), when scanning red unread dots, or when header OCR is blank/ambiguous.
  - Uses `overlay="ruler"` for pixel-accurate clicks, distinguishes **white left-aligned (incoming)** vs **green right-aligned (outgoing)** bubbles, checks `header_region_rel`, and immediately deletes `media_*.png`.

Adaptive polling shifts between `active_interval_sec` (`2s`), `normal_interval_sec` (`6s`), `idle_interval_sec` (`15s`), and `deep_idle_interval_sec` (`30s`).

---

## 5. Safety Guardrails & Privacy

- **Start Safe**: Test with `runtime.dry_run: true` or `mode: "draft_only"` / `"alert_only"` first.
- **Never Auto-Handle**: Transfers, red packets, loans, verification codes, passwords, IDs/addresses, friend/group invites, job commitments, pricing, scheduling, and voice/video calls always defer politely to the human owner.
- **Anti-Spam & Anti-Loop**: `max_bubbles_per_reply: 1`, `forbid_flood_mode: true`, `max_messages_per_minute`, and `max_consecutive_auto_replies`.
- **Kill-Switch**: Send `/stop`, `停止托管`, or `暂停分身` in your prompt/terminal to halt immediately.
- **Zero Disk Residue**: `auto_delete_screenshots: true`, `persist_chat_logs: false`, plus clipboard, cursor, and focus restore.
- **Never Blindly Resend**: If `SendToWindow` returns `SUBMITTED_UNVERIFIED`, `PASTE_UNVERIFIED`, or `INVOKE_DISPATCHED_TIMEOUT`, run a read-only check first — never resend blindly.

---

## 6. Troubleshooting Quick Reference

| Symptom / Error | Cause & Fix |
| :--- | :--- |
| `TARGET_MISMATCH_LOCK` | Active chat header did not match the locked target after retry (or `pause_and_alert` fired). Check if you clicked another chat, refresh window `rect` after resizing, or use `header_match_mode: "contains"` for group chats showing member counts like `Example Group (12)`. |
| `AMBIGUOUS_TARGET` | Multiple WeChat windows detected. Close extra windows or specify a single `hwnd:<id>` via `ListWindows`. |
| `UIPI_BLOCKED` | WeChat is running elevated. Restart WeChat with normal user privileges. |
| `MODAL_BLOCKED` | A popup dialog is blocking WeChat. Dismiss it manually before resuming. |
| Message stays in input box | Confirm WeChat's send shortcut matches `window.submit_key` (`Return` vs `Ctrl+Return`) and refresh `input_box_rel`. |
| Leftover `media_*.png` files | Run `python .\scripts\cleanup_screenshots.py --path "<dir>" --dry-run`, then re-run without `--dry-run`. |
| Secondary persona never cools down | Ensure `pressure_meter.decay_on_calm_turn >= 1` and reduce `secondary.cooldown_turns`. |

---

## 7. Ready-to-Use Prompts & Walkthrough

- Copy-paste bilingual startup prompts: [examples/start-prompts.md](../examples/start-prompts.md)
- Annotated end-to-end walkthrough (scan table + pressure meter + header mismatch catch): [examples/scenario-walkthrough.md](../examples/scenario-walkthrough.md)

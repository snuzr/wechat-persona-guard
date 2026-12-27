#!/usr/bin/env python3
"""WeChat Persona Guard 配置校验与发布前自检脚本（纯标准库，零依赖）。

用法：
  python scripts/validate_config.py config/config.example.json
  python scripts/validate_config.py --presets presets
  python scripts/validate_config.py --audit-repo .
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REQUIRED_TOP_SECTIONS = (
    "meta",
    "runtime",
    "target_lock",
    "persona",
    "monitoring",
    "filters",
    "reply",
    "safety",
    "privacy",
    "window",
)

VALID_MODES = {"auto_reply", "draft_only", "alert_only", "proactive_chat"}
VALID_EMOJI_POLICIES = {"always", "moderate", "minimal", "none"}
VALID_TRIGGER_MODES = {"pressure", "keyword", "manual", "off"}
VALID_STRATEGIES = {"dual_engine", "ocr_only", "image_only"}
VALID_FILTER_MODES = {"all_except_blacklist", "whitelist_only"}
VALID_SUBMIT_KEYS = {"Return", "Ctrl+Return"}
VALID_SELECTION_MODES = {"interactive", "configured"}
VALID_HEADER_MATCH_MODES = {"exact", "contains", "fuzzy"}
VALID_MISMATCH_ACTIONS = {"switch_and_reverify", "pause_and_alert"}
VALID_NARRATION_STYLES = {"dialogue_only", "subtle_action", "theatrical"}
VALID_OOC_STRICTNESS = {"low", "medium", "high"}

# 常见误提交隐私模式（仅用于发布前提醒，不代表完整合规审计）
PRIVACY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("疑似手机号", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("疑似邮箱地址", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("疑似本地绝对路径(Windows用户目录)", re.compile(r"[A-Za-z]:\\Users\\(?!<|example|YOUR_NAME)[^\\\s\"'`]+", re.IGNORECASE)),
)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_str_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _validate_target_lock(target_lock: Any) -> tuple[list[str], list[str]]:
    """校验 target_lock 防误回锁配置节。"""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(target_lock, dict):
        return ["target_lock 必须为对象"], warnings

    bool_fields = (
        "enabled",
        "scan_on_startup",
        "require_user_selection",
        "verify_header_before_send",
        "lock_single_contact",
    )
    for field in bool_fields:
        if not isinstance(target_lock.get(field), bool):
            errors.append(f"target_lock.{field} 必须为布尔值")

    sel_mode = target_lock.get("selection_mode")
    if sel_mode not in VALID_SELECTION_MODES:
        errors.append(f"target_lock.selection_mode 无效: {sel_mode}，可选: {sorted(VALID_SELECTION_MODES)}")

    allowed = target_lock.get("allowed_contacts")
    if not _is_str_list(allowed):
        errors.append("target_lock.allowed_contacts 必须为字符串数组")
    else:
        if sel_mode == "configured" and target_lock.get("enabled") and not allowed:
            warnings.append("target_lock.selection_mode 为 configured，但 allowed_contacts 为空，启动后将无可选目标")
        if target_lock.get("lock_single_contact") and len(allowed) > 1:
            warnings.append("target_lock.lock_single_contact 为 true，但 allowed_contacts 超过 1 个，运行时应仅锁定单个目标")

    max_scan = target_lock.get("max_scan_items")
    if not _is_int(max_scan) or not (1 <= max_scan <= 50):
        errors.append("target_lock.max_scan_items 必须为 1..50 的整数")

    match_mode = target_lock.get("header_match_mode")
    if match_mode not in VALID_HEADER_MATCH_MODES:
        errors.append(f"target_lock.header_match_mode 无效: {match_mode}，可选: {sorted(VALID_HEADER_MATCH_MODES)}")

    region = target_lock.get("header_region_rel")
    if (
        not isinstance(region, list)
        or len(region) != 4
        or not all(_is_number(x) and 0 <= x <= 1 for x in region)
    ):
        errors.append("target_lock.header_region_rel 必须为 4 个 0..1 之间的数字 [left, top, right, bottom]")
    elif not (region[0] < region[2] and region[1] < region[3]):
        errors.append("target_lock.header_region_rel 必须满足 left < right 且 top < bottom")

    on_mismatch = target_lock.get("on_mismatch_action")
    if on_mismatch not in VALID_MISMATCH_ACTIONS:
        errors.append(f"target_lock.on_mismatch_action 无效: {on_mismatch}，可选: {sorted(VALID_MISMATCH_ACTIONS)}")

    retries = target_lock.get("max_switch_retries")
    if not _is_int(retries) or not (0 <= retries <= 5):
        errors.append("target_lock.max_switch_retries 必须为 0..5 的整数")

    err_code = target_lock.get("mismatch_error_code")
    if not isinstance(err_code, str) or not err_code.strip():
        errors.append("target_lock.mismatch_error_code 必须为非空字符串")

    if target_lock.get("enabled") is False:
        warnings.append("target_lock.enabled 为 false，已关闭发前抬头校验与防误回锁，请谨慎使用")
    elif target_lock.get("verify_header_before_send") is False:
        warnings.append("target_lock.verify_header_before_send 为 false，发消息前将不会核对会话抬头")

    return errors, warnings


def _validate_roleplay(roleplay: Any, prefix: str = "persona.roleplay") -> tuple[list[str], list[str]]:
    """校验 persona.roleplay（或预设顶层 roleplay）角色扮演配置节。"""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(roleplay, dict):
        return [f"{prefix} 必须为对象"], warnings

    for text_field in ("worldview", "relationship_to_owner", "relationship_to_target"):
        val = roleplay.get(text_field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"{prefix}.{text_field} 必须为非空字符串")

    narration_style = roleplay.get("narration_style")
    if narration_style not in VALID_NARRATION_STYLES:
        errors.append(f"{prefix}.narration_style 无效: {narration_style}，可选: {sorted(VALID_NARRATION_STYLES)}")

    stage_limit = roleplay.get("stage_direction_limit")
    if not _is_int(stage_limit) or not (0 <= stage_limit <= 5):
        errors.append(f"{prefix}.stage_direction_limit 必须为 0..5 的整数")
    elif narration_style == "dialogue_only" and stage_limit > 0:
        warnings.append(f"{prefix}.narration_style 为 dialogue_only，但 stage_direction_limit > 0")

    ooc = roleplay.get("ooc_guard")
    if not isinstance(ooc, dict):
        errors.append(f"{prefix}.ooc_guard 必须为对象")
    else:
        if not isinstance(ooc.get("enabled"), bool):
            errors.append(f"{prefix}.ooc_guard.enabled 必须为布尔值")
        strictness = ooc.get("strictness")
        if strictness not in VALID_OOC_STRICTNESS:
            errors.append(f"{prefix}.ooc_guard.strictness 无效: {strictness}，可选: {sorted(VALID_OOC_STRICTNESS)}")
        if not _is_str_list(ooc.get("forbidden_meta_phrases")):
            errors.append(f"{prefix}.ooc_guard.forbidden_meta_phrases 必须为字符串数组")

    emotion = roleplay.get("emotion_state")
    if not isinstance(emotion, dict):
        errors.append(f"{prefix}.emotion_state 必须为对象")
    else:
        if not isinstance(emotion.get("enabled"), bool):
            errors.append(f"{prefix}.emotion_state.enabled 必须为布尔值")
        initial_mood = emotion.get("initial_mood")
        if not isinstance(initial_mood, str) or not initial_mood.strip():
            errors.append(f"{prefix}.emotion_state.initial_mood 必须为非空字符串")
        mood_axis = emotion.get("mood_axis")
        if not _is_str_list(mood_axis) or not mood_axis:
            errors.append(f"{prefix}.emotion_state.mood_axis 必须为非空字符串数组")
        elif isinstance(initial_mood, str) and initial_mood not in mood_axis:
            warnings.append(f"{prefix}.emotion_state.initial_mood ({initial_mood}) 未出现在 mood_axis 中")

        mem_notes = emotion.get("memory_notes_per_session")
        if not _is_int(mem_notes) or not (0 <= mem_notes <= 30):
            errors.append(f"{prefix}.emotion_state.memory_notes_per_session 必须为 0..30 的整数")

        meter = emotion.get("pressure_meter")
        if not isinstance(meter, dict):
            errors.append(f"{prefix}.emotion_state.pressure_meter 必须为对象")
        else:
            t_hint = meter.get("threshold_to_hint")
            t_shift = meter.get("threshold_to_shift")
            decay = meter.get("decay_on_calm_turn")
            if not _is_int(t_hint) or not (1 <= t_hint <= 20):
                errors.append(f"{prefix}.emotion_state.pressure_meter.threshold_to_hint 必须为 1..20 的整数")
            if not _is_int(t_shift) or not (1 <= t_shift <= 30):
                errors.append(f"{prefix}.emotion_state.pressure_meter.threshold_to_shift 必须为 1..30 的整数")
            if _is_int(t_hint) and _is_int(t_shift) and t_hint > t_shift:
                errors.append(f"{prefix}.emotion_state.pressure_meter 必须满足 threshold_to_hint <= threshold_to_shift")
            if not _is_int(decay) or not (0 <= decay <= 10):
                errors.append(f"{prefix}.emotion_state.pressure_meter.decay_on_calm_turn 必须为 0..10 的整数")

    if not _is_str_list(roleplay.get("plot_hooks")):
        errors.append(f"{prefix}.plot_hooks 必须为字符串数组")

    return errors, warnings


def validate_config(data: dict[str, Any]) -> tuple[list[str], list[str]]:
    """校验主配置文件，返回 (errors, warnings)。"""
    errors: list[str] = []
    warnings: list[str] = []

    for section in REQUIRED_TOP_SECTIONS:
        if section not in data or not isinstance(data[section], dict):
            errors.append(f"缺少必填配置节或类型不是对象: {section}")

    if errors:
        return errors, warnings

    runtime = data["runtime"]
    if runtime.get("mode") not in VALID_MODES:
        errors.append(f"runtime.mode 无效: {runtime.get('mode')}，可选: {sorted(VALID_MODES)}")
    if not isinstance(runtime.get("dry_run"), bool):
        errors.append("runtime.dry_run 必须为布尔值")
    dur = runtime.get("duration_minutes")
    if not _is_int(dur) or not (0 <= dur <= 1440):
        errors.append("runtime.duration_minutes 必须为 0..1440 之间的整数")
    stop_time = runtime.get("stop_at_local_time", "")
    if stop_time and not re.match(r"^([01]\d|2[0-3]):[0-5]\d$", str(stop_time)):
        errors.append(f"runtime.stop_at_local_time 格式应为 HH:MM 或空字符串: {stop_time}")

    tl_errors, tl_warnings = _validate_target_lock(data["target_lock"])
    errors.extend(tl_errors)
    warnings.extend(tl_warnings)

    persona = data["persona"]
    if "roleplay" not in persona:
        errors.append("缺少必填字段: persona.roleplay")
    else:
        rp_errors, rp_warnings = _validate_roleplay(persona.get("roleplay"), "persona.roleplay")
        errors.extend(rp_errors)
        warnings.extend(rp_warnings)

    primary = persona.get("primary") or {}
    if not primary.get("name") or not primary.get("speaking_style"):
        errors.append("persona.primary 必须包含 name 与 speaking_style")
    if primary.get("emoji_policy") not in VALID_EMOJI_POLICIES:
        errors.append(f"persona.primary.emoji_policy 无效: {primary.get('emoji_policy')}")

    secondary = persona.get("secondary") or {}
    if secondary:
        t_mode = secondary.get("trigger_mode")
        if t_mode not in VALID_TRIGGER_MODES:
            errors.append(f"persona.secondary.trigger_mode 无效: {t_mode}")
        if secondary.get("enabled") and t_mode == "off":
            warnings.append("persona.secondary.enabled 为 true，但 trigger_mode 为 off，副人格不会触发")

    monitoring = data["monitoring"]
    if monitoring.get("strategy") not in VALID_STRATEGIES:
        errors.append(f"monitoring.strategy 无效: {monitoring.get('strategy')}")

    polling = monitoring.get("adaptive_polling") or {}
    active = polling.get("active_interval_sec")
    normal = polling.get("normal_interval_sec")
    idle = polling.get("idle_interval_sec")
    if not (_is_number(active) and _is_number(normal) and _is_number(idle)):
        errors.append("monitoring.adaptive_polling 的三个间隔必须为数字")
    elif not (1 <= active <= normal <= idle):
        errors.append("建议满足 1 <= active_interval_sec <= normal_interval_sec <= idle_interval_sec")

    filters = data["filters"]
    if filters.get("mode") not in VALID_FILTER_MODES:
        errors.append(f"filters.mode 无效: {filters.get('mode')}")
    if filters.get("mode") == "whitelist_only" and not filters.get("whitelist_contacts"):
        warnings.append("filters.mode 为 whitelist_only，但 whitelist_contacts 为空，将不会监测任何联系人")

    reply = data["reply"]
    if not _is_int(reply.get("max_chars")) or not (10 <= reply["max_chars"] <= 500):
        errors.append("reply.max_chars 必须为 10..500 的整数")
    if not _is_int(reply.get("max_bubbles_per_reply")) or not (1 <= reply["max_bubbles_per_reply"] <= 3):
        errors.append("reply.max_bubbles_per_reply 必须为 1..3 的整数")

    safety = data["safety"]
    anti_spam = safety.get("anti_spam") or {}
    if anti_spam and anti_spam.get("forbid_flood_mode") is False:
        warnings.append("safety.anti_spam.forbid_flood_mode 被关闭，存在骚扰与风控风险")
    if not safety.get("kill_switch_keywords"):
        warnings.append("safety.kill_switch_keywords 为空，建议保留急停词")

    privacy = data["privacy"]
    if privacy.get("auto_delete_screenshots") is False:
        warnings.append("privacy.auto_delete_screenshots 为 false，长期运行可能堆积截图文件")

    window = data["window"]
    box = window.get("input_box_rel")
    if (
        not isinstance(box, list)
        or len(box) != 2
        or not all(_is_number(x) and 0 <= x <= 1 for x in box)
    ):
        errors.append("window.input_box_rel 必须为两个 0..1 之间的数字")
    if window.get("submit_key") not in VALID_SUBMIT_KEYS:
        errors.append(f"window.submit_key 无效: {window.get('submit_key')}")

    return errors, warnings


def validate_preset(data: dict[str, Any]) -> tuple[list[str], list[str]]:
    """校验人格预设文件。"""
    errors: list[str] = []
    warnings: list[str] = []

    for key in ("preset_id", "display_name", "identity_policy", "roleplay", "primary"):
        if key not in data:
            errors.append(f"预设缺少必填字段: {key}")

    if "roleplay" in data:
        rp_errors, rp_warnings = _validate_roleplay(data.get("roleplay"), "roleplay")
        errors.extend(rp_errors)
        warnings.extend(rp_warnings)

    primary = data.get("primary") or {}
    if primary.get("emoji_policy") not in VALID_EMOJI_POLICIES:
        errors.append(f"预设 primary.emoji_policy 无效: {primary.get('emoji_policy')}")

    secondary = data.get("secondary") or {}
    if secondary and secondary.get("trigger_mode") not in VALID_TRIGGER_MODES:
        errors.append(f"预设 secondary.trigger_mode 无效: {secondary.get('trigger_mode')}")

    return errors, warnings


def audit_repo(root: Path) -> tuple[list[str], list[str]]:
    """检查仓库中是否存在未忽略的本地敏感文件或常见隐私模式。"""
    errors: list[str] = []
    warnings: list[str] = []

    text_exts = {".md", ".json", ".py", ".ps1", ".txt", ".yml", ".yaml"}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in {".git", "__pycache__", ".venv", "venv"} for part in rel.parts):
            continue
        if path.name.endswith(".local.json"):
            warnings.append(f"检测到本地私有配置文件（发布前确认已在 .gitignore 中排除）: {rel}")
        if re.match(r"media_.*\.png$", path.name, re.IGNORECASE):
            errors.append(f"检测到残留临时截图文件: {rel}")
        if path.suffix.lower() in text_exts:
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for label, pattern in PRIVACY_PATTERNS:
                for match in pattern.finditer(content):
                    warnings.append(f"{rel} 发现{label}: {match.group(0)}")

    return errors, warnings


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        loaded = json.load(fh)
    if not isinstance(loaded, dict):
        raise ValueError("JSON 根节点必须是对象")
    return loaded


def _print_report(title: str, errors: list[str], warnings: list[str]) -> None:
    status = "FAIL" if errors else "OK"
    print(f"[{status}] {title}")
    for err in errors:
        print(f"  ERROR: {err}")
    for warn in warnings:
        print(f"  WARN : {warn}")


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 WeChat Persona Guard 配置与预设")
    parser.add_argument("config_file", nargs="?", help="待校验的主配置文件路径")
    parser.add_argument("--presets", help="待校验的人格预设目录路径")
    parser.add_argument("--audit-repo", help="待执行隐私与残留截图自检的仓库根目录")
    args = parser.parse_args()

    if not args.config_file and not args.presets and not args.audit_repo:
        parser.print_help()
        return 2

    has_error = False

    if args.config_file:
        cfg_path = Path(args.config_file)
        try:
            errors, warnings = validate_config(_load_json(cfg_path))
        except Exception as exc:
            errors, warnings = [f"无法读取或解析 JSON: {exc}"], []
        _print_report(f"配置校验: {cfg_path}", errors, warnings)
        has_error = has_error or bool(errors)

    if args.presets:
        preset_dir = Path(args.presets)
        files = sorted(preset_dir.glob("*.json"))
        if not files:
            _print_report(f"预设目录为空: {preset_dir}", ["未找到任何 .json 预设"], [])
            has_error = True
        for file_path in files:
            try:
                errors, warnings = validate_preset(_load_json(file_path))
            except Exception as exc:
                errors, warnings = [f"无法读取或解析 JSON: {exc}"], []
            _print_report(f"预设校验: {file_path}", errors, warnings)
            has_error = has_error or bool(errors)

    if args.audit_repo:
        errors, warnings = audit_repo(Path(args.audit_repo))
        _print_report(f"仓库隐私与残留自检: {args.audit_repo}", errors, warnings)
        has_error = has_error or bool(errors)

    return 1 if has_error else 0


if __name__ == "__main__":
    sys.exit(main())

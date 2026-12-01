#!/usr/bin/env python3
"""Static validator for the standalone XDJ_RX3 Mixxx 2.7 skin.

Verifies:
1. XML well-formedness & recursive <Template src="skin:..."> resolution
2. Zero NauticMixxx C++-patch-only XML tags or dead ControlObject groups
3. All XML widget tags match Mixxx 2.7 LegacySkinParser
4. All <TooltipId> values exist in Mixxx 2.7 tooltips.cpp (when --mixxx-src is given)
5. All <ConfigKey> entries are valid Mixxx 2.7 ControlObjects or declared skin controls
6. All skin:/... assets referenced in XML and QSS exist on disk
7. style.qss has balanced braces and comments
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FORBIDDEN_TAGS = {
    "Rx3Browser",
    "ReferenceSize",
    "ReferenceFill",
    "Rx3DisplayState",
    "Rx3Deck",
    "Rx3DeckSelect",
    "Rx3DeckBadge",
    "Rx3Format",
    "Rx3RangeBadge",
    "Rx3QuantizeValue",
    "Rx3Overview",
    "Rx3Hotcue",
    "Rx3Triangle",
    "Rx3SharedWheelZoom",
    "DisableSeek",
    "ShowPreroll",
    "ShowUntilNextMark",
    "DownbeatColor",
    "BeatTickLength",
    "PlayPosStoppedColor",
    "Rx3BeatLoopPad",
    "Rx3SlipLoopPad",
    "Rx3ReleaseFxPad",
    "Rx3JumpPad",
    "Rx3GridButton",
    "Rx3MemoryButton",
    "Rx3ModeTitle",
    "Rx3Badge",
    "Rx3GateCue",
}

FORBIDDEN_GROUPS = {
    "[RX3Display]",
    "[RX3Controller]",
    "[RX3BeatFx]",
    "[Pioneered]",
    "[RX3SidePanel]",
    "[RX3PadModeDeck1]",
    "[RX3PadModeDeck2]",
}

FORBIDDEN_KEYS = {
    "rx3_time_remaining",
    "rx3_auto_cue",
    "grid_snap_cue",
    "grid_shift",
    "grid_earlier_half",
    "grid_later_half",
    "grid_reset",
}

KNOWN_STANDARD_KEYS = {
    "[App]": {"num_decks", "num_samplers", "audio_latency_usage", "audio_latency_overload"},
    "[AutoDJ]": {
        "enabled",
        "fade_now",
        "skip_next",
        "shuffle_playlist",
        "add_random_track",
    },
    "[Controls]": {"ShowDurationRemaining"},
    "[Recording]": {"toggle_recording", "status"},
    "[Skin]": {
        "show_preview_decks",
        "show_library_coverart",
        "show_maximized_library",
        "librarySidebar_splitsize",
        "coverArt_splitsize",
    },
    "[PreviewDeck1]": {"track_loaded", "eject", "play", "start", "play_indicator", "playposition", "vu_meter", "pregain"},
}

CHANNEL_KEY_PATTERNS = [
    re.compile(r"^(track_loaded|play|play_indicator|play_latched|stop|cue_default|cue_set|cue_gotoandplay|cue_gotoandstop|cue_indicator|eject|repeat|quantize|slip_enabled|keylock|sync_enabled|sync_leader|visual_key|visual_bpm|playposition|rate_temp_down|rate_temp_down_small|rate_temp_up|rate_temp_up_small|rate_set_default|waveform_zoom_up|waveform_zoom_down|loop_enabled|beatloop_size|bpmlock|beats_translate_curpos|beats_translate_match_alignment|beats_translate_earlier|beats_translate_later|beats_translate_half|beats_set_halve|beats_set_double|beats_undo_adjustment)$"),
    re.compile(r"^beatloop_[0-9.]+_(toggle|enabled)$"),
    re.compile(r"^beatlooproll_[0-9.]+_activate$"),
    re.compile(r"^beatjump_[0-9.]+_(backward|forward)$"),
]

EFFECT_UNIT_KEYS = {
    "group_[Channel1]_enable",
    "group_[Channel2]_enable",
    "group_[Master]_enable",
    "group_[Headphone]_enable",
    "mix",
    "super1",
    "mix_mode",
}

EFFECT_SLOT_KEYS = {"enabled", "meta"}


def resolve_text(elem: ET.Element, variables: dict[str, str]) -> str:
    parts: list[str] = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        if child.tag == "Variable":
            name = child.attrib.get("name", "")
            parts.append(variables.get(name, f"<UNRESOLVED:{name}>"))
        else:
            parts.append(resolve_text(child, variables))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts).strip()


def load_mixxx_reference(mixxx_src: Path | None) -> tuple[set[str] | None, set[str] | None]:
    if not mixxx_src:
        return None, None
    parser_cpp = mixxx_src / "src/skin/legacy/legacyskinparser.cpp"
    tooltips_cpp = mixxx_src / "src/skin/legacy/tooltips.cpp"

    widget_tags: set[str] | None = None
    tooltip_ids: set[str] | None = None

    if parser_cpp.exists():
        text = parser_cpp.read_text(encoding="utf-8")
        widget_tags = set(re.findall(r'nodeName\s*==\s*"([A-Za-z0-9_]+)"', text))
    if tooltips_cpp.exists():
        text = tooltips_cpp.read_text(encoding="utf-8")
        tooltip_ids = set(re.findall(r'add\("([A-Za-z0-9_]+)"\)', text))

    return widget_tags, tooltip_ids


def validate_qss(qss_path: Path, skin_dir: Path, errors: list[str]) -> None:
    raw = qss_path.read_text(encoding="utf-8")
    # Strip /* ... */ comments
    if raw.count("/*") != raw.count("*/"):
        errors.append(f"{qss_path.name}: unbalanced /* */ block comments")
    cleaned = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
    depth = 0
    for idx, ch in enumerate(cleaned):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                errors.append(f"{qss_path.name}: stray closing brace near offset {idx}")
                break
    if depth != 0:
        errors.append(f"{qss_path.name}: unbalanced braces (final depth={depth})")

    for match in re.finditer(r"url\(\s*skin:/([^)\s'\"]+)\s*\)", cleaned):
        rel = match.group(1)
        if not (skin_dir / rel).exists():
            errors.append(f"{qss_path.name}: missing asset skin:/{rel}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skin", required=True, help="Path to skin directory (e.g. XDJ_RX3)")
    ap.add_argument("--mixxx-src", default=None, help="Optional path to Mixxx source tree")
    args = ap.parse_args()

    skin_dir = Path(args.skin).resolve()
    mixxx_src = Path(args.mixxx_src).resolve() if args.mixxx_src else None
    skin_xml = skin_dir / "skin.xml"

    errors: list[str] = []
    warnings: list[str] = []

    if not skin_xml.exists():
        print(f"ERROR: {skin_xml} does not exist", file=sys.stderr)
        return 1

    mixxx_widget_tags, mixxx_tooltip_ids = load_mixxx_reference(mixxx_src)

    # 1. Parse all XML files individually for well-formedness & forbidden tags
    xml_files = sorted(skin_dir.glob("*.xml"))
    parsed_docs: dict[str, ET.Element] = {}
    for xf in xml_files:
        try:
            tree = ET.parse(xf)
            root = tree.getroot()
            parsed_docs[xf.name] = root
        except ET.ParseError as exc:
            errors.append(f"{xf.name}: XML parse error: {exc}")
            continue

        for elem in root.iter():
            if elem.tag in FORBIDDEN_TAGS:
                errors.append(f"{xf.name}: forbidden NauticMixxx C++ tag <{elem.tag}>")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    # 2. Collect manifest attributes & stack triggers
    skin_declared_cos: set[tuple[str, str]] = set()
    root = parsed_docs["skin.xml"]
    for attr in root.findall("./manifest/attributes/attribute"):
        ck = attr.attrib.get("config_key", "").strip()
        if "," in ck:
            g, k = ck.split(",", 1)
            skin_declared_cos.add((g.strip(), k.strip()))

    # Recursive walk of skin.xml expanding templates and variables
    visited_templates: set[str] = set()
    found_config_keys: list[tuple[str, str, str]] = []
    found_tooltips: list[tuple[str, str]] = []
    found_assets: list[tuple[str, str]] = []
    found_widget_tags: set[str] = set()

    def walk(elem: ET.Element, filename: str, variables: dict[str, str], depth: int = 0) -> None:
        if depth > 40:
            errors.append(f"{filename}: template recursion depth exceeded")
            return

        # Track WidgetStack currentpage and trigger controls as valid skin-owned COs
        for attr_name in ("currentpage", "trigger"):
            val = elem.attrib.get(attr_name)
            if val and "," in val:
                g, k = val.split(",", 1)
                skin_declared_cos.add((g.strip(), k.strip()))

        if elem.tag == "SetVariable":
            name = elem.attrib.get("name", "")
            variables[name] = resolve_text(elem, variables)
            return

        if elem.tag == "Template" and "src" in elem.attrib:
            src = elem.attrib["src"]
            if not src.startswith("skin:"):
                errors.append(f"{filename}: unexpected non-local template src '{src}'")
                return
            tpl_name = src.split("skin:", 1)[1]
            if tpl_name not in parsed_docs:
                errors.append(f"{filename}: missing template '{tpl_name}'")
                return
            visited_templates.add(tpl_name)
            child_vars = dict(variables)
            for child in elem:
                if child.tag == "SetVariable":
                    cname = child.attrib.get("name", "")
                    child_vars[cname] = resolve_text(child, variables)
            walk(parsed_docs[tpl_name], tpl_name, child_vars, depth + 1)
            return

        if elem.tag == "Children":
            for child in elem:
                if child.tag not in ("Template", "SetVariable", "SingletonDefinition", "SingletonContainer"):
                    found_widget_tags.add(child.tag)
                walk(child, filename, dict(variables), depth + 1)
            return

        if elem.tag == "ConfigKey":
            ck = resolve_text(elem, variables)
            if "<UNRESOLVED:" in ck:
                errors.append(f"{filename}: unresolved variable in ConfigKey '{ck}'")
            elif "," not in ck:
                errors.append(f"{filename}: malformed ConfigKey '{ck}'")
            else:
                g, k = ck.split(",", 1)
                found_config_keys.append((filename, g.strip(), k.strip()))
            return

        if elem.tag == "TooltipId":
            tid = resolve_text(elem, variables)
            found_tooltips.append((filename, tid))
            return

        if elem.tag in ("Style", "PathBack", "PathVu", "Slider", "Handle", "PathStatusLight1", "PathStatusLight2", "PathStatusLight3"):
            src_val = elem.attrib.get("src") or resolve_text(elem, variables)
            if src_val.startswith("skin:/"):
                found_assets.append((filename, src_val[len("skin:/"):]))
            elif src_val.startswith("skin:"):
                found_assets.append((filename, src_val[len("skin:"):]))

        if elem.tag == "LaunchImageStyle" and elem.text:
            for m in re.finditer(r"url\(\s*skin:/([^)\s'\"]+)\s*\)", elem.text):
                found_assets.append((filename, m.group(1)))

        child_vars = dict(variables)
        for child in elem:
            walk(child, filename, child_vars, depth + 1)

    walk(root, "skin.xml", {})

    # 3. Validate widget tags against LegacySkinParser
    if mixxx_widget_tags is not None:
        unknown_widgets = sorted(found_widget_tags - mixxx_widget_tags)
        for w in unknown_widgets:
            errors.append(f"Widget tag <{w}> is not recognized by Mixxx 2.7 LegacySkinParser")

    # 4. Validate TooltipIds against tooltips.cpp
    if mixxx_tooltip_ids is not None:
        for fn, tid in found_tooltips:
            if tid not in mixxx_tooltip_ids:
                errors.append(f"{fn}: unknown Mixxx 2.7 TooltipId '{tid}'")

    # 5. Validate ConfigKeys
    for fn, group, key in found_config_keys:
        if group in FORBIDDEN_GROUPS:
            errors.append(f"{fn}: forbidden NauticMixxx group '{group},{key}'")
            continue
        if key in FORBIDDEN_KEYS:
            errors.append(f"{fn}: forbidden NauticMixxx key '{group},{key}'")
            continue
        if (group, key) in skin_declared_cos:
            continue
        if group in KNOWN_STANDARD_KEYS and key in KNOWN_STANDARD_KEYS[group]:
            continue
        if re.fullmatch(r"\[Channel[1-4]\]", group) or re.fullmatch(r"\[Sampler([1-9]|1[0-6])\]", group):
            if any(pat.fullmatch(key) for pat in CHANNEL_KEY_PATTERNS):
                continue
        if re.fullmatch(r"\[EffectRack1_EffectUnit[1-4]\]", group) and key in EFFECT_UNIT_KEYS:
            continue
        if re.fullmatch(r"\[EffectRack1_EffectUnit[1-4]_Effect[1-3]\]", group) and key in EFFECT_SLOT_KEYS:
            continue
        errors.append(f"{fn}: unverified ConfigKey '{group},{key}'")

    # 6. Validate assets
    for fn, rel in found_assets:
        if not (skin_dir / rel).exists():
            errors.append(f"{fn}: missing referenced asset '{rel}'")

    # 7. Check for unused XML templates
    for xf in xml_files:
        if xf.name != "skin.xml" and xf.name not in visited_templates:
            warnings.append(f"Unused XML file in skin directory: {xf.name}")

    # 8. Validate QSS
    qss_path = skin_dir / "style.qss"
    if not qss_path.exists():
        errors.append("Missing style.qss")
    else:
        validate_qss(qss_path, skin_dir, errors)

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(
        f"Validation PASSED: {len(xml_files)} XML files, "
        f"{len(found_widget_tags)} distinct Mixxx 2.7 widget types, "
        f"{len(found_config_keys)} ConfigKey bindings, "
        f"{len(found_tooltips)} TooltipIds, "
        f"{len(found_assets)} asset references verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

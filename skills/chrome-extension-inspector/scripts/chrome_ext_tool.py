#!/usr/bin/env python3
"""Chrome Extension Inspector & Chrome Beta Tool.

Deterministisches Werkzeug zum Auslesen, Prüfen, Vergleichen, Packen und
Starten von lokalen Chrome-Extensions (D:\\antigravity\\) sowie installierten
Extensions in Google Chrome Beta.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import argparse
import fnmatch
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Standardpfade & Konstanten (Chrome Beta & D:\antigravity\)
# ---------------------------------------------------------------------------

CHROME_BETA_EXE_CANDIDATES = [
    r"C:\Program Files\Google\Chrome Beta\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome Beta\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome Beta\Application\chrome.exe"),
]

DEFAULT_CHROME_BETA_USER_DATA = os.path.expandvars(
    r"%LOCALAPPDATA%\Google\Chrome Beta\User Data"
)
DEFAULT_PROFILE = "Default"

DEFAULT_LOCAL_ROOTS = [
    r"D:\antigravity\chrome-extensions",
    r"D:\antigravity\repos",
]

DEFAULT_IGNORE_DIRS = {
    ".git",
    "node_modules",
    "backups",
    "dist",
    "build",
    "__pycache__",
    ".venv",
    "_ai_handoff",
    ".idea",
    ".vscode",
}

TEXT_EXTENSIONS = {
    ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx",
    ".json", ".jsonc", ".html", ".htm", ".css", ".scss", ".less",
    ".md", ".txt", ".svg", ".xml", ".yaml", ".yml", ".csv",
    ".sh", ".ps1", ".bat", ".cmd", ".py", ".map",
}

JS_CODE_EXTENSIONS = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx"}
NODE_CHECK_EXTENSIONS = {".js", ".mjs", ".cjs"}

LOCATION_MAP = {
    1: "webstore",
    2: "external_pref",
    3: "external_pref",
    4: "unpacked",
    5: "component",
    6: "external_policy",
    8: "external_policy",
    10: "external_component",
}

DISABLE_REASON_MAP = {
    1: "USER_ACTION",
    2: "PERMISSIONS_INCREASE",
    4: "RELOAD",
    8: "UNSUPPORTED_REQUIREMENT",
    16: "SIDELOAD_WIPEOUT",
    32: "NOT_VERIFIED",
    64: "CORRUPTED",
    128: "UPDATE_REQUIRED",
    256: "EXTERNAL_EXTENSION",
    512: "BLOCKLISTED",
    1024: "BLOCKED_BY_POLICY",
    2048: "BLOCKED_BY_POLICY",
    4096: "BLOCKED_MATURE",
    8192: "REMOTELY_DISABLED",
    16384: "DISABLED_BY_CUSTODIAN",
    65536: "RELOAD_REQUIRED",
    131072: "PUBLISHED_IN_STORE_REQUIRED",
}

KNOWN_DEPRECATED_MV3_PERMS = {"webRequestBlocking"}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Google API Key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[0-9A-Za-z]{36}\b")),
    ("OpenAI/API Secret Key", re.compile(r"\bsk-[0-9A-Za-z_-]{20,}\b")),
    (
        "Private Key Header",
        re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"),
    ),
]

CHROME_API_RE = re.compile(r"\bchrome\.([a-zA-Z0-9_]+)(?:\.([a-zA-Z0-9_]+))?")
URL_RE = re.compile(r"""(?:https?|wss?)://[a-zA-Z0-9._~:/?#\[\]@!$&'()*+,;=%-]+""")
MSG_API_RE = re.compile(
    r"\b(?:chrome\.runtime|chrome\.tabs|window|port|worker)\."
    r"(sendMessage|onMessage|connect|onConnect|postMessage|sendNativeMessage)\b"
)
MSG_ACTION_RE = re.compile(
    r"""\b(?:type|action|cmd|command)\s*[:=]{1,3}\s*['"]([a-zA-Z0-9_.:/-]{2,64})['"]"""
)
IMPORT_RE = re.compile(
    r"""^\s*import\s+(?:.+?\s+from\s+)?['"]([^'"]+)['"]""", re.MULTILINE
)
EXPORT_RE = re.compile(
    r"^\s*export\s+(?:default\s+|async\s+)?(?:function|const|let|var|class|\{)",
    re.MULTILINE,
)
HTML_SCRIPT_RE = re.compile(
    r"""<script\b[^>]*?\bsrc\s*=\s*['"]([^'"]+)['"]""", re.IGNORECASE
)
HTML_LINK_RE = re.compile(
    r"""<link\b[^>]*?\bhref\s*=\s*['"]([^'"]+)['"]""", re.IGNORECASE
)
I18N_TOKEN_RE = re.compile(r"__MSG_([A-Za-z0-9_@]+)__")
EXT_ID_RE = re.compile(r"^[a-p]{32}$")


# ---------------------------------------------------------------------------
# Allgemeine Hilfsfunktionen
# ---------------------------------------------------------------------------

def norm_path_key(path: str | Path) -> str:
    return os.path.normcase(os.path.realpath(str(path)))


def safe_read_json(path: str | Path) -> tuple[Any | None, str | None]:
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            return json.load(f), None
    except OSError as exc:
        return None, f"OSError: {exc}"
    except json.JSONDecodeError as exc:
        return None, f"JSONDecodeError: {exc}"


def find_chrome_beta_exe(override: str | None = None) -> str | None:
    if override:
        return override if os.path.isfile(override) else None
    for cand in CHROME_BETA_EXE_CANDIDATES:
        if os.path.isfile(cand):
            return cand
    return None


def get_chrome_beta_version(exe_path: str | None) -> str | None:
    if not exe_path:
        return None
    app_dir = os.path.dirname(exe_path)
    versions: list[str] = []
    try:
        for entry in os.scandir(app_dir):
            if entry.is_dir() and re.match(r"^\d+\.\d+\.\d+\.\d+$", entry.name):
                versions.append(entry.name)
    except OSError:
        return None
    if not versions:
        return None
    versions.sort(key=lambda v: [int(p) for p in v.split(".")], reverse=True)
    return versions[0]


def webkit_time_to_iso(val: Any) -> str | None:
    if val is None or val == "" or val == "0":
        return None
    try:
        micros = int(val)
        if micros <= 0:
            return None
        unix_sec = (micros / 1_000_000.0) - 11644473600.0
        if unix_sec < 0 or unix_sec > 4102444800:  # 1970..2100
            return None
        return datetime.fromtimestamp(unix_sec).strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError, OSError, OverflowError):
        return None


def format_bytes(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.2f} MB"


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def is_test_relpath(rel_posix: str) -> bool:
    low = rel_posix.lower()
    parts = low.split("/")
    if any(p in ("__tests__", "test", "tests") for p in parts[:-1]):
        return True
    name = parts[-1]
    return (
        ".test." in name
        or ".spec." in name
        or name.startswith("test_")
        or name.endswith("_test.js")
        or name.endswith("_test.mjs")
    )


def map_location(loc: Any) -> str:
    if loc is None:
        return "unknown"
    return LOCATION_MAP.get(loc, f"other({loc})")


def decode_disable_reasons(raw: Any) -> list[str]:
    if not raw:
        return []
    codes: list[int] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, int):
                codes.append(item)
    elif isinstance(raw, int):
        if raw in DISABLE_REASON_MAP:
            codes.append(raw)
        else:
            bit = 1
            while bit <= raw:
                if raw & bit:
                    codes.append(bit)
                bit <<= 1
    labels: list[str] = []
    for c in codes:
        labels.append(DISABLE_REASON_MAP.get(c, f"REASON_{c}"))
    return labels


def resolve_i18n(text: Any, ext_dir: str | None, manifest: dict[str, Any]) -> Any:
    if not isinstance(text, str) or "__MSG_" not in text or not ext_dir:
        return text
    locales_dir = os.path.join(ext_dir, "_locales")
    if not os.path.isdir(locales_dir):
        return text

    candidates: list[str] = ["de"]
    default_loc = manifest.get("default_locale")
    if isinstance(default_loc, str) and default_loc:
        candidates.append(default_loc)
    candidates.extend(["en", "en_US"])

    try:
        existing = sorted(
            e.name for e in os.scandir(locales_dir) if e.is_dir()
        )
    except OSError:
        existing = []

    ordered_locales: list[str] = []
    existing_lower = {loc.lower(): loc for loc in existing}
    for cand in candidates:
        match = existing_lower.get(cand.lower())
        if match and match not in ordered_locales:
            ordered_locales.append(match)
    for loc in existing:
        if loc not in ordered_locales:
            ordered_locales.append(loc)

    messages_by_loc: list[dict[str, str]] = []
    for loc in ordered_locales:
        msg_path = os.path.join(locales_dir, loc, "messages.json")
        if os.path.isfile(msg_path):
            data, _ = safe_read_json(msg_path)
            if isinstance(data, dict):
                lowered = {
                    k.lower(): str(v.get("message", ""))
                    for k, v in data.items()
                    if isinstance(v, dict) and "message" in v
                }
                if lowered:
                    messages_by_loc.append(lowered)

    if not messages_by_loc:
        return text

    def _repl(match: re.Match[str]) -> str:
        key = match.group(1).lower()
        for table in messages_by_loc:
            if key in table and table[key]:
                return table[key]
        return match.group(0)

    return I18N_TOKEN_RE.sub(_repl, text)


def list_locales(ext_dir: str | None) -> list[str]:
    if not ext_dir:
        return []
    locales_dir = os.path.join(ext_dir, "_locales")
    if not os.path.isdir(locales_dir):
        return []
    try:
        return sorted(e.name for e in os.scandir(locales_dir) if e.is_dir())
    except OSError:
        return []


# ---------------------------------------------------------------------------
# Chrome-Beta-Profile & installierte Extensions
# ---------------------------------------------------------------------------

def read_chrome_beta_profiles(user_data_dir: str) -> list[dict[str, Any]]:
    if not os.path.isdir(user_data_dir):
        return []

    local_state_path = os.path.join(user_data_dir, "Local State")
    info_cache: dict[str, Any] = {}
    if os.path.isfile(local_state_path):
        ls_data, _ = safe_read_json(local_state_path)
        if isinstance(ls_data, dict):
            info_cache = ls_data.get("profile", {}).get("info_cache", {}) or {}

    profiles: list[dict[str, Any]] = []
    try:
        entries = list(os.scandir(user_data_dir))
    except OSError:
        return []

    for entry in entries:
        if not entry.is_dir():
            continue
        if entry.name == "System Profile":
            continue
        sec_pref = os.path.join(entry.full_path if hasattr(entry, "full_path") else entry.path, "Secure Preferences")
        pref = os.path.join(entry.path, "Preferences")
        sec_pref = os.path.join(entry.path, "Secure Preferences")
        if not (os.path.isfile(sec_pref) or os.path.isfile(pref)):
            continue
        meta = info_cache.get(entry.name) or {}
        profiles.append(
            {
                "directory": entry.name,
                "path": entry.path,
                "display_name": meta.get("name") or entry.name,
                "shortcut_name": meta.get("shortcut_name"),
                "in_local_state": entry.name in info_cache,
                "has_secure_preferences": os.path.isfile(sec_pref),
                "has_preferences": os.path.isfile(pref),
                "extensions_dir_exists": os.path.isdir(
                    os.path.join(entry.path, "Extensions")
                ),
            }
        )

    def _sort_key(p: dict[str, Any]) -> tuple[int, str]:
        d = p["directory"]
        if d == "Default":
            return (0, d)
        return (1, d.lower())

    profiles.sort(key=_sort_key)
    return profiles


def read_chrome_beta_extensions(
    user_data_dir: str,
    profiles: list[str] | None = None,
    include_components: bool = False,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Liest installierte Extensions aus Chrome Beta Profilen."""
    warnings: list[str] = []
    all_profiles = read_chrome_beta_profiles(user_data_dir)
    if not all_profiles:
        if not os.path.isdir(user_data_dir):
            warnings.append(f"Chrome Beta User Data nicht gefunden: {user_data_dir}")
        return [], warnings

    target_dirs = profiles if profiles else [DEFAULT_PROFILE]
    profile_map = {p["directory"]: p for p in all_profiles}

    results: list[dict[str, Any]] = []
    for prof_dir_name in target_dirs:
        if prof_dir_name not in profile_map:
            warnings.append(f"Profil '{prof_dir_name}' nicht in {user_data_dir} gefunden.")
            continue
        prof_path = profile_map[prof_dir_name]["path"]
        prof_meta = profile_map[prof_dir_name]

        sec_path = os.path.join(prof_path, "Secure Preferences")
        pref_path = os.path.join(prof_path, "Preferences")

        sec_data: dict[str, Any] = {}
        pref_data: dict[str, Any] = {}
        if os.path.isfile(sec_path):
            d, err = safe_read_json(sec_path)
            if isinstance(d, dict):
                sec_data = d
            elif err:
                warnings.append(f"{prof_dir_name}/Secure Preferences: {err}")
        if os.path.isfile(pref_path):
            d, err = safe_read_json(pref_path)
            if isinstance(d, dict):
                pref_data = d
            elif err:
                warnings.append(f"{prof_dir_name}/Preferences: {err}")

        pref_ext = pref_data.get("extensions", {}) or {}
        sec_ext = sec_data.get("extensions", {}) or {}

        pinned_ids = set(
            pref_ext.get("pinned_extensions")
            or sec_ext.get("pinned_extensions")
            or []
        )
        last_chrome_ver = pref_ext.get("last_chrome_version")

        merged_settings: dict[str, Any] = {}
        for k, v in (pref_ext.get("settings") or {}).items():
            if isinstance(v, dict):
                merged_settings[k] = v
        for k, v in (sec_ext.get("settings") or {}).items():
            if isinstance(v, dict):
                merged_settings[k] = v

        for ext_id, info in merged_settings.items():
            if not info or (
                info.get("path") is None
                and info.get("location") is None
                and not info.get("manifest")
            ):
                continue

            loc_raw = info.get("location")
            loc_type = map_location(loc_raw)
            if not include_components and loc_type in ("component", "external_component"):
                continue

            raw_path = info.get("path")
            resolved_path: str | None = None
            if isinstance(raw_path, str) and raw_path:
                if os.path.isabs(raw_path):
                    resolved_path = os.path.normpath(raw_path)
                else:
                    resolved_path = os.path.normpath(
                        os.path.join(prof_path, "Extensions", raw_path)
                    )

            disk_manifest: dict[str, Any] | None = None
            disk_manifest_err: str | None = None
            if resolved_path and os.path.isdir(resolved_path):
                m_path = os.path.join(resolved_path, "manifest.json")
                if os.path.isfile(m_path):
                    dm, disk_manifest_err = safe_read_json(m_path)
                    if isinstance(dm, dict):
                        disk_manifest = dm

            pref_manifest = info.get("manifest") if isinstance(info.get("manifest"), dict) else {}
            manifest = disk_manifest if disk_manifest is not None else pref_manifest

            raw_name = manifest.get("name") or ext_id
            resolved_name = resolve_i18n(raw_name, resolved_path, manifest)
            raw_desc = manifest.get("description") or ""
            resolved_desc = resolve_i18n(raw_desc, resolved_path, manifest)

            disable_reasons = decode_disable_reasons(info.get("disable_reasons"))
            state = info.get("state")
            enabled = (state != 0) and (len(disable_reasons) == 0)

            sw_reg = info.get("service_worker_registration_info")
            sw_ver = sw_reg.get("version") if isinstance(sw_reg, dict) else None
            disk_ver = str(manifest.get("version")) if manifest.get("version") is not None else None
            reload_needed = bool(disk_ver and sw_ver and str(disk_ver) != str(sw_ver))

            active_perms = info.get("active_permissions")
            if not isinstance(active_perms, dict):
                active_perms = {}

            path_exists = bool(resolved_path and os.path.isdir(resolved_path))
            norm_real = norm_path_key(resolved_path) if path_exists else None

            results.append(
                {
                    "id": ext_id,
                    "profile": prof_dir_name,
                    "profile_display": prof_meta.get("display_name"),
                    "profile_in_local_state": prof_meta.get("in_local_state"),
                    "last_chrome_version": last_chrome_ver,
                    "name": resolved_name,
                    "raw_name": raw_name,
                    "description": resolved_desc,
                    "version": disk_ver or "",
                    "manifest_version": manifest.get("manifest_version"),
                    "location": loc_type,
                    "location_code": loc_raw,
                    "raw_path": raw_path,
                    "resolved_path": resolved_path,
                    "path_exists": path_exists,
                    "norm_real": norm_real,
                    "enabled": enabled,
                    "state": state,
                    "disable_reasons": disable_reasons,
                    "pinned": ext_id in pinned_ids,
                    "incognito": bool(info.get("incognito", False)),
                    "file_access": bool(info.get("newAllowFileAccess", False)),
                    "from_webstore": bool(info.get("from_webstore", False)),
                    "has_started_service_worker": info.get("has_started_service_worker"),
                    "sw_registered_version": sw_ver,
                    "sw_events": info.get("serviceworkerevents") or [],
                    "reload_needed": reload_needed,
                    "store_extension_errors": info.get("store_extension_errors", 0),
                    "first_install_time": webkit_time_to_iso(info.get("first_install_time")),
                    "last_update_time": webkit_time_to_iso(info.get("last_update_time")),
                    "active_permissions": {
                        "api": active_perms.get("api") or [],
                        "explicit_host": active_perms.get("explicit_host") or [],
                        "scriptable_host": active_perms.get("scriptable_host") or [],
                    },
                    "disk_manifest_error": disk_manifest_err,
                }
            )

    results.sort(key=lambda e: (e["profile"] != "Default", e["location"] != "unpacked", str(e["name"]).lower()))
    return results, warnings


# ---------------------------------------------------------------------------
# Lokale Extension-Discovery & Deduplizierung
# ---------------------------------------------------------------------------

def _scan_manifest_dirs(
    root: str,
    max_depth: int,
    follow_direct_links: bool = False,
) -> list[str]:
    found: list[str] = []
    if not os.path.isdir(root):
        return found

    visited_real: set[str] = set()

    def _walk(current: str, depth: int, allow_link_follow: bool) -> None:
        real_key = norm_path_key(current)
        if real_key in visited_real:
            return
        visited_real.add(real_key)

        manifest_candidate = os.path.join(current, "manifest.json")
        if os.path.isfile(manifest_candidate):
            found.append(os.path.normpath(current))

        if depth >= max_depth:
            return

        try:
            entries = sorted(os.scandir(current), key=lambda e: e.name.lower())
        except OSError:
            return

        for entry in entries:
            if not entry.is_dir(follow_symlinks=allow_link_follow):
                continue
            if entry.name in DEFAULT_IGNORE_DIRS or entry.name.startswith("."):
                continue
            _walk(entry.path, depth + 1, False)

    if follow_direct_links:
        try:
            top_entries = sorted(os.scandir(root), key=lambda e: e.name.lower())
        except OSError:
            top_entries = []
        for entry in top_entries:
            if entry.name in DEFAULT_IGNORE_DIRS or entry.name.startswith("."):
                continue
            if entry.is_dir(follow_symlinks=True):
                _walk(entry.path, 1, False)
    else:
        _walk(root, 0, False)

    return found


def discover_local_extensions(
    roots: list[str] | None = None,
    browser_exts: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    scan_roots = roots if roots is not None else DEFAULT_LOCAL_ROOTS
    raw_dirs: list[str] = []
    for root in scan_roots:
        if not os.path.isdir(root):
            continue
        is_ext_root = os.path.basename(os.path.normpath(root)).lower() == "chrome-extensions"
        raw_dirs.extend(
            _scan_manifest_dirs(
                root,
                max_depth=3 if is_ext_root else 4,
                follow_direct_links=is_ext_root,
            )
        )

    grouped: dict[str, dict[str, Any]] = {}
    for d in raw_dirs:
        norm_d = os.path.normpath(d)
        real_d = os.path.normpath(os.path.realpath(norm_d))
        key = os.path.normcase(real_d)

        if key not in grouped:
            manifest, m_err = safe_read_json(os.path.join(real_d, "manifest.json"))
            m_dict = manifest if isinstance(manifest, dict) else {}
            raw_name = m_dict.get("name") or os.path.basename(real_d)
            resolved_name = resolve_i18n(raw_name, real_d, m_dict)
            grouped[key] = {
                "canonical_path": real_d,
                "norm_real": key,
                "dir_name": os.path.basename(real_d),
                "aliases": [],
                "name": resolved_name,
                "version": str(m_dict.get("version", "")),
                "manifest_version": m_dict.get("manifest_version"),
                "description": resolve_i18n(m_dict.get("description") or "", real_d, m_dict),
                "manifest_error": m_err,
                "browser_matches": [],
            }

        entry = grouped[key]
        if os.path.normcase(norm_d) != os.path.normcase(real_d):
            if norm_d not in entry["aliases"]:
                entry["aliases"].append(norm_d)

    if browser_exts:
        by_real: dict[str, list[dict[str, Any]]] = {}
        for be in browser_exts:
            if be.get("norm_real"):
                by_real.setdefault(be["norm_real"], []).append(be)

        for key, local_entry in grouped.items():
            matches = by_real.get(key, [])
            for m in matches:
                local_entry["browser_matches"].append(
                    {
                        "id": m["id"],
                        "profile": m["profile"],
                        "profile_display": m["profile_display"],
                        "enabled": m["enabled"],
                        "pinned": m["pinned"],
                        "reload_needed": m["reload_needed"],
                        "sw_registered_version": m["sw_registered_version"],
                        "raw_path": m["raw_path"],
                    }
                )
                m["local_canonical_path"] = local_entry["canonical_path"]
                m["local_aliases"] = local_entry["aliases"]

    result = list(grouped.values())
    result.sort(key=lambda x: str(x["dir_name"]).lower())
    return result


# ---------------------------------------------------------------------------
# Ziel-Auflösung
# ---------------------------------------------------------------------------

def resolve_target(
    target: str,
    user_data_dir: str,
    profiles: list[str] | None,
    all_profiles: bool,
    include_components: bool = True,
) -> tuple[dict[str, Any] | None, str | None]:
    """Löst einen Pfad, eine Chrome-Beta-ID oder einen Namen in ein Zielobjekt auf."""
    expanded = os.path.expandvars(target.strip().strip('"').strip("'"))

    avail_profiles = [p["directory"] for p in read_chrome_beta_profiles(user_data_dir)]
    query_profiles = avail_profiles if all_profiles else (profiles or [DEFAULT_PROFILE])
    browser_exts, _ = read_chrome_beta_extensions(
        user_data_dir, profiles=query_profiles, include_components=include_components
    )
    local_exts = discover_local_extensions(browser_exts=browser_exts)

    # 1. Direkter Dateisystempfad
    if os.path.exists(expanded):
        p = os.path.abspath(expanded)
        if os.path.isfile(p) and os.path.basename(p).lower() == "manifest.json":
            p = os.path.dirname(p)
        if os.path.isdir(p):
            real_p = os.path.normpath(os.path.realpath(p))
            key = os.path.normcase(real_p)
            matched_local = next((x for x in local_exts if x["norm_real"] == key), None)
            matched_browser = [b for b in browser_exts if b.get("norm_real") == key]
            aliases = list(matched_local["aliases"]) if matched_local else []
            if os.path.normcase(os.path.normpath(p)) != key and p not in aliases:
                aliases.append(os.path.normpath(p))
            return (
                {
                    "path": real_p,
                    "input_path": os.path.normpath(p),
                    "aliases": aliases,
                    "local": matched_local,
                    "browser_matches": matched_browser,
                },
                None,
            )

    # 2. Exakte Chrome-Beta-Extension-ID
    if EXT_ID_RE.match(expanded.lower()):
        eid = expanded.lower()
        matches = [b for b in browser_exts if b["id"] == eid]
        if not matches and not all_profiles and avail_profiles:
            all_b, _ = read_chrome_beta_extensions(
                user_data_dir, profiles=avail_profiles, include_components=include_components
            )
            matches = [b for b in all_b if b["id"] == eid]
        if not matches:
            return None, f"Extension-ID '{eid}' wurde in Chrome Beta nicht gefunden."
        chosen = matches[0]
        if not chosen.get("path_exists"):
            return (
                None,
                f"Extension '{eid}' ({chosen['name']}) hat keinen gültigen Ordner auf der Festplatte: {chosen.get('resolved_path')}",
            )
        real_p = os.path.normpath(os.path.realpath(chosen["resolved_path"]))
        key = os.path.normcase(real_p)
        matched_local = next((x for x in local_exts if x["norm_real"] == key), None)
        return (
            {
                "path": real_p,
                "input_path": chosen["resolved_path"],
                "aliases": matched_local["aliases"] if matched_local else [],
                "local": matched_local,
                "browser_matches": matches,
            },
            None,
        )

    # 3. Case-insensitiver Teilstring (zuerst lokal, dann Chrome Beta)
    needle = expanded.lower()
    local_hits: list[dict[str, Any]] = []
    for le in local_exts:
        haystack = " | ".join(
            [
                le["dir_name"],
                str(le["name"]),
                *(os.path.basename(a) for a in le["aliases"]),
                *(bm["id"] for bm in le["browser_matches"]),
            ]
        ).lower()
        if needle in haystack:
            local_hits.append(le)

    if len(local_hits) == 1:
        le = local_hits[0]
        matched_browser = [b for b in browser_exts if b.get("norm_real") == le["norm_real"]]
        return (
            {
                "path": le["canonical_path"],
                "input_path": le["canonical_path"],
                "aliases": le["aliases"],
                "local": le,
                "browser_matches": matched_browser,
            },
            None,
        )
    if len(local_hits) > 1:
        cands = ", ".join(f"{h['dir_name']} ({h['canonical_path']})" for h in local_hits)
        return None, f"Mehrdeutiges Ziel '{target}'. Lokale Treffer: {cands}"

    # Fallback: Suche in Chrome Beta Extensions
    browser_hits: list[dict[str, Any]] = []
    for be in browser_exts:
        if not be.get("path_exists"):
            continue
        haystack = f"{be['id']} | {be['name']} | {be.get('raw_name', '')}".lower()
        if needle in haystack:
            browser_hits.append(be)

    if not browser_hits and not all_profiles and avail_profiles:
        all_b, _ = read_chrome_beta_extensions(
            user_data_dir, profiles=avail_profiles, include_components=False
        )
        for be in all_b:
            if not be.get("path_exists"):
                continue
            haystack = f"{be['id']} | {be['name']} | {be.get('raw_name', '')}".lower()
            if needle in haystack:
                browser_hits.append(be)

    # Dedupliziere über gleichen norm_real
    unique_paths: dict[str, list[dict[str, Any]]] = {}
    for bh in browser_hits:
        k = bh.get("norm_real") or bh["id"]
        unique_paths.setdefault(k, []).append(bh)

    if len(unique_paths) == 1:
        group = next(iter(unique_paths.values()))
        chosen = group[0]
        real_p = os.path.normpath(os.path.realpath(chosen["resolved_path"]))
        return (
            {
                "path": real_p,
                "input_path": chosen["resolved_path"],
                "aliases": [],
                "local": None,
                "browser_matches": group,
            },
            None,
        )
    if len(unique_paths) > 1:
        cands = ", ".join(
            f"{grp[0]['name']} [{grp[0]['id']} / {grp[0]['profile']}]"
            for grp in unique_paths.values()
        )
        return None, f"Mehrdeutiges Ziel '{target}'. Chrome-Beta-Treffer: {cands}"

    return (
        None,
        f"Ziel '{target}' nicht gefunden. Nutze 'list', um alle lokalen und Chrome-Beta-Extensions anzuzeigen.",
    )


# ---------------------------------------------------------------------------
# Dateibaum & Inventar
# ---------------------------------------------------------------------------

def _should_ignore_name(
    name: str,
    rel_posix: str,
    include_hidden: bool,
    extra_excludes: list[str],
) -> bool:
    if not include_hidden and name.startswith("."):
        return True
    if name in DEFAULT_IGNORE_DIRS:
        return True
    for pat in extra_excludes:
        if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(rel_posix, pat):
            return True
    return False


def build_tree_data(
    root_dir: str,
    max_depth: int | None = None,
    include_hashes: bool = False,
    include_hidden: bool = False,
    extra_excludes: list[str] | None = None,
) -> dict[str, Any]:
    excludes = extra_excludes or []
    files: list[dict[str, Any]] = []
    ext_stats: dict[str, dict[str, int]] = {}
    total_bytes = 0
    total_lines = 0
    total_chars = 0

    def _build_node(abs_dir: str, rel_dir: str, depth: int) -> dict[str, Any]:
        nonlocal total_bytes, total_lines, total_chars
        node: dict[str, Any] = {
            "name": os.path.basename(abs_dir) or abs_dir,
            "rel_path": rel_dir or ".",
            "type": "dir",
            "children": [],
            "truncated": False,
        }
        if max_depth is not None and depth >= max_depth:
            node["truncated"] = True
            return node

        try:
            entries = list(os.scandir(abs_dir))
        except OSError:
            return node

        dirs = []
        f_entries = []
        for e in entries:
            rel_child = f"{rel_dir}/{e.name}" if rel_dir else e.name
            if _should_ignore_name(e.name, rel_child, include_hidden, excludes):
                continue
            if e.is_dir(follow_symlinks=False):
                dirs.append((e, rel_child))
            elif e.is_file(follow_symlinks=False):
                f_entries.append((e, rel_child))

        dirs.sort(key=lambda item: item[0].name.lower())
        f_entries.sort(key=lambda item: item[0].name.lower())

        for d_entry, rel_child in dirs:
            node["children"].append(_build_node(d_entry.path, rel_child, depth + 1))

        for f_entry, rel_child in f_entries:
            try:
                size = f_entry.stat(follow_symlinks=False).st_size
            except OSError:
                size = 0
            ext = os.path.splitext(f_entry.name)[1].lower() or "<none>"
            is_text = ext in TEXT_EXTENSIONS
            lines_count: int | None = None
            chars_count = 0
            if is_text and size <= 2 * 1024 * 1024:
                try:
                    with open(f_entry.path, "r", encoding="utf-8", errors="replace") as tf:
                        content = tf.read()
                    chars_count = len(content)
                    lines_count = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
                except OSError:
                    lines_count = None

            file_hash = sha256_file(f_entry.path) if include_hashes else None
            is_test = is_test_relpath(rel_child)

            total_bytes += size
            if lines_count is not None:
                total_lines += lines_count
            total_chars += chars_count

            st = ext_stats.setdefault(ext, {"count": 0, "bytes": 0, "lines": 0})
            st["count"] += 1
            st["bytes"] += size
            st["lines"] += lines_count or 0

            rec = {
                "name": f_entry.name,
                "rel_path": rel_child,
                "abs_path": f_entry.path,
                "type": "file",
                "ext": ext,
                "size": size,
                "lines": lines_count,
                "is_text": is_text,
                "is_test": is_test,
                "sha256": file_hash,
            }
            files.append(rec)
            node["children"].append(rec)

        return node

    tree_root = _build_node(root_dir, "", 0)
    return {
        "root": root_dir,
        "tree": tree_root,
        "files": files,
        "summary": {
            "file_count": len(files),
            "total_bytes": total_bytes,
            "total_lines": total_lines,
            "estimated_tokens": total_chars // 4,
            "by_extension": dict(
                sorted(ext_stats.items(), key=lambda kv: (-kv[1]["bytes"], kv[0]))
            ),
        },
    }


def render_tree_lines(node: dict[str, Any], include_hashes: bool = False) -> list[str]:
    lines: list[str] = [f"{os.path.basename(node['name'])}/"]

    def _walk(children: list[dict[str, Any]], prefix: str) -> None:
        for idx, child in enumerate(children):
            is_last = idx == len(children) - 1
            connector = "└── " if is_last else "├── "
            next_prefix = prefix + ("    " if is_last else "│   ")
            if child["type"] == "dir":
                suffix = " (max-depth)" if child.get("truncated") else ""
                lines.append(f"{prefix}{connector}{child['name']}/{suffix}")
                if not child.get("truncated"):
                    _walk(child.get("children", []), next_prefix)
            else:
                meta_parts = [format_bytes(child["size"])]
                if child.get("lines") is not None:
                    meta_parts.append(f"{child['lines']} Z.")
                if child.get("is_test"):
                    meta_parts.append("test")
                if include_hashes and child.get("sha256"):
                    meta_parts.append(f"sha256:{child['sha256'][:10]}")
                lines.append(
                    f"{prefix}{connector}{child['name']} ({', '.join(meta_parts)})"
                )

    _walk(node.get("children", []), "")
    return lines


# ---------------------------------------------------------------------------
# Manifest-, Referenz-, Code- & Audit-Analyse
# ---------------------------------------------------------------------------

def _normalize_ref_path(raw: str) -> str | None:
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    if not s:
        return None
    low = s.lower()
    if low.startswith(("http://", "https://", "chrome://", "chrome-extension://", "data:", "blob:", "//", "#")):
        return None
    s = s.split("#", 1)[0].split("?", 1)[0].lstrip("/")
    if not s:
        return None
    return s.replace("\\", "/")


def _collect_manifest_file_refs(manifest: dict[str, Any]) -> list[tuple[str, str]]:
    refs: list[tuple[str, str]] = []

    def _add(source: str, val: Any) -> None:
        if isinstance(val, str):
            norm = _normalize_ref_path(val)
            if norm:
                refs.append((source, norm))
        elif isinstance(val, list):
            for item in val:
                _add(source, item)
        elif isinstance(val, dict):
            for k, v in val.items():
                _add(f"{source}.{k}", v)

    bg = manifest.get("background")
    if isinstance(bg, dict):
        if "service_worker" in bg:
            _add("background.service_worker", bg.get("service_worker"))
        if "scripts" in bg:
            _add("background.scripts", bg.get("scripts"))
        if "page" in bg:
            _add("background.page", bg.get("page"))

    for idx, cs in enumerate(manifest.get("content_scripts") or []):
        if isinstance(cs, dict):
            _add(f"content_scripts[{idx}].js", cs.get("js"))
            _add(f"content_scripts[{idx}].css", cs.get("css"))

    for key in ("action", "browser_action", "page_action"):
        act = manifest.get(key)
        if isinstance(act, dict):
            _add(f"{key}.default_popup", act.get("default_popup"))
            _add(f"{key}.default_icon", act.get("default_icon"))

    _add("icons", manifest.get("icons"))

    sp = manifest.get("side_panel")
    if isinstance(sp, dict):
        _add("side_panel.default_path", sp.get("default_path"))

    _add("options_page", manifest.get("options_page"))
    opt_ui = manifest.get("options_ui")
    if isinstance(opt_ui, dict):
        _add("options_ui.page", opt_ui.get("page"))

    overrides = manifest.get("chrome_url_overrides")
    if isinstance(overrides, dict):
        _add("chrome_url_overrides", overrides)

    dnr = manifest.get("declarative_net_request")
    if isinstance(dnr, dict):
        for idx, rr in enumerate(dnr.get("rule_resources") or []):
            if isinstance(rr, dict):
                _add(f"declarative_net_request.rule_resources[{idx}].path", rr.get("path"))

    for idx, war in enumerate(manifest.get("web_accessible_resources") or []):
        if isinstance(war, dict):
            for r in war.get("resources") or []:
                if isinstance(r, str) and "*" not in r and "?" not in r:
                    _add(f"web_accessible_resources[{idx}].resources", r)
        elif isinstance(war, str) and "*" not in war and "?" not in war:
            _add(f"web_accessible_resources[{idx}]", war)

    return refs


def _check_js_syntax(
    file_path: str,
    rel_path: str,
    node_exe: str | None,
) -> dict[str, Any]:
    if not node_exe:
        return {"file": rel_path, "status": "skipped", "mode": "none", "message": "node nicht im PATH"}
    try:
        res = subprocess.run(
            [node_exe, "--check", file_path],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"file": rel_path, "status": "error", "mode": "commonjs/default", "message": str(exc)}

    if res.returncode == 0:
        return {"file": rel_path, "status": "ok", "mode": "default", "message": ""}

    err_text = (res.stderr or res.stdout or "").strip()
    is_esm_hint = (
        "Cannot use import statement outside a module" in err_text
        or "Unexpected token 'export'" in err_text
    )
    if is_esm_hint and rel_path.lower().endswith(".js"):
        try:
            with open(file_path, "rb") as f:
                src_bytes = f.read()
            res_esm = subprocess.run(
                [node_exe, "--input-type=module", "--check"],
                input=src_bytes,
                capture_output=True,
                timeout=15,
            )
            if res_esm.returncode == 0:
                return {"file": rel_path, "status": "ok", "mode": "esm-fallback", "message": ""}
            esm_err = res_esm.stderr.decode("utf-8", errors="replace").strip()
            return {"file": rel_path, "status": "error", "mode": "esm-fallback", "message": esm_err or err_text}
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {"file": rel_path, "status": "error", "mode": "esm-fallback", "message": str(exc)}

    first_lines = "\n".join(err_text.splitlines()[:4])
    return {"file": rel_path, "status": "error", "mode": "default", "message": first_lines}


def analyze_extension(
    target_info: dict[str, Any],
    max_depth: int | None = None,
    include_hashes: bool = False,
    syntax_check: bool = True,
) -> dict[str, Any]:
    root_dir = target_info["path"]
    tree_data = build_tree_data(
        root_dir,
        max_depth=max_depth,
        include_hashes=include_hashes,
        include_hidden=False,
    )
    # Für die Code-/Audit-Analyse stets vollständige Dateiliste ohne max_depth-Kappung nutzen
    full_tree = (
        tree_data
        if max_depth is None
        else build_tree_data(root_dir, max_depth=None, include_hashes=False, include_hidden=False)
    )
    all_files = full_tree["files"]
    rel_file_set = {f["rel_path"].lower(): f["rel_path"] for f in all_files}

    manifest_path = os.path.join(root_dir, "manifest.json")
    manifest: dict[str, Any] = {}
    manifest_err: str | None = None
    if os.path.isfile(manifest_path):
        m_data, manifest_err = safe_read_json(manifest_path)
        if isinstance(m_data, dict):
            manifest = m_data
        elif manifest_err is None:
            manifest_err = "manifest.json enthält kein JSON-Objekt."
    else:
        manifest_err = "manifest.json fehlt im Zielverzeichnis."

    resolved_name = resolve_i18n(manifest.get("name") or os.path.basename(root_dir), root_dir, manifest)
    resolved_desc = resolve_i18n(manifest.get("description") or "", root_dir, manifest)

    # 1. Datei-Referenzen (Manifest + HTML)
    manifest_refs = _collect_manifest_file_refs(manifest) if manifest else []
    html_refs: list[tuple[str, str]] = []

    for f in all_files:
        if f["ext"] in (".html", ".htm"):
            try:
                with open(f["abs_path"], "r", encoding="utf-8", errors="replace") as hf:
                    html_txt = hf.read()
            except OSError:
                continue
            html_dir = posix_dirname(f["rel_path"])
            for raw_ref in HTML_SCRIPT_RE.findall(html_txt) + HTML_LINK_RE.findall(html_txt):
                norm = _normalize_ref_path(raw_ref)
                if not norm:
                    continue
                if raw_ref.strip().startswith("/"):
                    resolved_rel = norm
                elif html_dir:
                    resolved_rel = posixpath.normpath(f"{html_dir}/{norm}").lstrip("./")
                else:
                    resolved_rel = norm
                html_refs.append((f["rel_path"], resolved_rel))

    all_refs = manifest_refs + html_refs
    missing_refs: list[dict[str, str]] = []
    referenced_rel_lower: set[str] = {"manifest.json"}
    for src, ref_rel in all_refs:
        referenced_rel_lower.add(ref_rel.lower())
        abs_ref = os.path.join(root_dir, ref_rel.replace("/", os.sep))
        if not os.path.exists(abs_ref):
            missing_refs.append({"source": src, "path": ref_rel})

    # 2. Statischer Code-Scan über JS/TS-Dateien
    chrome_apis: dict[str, dict[str, Any]] = {}
    messaging_by_file: list[dict[str, Any]] = []
    modules_by_file: list[dict[str, Any]] = []
    external_urls: set[str] = set()
    secret_hits: list[dict[str, Any]] = []
    syntax_results: list[dict[str, Any]] = []

    node_exe = shutil.which("node") if syntax_check else None

    for f in all_files:
        if f["ext"] not in JS_CODE_EXTENSIONS:
            continue
        rel = f["rel_path"]
        is_test = f["is_test"]

        try:
            with open(f["abs_path"], "r", encoding="utf-8", errors="replace") as cf:
                code = cf.read()
        except OSError:
            continue

        # Imports / Exports erfassen (auch für Referenz-Abgleich)
        imports = IMPORT_RE.findall(code)
        has_export = bool(EXPORT_RE.search(code))
        code_dir = posix_dirname(rel)
        for imp in imports:
            if imp.startswith("."):
                joined = posixpath.normpath(f"{code_dir}/{imp}" if code_dir else imp)
                referenced_rel_lower.add(joined.lower())
        if (imports or has_export) and not is_test:
            modules_by_file.append(
                {"file": rel, "imports": imports, "has_exports": has_export}
            )

        # Secret-Pattern-Check (alle Dateien prüfen, aber niemals Secret-Wert speichern!)
        for idx, line in enumerate(code.splitlines(), start=1):
            for pat_name, pat in SECRET_PATTERNS:
                if pat.search(line):
                    secret_hits.append(
                        {"file": rel, "line": idx, "pattern": pat_name}
                    )

        # Syntax-Check
        if syntax_check and f["ext"] in NODE_CHECK_EXTENSIONS:
            syntax_results.append(_check_js_syntax(f["abs_path"], rel, node_exe))

        if is_test:
            continue

        # chrome.* APIs
        for ns, method in CHROME_API_RE.findall(code):
            ns_entry = chrome_apis.setdefault(ns, {"methods": set(), "files": set()})
            if method:
                ns_entry["methods"].add(method)
            ns_entry["files"].add(rel)

        # Message Passing
        msg_calls = sorted(set(MSG_API_RE.findall(code)))
        if msg_calls:
            actions = sorted(set(MSG_ACTION_RE.findall(code)))
            messaging_by_file.append(
                {
                    "file": rel,
                    "apis": msg_calls,
                    "actions": actions[:25],
                }
            )

        # Externe URLs
        for u in URL_RE.findall(code):
            external_urls.add(u.rstrip(").,;'\"`"))

    # Auch JSON/HTML auf Secrets scannen
    for f in all_files:
        if f["ext"] in (".json", ".html", ".htm") and f["size"] <= 1024 * 1024:
            try:
                with open(f["abs_path"], "r", encoding="utf-8", errors="replace") as tf:
                    txt = tf.read()
                for idx, line in enumerate(txt.splitlines(), start=1):
                    for pat_name, pat in SECRET_PATTERNS:
                        if pat.search(line):
                            secret_hits.append(
                                {"file": f["rel_path"], "line": idx, "pattern": pat_name}
                            )
            except OSError:
                pass

    # Unreferenzierte Code/HTML/CSS-Dateien
    unreferenced_files: list[str] = []
    for f in all_files:
        if f["is_test"]:
            continue
        if f["ext"] in (".js", ".mjs", ".cjs", ".html", ".htm", ".css"):
            if f["rel_path"].lower() not in referenced_rel_lower:
                unreferenced_files.append(f["rel_path"])

    # Findings / Audit
    findings: list[dict[str, str]] = []
    if manifest_err:
        findings.append({"severity": "ERROR", "code": "MANIFEST_INVALID", "message": manifest_err})
    else:
        mv = manifest.get("manifest_version")
        if mv not in (2, 3):
            findings.append(
                {
                    "severity": "ERROR",
                    "code": "MANIFEST_VERSION",
                    "message": f"Ungültige oder fehlende manifest_version: {mv!r}",
                }
            )
        if not manifest.get("name"):
            findings.append({"severity": "ERROR", "code": "MANIFEST_NAME", "message": "Feld 'name' fehlt im Manifest."})
        if not manifest.get("version"):
            findings.append({"severity": "ERROR", "code": "MANIFEST_VERSION_NUM", "message": "Feld 'version' fehlt im Manifest."})

        if mv == 3:
            bg = manifest.get("background")
            if isinstance(bg, dict) and "scripts" in bg and "service_worker" not in bg:
                findings.append(
                    {
                        "severity": "WARN",
                        "code": "MV3_BG_SCRIPTS",
                        "message": "MV3 nutzt in Chrome typischerweise 'background.service_worker' statt 'background.scripts'.",
                    }
                )
            if "browser_action" in manifest or "page_action" in manifest:
                findings.append(
                    {
                        "severity": "ERROR",
                        "code": "MV3_LEGACY_ACTION",
                        "message": "'browser_action'/'page_action' ist in Manifest V3 ungültig (nutze 'action').",
                    }
                )
            for perm in manifest.get("permissions") or []:
                if perm in KNOWN_DEPRECATED_MV3_PERMS:
                    findings.append(
                        {
                            "severity": "WARN",
                            "code": "MV3_DEPRECATED_PERM",
                            "message": f"Permission '{perm}' ist in MV3 eingeschränkt/veraltet.",
                        }
                    )

        host_perms = list(manifest.get("host_permissions") or [])
        if mv == 2:
            host_perms.extend(
                p for p in (manifest.get("permissions") or []) if isinstance(p, str) and ("://" in p or p == "<all_urls>")
            )
        if "<all_urls>" in host_perms or "*://*/*" in host_perms:
            findings.append(
                {
                    "severity": "WARN",
                    "code": "BROAD_HOST_PERM",
                    "message": "Sehr breite Host-Berechtigung (<all_urls> / *://*/*) konfiguriert.",
                }
            )

        csp = json.dumps(manifest.get("content_security_policy") or "")
        if "unsafe-eval" in csp or "unsafe-inline" in csp:
            findings.append(
                {
                    "severity": "WARN",
                    "code": "CSP_UNSAFE",
                    "message": "Content Security Policy enthält 'unsafe-eval' oder 'unsafe-inline'.",
                }
            )

    for mr in missing_refs:
        findings.append(
            {
                "severity": "ERROR",
                "code": "MISSING_FILE_REF",
                "message": f"Fehlende Datei '{mr['path']}' (referenziert in {mr['source']}).",
            }
        )

    for sr in syntax_results:
        if sr["status"] == "error":
            findings.append(
                {
                    "severity": "ERROR",
                    "code": "JS_SYNTAX_ERROR",
                    "message": f"Syntaxfehler in {sr['file']}: {sr['message']}",
                }
            )

    for sh in secret_hits:
        findings.append(
            {
                "severity": "WARN",
                "code": "POTENTIAL_SECRET",
                "message": f"Mögliches Secret ({sh['pattern']}) in {sh['file']} Zeile {sh['line']}.",
            }
        )

    for bm in target_info.get("browser_matches") or []:
        if bm.get("reload_needed"):
            findings.append(
                {
                    "severity": "WARN",
                    "code": "CHROME_BETA_RELOAD_NEEDED",
                    "message": (
                        f"Chrome Beta ({bm['profile']}) hat Version {bm.get('sw_registered_version')} registriert, "
                        f"auf Festplatte liegt aber {manifest.get('version')} -> Reload in chrome://extensions empfohlen."
                    ),
                }
            )

    if unreferenced_files:
        findings.append(
            {
                "severity": "INFO",
                "code": "UNREFERENCED_FILES",
                "message": f"{len(unreferenced_files)} Datei(en) nicht direkt im Manifest/HTML/Import referenziert (z. B. dynamisch via scripting/fetch geladen): {', '.join(unreferenced_files[:8])}"
                + (" …" if len(unreferenced_files) > 8 else ""),
            }
        )

    chrome_apis_clean = {
        ns: {
            "methods": sorted(v["methods"]),
            "files": sorted(v["files"]),
        }
        for ns, v in sorted(chrome_apis.items())
    }

    sorted_urls = sorted(external_urls)
    return {
        "target": {
            "canonical_path": root_dir,
            "aliases": target_info.get("aliases") or [],
            "browser_matches": target_info.get("browser_matches") or [],
        },
        "manifest": {
            "valid": manifest_err is None,
            "error": manifest_err,
            "name": resolved_name,
            "raw_name": manifest.get("name"),
            "version": manifest.get("version"),
            "manifest_version": manifest.get("manifest_version"),
            "description": resolved_desc,
            "permissions": manifest.get("permissions") or [],
            "optional_permissions": manifest.get("optional_permissions") or [],
            "host_permissions": manifest.get("host_permissions") or [],
            "background": manifest.get("background"),
            "content_scripts": manifest.get("content_scripts") or [],
            "action": manifest.get("action") or manifest.get("browser_action") or manifest.get("page_action"),
            "side_panel": manifest.get("side_panel"),
            "options_page": manifest.get("options_page") or manifest.get("options_ui"),
            "web_accessible_resources": manifest.get("web_accessible_resources") or [],
            "declarative_net_request": manifest.get("declarative_net_request"),
            "commands": manifest.get("commands"),
            "content_security_policy": manifest.get("content_security_policy"),
            "externally_connectable": manifest.get("externally_connectable"),
            "default_locale": manifest.get("default_locale"),
            "locales": list_locales(root_dir),
        },
        "tree": tree_data,
        "references": {
            "manifest_refs": [{"source": s, "path": p} for s, p in manifest_refs],
            "html_refs": [{"source": s, "path": p} for s, p in html_refs],
            "missing": missing_refs,
            "unreferenced": unreferenced_files,
        },
        "code_scan": {
            "chrome_apis": chrome_apis_clean,
            "messaging": messaging_by_file,
            "modules": modules_by_file,
            "external_urls": sorted_urls[:40],
            "external_urls_total": len(sorted_urls),
            "syntax_checks": syntax_results,
            "secret_hits": secret_hits,
        },
        "audit": {
            "findings": findings,
            "error_count": sum(1 for x in findings if x["severity"] == "ERROR"),
            "warn_count": sum(1 for x in findings if x["severity"] == "WARN"),
            "info_count": sum(1 for x in findings if x["severity"] == "INFO"),
        },
    }


def posix_dirname(rel_posix: str) -> str:
    if "/" not in rel_posix:
        return ""
    return rel_posix.rsplit("/", 1)[0]


# ---------------------------------------------------------------------------
# Diff & Pack
# ---------------------------------------------------------------------------

def diff_extensions(info_a: dict[str, Any], info_b: dict[str, Any]) -> dict[str, Any]:
    tree_a = build_tree_data(info_a["path"], include_hashes=True, include_hidden=False)
    tree_b = build_tree_data(info_b["path"], include_hashes=True, include_hidden=False)

    files_a = {f["rel_path"]: f for f in tree_a["files"]}
    files_b = {f["rel_path"]: f for f in tree_b["files"]}
    all_keys = sorted(set(files_a.keys()) | set(files_b.keys()))

    added: list[dict[str, Any]] = []
    removed: list[dict[str, Any]] = []
    modified: list[dict[str, Any]] = []
    unchanged_count = 0

    for rel in all_keys:
        fa = files_a.get(rel)
        fb = files_b.get(rel)
        if fa is None and fb is not None:
            added.append({"path": rel, "size": fb["size"], "lines": fb["lines"]})
        elif fb is None and fa is not None:
            removed.append({"path": rel, "size": fa["size"], "lines": fa["lines"]})
        elif fa is not None and fb is not None:
            if fa["sha256"] != fb["sha256"]:
                line_delta = (
                    (fb["lines"] - fa["lines"])
                    if (fa["lines"] is not None and fb["lines"] is not None)
                    else None
                )
                modified.append(
                    {
                        "path": rel,
                        "size_a": fa["size"],
                        "size_b": fb["size"],
                        "size_delta": fb["size"] - fa["size"],
                        "lines_a": fa["lines"],
                        "lines_b": fb["lines"],
                        "line_delta": line_delta,
                    }
                )
            else:
                unchanged_count += 1

    ma, _ = safe_read_json(os.path.join(info_a["path"], "manifest.json"))
    mb, _ = safe_read_json(os.path.join(info_b["path"], "manifest.json"))
    ma = ma if isinstance(ma, dict) else {}
    mb = mb if isinstance(mb, dict) else {}

    manifest_changes: dict[str, dict[str, Any]] = {}
    for field in ("version", "manifest_version", "name", "permissions", "host_permissions", "background", "content_scripts", "action"):
        if ma.get(field) != mb.get(field):
            manifest_changes[field] = {"a": ma.get(field), "b": mb.get(field)}

    return {
        "a": info_a["path"],
        "b": info_b["path"],
        "summary": {
            "added": len(added),
            "removed": len(removed),
            "modified": len(modified),
            "unchanged": unchanged_count,
        },
        "added": added,
        "removed": removed,
        "modified": modified,
        "manifest_changes": manifest_changes,
    }


def pack_extension(
    target_info: dict[str, Any],
    out_zip: str | None = None,
    include_tests: bool = False,
    force: bool = False,
    syntax_check: bool = True,
) -> tuple[dict[str, Any], int]:
    analysis = analyze_extension(target_info, syntax_check=syntax_check)
    audit = analysis["audit"]
    if audit["error_count"] > 0 and not force:
        return (
            {
                "ok": False,
                "reason": "Audit hat ERROR-Findings ergeben. Mit --force überschreibbar.",
                "audit": audit,
            },
            1,
        )

    root_dir = target_info["path"]
    manifest = analysis["manifest"]
    ver = manifest.get("version") or "0.0.0"
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", os.path.basename(root_dir)).strip("-") or "extension"
    if not out_zip:
        parent_dir = os.path.dirname(root_dir)
        out_zip = os.path.join(parent_dir, f"{slug}-v{ver}.zip")
    out_zip = os.path.abspath(out_zip)

    # Keine bereits existierende Ziel-ZIP mit einpacken
    out_zip_norm = os.path.normcase(out_zip)
    files_to_pack: list[dict[str, Any]] = []
    for f in analysis["tree"]["files"]:
        if os.path.normcase(os.path.abspath(f["abs_path"])) == out_zip_norm:
            continue
        if not include_tests and f["is_test"]:
            continue
        if f["ext"] == ".zip":
            continue
        files_to_pack.append(f)

    os.makedirs(os.path.dirname(out_zip), exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in files_to_pack:
            zf.write(f["abs_path"], arcname=f["rel_path"])

    zip_size = os.path.getsize(out_zip)
    zip_hash = sha256_file(out_zip)
    return (
        {
            "ok": True,
            "source": root_dir,
            "zip_path": out_zip,
            "file_count": len(files_to_pack),
            "zip_bytes": zip_size,
            "sha256": zip_hash,
            "audit_warnings": audit["warn_count"],
            "audit_errors": audit["error_count"],
        },
        0,
    )


# ---------------------------------------------------------------------------
# Chrome Beta Browser-Integration
# ---------------------------------------------------------------------------

def check_chrome_beta_running() -> dict[str, Any]:
    """Prüft laufende Chrome-Prozesse und speziell Chrome Beta."""
    beta_pids: list[int] = []
    all_chrome_count = 0
    ps_cmd = (
        "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | "
        "Select-Object ProcessId, ExecutablePath | ConvertTo-Json -Compress"
    )
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=8,
        )
        raw = (res.stdout or "").strip()
        if raw:
            parsed = json.loads(raw)
            rows = parsed if isinstance(parsed, list) else [parsed]
            all_chrome_count = len(rows)
            for row in rows:
                exe = str(row.get("ExecutablePath") or "")
                if "chrome beta" in exe.lower():
                    pid = row.get("ProcessId")
                    if isinstance(pid, int):
                        beta_pids.append(pid)
    except Exception:
        pass

    return {
        "chrome_beta_running": len(beta_pids) > 0,
        "chrome_beta_process_count": len(beta_pids),
        "all_chrome_process_count": all_chrome_count,
    }


def launch_chrome_beta(args_list: list[str], exe_path: str) -> int:
    creationflags = 0
    if os.name == "nt":
        creationflags = (
            getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        )
    proc = subprocess.Popen(
        [exe_path, *args_list],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
        close_fds=True,
    )
    return proc.pid


# ---------------------------------------------------------------------------
# Markdown-Formatter
# ---------------------------------------------------------------------------

def render_list_md(
    local_exts: list[dict[str, Any]],
    browser_exts: list[dict[str, Any]],
    profiles: list[dict[str, Any]],
    warnings: list[str],
    source: str,
) -> str:
    out: list[str] = ["# Chrome Extension Übersicht (Chrome Beta & D:\\antigravity\\)"]
    if profiles:
        prof_str = ", ".join(
            f"`{p['directory']}` ({p['display_name']}{'' if p['in_local_state'] else ', nicht in Local State'})"
            for p in profiles
        )
        out.append(f"**Erkannte Chrome-Beta-Profile:** {prof_str}")
    if warnings:
        out.append("**Hinweise:** " + " | ".join(warnings))

    if source in ("all", "local"):
        out.append("\n## Lokale Projekte (`D:\\antigravity\\`)")
        if not local_exts:
            out.append("_Keine lokalen Extensions gefunden._")
        else:
            out.append("| Ordner | Name | Version | MV | Chrome Beta Verknüpfung | Pfad & Aliase |")
            out.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
            for le in local_exts:
                bm_list = le["browser_matches"]
                if bm_list:
                    bm_str = "; ".join(
                        f"`{b['id'][:12]}…` ({b['profile']}, {'aktiv' if b['enabled'] else 'aus'}"
                        + (", **Reload nötig**" if b["reload_needed"] else "")
                        + ")"
                        for b in bm_list
                    )
                else:
                    bm_str = "nicht geladen"
                alias_str = (
                    f"<br>Alias: `{'`, `'.join(le['aliases'])}`"
                    if le["aliases"]
                    else ""
                )
                out.append(
                    f"| `{le['dir_name']}` | {le['name']} | `{le['version']}` | {le['manifest_version']} | {bm_str} | `{le['canonical_path']}`{alias_str} |"
                )

    if source in ("all", "browser"):
        out.append("\n## Chrome Beta Installierte Extensions")
        if not browser_exts:
            out.append("_Keine passenden Extensions in den gewählten Profilen._")
        else:
            out.append("| Profil | Name | ID | Typ | Ver | Status | Pfad |")
            out.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            for be in browser_exts:
                status_parts = ["aktiv" if be["enabled"] else f"aus ({','.join(be['disable_reasons']) or 'state=0'})"]
                if be["pinned"]:
                    status_parts.append("pinned")
                if be["reload_needed"]:
                    status_parts.append("Reload!")
                path_disp = be["resolved_path"] or "-"
                if not be["path_exists"] and be["resolved_path"]:
                    path_disp += " (fehlt!)"
                out.append(
                    f"| `{be['profile']}` | {be['name']} | `{be['id']}` | {be['location']} | `{be['version']}` | {', '.join(status_parts)} | `{path_disp}` |"
                )
    return "\n".join(out)


def render_inspect_md(data: dict[str, Any]) -> str:
    t = data["target"]
    m = data["manifest"]
    s = data["tree"]["summary"]
    ref = data["references"]
    cs = data["code_scan"]
    aud = data["audit"]

    lines: list[str] = [f"# Extension-Inspektion: {m['name']} (`v{m.get('version') or '?'}` · MV{m.get('manifest_version') or '?'})"]
    lines.append(f"- **Pfad:** `{t['canonical_path']}`")
    if t["aliases"]:
        lines.append(f"- **Aliase / Junctions:** {', '.join(f'`{a}`' for a in t['aliases'])}")
    if t["browser_matches"]:
        for bm in t["browser_matches"]:
            lines.append(
                f"- **Chrome Beta:** ID `{bm['id']}` · Profil `{bm['profile']}` · "
                f"Status `{'aktiv' if bm['enabled'] else 'deaktiviert'}` · "
                f"SW-Version `{bm.get('sw_registered_version') or '-'}`"
                + (" · **Reload erforderlich!**" if bm.get("reload_needed") else "")
            )
    if m.get("description"):
        lines.append(f"- **Beschreibung:** {m['description']}")

    lines.append("\n## Manifest & Berechtigungen")
    lines.append(f"- **Permissions:** {', '.join(f'`{p}`' for p in m['permissions']) or '_keine_'}")
    if m["optional_permissions"]:
        lines.append(f"- **Optional:** {', '.join(f'`{p}`' for p in m['optional_permissions'])}")
    if m["host_permissions"]:
        lines.append(f"- **Host Permissions:** {', '.join(f'`{p}`' for p in m['host_permissions'])}")
    if m["background"]:
        lines.append(f"- **Background:** `{json.dumps(m['background'], ensure_ascii=False)}`")
    if m["action"]:
        lines.append(f"- **Action / UI:** `{json.dumps(m['action'], ensure_ascii=False)}`")
    if m["side_panel"]:
        lines.append(f"- **Side Panel:** `{json.dumps(m['side_panel'], ensure_ascii=False)}`")
    if m["content_scripts"]:
        lines.append(f"- **Content Scripts ({len(m['content_scripts'])}):**")
        for idx, c in enumerate(m["content_scripts"]):
            lines.append(
                f"  - `[{idx}]` matches={c.get('matches')} · js={c.get('js', [])} · css={c.get('css', [])} · run_at={c.get('run_at', 'document_idle')}"
            )
    if m["locales"]:
        lines.append(f"- **Locales ({len(m['locales'])}):** {', '.join(m['locales'])} (default: `{m.get('default_locale')}`)")

    lines.append(
        f"\n## Dateibaum ({s['file_count']} Dateien · {format_bytes(s['total_bytes'])} · {s['total_lines']} Zeilen · ~{s['estimated_tokens']} Tokens)"
    )
    lines.append("```text")
    lines.extend(render_tree_lines(data["tree"]["tree"]))
    lines.append("```")

    lines.append("\n## Statischer Code- & Architektur-Scan")
    if cs["chrome_apis"]:
        lines.append("- **Genutzte `chrome.*`-APIs:**")
        for ns, info in cs["chrome_apis"].items():
            meths = ", ".join(info["methods"][:8]) + (" …" if len(info["methods"]) > 8 else "")
            lines.append(f"  - `chrome.{ns}` ({meths or 'Namespace'}) -> {', '.join(f'`{fn}`' for fn in info['files'])}")
    else:
        lines.append("- **Genutzte `chrome.*`-APIs:** _keine erkannt_")

    if cs["messaging"]:
        lines.append("- **Message-Passing:**")
        for mp in cs["messaging"]:
            acts = f" · Actions: {', '.join(f'`{a}`' for a in mp['actions'][:10])}" if mp["actions"] else ""
            lines.append(f"  - `{mp['file']}`: {', '.join(mp['apis'])}{acts}")

    if cs["modules"]:
        lines.append(f"- **ES-Module ({len(cs['modules'])} Dateien):**")
        for mod in cs["modules"]:
            lines.append(f"  - `{mod['file']}` -> imports: {mod['imports']}")

    if cs["external_urls"]:
        lines.append(f"- **Externe URLs ({cs['external_urls_total']} gefunden):** {', '.join(f'`{u}`' for u in cs['external_urls'][:15])}")

    if ref["missing"]:
        lines.append("\n## Fehlende Datei-Referenzen (FEHLER)")
        for mr in ref["missing"]:
            lines.append(f"- `{mr['path']}` (referenziert in `{mr['source']}`)")

    lines.append(
        f"\n## Audit-Zusammenfassung ({aud['error_count']} ERROR · {aud['warn_count']} WARN · {aud['info_count']} INFO)"
    )
    if not aud["findings"]:
        lines.append("- Keine Auffälligkeiten gefunden (alles sauber).")
    else:
        for fnd in aud["findings"]:
            lines.append(f"- **[{fnd['severity']}] `{fnd['code']}`:** {fnd['message']}")

    return "\n".join(lines)


def render_audit_md(data: dict[str, Any]) -> str:
    m = data["manifest"]
    aud = data["audit"]
    cs = data["code_scan"]
    lines = [
        f"# Audit: {m['name']} (`v{m.get('version') or '?'}`)",
        f"- **Pfad:** `{data['target']['canonical_path']}`",
        f"- **Ergebnis:** **{aud['error_count']} ERROR** · **{aud['warn_count']} WARN** · **{aud['info_count']} INFO**",
    ]
    checked = [s for s in cs["syntax_checks"] if s["status"] == "ok"]
    skipped = [s for s in cs["syntax_checks"] if s["status"] == "skipped"]
    failed = [s for s in cs["syntax_checks"] if s["status"] == "error"]
    lines.append(
        f"- **JS Syntax (`node --check`):** {len(checked)} OK · {len(failed)} Fehler · {len(skipped)} übersprungen"
    )
    if aud["findings"]:
        lines.append("\n## Befunde")
        for fnd in aud["findings"]:
            lines.append(f"- **[{fnd['severity']}] `{fnd['code']}`:** {fnd['message']}")
    else:
        lines.append("\nAlle Prüfungen bestanden.")
    return "\n".join(lines)


def render_diff_md(d: dict[str, Any]) -> str:
    s = d["summary"]
    lines = [
        "# Extension-Diff",
        f"- **A:** `{d['a']}`",
        f"- **B:** `{d['b']}`",
        f"- **Dateien:** +{s['added']} neu · -{s['removed']} entfernt · ~{s['modified']} geändert · ={s['unchanged']} unverändert",
    ]
    if d["manifest_changes"]:
        lines.append("\n## Manifest-Änderungen")
        for k, v in d["manifest_changes"].items():
            lines.append(f"- `{k}`: `{json.dumps(v['a'], ensure_ascii=False)}` -> `{json.dumps(v['b'], ensure_ascii=False)}`")
    if d["added"]:
        lines.append("\n## Neu in B")
        for item in d["added"]:
            lines.append(f"- `+ {item['path']}` ({format_bytes(item['size'])})")
    if d["removed"]:
        lines.append("\n## Entfernt aus A")
        for item in d["removed"]:
            lines.append(f"- `- {item['path']}` ({format_bytes(item['size'])})")
    if d["modified"]:
        lines.append("\n## Geändert")
        for item in d["modified"]:
            ld = f", {item['line_delta']:+d} Z." if item["line_delta"] is not None else ""
            lines.append(f"- `~ {item['path']}` ({item['size_delta']:+d} B{ld})")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI-Handler
# ---------------------------------------------------------------------------

def _add_browser_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--profile", default=DEFAULT_PROFILE, help="Chrome Beta Profil-Ordner (Standard: Default)")
    parser.add_argument("--all-profiles", action="store_true", help="Alle Chrome Beta Profile lesen")
    parser.add_argument("--user-data", default=DEFAULT_CHROME_BETA_USER_DATA, help="Pfad zu Chrome Beta User Data")
    parser.add_argument("--format", choices=("md", "json"), default="md", help="Ausgabeformat (md oder json)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chrome_ext_tool.py",
        description="Chrome Extension Inspector für D:\\antigravity\\ und Google Chrome Beta",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # list
    p_list = sub.add_parser("list", help="Lokale und Chrome-Beta-Extensions auflisten")
    p_list.add_argument("--source", choices=("all", "local", "browser"), default="all")
    p_list.add_argument("--include-components", action="store_true", help="Chrome-interne Component-Extensions mit anzeigen")
    _add_browser_args(p_list)

    # tree
    p_tree = sub.add_parser("tree", help="Dateibaum und Inventar einer Extension ausgeben")
    p_tree.add_argument("target", help="Pfad, Chrome-Beta-ID oder Name")
    p_tree.add_argument("--max-depth", type=int, default=None)
    p_tree.add_argument("--hashes", action="store_true")
    p_tree.add_argument("--include-hidden", action="store_true")
    p_tree.add_argument("--exclude", nargs="*", default=[])
    _add_browser_args(p_tree)

    # inspect
    p_insp = sub.add_parser("inspect", help="Vollständige Tiefenanalyse (Tree + Manifest + Code-Scan + Audit)")
    p_insp.add_argument("target", help="Pfad, Chrome-Beta-ID oder Name")
    p_insp.add_argument("--max-depth", type=int, default=None)
    p_insp.add_argument("--hashes", action="store_true")
    p_insp.add_argument("--no-syntax-check", action="store_true")
    p_insp.add_argument("--out", default=None, help="Ausgabe zusätzlich in Datei schreiben")
    _add_browser_args(p_insp)

    # audit
    p_aud = sub.add_parser("audit", help="Manifest-, Referenz-, Syntax- und Secret-Prüfung")
    p_aud.add_argument("target", help="Pfad, Chrome-Beta-ID oder Name")
    p_aud.add_argument("--no-syntax-check", action="store_true")
    _add_browser_args(p_aud)

    # diff
    p_diff = sub.add_parser("diff", help="Zwei Extensions oder Stände vergleichen")
    p_diff.add_argument("target_a", help="Erste Extension (Pfad, ID oder Name)")
    p_diff.add_argument("target_b", help="Zweite Extension (Pfad, ID oder Name)")
    _add_browser_args(p_diff)

    # pack
    p_pack = sub.add_parser("pack", help="Saubere Upload-ZIP ohne Tests/Caches bauen")
    p_pack.add_argument("target", help="Pfad, Chrome-Beta-ID oder Name")
    p_pack.add_argument("--out", default=None, help="Ziel-ZIP-Pfad")
    p_pack.add_argument("--include-tests", action="store_true")
    p_pack.add_argument("--force", action="store_true", help="Auch bei Audit-ERROR packen")
    p_pack.add_argument("--no-syntax-check", action="store_true")
    _add_browser_args(p_pack)

    # chrome-beta
    p_cb = sub.add_parser("chrome-beta", help="Chrome Beta Status, Extensions-Seite oder isolierten Teststart")
    p_cb.add_argument("--status", action="store_true", help="Statusbericht ausgeben (Standard)")
    p_cb.add_argument("--open-extensions", action="store_true", help="chrome://extensions in Chrome Beta öffnen")
    p_cb.add_argument("--load-isolated", default=None, help="Extension isoliert in temporärem Chrome-Beta-Profil laden")
    p_cb.add_argument("--target", default=None, help="Optionales Ziel für --open-extensions (?id=...)")
    p_cb.add_argument("--url", default=None, help="Optionale Start-URL für Chrome Beta")
    p_cb.add_argument("--exe", default=None, help="Pfad zur Chrome Beta chrome.exe überschreiben")
    _add_browser_args(p_cb)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "list":
        profiles = read_chrome_beta_profiles(args.user_data)
        query_profs = [p["directory"] for p in profiles] if args.all_profiles else [args.profile]
        browser_exts, warnings = read_chrome_beta_extensions(
            args.user_data,
            profiles=query_profs,
            include_components=args.include_components,
        )
        local_exts = discover_local_extensions(browser_exts=browser_exts)
        if args.format == "json":
            payload = {
                "profiles": profiles,
                "warnings": warnings,
                "local": local_exts if args.source in ("all", "local") else [],
                "browser": browser_exts if args.source in ("all", "browser") else [],
            }
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print(render_list_md(local_exts, browser_exts, profiles, warnings, args.source))
        return 0

    if args.command == "tree":
        info, err = resolve_target(
            args.target, args.user_data, [args.profile], args.all_profiles
        )
        if err or info is None:
            print(f"FEHLER: {err}", file=sys.stderr)
            return 1
        tdata = build_tree_data(
            info["path"],
            max_depth=args.max_depth,
            include_hashes=args.hashes,
            include_hidden=args.include_hidden,
            extra_excludes=args.exclude,
        )
        if args.format == "json":
            print(json.dumps(tdata, indent=2, ensure_ascii=False))
        else:
            s = tdata["summary"]
            print(f"# Dateibaum: `{info['path']}`")
            print(
                f"Dateien: **{s['file_count']}** · Größe: **{format_bytes(s['total_bytes'])}** · "
                f"Zeilen: **{s['total_lines']}** · ~**{s['estimated_tokens']}** Tokens\n"
            )
            print("```text")
            print("\n".join(render_tree_lines(tdata["tree"], include_hashes=args.hashes)))
            print("```")
        return 0

    if args.command == "inspect":
        info, err = resolve_target(
            args.target, args.user_data, [args.profile], args.all_profiles
        )
        if err or info is None:
            print(f"FEHLER: {err}", file=sys.stderr)
            return 1
        data = analyze_extension(
            info,
            max_depth=args.max_depth,
            include_hashes=args.hashes,
            syntax_check=not args.no_syntax_check,
        )
        output = (
            json.dumps(data, indent=2, ensure_ascii=False)
            if args.format == "json"
            else render_inspect_md(data)
        )
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(output)
        print(output)
        return 0

    if args.command == "audit":
        info, err = resolve_target(
            args.target, args.user_data, [args.profile], args.all_profiles
        )
        if err or info is None:
            print(f"FEHLER: {err}", file=sys.stderr)
            return 1
        data = analyze_extension(info, syntax_check=not args.no_syntax_check)
        if args.format == "json":
            print(json.dumps({"target": data["target"], "audit": data["audit"], "syntax_checks": data["code_scan"]["syntax_checks"]}, indent=2, ensure_ascii=False))
        else:
            print(render_audit_md(data))
        return 1 if data["audit"]["error_count"] > 0 else 0

    if args.command == "diff":
        info_a, err_a = resolve_target(
            args.target_a, args.user_data, [args.profile], args.all_profiles
        )
        if err_a or info_a is None:
            print(f"FEHLER (target_a): {err_a}", file=sys.stderr)
            return 1
        info_b, err_b = resolve_target(
            args.target_b, args.user_data, [args.profile], args.all_profiles
        )
        if err_b or info_b is None:
            print(f"FEHLER (target_b): {err_b}", file=sys.stderr)
            return 1
        d = diff_extensions(info_a, info_b)
        if args.format == "json":
            print(json.dumps(d, indent=2, ensure_ascii=False))
        else:
            print(render_diff_md(d))
        return 0

    if args.command == "pack":
        info, err = resolve_target(
            args.target, args.user_data, [args.profile], args.all_profiles
        )
        if err or info is None:
            print(f"FEHLER: {err}", file=sys.stderr)
            return 1
        res, code = pack_extension(
            info,
            out_zip=args.out,
            include_tests=args.include_tests,
            force=args.force,
            syntax_check=not args.no_syntax_check,
        )
        if args.format == "json":
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            if res["ok"]:
                print(
                    f"ZIP erstellt: `{res['zip_path']}`\n"
                    f"- Dateien: {res['file_count']} · Größe: {format_bytes(res['zip_bytes'])}\n"
                    f"- SHA-256: `{res['sha256']}`"
                )
            else:
                print(f"ABGEBROCHEN: {res['reason']}")
                for fnd in res["audit"]["findings"]:
                    print(f"- [{fnd['severity']}] {fnd['code']}: {fnd['message']}")
        return code

    if args.command == "chrome-beta":
        exe = find_chrome_beta_exe(args.exe)
        if args.load_isolated:
            if not exe:
                print("FEHLER: Chrome Beta Binary nicht gefunden.", file=sys.stderr)
                return 1
            info, err = resolve_target(
                args.load_isolated, args.user_data, [args.profile], args.all_profiles
            )
            if err or info is None:
                print(f"FEHLER: {err}", file=sys.stderr)
                return 1
            slug = re.sub(r"[^A-Za-z0-9._-]+", "-", os.path.basename(info["path"])).strip("-") or "ext"
            temp_profile = os.path.join(tempfile.gettempdir(), f"chrome-beta-ext-test-{slug}")
            os.makedirs(temp_profile, exist_ok=True)
            launch_args = [
                f"--user-data-dir={temp_profile}",
                "--no-first-run",
                "--no-default-browser-check",
                f"--load-extension={info['path']}",
            ]
            if args.url:
                launch_args.append(args.url)
            pid = launch_chrome_beta(launch_args, exe)
            payload = {
                "action": "load_isolated",
                "pid": pid,
                "chrome_beta_exe": exe,
                "extension_path": info["path"],
                "temp_profile_dir": temp_profile,
            }
            if args.format == "json":
                print(json.dumps(payload, indent=2, ensure_ascii=False))
            else:
                print(
                    f"Chrome Beta isoliert gestartet (PID {pid}):\n"
                    f"- Extension: `{info['path']}`\n"
                    f"- Temporäres Profil: `{temp_profile}`"
                )
            return 0

        if args.open_extensions:
            if not exe:
                print("FEHLER: Chrome Beta Binary nicht gefunden.", file=sys.stderr)
                return 1
            url = "chrome://extensions"
            if args.target:
                info, err = resolve_target(
                    args.target, args.user_data, [args.profile], args.all_profiles
                )
                if err is None and info and info["browser_matches"]:
                    url = f"chrome://extensions/?id={info['browser_matches'][0]['id']}"
            launch_args = [f"--profile-directory={args.profile}", url]
            pid = launch_chrome_beta(launch_args, exe)
            payload = {
                "action": "open_extensions",
                "pid": pid,
                "chrome_beta_exe": exe,
                "profile": args.profile,
                "url": url,
            }
            if args.format == "json":
                print(json.dumps(payload, indent=2, ensure_ascii=False))
            else:
                print(f"Chrome Beta geöffnet (PID {pid}): `{url}` im Profil `{args.profile}`")
            return 0

        # Standard: --status
        profiles = read_chrome_beta_profiles(args.user_data)
        query_profs = [p["directory"] for p in profiles] if args.all_profiles else [args.profile]
        browser_exts, warnings = read_chrome_beta_extensions(
            args.user_data, profiles=query_profs, include_components=False
        )
        unpacked = [b for b in browser_exts if b["location"] == "unpacked"]
        proc_info = check_chrome_beta_running()
        status_payload = {
            "chrome_beta_exe": exe,
            "chrome_beta_version": get_chrome_beta_version(exe),
            "user_data_dir": args.user_data,
            "user_data_exists": os.path.isdir(args.user_data),
            "processes": proc_info,
            "profiles": profiles,
            "unpacked_extensions": unpacked,
            "warnings": warnings,
        }
        if args.format == "json":
            print(json.dumps(status_payload, indent=2, ensure_ascii=False))
        else:
            lines = ["# Chrome Beta Status"]
            lines.append(f"- **Binary:** `{exe or 'NICHT GEFUNDEN'}` (Version: `{status_payload['chrome_beta_version'] or '?'}`)")
            lines.append(f"- **User Data:** `{args.user_data}` ({'vorhanden' if status_payload['user_data_exists'] else 'FEHLT'})")
            lines.append(
                f"- **Prozesse:** Chrome Beta läuft = `{'Ja' if proc_info['chrome_beta_running'] else 'Nein'}` "
                f"({proc_info['chrome_beta_process_count']} Chrome-Beta / {proc_info['all_chrome_process_count']} chrome.exe gesamt)"
            )
            lines.append(
                "- **Profile:** "
                + (", ".join(f"`{p['directory']}` ({p['display_name']})" for p in profiles) or "_keine_")
            )
            lines.append(f"- **Geladene Unpacked-Extensions ({len(unpacked)}):**")
            for u in unpacked:
                lines.append(
                    f"  - `{u['name']}` (`{u['id']}`) · Profil `{u['profile']}` · `v{u['version']}` -> `{u['resolved_path']}`"
                    + (" **[Reload nötig]**" if u["reload_needed"] else "")
                )
            if warnings:
                lines.append("- **Hinweise:** " + " | ".join(warnings))
            print("\n".join(lines))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

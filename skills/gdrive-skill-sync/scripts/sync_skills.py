#!/usr/bin/env python3
"""Bidirektionaler, duplikatfreier Google-Drive-Sync für Antigravity-Skills (v1.0-DE)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any

sys.dont_write_bytecode = True

DEFAULT_DRIVE_FOLDER = "Antigravity_Skills"
MANIFEST_NAME = ".skill-sync-manifest.json"
EXCLUDED_DIRS = {"__pycache__", ".git", ".pytest_cache", ".mypy_cache", ".venv", "venv", "node_modules"}
EXCLUDED_FILES = {".DS_Store", "Thumbs.db", MANIFEST_NAME}
EXCLUDED_EXTS = {".pyc", ".pyo", ".tmp"}
FOLDER_MIME = "application/vnd.google-apps.folder"
WORKSPACE_MIMES = {
    "application/vnd.google-apps.document",
    "application/vnd.google-apps.spreadsheet",
    "application/vnd.google-apps.presentation",
    "application/vnd.google-apps.shortcut",
}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def parse_iso_ts(val: str | None) -> float:
    if not val:
        return 0.0
    s = val.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
        return (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).timestamp()
    except ValueError:
        return 0.0


def fmt_ts(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def extract_skill_version(skill_dir: pathlib.Path) -> str:
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return ""
    txt = md.read_text(encoding="utf-8", errors="replace")
    if not txt.startswith("---"):
        return ""
    for line in txt.splitlines()[1:35]:
        s = line.strip()
        if s == "---":
            break
        if s.startswith("version:"):
            return s.split(":", 1)[1].strip().strip("\"'")
    return ""


def is_ignored(parts: tuple[str, ...]) -> bool:
    if not parts or any(p in EXCLUDED_DIRS or p.startswith(".git") for p in parts[:-1]):
        return True
    fn = parts[-1]
    return fn in EXCLUDED_FILES or fn in EXCLUDED_DIRS or pathlib.Path(fn).suffix.lower() in EXCLUDED_EXTS


def _local_entry(path: pathlib.Path) -> dict[str, Any]:
    st = path.stat()
    return {"path": path, "size": st.st_size, "mtime": st.st_mtime, "sha256": sha256_file(path)}


def collect_local_skills(local_root: pathlib.Path, skill_filter: str | None = None) -> dict[str, dict[str, dict[str, Any]]]:
    skills: dict[str, dict[str, dict[str, Any]]] = {}
    if not local_root.is_dir():
        return skills
    for child in sorted(local_root.iterdir()):
        if not child.is_dir() or child.name in EXCLUDED_DIRS or child.name.startswith("."):
            continue
        if (skill_filter and child.name != skill_filter) or not (child / "SKILL.md").is_file():
            continue
        files: dict[str, dict[str, Any]] = {}
        for root_str, dirnames, filenames in os.walk(child):
            dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS and not d.startswith("."))
            rp = pathlib.Path(root_str)
            for fn in sorted(filenames):
                fp = rp / fn
                rel = fp.relative_to(child)
                if not is_ignored(rel.parts):
                    files[rel.as_posix()] = _local_entry(fp)
        skills[child.name] = files
    return skills


class GDriveBackend:
    name = "abstract"

    def ensure_root(self, create: bool) -> tuple[str | None, list[str]]:
        raise NotImplementedError

    def list_skills_and_files(self, root_id: str, skill_filter: str | None = None) -> tuple[dict[str, dict[str, Any]], dict[str, Any], str | None, list[str]]:
        raise NotImplementedError

    def compute_remote_sha256(self, entry: dict[str, Any]) -> str:
        raise NotImplementedError

    def push_file(self, root_id: str, skill: str, rel: str, local_path: pathlib.Path, existing: dict[str, Any] | None, folder_id: str | None) -> dict[str, Any]:
        raise NotImplementedError

    def pull_file(self, entry: dict[str, Any], dest_path: pathlib.Path) -> None:
        raise NotImplementedError

    def save_manifest(self, root_id: str, manifest: dict[str, Any], manifest_id: str | None) -> str | None:
        raise NotImplementedError


class GDriveCliBackend(GDriveBackend):
    name = "gdrive"

    def __init__(self, drive_folder: str = DEFAULT_DRIVE_FOLDER, exe: str | None = None) -> None:
        self.drive_folder_name = drive_folder
        self.exe = exe or find_gdrive_executable()
        if not self.exe:
            raise RuntimeError("gdrive-CLI nicht gefunden.")
        self._folder_cache: dict[tuple[str, str], str] = {}

    @staticmethod
    def _parse_cli_output(raw: str) -> Any:
        if not raw:
            return []
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            if m := re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", raw):
                return {"id": m.group(1), "raw": raw}
            raise RuntimeError(f"Ungültige gdrive-Ausgabe: {raw[:160]}") from exc

    def _run_json(self, args: list[str]) -> Any:
        proc = subprocess.run([self.exe, *args, "--json"], capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"gdrive Fehler ({' '.join(args)}): {(proc.stderr or proc.stdout or '').strip()}")
        return self._parse_cli_output(proc.stdout.strip())

    def _fetch_modified_time(self, fid: str, fallback: str = "") -> str:
        try:
            info = self._run_json(["readonly", "info", fid])
            if isinstance(info, dict) and info.get("modifiedTime"):
                return str(info["modifiedTime"])
        except RuntimeError:
            pass
        return fallback

    def _ls(self, folder_id: str) -> list[dict[str, Any]]:
        data = self._run_json(["readonly", "ls", folder_id, "--max", "0"])
        return [x for x in data if isinstance(x, dict)] if isinstance(data, list) else []

    @staticmethod
    def _newest(items: list[dict[str, Any]]) -> dict[str, Any]:
        return max(items, key=lambda x: parse_iso_ts(str(x.get("modifiedTime", ""))))

    def _dedup(self, items: list[dict[str, Any]], ctx: str, dups: list[str]) -> dict[str, dict[str, Any]]:
        grouped: dict[str, list[dict[str, Any]]] = {}
        for it in items:
            if nm := str(it.get("name", "")):
                grouped.setdefault(nm, []).append(it)
        out: dict[str, dict[str, Any]] = {}
        for nm, grp in grouped.items():
            best = self._newest(grp)
            if len(grp) > 1:
                dups.append(f"Duplikat unter `{ctx}`: `{nm}` ({len(grp)}x, nutze `{best.get('id')}`).")
            out[nm] = best
        return out

    def _download_file(self, file_id: str, out_path: pathlib.Path) -> None:
        proc = subprocess.run([self.exe, "readonly", "download", file_id, "--out", str(out_path)], capture_output=True, text=True, check=False)
        if proc.returncode != 0 or not out_path.is_file():
            raise RuntimeError(f"Download fehlgeschlagen ({file_id}): {(proc.stderr or proc.stdout or '').strip()}")

    def ensure_root(self, create: bool) -> tuple[str | None, list[str]]:
        dups: list[str] = []
        raw = self._run_json(["readonly", "search", "--parent-id", "root", "--name-exact", self.drive_folder_name, "--type", "folder", "--max", "20"])
        hits = [x for x in (raw if isinstance(raw, list) else []) if isinstance(x, dict)]
        if hits:
            best = self._newest(hits)
            if len(hits) > 1:
                dups.append(f"Ordner `{self.drive_folder_name}` existiert {len(hits)}x (nutze `{best.get('id')}`).")
            return str(best["id"]), dups
        if not create:
            return None, dups
        created = self._run_json(["mutate", "mkdir", self.drive_folder_name, "--parent", "root"])
        if isinstance(created, dict) and created.get("id"):
            return str(created["id"]), dups
        raise RuntimeError(f"Ordner `{self.drive_folder_name}` konnte nicht angelegt werden.")

    def _ensure_subdir(self, parent_id: str, name: str) -> str:
        key = (parent_id, name)
        if key in self._folder_cache:
            return self._folder_cache[key]
        dirs = [x for x in self._ls(parent_id) if str(x.get("name", "")) == name and str(x.get("mimeType", "")) == FOLDER_MIME]
        if dirs:
            fid = str(self._newest(dirs)["id"])
        else:
            res = self._run_json(["mutate", "mkdir", name, "--parent", parent_id])
            if not (isinstance(res, dict) and res.get("id")):
                raise RuntimeError(f"Unterordner `{name}` fehlgeschlagen.")
            fid = str(res["id"])
        self._folder_cache[key] = fid
        return fid

    def _walk(self, folder_id: str, prefix: str, ctx: str, out: dict[str, dict[str, Any]], dups: list[str]) -> None:
        for nm, entry in sorted(self._dedup(self._ls(folder_id), ctx, dups).items()):
            mime = str(entry.get("mimeType", ""))
            if nm in EXCLUDED_DIRS or nm in EXCLUDED_FILES or pathlib.Path(nm).suffix.lower() in EXCLUDED_EXTS:
                continue
            rel = f"{prefix}/{nm}" if prefix else nm
            if mime == FOLDER_MIME:
                self._folder_cache[(folder_id, nm)] = str(entry["id"])
                self._walk(str(entry["id"]), rel, f"{ctx}/{nm}", out, dups)
            elif mime not in WORKSPACE_MIMES:
                try:
                    sz = int(entry.get("size", 0))
                except (TypeError, ValueError):
                    sz = 0
                mt = str(entry.get("modifiedTime", ""))
                out[rel] = {"id": str(entry["id"]), "parent_id": folder_id, "name": nm, "size": sz, "modifiedTime": mt, "mtime": parse_iso_ts(mt), "sha256": ""}

    def list_skills_and_files(self, root_id: str, skill_filter: str | None = None) -> tuple[dict[str, dict[str, Any]], dict[str, Any], str | None, list[str]]:
        dups: list[str] = []
        top = self._dedup(self._ls(root_id), self.drive_folder_name, dups)
        manifest: dict[str, Any] = {"schema_version": 1, "skills": {}}
        manifest_id: str | None = None
        if MANIFEST_NAME in top and str(top[MANIFEST_NAME].get("mimeType", "")) != FOLDER_MIME:
            manifest_id = str(top[MANIFEST_NAME]["id"])
            with tempfile.TemporaryDirectory() as tmp:
                tm = pathlib.Path(tmp) / MANIFEST_NAME
                try:
                    self._download_file(manifest_id, tm)
                    if isinstance(loaded := json.loads(tm.read_text(encoding="utf-8")), dict):
                        manifest = loaded
                except (RuntimeError, json.JSONDecodeError):
                    pass

        remote: dict[str, dict[str, Any]] = {}
        m_skills = manifest.get("skills", {}) if isinstance(manifest.get("skills"), dict) else {}
        for nm, entry in sorted(top.items()):
            if str(entry.get("mimeType", "")) != FOLDER_MIME or nm in EXCLUDED_DIRS or nm.startswith("."):
                continue
            if skill_filter and nm != skill_filter:
                continue
            fid = str(entry["id"])
            self._folder_cache[(root_id, nm)] = fid
            files: dict[str, dict[str, Any]] = {}
            self._walk(fid, "", f"{self.drive_folder_name}/{nm}", files, dups)
            mf = m_skills.get(nm, {}).get("files", {}) if isinstance(m_skills.get(nm), dict) else {}
            if isinstance(mf, dict):
                for rel, fe in files.items():
                    mi = mf.get(rel)
                    if isinstance(mi, dict) and mi.get("drive_file_id") == fe["id"] and mi.get("drive_modified_time") == fe["modifiedTime"] and mi.get("sha256"):
                        fe["sha256"] = str(mi["sha256"])
            remote[nm] = {"folder_id": fid, "files": files}
        return remote, manifest, manifest_id, dups

    def compute_remote_sha256(self, entry: dict[str, Any]) -> str:
        if entry.get("sha256"):
            return str(entry["sha256"])
        with tempfile.TemporaryDirectory() as tmp:
            out_p = pathlib.Path(tmp) / "dl"
            self._download_file(str(entry["id"]), out_p)
            entry["sha256"] = sha256_file(out_p)
            return str(entry["sha256"])

    def _update_in_place(self, fid: str, local_path: pathlib.Path, fallback_mt: str = "") -> dict[str, Any]:
        res = self._run_json(["mutate", "update", fid, str(local_path)])
        mt = (str(res["modifiedTime"]) if isinstance(res, dict) and res.get("modifiedTime") else self._fetch_modified_time(fid, fallback_mt or fmt_ts(local_path.stat().st_mtime)))
        return {"id": fid, "modifiedTime": mt, "size": local_path.stat().st_size, "sha256": sha256_file(local_path)}

    def push_file(self, root_id: str, skill: str, rel: str, local_path: pathlib.Path, existing: dict[str, Any] | None, folder_id: str | None) -> dict[str, Any]:
        if existing and existing.get("id"):
            return self._update_in_place(str(existing["id"]), local_path)
        parent = folder_id or self._ensure_subdir(root_id, skill)
        parts = pathlib.PurePosixPath(rel).parts
        for dp in parts[:-1]:
            parent = self._ensure_subdir(parent, dp)
        same = [x for x in self._ls(parent) if str(x.get("name", "")) == parts[-1] and str(x.get("mimeType", "")) != FOLDER_MIME]
        if same:
            best = self._newest(same)
            return self._update_in_place(str(best["id"]), local_path, str(best.get("modifiedTime", "")))
        up = self._run_json(["mutate", "upload", str(local_path), "--parent", parent])
        if not (isinstance(up, dict) and up.get("id")):
            raise RuntimeError(f"Upload fehlgeschlagen ({rel}): {up}")
        fid = str(up["id"])
        mt = str(up["modifiedTime"]) if up.get("modifiedTime") else self._fetch_modified_time(fid, fmt_ts(local_path.stat().st_mtime))
        return {"id": fid, "modifiedTime": mt, "size": local_path.stat().st_size, "sha256": sha256_file(local_path)}

    def pull_file(self, entry: dict[str, Any], dest_path: pathlib.Path) -> None:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            tf = pathlib.Path(tmp) / dest_path.name
            self._download_file(str(entry["id"]), tf)
            dest_path.write_bytes(tf.read_bytes())

    def save_manifest(self, root_id: str, manifest: dict[str, Any], manifest_id: str | None) -> str | None:
        with tempfile.TemporaryDirectory() as tmp:
            tm = pathlib.Path(tmp) / MANIFEST_NAME
            tm.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if not manifest_id:
                hits = [x for x in self._ls(root_id) if str(x.get("name", "")) == MANIFEST_NAME and str(x.get("mimeType", "")) != FOLDER_MIME]
                if hits:
                    manifest_id = str(self._newest(hits)["id"])
            if manifest_id:
                self._run_json(["mutate", "update", manifest_id, str(tm)])
                return manifest_id
            up = self._run_json(["mutate", "upload", str(tm), "--parent", root_id])
            return str(up["id"]) if isinstance(up, dict) and up.get("id") else None


class FilesystemDriveBackend(GDriveBackend):
    name = "fs"

    def __init__(self, drive_root: pathlib.Path) -> None:
        self.drive_root = drive_root

    def ensure_root(self, create: bool) -> tuple[str | None, list[str]]:
        if self.drive_root.is_dir():
            return str(self.drive_root), []
        if not create:
            return None, []
        self.drive_root.mkdir(parents=True, exist_ok=True)
        return str(self.drive_root), []

    def list_skills_and_files(self, root_id: str, skill_filter: str | None = None) -> tuple[dict[str, dict[str, Any]], dict[str, Any], str | None, list[str]]:
        rp = pathlib.Path(root_id)
        manifest: dict[str, Any] = {"schema_version": 1, "skills": {}}
        mp = rp / MANIFEST_NAME
        mid = str(mp) if mp.is_file() else None
        if mp.is_file():
            try:
                if isinstance(loaded := json.loads(mp.read_text(encoding="utf-8")), dict):
                    manifest = loaded
            except json.JSONDecodeError:
                pass
        remote: dict[str, dict[str, Any]] = {}
        if not rp.is_dir():
            return remote, manifest, mid, []
        for child in sorted(rp.iterdir()):
            if not child.is_dir() or child.name in EXCLUDED_DIRS or child.name.startswith("."):
                continue
            if skill_filter and child.name != skill_filter:
                continue
            files: dict[str, dict[str, Any]] = {}
            for cstr, dnames, fnames in os.walk(child):
                dnames[:] = sorted(d for d in dnames if d not in EXCLUDED_DIRS and not d.startswith("."))
                cp = pathlib.Path(cstr)
                for fn in sorted(fnames):
                    fp = cp / fn
                    rel = fp.relative_to(child)
                    if not is_ignored(rel.parts):
                        st = fp.stat()
                        files[rel.as_posix()] = {"id": str(fp), "path": fp, "size": st.st_size, "modifiedTime": fmt_ts(st.st_mtime), "mtime": st.st_mtime, "sha256": sha256_file(fp)}
            remote[child.name] = {"folder_id": str(child), "files": files}
        return remote, manifest, mid, []

    def compute_remote_sha256(self, entry: dict[str, Any]) -> str:
        if not entry.get("sha256"):
            entry["sha256"] = sha256_file(pathlib.Path(str(entry["path"])))
        return str(entry["sha256"])

    def push_file(self, root_id: str, skill: str, rel: str, local_path: pathlib.Path, existing: dict[str, Any] | None, folder_id: str | None) -> dict[str, Any]:
        dest = pathlib.Path(root_id) / skill / pathlib.PurePosixPath(rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(local_path.read_bytes())
        st = dest.stat()
        return {"id": str(dest), "modifiedTime": fmt_ts(st.st_mtime), "size": st.st_size, "sha256": sha256_file(dest)}

    def pull_file(self, entry: dict[str, Any], dest_path: pathlib.Path) -> None:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_bytes(pathlib.Path(str(entry["path"])).read_bytes())

    def save_manifest(self, root_id: str, manifest: dict[str, Any], manifest_id: str | None) -> str | None:
        mp = pathlib.Path(root_id) / MANIFEST_NAME
        mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return str(mp)


def find_gdrive_executable() -> str | None:
    for c in ("gdrive", "gdrive.cmd", "gdrive.exe", "/opt/antigravity/bin/gdrive"):
        if found := shutil.which(c):
            return found
        if pathlib.Path(c).is_file():
            return c
    return None


def detect_windows_drive_desktop_dir(folder: str) -> pathlib.Path | None:
    home = pathlib.Path.home()
    cands = [home / "Google Drive" / "Meine Ablage" / folder, home / "Google Drive" / "My Drive" / folder, home / "Meine Ablage" / folder, home / "My Drive" / folder]
    if sys.platform.startswith("win"):
        for ltr in "GFEDHIJKLMNOPQRSTUVWXYZ":
            for sub in ("Meine Ablage", "My Drive"):
                if (dr := pathlib.Path(f"{ltr}:\\{sub}")).is_dir():
                    cands.insert(0, dr / folder)
    return next((c for c in cands if c.is_dir() or c.parent.is_dir()), None)


def select_backend(backend_arg: str, drive_folder: str, drive_dir: str | None) -> GDriveBackend:
    if drive_dir or backend_arg == "fs":
        target = pathlib.Path(drive_dir) if drive_dir else detect_windows_drive_desktop_dir(drive_folder)
        if not target:
            raise RuntimeError("Kein Drive-Desktop-Ordner gefunden (`--drive-dir <Pfad>` angeben).")
        return FilesystemDriveBackend(target)
    if backend_arg == "gdrive":
        return GDriveCliBackend(drive_folder=drive_folder)
    win_dir = detect_windows_drive_desktop_dir(drive_folder) if sys.platform.startswith("win") else None
    exe = find_gdrive_executable()
    if sys.platform.startswith("win") and win_dir is not None and not exe:
        return FilesystemDriveBackend(win_dir)
    if exe:
        return GDriveCliBackend(drive_folder=drive_folder, exe=exe)
    if win_dir is not None:
        return FilesystemDriveBackend(win_dir)
    raise RuntimeError("Weder `gdrive`-CLI noch Drive-Desktop-Ordner gefunden.")


def _do_pull(backend: GDriveBackend, r_entry: dict[str, Any], local_root: pathlib.Path, sname: str, rel: str, l_files: dict[str, dict[str, Any]]) -> None:
    dest = local_root / sname / pathlib.PurePosixPath(rel)
    backend.pull_file(r_entry, dest)
    l_files[rel] = _local_entry(dest)


def plan_and_execute_sync(backend: GDriveBackend, local_root: pathlib.Path, direction: str = "sync", prefer: str = "ask", skill_filter: str | None = None, dry_run: bool = True) -> dict[str, Any]:
    local_skills = collect_local_skills(local_root, skill_filter=skill_filter)
    root_id, dups = backend.ensure_root(create=not dry_run and direction in {"push", "sync"})
    remote_skills: dict[str, dict[str, Any]] = {}
    manifest: dict[str, Any] = {"schema_version": 1, "skills": {}}
    manifest_id: str | None = None
    if root_id:
        remote_skills, manifest, manifest_id, list_dups = backend.list_skills_and_files(root_id, skill_filter=skill_filter)
        dups.extend(list_dups)

    actions: list[dict[str, Any]] = []
    conflicts: list[dict[str, Any]] = []
    unchanged = 0

    for sname in sorted(set(local_skills) | set(remote_skills)):
        l_files = local_skills.get(sname, {})
        r_info = remote_skills.get(sname, {})
        r_files: dict[str, Any] = r_info.get("files", {}) if isinstance(r_info, dict) else {}
        r_fid: str | None = r_info.get("folder_id") if isinstance(r_info, dict) else None

        for rel in sorted(set(l_files) | set(r_files)):
            le, re = l_files.get(rel), r_files.get(rel)
            if le and not re:
                if direction in {"push", "sync"}:
                    actions.append({"action": "push_create", "skill": sname, "file": rel, "reason": "Nur lokal → auf Drive anlegen"})
                    if not dry_run and root_id:
                        r_files[rel] = backend.push_file(root_id, sname, rel, le["path"], None, r_fid)
                        if isinstance(r_info, dict):
                            r_info.setdefault("files", r_files)
                else:
                    actions.append({"action": "skip_local_only", "skill": sname, "file": rel, "reason": "pull: lokal belassen"})
                continue
            if re and not le:
                if direction in {"pull", "sync"}:
                    actions.append({"action": "pull_create", "skill": sname, "file": rel, "reason": "Nur auf Drive → herunterladen"})
                    if not dry_run:
                        _do_pull(backend, re, local_root, sname, rel, l_files)
                else:
                    actions.append({"action": "skip_remote_only", "skill": sname, "file": rel, "reason": "push: Drive belassen"})
                continue

            assert le is not None and re is not None
            r_sha = str(re.get("sha256") or "") or backend.compute_remote_sha256(re)
            if str(le["sha256"]) == r_sha:
                unchanged += 1
                continue

            if direction == "push":
                actions.append({"action": "push_update", "skill": sname, "file": rel, "reason": "Geändert → in-place per update"})
                if not dry_run and root_id:
                    r_files[rel] = backend.push_file(root_id, sname, rel, le["path"], re, r_fid)
            elif direction == "pull":
                actions.append({"action": "pull_update", "skill": sname, "file": rel, "reason": "Drive abweichend → lokal aktualisieren"})
                if not dry_run:
                    _do_pull(backend, re, local_root, sname, rel, l_files)
            else:
                lm, rm = float(le["mtime"]), float(re.get("mtime", 0.0))
                win = ("ask" if abs(lm - rm) <= 5.0 else ("local" if lm > rm else "drive")) if prefer == "newer" else prefer
                if win == "local":
                    actions.append({"action": "push_update", "skill": sname, "file": rel, "reason": "Lokal neuer → Drive update"})
                    if not dry_run and root_id:
                        r_files[rel] = backend.push_file(root_id, sname, rel, le["path"], re, r_fid)
                elif win == "drive":
                    actions.append({"action": "pull_update", "skill": sname, "file": rel, "reason": "Drive neuer → lokal update"})
                    if not dry_run:
                        _do_pull(backend, re, local_root, sname, rel, l_files)
                else:
                    c = {"action": "conflict", "skill": sname, "file": rel, "local_mtime": fmt_ts(lm), "remote_mtime": str(re.get("modifiedTime", "")), "reason": "Konflikt: `--prefer local|drive|newer` nötig"}
                    actions.append(c)
                    conflicts.append(c)

        if not dry_run and root_id and (l_files or r_files):
            manifest.setdefault("skills", {})[sname] = {
                "version": extract_skill_version(local_root / sname),
                "files": {rel: {"drive_file_id": fe.get("id", ""), "drive_modified_time": fe.get("modifiedTime", ""), "size": fe.get("size", 0), "sha256": fe.get("sha256", "")} for rel, fe in sorted(r_files.items())},
            }

    if not dry_run and root_id and (any(a["action"] in {"push_create", "push_update"} for a in actions) or manifest_id is None):
        manifest["updated_at"] = fmt_ts(datetime.now(tz=timezone.utc).timestamp())
        manifest_id = backend.save_manifest(root_id, manifest, manifest_id)

    return {
        "backend": backend.name,
        "local_root": str(local_root),
        "drive_root_id": root_id,
        "direction": direction,
        "prefer": prefer,
        "dry_run": dry_run,
        "local_skills": sorted(local_skills),
        "remote_skills": sorted(remote_skills),
        "unchanged_count": unchanged,
        "actions": actions,
        "conflicts": conflicts,
        "duplicate_warnings": dups,
    }


def render_markdown_report(res: dict[str, Any]) -> str:
    tag = "DRY-RUN (nichts geändert)" if res["dry_run"] else "AUSGEFÜHRT"
    lines = [
        f"# Google Drive Skill-Sync Report ({tag})",
        "",
        f"- **Backend:** `{res['backend']}` | **Richtung:** `{res['direction']}` (`--prefer {res['prefer']}`)",
        f"- **Lokal:** `{res['local_root']}` ({len(res['local_skills'])} Skills) | **Drive:** `{res['drive_root_id'] or '<neu>'}` ({len(res['remote_skills'])} Skills)",
        f"- **Identisch:** {res['unchanged_count']} | **Aktionen:** {len(res['actions'])} | **Konflikte:** {len(res['conflicts'])}",
    ]
    if res["duplicate_warnings"]:
        lines.extend(["", "## Duplikat-Warnungen", *(f"- {w}" for w in res["duplicate_warnings"])])
    if res["actions"]:
        lines.extend(["", "| Aktion | Skill | Datei | Grund |", "|---|---|---|---|", *(f"| `{a['action']}` | `{a['skill']}` | `{a['file']}` | {a['reason']} |" for a in res["actions"])])
    else:
        lines.extend(["", "- Alles synchron — keine Änderungen nötig."])
    return "\n".join(lines) + "\n"


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        cloud, win, dfs = root / "cloud", root / "win", root / "gdrive" / DEFAULT_DRIVE_FOLDER
        s1 = cloud / "demo-skill"
        (s1 / "scripts").mkdir(parents=True)
        (s1 / "__pycache__").mkdir()
        (s1 / "__pycache__" / "j.pyc").write_bytes(b"pyc")
        (s1 / "SKILL.md").write_text("---\nname: demo-skill\nmetadata:\n  version: 1.0-DE\n---\n# Demo\n", encoding="utf-8")
        (s1 / "scripts" / "tool.py").write_text("print('v1')\n", encoding="utf-8")

        fs = FilesystemDriveBackend(dfs)
        assert not dfs.exists() and len(plan_and_execute_sync(fs, cloud, "push", dry_run=True)["actions"]) == 2
        assert not dfs.exists()
        assert len(plan_and_execute_sync(fs, cloud, "push", dry_run=False)["actions"]) == 2
        assert not (dfs / "demo-skill" / "__pycache__").exists() and (dfs / MANIFEST_NAME).is_file()
        idem = plan_and_execute_sync(fs, cloud, "push", dry_run=False)
        assert idem["actions"] == [] and idem["unchanged_count"] == 2

        assert len(plan_and_execute_sync(fs, win, "pull", dry_run=False)["actions"]) == 2
        wt = win / "demo-skill" / "scripts" / "tool.py"
        wt.write_text("print('v2-win')\n", encoding="utf-8")
        os.utime(wt, (2000000000.0, 2000000000.0))
        assert len(plan_and_execute_sync(fs, win, "sync", "ask", dry_run=False)["conflicts"]) == 1
        assert [a["action"] for a in plan_and_execute_sync(fs, win, "sync", "newer", dry_run=False)["actions"]] == ["push_update"]
        assert [a["action"] for a in plan_and_execute_sync(fs, cloud, "pull", dry_run=False)["actions"]] == ["pull_update"]
        assert (s1 / "scripts" / "tool.py").read_text(encoding="utf-8") == "print('v2-win')\n"

        class MockCli(GDriveCliBackend):
            def __init__(self) -> None:
                self.name, self.drive_folder_name, self.exe = "mock", DEFAULT_DRIVE_FOLDER, "mock"
                self._folder_cache, self.updates, self.uploads = {}, [], []
                self._nodes: dict[str, dict[str, Any]] = {"root": {"id": "root", "name": "root", "mimeType": FOLDER_MIME, "children": []}}
                self._blobs: dict[str, bytes] = {}
                self._seq = 1

            def _run_json(self, args: list[str]) -> Any:
                ns, cmd = args[0], args[1]
                if ns == "readonly" and cmd == "search":
                    nm = args[args.index("--name-exact") + 1]
                    return [c for c in self._nodes["root"]["children"] if c["name"] == nm and c["mimeType"] == FOLDER_MIME]
                if ns == "readonly" and cmd == "ls":
                    return list(self._nodes.get(args[2], {}).get("children", []))
                if ns == "readonly" and cmd == "info":
                    return self._nodes.get(args[2], {})
                if ns == "mutate" and cmd == "mkdir":
                    self._seq += 1
                    nid = f"id-{self._seq}"
                    node = {"id": nid, "name": args[2], "mimeType": FOLDER_MIME, "modifiedTime": "2026-11-18T12:00:00Z", "children": []}
                    self._nodes[nid] = node
                    self._nodes[args[args.index("--parent") + 1]]["children"].append(node)
                    return self._parse_cli_output(f"Created folder: {args[2]} (ID: {nid})")
                if ns == "mutate" and cmd == "upload":
                    self._seq += 1
                    nid, fp = f"id-{self._seq}", pathlib.Path(args[2])
                    data = fp.read_bytes()
                    node = {"id": nid, "name": fp.name, "mimeType": "text/plain", "modifiedTime": "2026-11-18T12:00:01Z", "size": str(len(data))}
                    self._blobs[nid] = data
                    self._nodes[nid] = node
                    self._nodes[args[args.index("--parent") + 1]]["children"].append(node)
                    self.uploads.append(fp.name)
                    return self._parse_cli_output(f"Uploaded: {fp.name} (ID: {nid})")
                if ns == "mutate" and cmd == "update":
                    fid, data = args[2], pathlib.Path(args[3]).read_bytes()
                    self._blobs[fid] = data
                    self.updates.append(fid)
                    self._nodes[fid]["modifiedTime"], self._nodes[fid]["size"] = "2026-11-18T12:05:00Z", str(len(data))
                    return {"id": fid, "kind": "drive#file", "name": self._nodes[fid]["name"]}
                raise AssertionError(args)

            def _download_file(self, file_id: str, out_path: pathlib.Path) -> None:
                out_path.write_bytes(self._blobs[file_id])

        mc = MockCli()
        assert len(plan_and_execute_sync(mc, cloud, "push", dry_run=False)["actions"]) == 2
        assert mc.uploads.count("SKILL.md") == 1 and mc.uploads.count("tool.py") == 1
        (s1 / "scripts" / "tool.py").write_text("print('v3')\n", encoding="utf-8")
        up_n = len(mc.uploads)
        assert [a["action"] for a in plan_and_execute_sync(mc, cloud, "push", dry_run=False)["actions"]] == ["push_update"]
        assert len(mc.uploads) == up_n and len(mc.updates) >= 2
        idem_mc = plan_and_execute_sync(mc, cloud, "sync", dry_run=True)
        assert idem_mc["actions"] == [] and idem_mc["unchanged_count"] == 2

    print("OK: sync_skills.py Selbsttest bestanden.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Duplikatfreier Google-Drive-Sync für Antigravity-Skills.")
    p.add_argument("--direction", choices=("sync", "push", "pull"), default="sync", help="sync, push oder pull")
    p.add_argument("--prefer", choices=("ask", "newer", "local", "drive"), default="ask", help="Konfliktstrategie")
    p.add_argument("--skill", help="Nur einen Skill abgleichen")
    p.add_argument("--local-skills", default=str(pathlib.Path.home() / ".gemini" / "skills"), help="Lokaler Skill-Ordner")
    p.add_argument("--drive-folder", default=DEFAULT_DRIVE_FOLDER, help="Drive-Ordnername")
    p.add_argument("--backend", choices=("auto", "gdrive", "fs"), default="auto", help="auto, gdrive oder fs")
    p.add_argument("--drive-dir", help="Pfad zu Google Drive für Desktop (--backend fs)")
    p.add_argument("--dry-run", action="store_true", help="Nur Plan anzeigen")
    p.add_argument("--json", action="store_true", help="JSON-Ausgabe")
    p.add_argument("--self-test", action="store_true", help="Selbsttest")
    a = p.parse_args()
    if a.self_test:
        return run_self_test()
    try:
        res = plan_and_execute_sync(select_backend(a.backend, a.drive_folder, a.drive_dir), pathlib.Path(a.local_skills).expanduser(), a.direction, a.prefer, a.skill, a.dry_run)
    except RuntimeError as exc:
        print(f"FEHLER: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2) if a.json else render_markdown_report(res), end="")
    return 2 if res["conflicts"] and not a.dry_run and a.prefer == "ask" else 0


if __name__ == "__main__":
    raise SystemExit(main())

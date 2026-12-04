#!/usr/bin/env python3
"""Universeller Web-, Bilder-, Dokument- und 100-%-YouTube-Transkript-Extraktor."""

import sys

sys.dont_write_bytecode = True
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import argparse
import datetime
import hashlib
import html as html_lib
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

DOC_EXTENSIONS = (".pdf", ".docx", ".pptx", ".xlsx", ".doc", ".ppt", ".xls")

GATE_HTML_MARKERS = (
    ('class="cf-turnstile"', "blocked_captcha", "Cloudflare Turnstile CAPTCHA erkannt"),
    ("challenges.cloudflare.com/turnstile", "blocked_captcha", "Cloudflare Turnstile Challenge erkannt"),
    ('class="g-recaptcha"', "blocked_captcha", "Google reCAPTCHA erkannt"),
    ("hcaptcha.com/1/api.js", "blocked_captcha", "hCaptcha erkannt"),
    ('class="h-captcha"', "blocked_captcha", "hCaptcha erkannt"),
    ("captcha-delivery.com", "blocked_captcha", "DataDome CAPTCHA erkannt"),
    ("attention required! | cloudflare", "blocked_captcha", "Cloudflare-Sicherheitsprüfung erkannt"),
)

GATE_SHORT_PAGE_MARKERS = (
    ("just a moment...", "blocked_captcha", "Cloudflare-Warteseite erkannt"),
    ("verify you are human", "blocked_captcha", "Bot-Schutz / Human-Verification erkannt"),
    ("enable javascript and cookies to continue", "blocked_captcha", "Browser-Challenge erkannt"),
    ("subscribe to continue reading", "blocked_paywall", "Paywall erkannt"),
    ("sign in to continue", "blocked_auth", "Login-Sperre erkannt"),
)


def detect_exports_root() -> Path:
    env_dir = os.environ.get("AGY_WEB_READER_EXPORTS")
    if env_dir:
        return Path(env_dir).expanduser()

    gemini_home = Path(os.environ.get("AGY_GEMINI_HOME") or (Path.home() / ".gemini"))
    for candidate in (gemini_home / "GEMINI.md", gemini_home / "config" / "GEMINI.md"):
        if not candidate.is_file():
            continue
        text = candidate.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r"`([^`\r\n]+)`", text):
            raw = match.group(1).strip()
            if len(raw) < 3:
                continue
            p = Path(raw).expanduser()
            if p.is_dir():
                return p / "exports" / "web-reader"
    return Path(tempfile.gettempdir()) / "web-reader-exports"


def slugify(text: str, max_len: int = 48) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", text).strip("-_").lower()
    return (cleaned[:max_len] or "export").strip("-")


def format_ts(seconds: float) -> str:
    total = max(0, int(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"


def extract_youtube_id(url: str) -> str | None:
    parsed = urlparse(url.strip())
    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    if host == "youtu.be":
        vid = parsed.path.strip("/").split("/")[0]
        return vid or None
    if host in ("youtube.com", "m.youtube.com", "music.youtube.com", "youtube-nocookie.com"):
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]
        for prefix in ("/shorts/", "/live/", "/embed/", "/v/"):
            if parsed.path.startswith(prefix):
                part = parsed.path[len(prefix) :].split("/")[0]
                return part or None
    return None


def detect_url_type(url: str, content_type: str = "") -> str:
    if extract_youtube_id(url):
        return "youtube"
    ct = content_type.lower()
    if "application/pdf" in ct or "officedocument" in ct or "msword" in ct:
        return "doc"
    path_lower = urlparse(url).path.lower()
    if any(path_lower.endswith(ext) for ext in DOC_EXTENSIONS):
        return "doc"
    return "web"


def detect_access_gate(status_code: int, html: str) -> tuple[str, str] | None:
    low = html.lower()
    for marker, code, msg in GATE_HTML_MARKERS:
        if marker in low:
            return code, msg

    if status_code in (401, 403, 429, 451) or len(html) < 15000:
        for marker, code, msg in GATE_SHORT_PAGE_MARKERS:
            if marker in low:
                return code, msg

    if status_code == 401:
        return "blocked_auth", "HTTP 401 (Anmeldung erforderlich)"
    if status_code == 403 and len(html) < 15000:
        return "blocked_auth", "HTTP 403 (Zugriff blockiert / Bot-Schutz)"
    if status_code == 429:
        return "blocked_captcha", "HTTP 429 (Rate-Limit erreicht)"
    if status_code == 451:
        return "blocked_paywall", "HTTP 451 (Rechtlich / regional blockiert)"
    return None


def _parse_ts_to_seconds(ts_str: str) -> float:
    parts = ts_str.replace(",", ".").split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return 0.0


def parse_vtt_to_segments(vtt_text: str) -> list[dict]:
    segments: list[dict] = []
    seen_recent: list[str] = []
    cur_start: float | None = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal cur_start, buf
        if cur_start is None or not buf:
            cur_start = None
            buf = []
            return
        raw = " ".join(buf)
        clean = re.sub(r"<[^>]+>", "", raw)
        clean = html_lib.unescape(clean)
        clean = re.sub(r"\s+", " ", clean).strip()
        if clean and clean not in seen_recent[-3:]:
            segments.append({"start": cur_start, "text": clean})
            seen_recent.append(clean)
        cur_start = None
        buf = []

    ts_re = re.compile(
        r"^(\d{1,2}:\d{2}:\d{2}[.,]\d{3}|\d{1,2}:\d{2}[.,]\d{3})\s+-->\s+(\d{1,2}:\d{2}:\d{2}[.,]\d{3}|\d{1,2}:\d{2}[.,]\d{3})"
    )
    for line in vtt_text.splitlines():
        s = line.strip()
        if not s:
            flush()
            continue
        if s.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")):
            continue
        m = ts_re.match(s)
        if m:
            flush()
            cur_start = _parse_ts_to_seconds(m.group(1))
            continue
        if cur_start is not None and not s.isdigit():
            buf.append(s)
    flush()
    return segments


def _group_segments_to_markdown(segments: list[dict], chunk_seconds: int = 45) -> str:
    if not segments:
        return "_Kein Transkript-Text vorhanden._"
    lines: list[str] = []
    bucket_start = segments[0]["start"]
    bucket_texts: list[str] = []
    for seg in segments:
        if seg["start"] - bucket_start >= chunk_seconds and bucket_texts:
            lines.append(f"**[{format_ts(bucket_start)}]** " + " ".join(bucket_texts))
            bucket_start = seg["start"]
            bucket_texts = [seg["text"]]
        else:
            bucket_texts.append(seg["text"])
    if bucket_texts:
        lines.append(f"**[{format_ts(bucket_start)}]** " + " ".join(bucket_texts))
    return "\n\n".join(lines)


def fetch_youtube(url: str, langs: list[str], use_whisper: bool = False) -> dict:
    import yt_dlp
    from youtube_transcript_api import YouTubeTranscriptApi

    vid = extract_youtube_id(url)
    if not vid:
        return {"status": "error", "error": "Ungültige YouTube-URL"}

    meta = {"title": vid, "uploader": "-", "duration": 0, "duration_string": "-", "chapters": [], "webpage_url": url}
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(url, download=False) or {}
            meta = {
                "title": info.get("title") or vid,
                "uploader": info.get("uploader") or info.get("channel") or "-",
                "duration": info.get("duration") or 0,
                "duration_string": info.get("duration_string") or format_ts(info.get("duration") or 0),
                "chapters": info.get("chapters") or [],
                "webpage_url": info.get("webpage_url") or url,
            }
    except Exception:
        pass

    segments: list[dict] = []
    engine = ""
    used_lang = ""

    # Stage YT-1: youtube-transcript-api
    try:
        ytt = YouTubeTranscriptApi()
        tlist = ytt.list(vid)
        chosen = None
        try:
            chosen = tlist.find_manually_created_transcript(langs)
        except Exception:
            try:
                chosen = tlist.find_generated_transcript(langs)
            except Exception:
                for tr in tlist:
                    chosen = tr
                    break
        if chosen is not None:
            fetched = chosen.fetch()
            raw_snips = getattr(fetched, "snippets", fetched)
            for sn in raw_snips:
                st = getattr(sn, "start", None) if not isinstance(sn, dict) else sn.get("start", 0.0)
                tx = getattr(sn, "text", None) if not isinstance(sn, dict) else sn.get("text", "")
                tx = re.sub(r"\s+", " ", str(tx or "")).strip()
                if tx:
                    segments.append({"start": float(st or 0.0), "text": tx})
            if segments:
                engine = "youtube-transcript-api"
                used_lang = getattr(chosen, "language_code", "auto")
    except Exception:
        segments = []

    # Stage YT-2: yt-dlp subtitle fallback
    if not segments:
        with tempfile.TemporaryDirectory() as td:
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "skip_download": True,
                "writesubtitles": True,
                "writeautomaticsub": True,
                "subtitleslangs": langs + ["en", "de"],
                "subtitlesformat": "vtt",
                "outtmpl": str(Path(td) / "%(id)s.%(ext)s"),
            }
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                vtts = sorted(Path(td).glob("*.vtt"))
                if vtts:
                    segments = parse_vtt_to_segments(vtts[0].read_text(encoding="utf-8", errors="replace"))
                    if segments:
                        engine = "yt-dlp-subtitles"
                        used_lang = vtts[0].stem.split(".")[-1]
            except Exception:
                pass

    # Stage YT-3: faster-whisper offline fallback
    if not segments and use_whisper:
        from faster_whisper import WhisperModel

        with tempfile.TemporaryDirectory() as td:
            audio_tmpl = str(Path(td) / "audio.%(ext)s")
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "format": "bestaudio/best",
                "outtmpl": audio_tmpl,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            audio_files = [p for p in Path(td).iterdir() if p.is_file()]
            if audio_files:
                try:
                    model = WhisperModel("small", device="auto", compute_type="int8")
                except Exception:
                    model = WhisperModel("small", device="cpu", compute_type="int8")
                segs_iter, info = model.transcribe(str(audio_files[0]), vad_filter=True)
                for s in segs_iter:
                    tx = s.text.strip()
                    if tx:
                        segments.append({"start": float(s.start), "text": tx})
                engine = "faster-whisper"
                used_lang = getattr(info, "language", "auto")

    if not segments:
        return {
            "status": "no_transcript",
            "title": meta["title"],
            "url": meta["webpage_url"],
            "error": "Keine Untertitel verfügbar. Starte erneut mit `--whisper` für lokale Offline-Transkription.",
        }

    last_ts = format_ts(segments[-1]["start"])
    header = [
        f"# {meta['title']}",
        "",
        f"- **Quelle:** {meta['webpage_url']}",
        f"- **Kanal:** {meta['uploader']} | **Dauer:** {meta['duration_string']} | **Letzter Zeitstempel:** {last_ts}",
        f"- **Engine:** `{engine}` | **Sprache:** `{used_lang}` | **Segmente:** {len(segments)}",
        "",
    ]
    if meta["chapters"]:
        header.append("## Kapitel")
        for ch in meta["chapters"]:
            header.append(f"- **[{format_ts(ch.get('start_time', 0))}]** {ch.get('title', '-')}")
        header.append("")
    header.append("## Vollständiges Transkript (100 %)")
    header.append("")
    header.append(_group_segments_to_markdown(segments))

    return {
        "status": "ok",
        "url_type": "youtube",
        "engine": engine,
        "title": meta["title"],
        "url": meta["webpage_url"],
        "language": used_lang,
        "segments_count": len(segments),
        "last_timestamp": last_ts,
        "markdown": "\n".join(header).strip() + "\n",
        "images": [],
    }


def fetch_document(url: str) -> dict:
    import httpx
    from markitdown import MarkItDown

    with httpx.Client(follow_redirects=True, timeout=30, headers={"User-Agent": USER_AGENT}) as client:
        resp = client.get(url)
        if resp.status_code >= 400:
            gate = detect_access_gate(resp.status_code, resp.text[:15000])
            if gate:
                return {"status": gate[0], "url": url, "error": gate[1]}
            return {"status": "error", "url": url, "error": f"HTTP {resp.status_code}"}
        if len(resp.content) > 50 * 1024 * 1024:
            return {"status": "error", "url": url, "error": "Dokument größer als 50 MB Limit"}

        suffix = Path(urlparse(url).path).suffix or ".pdf"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tf:
            tf.write(resp.content)
            tmp_path = Path(tf.name)
        try:
            res = MarkItDown().convert(str(tmp_path))
            md = (res.text_content or "").strip()
        finally:
            tmp_path.unlink(missing_ok=True)

    return {
        "status": "ok",
        "url_type": "doc",
        "engine": "markitdown",
        "title": Path(urlparse(url).path).name or "Dokument",
        "url": url,
        "markdown": f"# {Path(urlparse(url).path).name or 'Dokument'}\n\n- **Quelle:** {url}\n\n{md}\n",
        "images": [],
    }


def extract_image_candidates(html: str, base_url: str) -> list[dict]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    seen: set[str] = set()
    candidates: list[dict] = []

    def add_url(raw_url: str, alt: str = "") -> None:
        if not raw_url:
            return
        raw_url = raw_url.strip()
        if raw_url.startswith("data:"):
            return
        full = urljoin(base_url, raw_url)
        low = full.lower()
        if any(bad in low for bad in (".svg", ".ico", "pixel", "spacer", "1x1", "favicon")):
            return
        if full not in seen:
            seen.add(full)
            candidates.append({"url": full, "alt": alt.strip()})

    og = soup.find("meta", property="og:image")
    if og and og.get("content"):
        add_url(og["content"], "og:image")

    containers = soup.select("article, main") or [soup]
    for container in containers:
        for img in container.find_all("img"):
            src = img.get("src") or img.get("data-src") or img.get("data-lazy-src") or ""
            if not src and img.get("srcset"):
                parts = [p.strip().split(" ")[0] for p in img["srcset"].split(",") if p.strip()]
                if parts:
                    src = parts[-1]
            add_url(src, img.get("alt") or "")
    return candidates


def download_images(candidates: list[dict], out_dir: Path, max_images: int = 8) -> list[dict]:
    import httpx
    from PIL import Image

    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[dict] = []
    with httpx.Client(follow_redirects=True, timeout=15, headers={"User-Agent": USER_AGENT}) as client:
        for cand in candidates:
            if len(saved) >= max_images:
                break
            try:
                resp = client.get(cand["url"])
                if resp.status_code != 200 or len(resp.content) > 10 * 1024 * 1024:
                    continue
                with Image.open(io.BytesIO(resp.content)) as im:
                    w, h = im.size
                    if w < 200 or h < 200:
                        continue
                    fmt = (im.format or "PNG").lower()
                    ext = "jpg" if fmt == "jpeg" else fmt
                    fname = f"img_{len(saved) + 1:02d}.{ext}"
                    fpath = out_dir / fname
                    fpath.write_bytes(resp.content)
                    saved.append(
                        {
                            "path": str(fpath),
                            "url": cand["url"],
                            "alt": cand["alt"],
                            "width": w,
                            "height": h,
                        }
                    )
            except Exception:
                continue
    return saved


def process_html(
    html: str,
    url: str = "https://local.chrome-beta/",
    download_imgs: bool = False,
    max_images: int = 8,
    img_dir: Path | None = None,
    engine: str = "trafilatura-html",
) -> dict:
    import trafilatura
    from bs4 import BeautifulSoup

    gate = detect_access_gate(200, html)
    if gate:
        return {"status": gate[0], "url": url, "error": gate[1]}

    title = urlparse(url).netloc or "Webseite"
    meta = trafilatura.extract_metadata(html)
    if meta and meta.title:
        title = meta.title

    extracted = trafilatura.extract(
        html,
        output_format="markdown",
        include_links=True,
        include_tables=True,
        include_images=True,
    )
    md = (extracted or "").strip()
    if not md:
        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        md = soup.get_text("\n", strip=True)

    if not md:
        return {"status": "error", "url": url, "error": "Kein verwertbarer Text im HTML gefunden."}

    images: list[dict] = []
    if download_imgs and img_dir is not None:
        cands = extract_image_candidates(html, url)
        images = download_images(cands, img_dir, max_images=max_images)

    out_lines = [f"# {title}", "", f"- **Quelle:** {url}", f"- **Engine:** `{engine}`", "", md]
    if images:
        out_lines.extend(["", "## Heruntergeladene Bilder"])
        for im in images:
            out_lines.append(f"- `{im['path']}` ({im['width']}x{im['height']} px) — {im['alt'] or im['url']}")

    return {
        "status": "ok",
        "url_type": "web",
        "engine": engine,
        "title": title,
        "url": url,
        "markdown": "\n".join(out_lines).strip() + "\n",
        "images": images,
    }


def fetch_web(
    url: str,
    download_imgs: bool = False,
    max_images: int = 8,
    img_dir: Path | None = None,
) -> dict:
    import httpx

    try:
        with httpx.Client(follow_redirects=True, timeout=20, headers={"User-Agent": USER_AGENT}) as client:
            resp = client.get(url)
            ct = resp.headers.get("content-type", "")
            if detect_url_type(url, ct) == "doc":
                return fetch_document(url)
            gate = detect_access_gate(resp.status_code, resp.text)
            if gate:
                return {"status": gate[0], "url": str(resp.url), "error": gate[1]}
            res = process_html(
                resp.text,
                url=str(resp.url),
                download_imgs=download_imgs,
                max_images=max_images,
                img_dir=img_dir,
                engine="trafilatura",
            )
            if res.get("status") != "ok" or len(res.get("markdown", "")) < 250:
                return {
                    "status": "needs_chrome_beta",
                    "url": str(resp.url),
                    "error": (
                        "Seite benötigt JavaScript oder deine eingeloggte Browser-Session — "
                        "bitte direkt über deinen laufenden Google Chrome Beta (chrome-devtools MCP) "
                        "im echten Tab öffnen/auslesen und optional mit --html-file übergeben."
                    ),
                }
            return res
    except Exception as exc:
        return {
            "status": "needs_chrome_beta",
            "url": url,
            "error": (
                f"HTTP-Abruf fehlgeschlagen ({exc}) — bitte direkt über deinen laufenden "
                "Google Chrome Beta (chrome-devtools MCP) im echten Tab öffnen/auslesen."
            ),
        }


def copy_to_clipboard(text: str) -> bool:
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "$input | Set-Clipboard"],
            input=text,
            text=True,
            encoding="utf-8",
            timeout=10,
            check=False,
        )
        return res.returncode == 0
    except Exception:
        return False


class TestWebMediaReader(unittest.TestCase):
    def test_youtube_id_and_url_type(self) -> None:
        self.assertEqual(extract_youtube_id("https://www.youtube.com/watch?v=jNQXAC9IVRw"), "jNQXAC9IVRw")
        self.assertEqual(extract_youtube_id("https://youtu.be/jNQXAC9IVRw?t=5"), "jNQXAC9IVRw")
        self.assertEqual(extract_youtube_id("https://www.youtube.com/shorts/abcDEF12345"), "abcDEF12345")
        self.assertEqual(detect_url_type("https://youtu.be/jNQXAC9IVRw"), "youtube")
        self.assertEqual(detect_url_type("https://example.com/paper.pdf"), "doc")
        self.assertEqual(detect_url_type("https://example.com/article"), "web")

    def test_vtt_dedup(self) -> None:
        vtt = (
            "WEBVTT\n\n"
            "00:00:01.000 --> 00:00:03.000\n<c>Hallo Welt</c>\n\n"
            "00:00:03.000 --> 00:00:05.000\nHallo Welt\n\n"
            "00:00:05.000 --> 00:00:07.000\nZweiter Satz\n"
        )
        segs = parse_vtt_to_segments(vtt)
        self.assertEqual(len(segs), 2)
        self.assertEqual(segs[0]["text"], "Hallo Welt")
        self.assertEqual(segs[1]["text"], "Zweiter Satz")

    def test_gate_detection(self) -> None:
        self.assertIsNotNone(detect_access_gate(403, '<div class="cf-turnstile"></div>'))
        self.assertIsNotNone(detect_access_gate(200, "<html><title>Just a moment...</title></html>"))
        long_article = "<html><body>" + ("x" * 20000) + "This article explains how reCAPTCHA works.</body></html>"
        self.assertIsNone(detect_access_gate(200, long_article))

    def test_image_candidates_and_pillow_filter(self) -> None:
        from PIL import Image

        html = (
            '<html><head><meta property="og:image" content="/hero.png"></head>'
            '<body><article><img src="data:image/png;base64,AAA"><img src="/icon.svg">'
            '<img src="/photo.jpg" alt="Foto"></article></body></html>'
        )
        cands = extract_image_candidates(html, "https://example.com/post")
        urls = [c["url"] for c in cands]
        self.assertEqual(urls, ["https://example.com/hero.png", "https://example.com/photo.jpg"])

        small_buf = io.BytesIO()
        Image.new("RGB", (50, 50)).save(small_buf, format="PNG")
        with Image.open(io.BytesIO(small_buf.getvalue())) as im:
            self.assertTrue(im.size[0] < 200)

    def test_html_file_processing(self) -> None:
        sample_html = (
            "<html><head><title>Chrome Beta Tab</title></head>"
            "<body><article><h1>Hallo Chrome Beta</h1>"
            "<p>Dies ist ein gerenderter Absatz aus einem echten Browser-Tab.</p></article></body></html>"
        )
        res = process_html(sample_html, url="https://example.com/tab")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["engine"], "trafilatura-html")
        self.assertIn("gerenderter Absatz", res["markdown"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Web-, Bilder-, Dokument- & YouTube-Media-Reader")
    parser.add_argument("url", nargs="?", help="Ziel-URL")
    parser.add_argument("--mode", choices=["auto", "fast", "html", "youtube", "doc"], default="auto")
    parser.add_argument("--html-file", help="Gerendertes HTML aus echtem Chrome Beta Tab")
    parser.add_argument("--base-url", help="Basis-URL für relative Links/Bilder bei --html-file")
    parser.add_argument("--lang", default="de,en", help="Sprach-Priorität für YouTube (z. B. de,en)")
    parser.add_argument("--images", action="store_true", help="Relevante Inhaltsbilder lokal herunterladen")
    parser.add_argument("--max-images", type=int, default=8, help="Maximale Anzahl Bilder")
    parser.add_argument("--whisper", action="store_true", help="Offline faster-whisper Fallback für YouTube")
    parser.add_argument("--export", action="store_true", help="Paket unter exports/web-reader/ speichern")
    parser.add_argument("--clipboard", action="store_true", help="Markdown in Windows-Zwischenablage kopieren")
    parser.add_argument("--stdout-limit", type=int, default=20000, help="Zeichenlimit für direkte Ausgabe (0=unbegrenzt)")
    parser.add_argument("--json", action="store_true", help="Strukturierte JSON-Ausgabe")
    parser.add_argument("--self-test", action="store_true", help="Offline-Selbsttest ausführen")
    args = parser.parse_args()

    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestWebMediaReader)
        res = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if res.wasSuccessful() else 1

    if not args.url and not args.html_file:
        parser.print_help()
        return 1

    ref_url = args.base_url or args.url or "https://local.chrome-beta/"
    langs = [x.strip() for x in args.lang.split(",") if x.strip()] or ["de", "en"]
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    url_hash = hashlib.sha256(ref_url.encode("utf-8")).hexdigest()[:6]
    export_dir = detect_exports_root() / f"{ts}_{slugify(urlparse(ref_url).netloc)}_{url_hash}"
    img_dir = export_dir / "images" if args.images else None

    if args.html_file:
        html_path = Path(args.html_file)
        if not html_path.is_file():
            print(f"[ERROR] HTML-Datei nicht gefunden: {html_path}", file=sys.stderr)
            return 1
        html_text = html_path.read_text(encoding="utf-8", errors="replace")
        result = process_html(
            html_text,
            url=ref_url,
            download_imgs=args.images,
            max_images=args.max_images,
            img_dir=img_dir,
        )
    else:
        url_type = detect_url_type(ref_url) if args.mode == "auto" else args.mode
        if url_type == "youtube":
            result = fetch_youtube(ref_url, langs=langs, use_whisper=args.whisper)
        elif url_type == "doc":
            result = fetch_document(ref_url)
        else:
            result = fetch_web(
                ref_url,
                download_imgs=args.images,
                max_images=args.max_images,
                img_dir=img_dir,
            )

    status = result.get("status", "error")
    if status.startswith("blocked_"):
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"[BLOCKED: {status}] {result.get('error')} — URL: {ref_url}", file=sys.stderr)
        return 2
    if status == "needs_chrome_beta":
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"[NEEDS_CHROME_BETA] {result.get('error')}", file=sys.stderr)
        return 3
    if status != "ok":
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"[ERROR: {status}] {result.get('error')}", file=sys.stderr)
        return 1

    md = result["markdown"]
    need_export = args.export or args.images or (args.stdout_limit > 0 and len(md) > args.stdout_limit)
    if need_export:
        export_dir.mkdir(parents=True, exist_ok=True)
        content_path = export_dir / "content.md"
        meta_path = export_dir / "metadata.json"
        content_path.write_text(md, encoding="utf-8")
        meta_payload = {k: v for k, v in result.items() if k != "markdown"}
        meta_payload["chars"] = len(md)
        meta_path.write_text(json.dumps(meta_payload, indent=2, ensure_ascii=False), encoding="utf-8")
        result["output_path"] = str(content_path)

    if args.clipboard:
        result["clipboard_copied"] = copy_to_clipboard(md)

    if args.json:
        out_json = dict(result)
        if args.stdout_limit > 0 and len(md) > args.stdout_limit:
            out_json["markdown_preview"] = md[:4000] + "\n\n... [gekürzt, Volltext in output_path]"
            del out_json["markdown"]
        print(json.dumps(out_json, indent=2, ensure_ascii=False))
    else:
        if args.stdout_limit > 0 and len(md) > args.stdout_limit:
            print(md[:4000])
            print(f"\n... [Gekürzt: {len(md)} Zeichen gesamt. Volltext gespeichert unter: {result.get('output_path')}]")
        else:
            print(md, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

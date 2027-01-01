# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""Clean minimal desktop window: global public social search + report.

Zero dependencies.  Serves the single-file page on 127.0.0.1 and opens
it like a native app (pywebview if installed, else Edge/Chrome
``--app`` window, else default browser).
"""
import base64
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import __version__, engine, platforms as pf, report as report_mod
from . import updates
from .app_html import HTML
from .i18n import UI

TITLE = "全球社交雷达"
_ICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
    '<rect width="1024" height="1024" rx="232" fill="#0a84ff"/>'
    '<g stroke="#fff" stroke-width="42" fill="none" '
    'stroke-linecap="round">'
    '<circle cx="512" cy="512" r="300" opacity="0.45"/>'
    '<circle cx="512" cy="512" r="190" opacity="0.7"/>'
    '<circle cx="512" cy="512" r="82"/>'
    '<path d="M512 512 L760 300"/></g>'
    '<circle cx="760" cy="300" r="46" fill="#fff"/>'
    '<circle cx="512" cy="512" r="30" fill="#fff"/></svg>')

_last_ping = time.time()


def render_html():
    return (HTML.replace("__UI_JSON__", json.dumps(UI, ensure_ascii=False))
            .replace("__ICON_SVG__", _ICON_SVG))


def history_dir():
    path = Path.home() / ".social-radar" / "reports"
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError:
        return Path.home()
    return path


def save_history(rep):
    try:
        stamp = re.sub(r"[^0-9]", "", rep["generated_at"])[:14]
        name = re.sub(r"[^\w.-]+", "_", rep["query"])[:40]
        path = history_dir() / ("%s-%s.json" % (stamp, name))
        # Privacy: history never stores a raw email / phone,
        # including inside search-link URLs.
        safe = engine.scrub_identifiers(
            json.dumps(rep, ensure_ascii=False))
        path.write_text(safe, encoding="utf-8")
        return str(path)
    except Exception:
        return ""


def load_history(limit=30):
    items = []
    try:
        files = sorted(history_dir().glob("*.json"),
                       key=lambda p: p.stat().st_mtime, reverse=True)
    except Exception:
        return items
    for path in files[:limit]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            summary = data.get("summary") or {}
            items.append({"query": data.get("query", ""),
                          "mode": data.get("mode", ""),
                          "generated_at": data.get("generated_at", ""),
                          "found": summary.get("found", 0),
                          "checked": summary.get("checked", 0),
                          "file": path.name})
        except Exception:
            continue
    return items


def handle_api(path, body):
    """Pure request handler (unit-testable). Returns (status, dict)."""
    try:
        if path == "/api/state":
            return 200, {"version": __version__,
                         "platform": "%s %s" % (platform.system(),
                                                platform.machine()),
                         "platforms": len(pf.PLATFORMS),
                         "categories": pf.CATEGORIES,
                         "regions": pf.REGIONS}
        if path == "/api/platforms":
            return 200, {"platforms": [
                {"id": p["id"], "name": p["name"],
                 "category": p["category"], "region": p["region"]}
                for p in pf.PLATFORMS]}
        if path == "/api/search":
            rep = engine.build_report(
                body.get("query", ""), mode=body.get("mode", "username"),
                scope=body.get("scope", "all"),
                with_mentions=bool(body.get("mentions", True)))
            rep["saved_to"] = save_history(rep)
            return 200, rep
        if path == "/api/demo":
            return 200, engine.demo_report()
        if path == "/api/history":
            return 200, {"items": load_history()}
        if path == "/api/export":
            rep = body.get("report") or {}
            text, ext = report_mod.export(rep, body.get("format", "md"))
            name = re.sub(r"[^\w.-]+", "_",
                          "social-radar-%s" % rep.get("query", "report"))
            return 200, {"filename": "%s.%s" % (name, ext),
                         "data_b64": base64.b64encode(
                             text.encode("utf-8")).decode()}
        if path == "/api/update":
            return 200, updates.check_software_update()
        if path == "/api/update/download":
            info = updates.check_software_update()
            if not info.get("asset"):
                raise ValueError("no download for this system yet")
            dest = updates.download_update(info["asset"])
            updates.open_path(os.path.dirname(dest))
            return 200, {"downloaded": dest}
        return 404, {"error": "not found"}
    except Exception as exc:
        return 400, {"error": str(exc)}


def make_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, body, content_type="application/json"):
            raw = body if isinstance(body, bytes) else json.dumps(
                body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            global _last_ping
            path = self.path.split("?", 1)[0]
            if path in ("/", "/index.html"):
                self._send(200, render_html().encode("utf-8"), "text/html")
            elif path == "/api/ping":
                _last_ping = time.time()
                self._send(200, {"ok": True})
            elif path in ("/api/state", "/api/platforms",
                               "/api/history", "/api/update"):
                status, payload = handle_api(path, {})
                self._send(status, payload)
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            global _last_ping
            _last_ping = time.time()
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                body = json.loads(raw.decode("utf-8"))
            except Exception:
                body = {}
            status, payload = handle_api(self.path, body)
            self._send(status, payload)

    return Handler



def _browser_candidates():
    """Edge/Chrome 可执行文件候选。

    Windows 上 Edge/Chrome 通常不在 PATH 里，只用 shutil.which 会找不到，
    然后误跳默认浏览器；必须查 Program Files / LOCALAPPDATA 固定位置。
    """
    names = []
    if sys.platform.startswith("win"):
        for root in (os.environ.get("ProgramFiles(x86)", ""),
                     os.environ.get("ProgramFiles", ""),
                     os.environ.get("LOCALAPPDATA", "")):
            if root:
                names += [os.path.join(
                    root, r"Microsoft\Edge\Application\msedge.exe"),
                    os.path.join(
                        root, r"Google\Chrome\Application\chrome.exe")]
        names += ["msedge", "chrome"]
    elif sys.platform == "darwin":
        names += ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "microsoft-edge", "google-chrome"]
    else:
        names += ["microsoft-edge", "google-chrome", "google-chrome-stable",
                  "chromium", "chromium-browser", "brave-browser"]
    found = []
    for name in names:
        try:
            path = name if os.path.isfile(name) else shutil.which(name)
        except Exception:
            path = None
        if path and path not in found:
            found.append(path)
    return found


def _open_window(url):
    try:
        import webview
        webview.create_window(TITLE, url, width=1180, height=840)
        webview.start()
        return True
    except Exception:
        pass
    for exe in _browser_candidates():
        # 独立 profile：已开着 Edge/Chrome 时 --app 也开独立应用窗口，
        # 不会把页面塞进已有浏览器窗口/标签页。
        profile = Path.home() / ".cache" / "social-radar" / "browser-profile"
        try:
            profile.mkdir(parents=True, exist_ok=True)
            subprocess.Popen([exe, "--app=" + url,
                              "--window-size=1180,840",
                              "--user-data-dir=" + str(profile),
                              "--no-first-run", "--disable-extensions"],
                             stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
            return False
        except Exception:
            continue
    webbrowser.open(url)
    return False

def main(argv=None):
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler())
    url = "http://127.0.0.1:%d/" % server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    global _last_ping
    started = time.time()
    _last_ping = started
    if _open_window(url):
        server.shutdown()
        return 0
    # 首次 ping 前给足冷启动时间；之后关窗 ping 停 25 秒自动退出。
    seen_ping = False
    while True:
        if _last_ping > started:
            seen_ping = True
        if seen_ping and time.time() - _last_ping > 25:
            break
        if not seen_ping and time.time() - started > 180:
            break
        time.sleep(1)
    server.shutdown()
    return 0


def self_test():
    html_text = render_html()
    assert "__UI_JSON__" not in html_text and "全球社交雷达" in html_text and "Social Radar" in html_text
    status, payload = handle_api("/api/demo", {})
    assert status == 200 and payload["summary"]["found"] >= 3, payload
    status, payload = handle_api(
        "/api/export", {"report": payload, "format": "md"})
    assert status == 200
    text = base64.b64decode(payload["data_b64"]).decode("utf-8")
    assert "octocat" in text and "GitHub" in text
    print("self-test OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

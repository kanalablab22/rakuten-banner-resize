#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
楽天バナーリサイズツール ウォッチャー

Downloads フォルダを監視して、ChatGPT/AI生成っぽい画像がダウンロードされたら
リサイズツール（index.html）をブラウザで自動的に開き、その画像を読み込ませる。

- 常駐: launchd（com.kana.banner-watcher.plist）で自動起動
- サーバー: http://localhost:8797 （127.0.0.1のみ、外部からはアクセス不可）
- 対象: PATTERNS にマッチするファイル名の画像だけ（スクショやCSVには反応しない）
"""
import http.server
import json
import re
import subprocess
import sys
import threading
import time
import mimetypes
import webbrowser
from pathlib import Path

PORT = 8797
DOWNLOADS = Path.home() / "Downloads"
TOOL_DIR = Path(__file__).resolve().parent
# 検知時に開くのはいつもの file:// のツールページ（ページ側が localhost:8797 のAPIを見に来る）
TOOL_URL = (TOOL_DIR / "index.html").as_uri()

# ==== 検知対象のファイル名パターン（大文字小文字は無視）====
# ここに追加すれば対象を増やせます
PATTERNS = [
    r"^file[_-]",                              # ChatGPT: file_0000xxxx.png
    r"^image(\s?\(\d+\))?$",                   # image.png / image (1).png
    r"^image[_-]",                             # image_xxx.png
    r"dall·e|dall-e|dalle",                    # DALL·E
    r"^generated",                             # Generated Image...
    r"^chatgpt",                               # ChatGPT Image 2026年7月2日 15_04_22.png など
    r"^assets_task",                           # ChatGPT/Sora asset
    r"^sora[_-]?",                             # Sora
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}",   # UUIDっぽい名前
]
EXTS = {".png", ".jpg", ".jpeg", ".webp"}

FILES = {}     # fid -> Path（配信用に保持）
PENDING = []   # まだページに渡していない fid
LOCK = threading.Lock()
LAST_POLL = 0.0  # ページが最後にポーリングしてきた時刻
NEXT_ID = 1


def matches(path: Path) -> bool:
    """検知対象のファイル名かどうか"""
    stem = path.stem
    # このツール自身の出力（re_xxx_1440x280.jpg など）は除外
    if re.search(r"_\d+x\d+$", stem):
        return False
    if stem.startswith(("re_", "new_")):
        return False
    return any(re.search(p, stem, re.IGNORECASE) for p in PATTERNS)


def notify(message: str):
    """デスクトップ通知（macOSのみ。Windowsは通知なしでブラウザが直接開く）"""
    if sys.platform != "darwin":
        return
    try:
        subprocess.run(
            ["osascript", "-e",
             f'display notification "{message}" with title "楽天バナーリサイズツール"'],
            capture_output=True, timeout=10,
        )
    except Exception:
        pass


def enqueue(path: Path):
    """検知した画像をキューに入れ、必要ならブラウザでツールを開く"""
    global NEXT_ID
    with LOCK:
        fid = str(NEXT_ID)
        NEXT_ID += 1
        FILES[fid] = path
        PENDING.append(fid)
    print(f"[detect] {path.name}", flush=True)
    notify(f"{path.name} を検知しました 📥 リサイズツールに送ります")
    # ページが直近6秒以内にポーリングしていれば、開いているタブが拾うので何もしない
    if time.time() - LAST_POLL > 6:
        webbrowser.open(TOOL_URL)  # macOS/Windows両対応


def watch():
    """Downloads を2秒おきにスキャン"""
    start = time.time()
    seen = set()
    while True:
        try:
            for f in DOWNLOADS.iterdir():
                if not f.is_file():
                    continue
                if f.suffix.lower() not in EXTS:
                    continue
                try:
                    st = f.stat()
                except FileNotFoundError:
                    continue
                if st.st_mtime < start or st.st_size == 0:
                    continue
                key = (f.name, int(st.st_mtime))
                if key in seen:
                    continue
                seen.add(key)
                if matches(f):
                    enqueue(f)
            # メモリ肥大防止
            if len(seen) > 5000:
                seen.clear()
        except Exception as e:
            print(f"[watch-error] {e}", flush=True)
        time.sleep(2)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(TOOL_DIR), **kwargs)

    def log_message(self, fmt, *args):
        pass  # アクセスログは出さない

    def do_GET(self):
        global LAST_POLL
        if self.path == "/api/pending":
            LAST_POLL = time.time()
            with LOCK:
                items = [
                    {"name": FILES[fid].name, "url": f"/api/file/{fid}"}
                    for fid in PENDING if FILES[fid].exists()
                ]
                PENDING.clear()
            body = json.dumps(items).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            # file:// で開いたツールページからも読めるようにする（サーバーはMac内限定）
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        m = re.match(r"^/api/file/(\d+)$", self.path)
        if m:
            path = FILES.get(m.group(1))
            if not path or not path.exists():
                self.send_error(404)
                return
            data = path.read_bytes()
            ctype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        super().do_GET()


def main():
    threading.Thread(target=watch, daemon=True).start()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"[start] watching {DOWNLOADS} / serving {TOOL_URL}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    try:
        main()
    except OSError as e:
        # ポートが使用中（多重起動など）→ 少し待ってから終了（launchdが再起動を管理）
        print(f"[fatal] {e}", flush=True)
        time.sleep(10)
        raise

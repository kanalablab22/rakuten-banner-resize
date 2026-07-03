#!/bin/bash
# 楽天バナーリサイズツール ウォッチャー（バックグラウンド起動用）
# Terminal経由で起動することでDownloadsフォルダへのアクセス権を継承する
# （webp-to-jpg-start.command と同じ方式）

# 既に動いてたら二重起動しない
if pgrep -f "27_楽天バナーリサイズツール/watcher.py" >/dev/null 2>&1; then
    exit 0
fi

# バックグラウンドでウォッチャーを起動
nohup /usr/bin/python3 "/Users/kananagai/楽天自動化ツール/27_楽天バナーリサイズツール/watcher.py" >> "$HOME/Library/Logs/banner-watcher.log" 2>&1 &

# Terminalウィンドウを閉じる
osascript -e 'tell application "Terminal" to close (every window whose name contains "banner-watcher-start")' &
exit 0

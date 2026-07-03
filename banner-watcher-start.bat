@echo off
rem 楽天バナーリサイズツール ウォッチャー起動（Windows用）
rem pythonw で黒い画面を出さずにバックグラウンド常駐する
rem ※二重起動しても、2つ目はポートが使用中のため自動で終了します

start "" pythonw "%~dp0watcher.py"
exit

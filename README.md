# 楽天バナーリサイズツール

画像を楽天バナーサイズにリサイズして、楽天RMS用に 1950KB 以下へ圧縮するブラウザツール。
ChatGPTなどからダウンロードした画像を**自動で検知してツールが開く**ウォッチャー付き。

## 機能一覧

- 📐 リサイズ: 1440×280 / 1080×210 / 1600×900 / カスタムサイズ
- ✂️ 1枚ずつ手動で位置調整（ドラッグ＋ズーム）or 中央クロップで自動処理
- 🎨 余白の色選択（白・黒・ベージュ・ピンク・楽天レッド・透明・馴染ませ）
- 🗜 楽天RMS用に指定KB以下へ自動圧縮（既定 1950KB）
- 📝 ファイル名の先頭に `re_` などのプレフィックス付与
- 📦 複数枚まとめてZIP保存
- 📥 **自動検知**: DownloadsフォルダにAI生成っぽい画像が入ると、ツールが自動で開いて画像が読み込み済みに

## 必要な環境

- **OS**: macOS または Windows
- **Python**: 3.8以上（ウォッチャー＝自動検知を使う場合のみ。手動モードはブラウザだけでOK）
- **ブラウザ**: Chrome / Edge / Safari など

## 使い方

### 自動モード（おすすめ）✨

1. ChatGPTなどから画像をダウンロードする
2. ウォッチャーが検知して、ブラウザでツールが自動で開く（画像は読み込み済み）
   - 対象のファイル名例: `ChatGPT Image 2026年7月2日 15_04_22.png` / `file_〜` / `image〜` / `DALL·E〜`
3. サイズを選ぶ → 位置を調整 → 書き出すだけ

※ ツールのタブを2枚以上開いていると、先に気づいたタブに画像が入ります。タブは1枚がおすすめ。
※ macOSでは検知時に通知が出ます。Windowsでは通知なしでブラウザが直接開きます。

### 手動モード

`index.html` をダブルクリックで開いて、画像をドラッグ＆ドロップ。
（ウォッチャーが止まっていても手動モードは普通に使えます）

## セットアップ手順（ウォッチャーの常駐）

### macOS の場合 🍎

このMacでは**設定済み**です（ログイン時に自動起動します）。

新しいMacに入れる場合:

1. このフォルダごとコピーする
2. `banner-watcher-start.command` 内のパスを新しい場所に書き換える
3. `banner-watcher-start.command` をダブルクリックして起動
   - 初回に「Downloadsフォルダへのアクセス」を聞かれたら「許可」する
4. システム設定 → 一般 → ログイン項目 → 「＋」で `banner-watcher-start.command` を追加

> ⚠️ macOSは launchd（plist）から直接起動するとDownloadsフォルダが読めません（プライバシー保護）。
> 必ず `.command` ファイル＋ログイン項目の方式を使ってください。

### Windows の場合 🪟

1. このフォルダごとWindows PCにコピーする（場所はどこでもOK）
2. Python をインストールする（未インストールの場合）
   - https://www.python.org/downloads/ から最新版をダウンロード
   - インストール時に **「Add python.exe to PATH」に必ずチェック** を入れる
3. `banner-watcher-start.bat` をダブルクリックして起動（画面には何も出ませんが裏で動いています）
4. ログイン時に自動起動させる:
   - `Win + R` キーを押して `shell:startup` と入力してEnter
   - 開いたフォルダに `banner-watcher-start.bat` の**ショートカット**をコピーする
     （.batファイルを右クリック → 「ショートカットの作成」→ できたショートカットをスタートアップフォルダへ移動）

## 停止・再起動の方法

### macOS

```bash
# 停止
pkill -f "27_楽天バナーリサイズツール/watcher.py"

# 起動（またはbanner-watcher-start.commandをダブルクリック）
open "banner-watcher-start.command"

# ログ確認
tail -f ~/Library/Logs/banner-watcher.log
```

### Windows

```bat
: 停止（コマンドプロンプトで）
taskkill /f /im pythonw.exe

: 起動
banner-watcher-start.bat をダブルクリック
```

## 設定変更

- **検知対象のファイル名を増やす/減らす**: `watcher.py` 冒頭の `PATTERNS` を編集
- **サイズの選択肢を変える**: `index.html` の `size-option` 部分を編集
- **ファイルサイズ上限**: ツール画面上でいつでも変更可能（既定 1950KB）

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| 画像をDLしてもツールが開かない | ウォッチャーが起動しているか確認（macOS: `pgrep -f watcher.py` / Windows: タスクマネージャーで pythonw.exe）。起動していなければ起動ファイルをダブルクリック |
| ツールは開くが画像が読み込まれない | ツールのタブを全部閉じてから、もう一度画像をDLしてみる |
| macOSで「Operation not permitted」ログが出る | launchd起動になっている。`.command`＋ログイン項目方式に切り替える（上記セットアップ参照） |
| Windowsで「'pythonw' は認識されていません」 | Pythonインストール時にPATHチェックを忘れている。Pythonを再インストールして「Add to PATH」にチェック |
| スクショなど普通の画像に反応してほしくない/してほしい | `watcher.py` の `PATTERNS` を調整 |

## 他の人に配るとき（Windows向け）

`楽天バナーリサイズツール_Windows版.zip` をそのままSlack等で渡せばOK。
中に非エンジニア向けのセットアップ手順（README.txt）が入っています。

ツールを更新したら、`配布用_Windows/` に index.html / watcher.py をコピーし直してZIPを作り直すこと。

## ファイル構成

| ファイル | 役割 | OS |
|---|---|---|
| index.html | リサイズツール本体（ブラウザで動く） | 共通 |
| watcher.py | Downloads監視＋画像受け渡しサーバー（ポート8797、PC内のみ） | 共通 |
| banner-watcher-start.command | ウォッチャー起動用（ログイン項目に登録済み） | macOS |
| banner-watcher-start.bat | ウォッチャー起動用（スタートアップに登録して使う） | Windows |
| 配布用_Windows/ | 他の人に配る用の一式（README.txt入り） | Windows |
| 楽天バナーリサイズツール_Windows版.zip | ↑をZIP化したもの（これを渡す） | Windows |

## よくある質問

**Q. 画像はどこかにアップロードされますか？**
A. されません。画像はPCの中だけで処理されます（サーバーは自分のPC内限定・ポート8797）。

**Q. ウォッチャーを止めたら手動でも使えなくなりますか？**
A. 使えます。`index.html` を直接開けば手動モードとして今まで通り動きます。

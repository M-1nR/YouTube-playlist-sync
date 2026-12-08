# YouTube Playlist Sync & Auto Resume

公式のYouTube再生リスト（ラジオアーカイブなど）に新しく追加された動画を検知し、自身の再生リストへ放送回順（昇順）で自動同期するPythonスクリプトと、前回の再生位置からワンクリックで再開できるTampermonkeyスクリプトをまとめたリポジトリです。

## ファイル構成

```text
.
├── .github/workflows/sync.yml            # GitHub Actions 定期実行設定
├── sync_playlist.py                      # 再生リスト自動同期スクリプト
├── youtube-playlist-auto-resume.user.js  # 続きから自動再生用 Tampermonkey スクリプト
└── README.md
```

---

## 1. 再生リスト自動同期 (GitHub Actions)

### 特徴
- **定期自動実行**: 毎週月曜 日本時間 18:15 (UTC 09:15) にバックグラウンドで同期を実行します。
- **差分のみを追加**: 自身のリストと公式リストを比較し、未追加の動画だけを追加します。
- **放送回順（昇順）ソート**: 動画タイトルから「第〇〇旗」「第〇〇回」の数字を抽出し、古い回から順に並ぶようソートしてから追加します（過去アーカイブが一斉公開され、公開日順が機能しないケースにも対応）。

### 必要な準備
Google Cloud Console で YouTube Data API v3 を有効化し、以下を取得します。

1. OAuth 2.0 クライアント ID (`YOUTUBE_CLIENT_ID`)
2. クライアント シークレット (`YOUTUBE_CLIENT_SECRET`)
3. リフレッシュトークン (`YOUTUBE_REFRESH_TOKEN`) ※Google OAuth 2.0 Playground 等で取得（スコープ: `[https://www.googleapis.com/auth/youtube](https://www.googleapis.com/auth/youtube)`）
4. 同期元の再生リストID (`SOURCE_PLAYLIST_ID`)
5. 同期先の再生リストID (`MY_PLAYLIST_ID`)

※ プレイリストIDはURLの `list=` 以降の文字列（`PL...` など）を指定します。

### セットアップ
GitHubリポジトリの `Settings` > `Secrets and variables` > `Actions` に移動し、以下の5つの Secret を登録します。

| Name | Value |
| ---- | ----- |
| `YOUTUBE_CLIENT_ID` | 取得したクライアントID |
| `YOUTUBE_CLIENT_SECRET` | 取得したクライアントシークレット |
| `YOUTUBE_REFRESH_TOKEN` | 取得したリフレッシュトークン |
| `SOURCE_PLAYLIST_ID` | 公式の再生リストID |
| `MY_PLAYLIST_ID` | 自身の再生リストID |

### 使い方・注意点
- **自動実行**: 毎週月曜 JST 18:15 に自動実行されます。
- **手動実行**: `Actions` タブから `YouTube Playlist Sync` を選択し、`Run workflow` で任意のタイミングに実行できます。
- **APIクォータ制限**: YouTube Data API v3 の無料枠は1日あたり10,000ポイント（動画追加は1件50ポイント＝約200本/日）です。初回に200本以上の過去アーカイブを同期する場合は、クォータリセット（日本時間 17:00）後に複数日に分けて手動実行してください。

---

## 2. 続きから自動再生 (Tampermonkey)

長大な再生リストで毎回スクロールする手間を省くため、再生位置を自動記録し、専用ブックマークから1クリックで前回の続きを再開できるユーザースクリプトです。

### 特徴
- **自動保存**: 対象リストの再生中、5秒ごとに「動画ID」と「再生時間（秒）」をブラウザ内へ自動上書き保存します（データ容量は常に最新1件分のみで一定）。
- **IDの分離管理**: プレイリストIDはコード内に直書きせず、ブラウザ側のメニューから設定します。
- **1クリック再開**: 専用パラメータ付きのURLを開くだけで、前回の動画・秒数へ自動リダイレクトします。

### セットアップ
1. ブラウザに [Tampermonkey](https://www.tampermonkey.net/) を導入します。
2. リポジトリ内の `youtube-playlist-auto-resume.user.js` を開き、Tampermonkey に新規スクリプトとして登録（または `Raw` ボタンからインストール）します。
3. YouTube を開いた状態でブラウザ右上の **Tampermonkey アイコン** をクリックし、メニューから **「対象プレイリストIDを設定」** を選んで自身の再生リストID（`PL...`）を保存します。
4. ブラウザのブックマークバーに、以下の再開用URLを登録します（`<MY_PLAYLIST_ID>` は自身のIDに置換）。

```text
https://www.youtube.com/playlist?list=<MY_PLAYLIST_ID>&resume=1
```

### 使い方
1. 普通に自分の再生リストから動画を視聴します（5秒以上再生すると自動で位置が記録されます）。
2. 次回続きを聴くときは、登録した**再開用ブックマークをクリックするだけ**で前回の回・秒数から再生が始まります。

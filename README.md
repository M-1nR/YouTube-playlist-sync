# YouTube Playlist Sync

特定のYouTube再生リスト（公式ラジオアーカイブなど）に新しく追加された動画を検知し、自身の再生リストへ自動的に同期（追加）するPythonスクリプトおよびGitHub Actionsワークフローです。

公式の再生リストが「新しい順」で更新されていく場合でも、このスクリプトを経由して自身のリストにまとめることで、「古い順（公開日順）」などに並び替えての連続自動再生が可能になります。

## 概要 (Features)
- **完全自動化**: GitHub Actionsのクーロンジョブ（cron）により、毎週月曜の更新（日本時間 18:15）に合わせて自動で同期処理を実行します。
- **差分のみを追加**: 自身のリストと公式リストの動画を比較し、まだ追加されていない新しい動画だけを取得して追加します。
- **追加順序の反転**: 複数件の追加がある場合、古いものから順番に追加されるよう配列を反転させて処理します。

## 必要な環境・準備 (Prerequisites)
このワークフローを実行するには、Google Cloud ConsoleでYouTube Data API v3を有効化し、以下の情報を取得する必要があります。

1. **OAuth 2.0 クライアント ID** (`CLIENT_ID`)
2. **クライアント シークレット** (`CLIENT_SECRET`)
3. **リフレッシュトークン** (`REFRESH_TOKEN`) ※Google OAuth 2.0 Playground等を利用して取得
4. **同期元の再生リストID** (`SOURCE_PLAYLIST_ID`)
5. **同期先の再生リストID** (`MY_PLAYLIST_ID`)

※ 各プレイリストIDは、YouTubeのURL `list=` の直後から始まる文字列（`PL...` など）を指定します。

## 設定方法 (Setup)

GitHubリポジトリの `Settings` > `Secrets and variables` > `Actions` に移動し、以下の5つの Secret を登録してください。

| Name | Value |
| ---- | ----- |
| `YOUTUBE_CLIENT_ID` | 取得したクライアントID |
| `YOUTUBE_CLIENT_SECRET` | 取得したクライアントシークレット |
| `YOUTUBE_REFRESH_TOKEN` | 取得したリフレッシュトークン |
| `SOURCE_PLAYLIST_ID` | 公式の再生リストID |
| `MY_PLAYLIST_ID` | 自身の再生リストID |

## 使い方 (Usage)
Secretsの登録とファイルの配置（`.github/workflows/sync.yml` および `sync_playlist.py`）が完了すると、以下のタイミングで処理が実行されます。

- **自動実行**: 毎週月曜 日本時間の 18:15 (UTC 09:15) にバックグラウンドで実行されます。
- **手動実行**: GitHubのリポジトリ画面の `Actions` タブから `YouTube Playlist Sync` ワークフローを選択し、`Run workflow` ボタンを押すことで即座に同期テストが可能です。

# Aqua Voice Clone 開発プロジェクトまとめ

最新の開発成果と、洗練されたシステムアーキテクチャの概要をまとめました。

---

## 1. 実装済み機能 (Highlight)

### 🎨 プレミアム・フィードバック・システム
- **数値表示付き進捗バー**: 画面最下部に AI の処理状況をパーセンテージ（0-100%）で表示。
- **動的カラーテーマ**: 録音中は「Apple Red」、処理中は「Ocean Blue」へとバーの色が変化し、直感的なステータス把握が可能。
- **プレースホルダー挿入**: 録音停止直後に `...` を入力し、AI が執筆中であることをユーザーに伝達。

### ⚙️ 次世代設定ダッシュボード (Web UI)
- **AI プロンプトエンジニアリング**: ユーザーの要望を入力するだけで、GPT-4o が最適な清書プロンプトを自動生成。
- **マルチ・プロンプト管理**: SOAP、議事録、メール、ギャグ＆ラップなど、用途別のプロンプトを簡単に作成・編集・切替。
- **インテリジェント辞書**: 専門用語（医療、IT等）の読みと正解を登録し、Whisper の誤変換を強制補正。
- **アプリ制御機能**: ブラウザ上からエンジンの開始・停止、ステータス確認が可能。

### 🏗️ 堅牢なバックエンドアーキテクチャ
- **PID ベースの二重起動防止**: `process_manager.py` により、常に単一のインスタンスが動作するよう厳密に管理。
- **モジュール化**: 録音、文字起こし、清書、ペーストの各工程を独立したモジュールへ分離し、保守性を向上。
- **究極の自己診断ツール**: `diagnose.py` により、マイク、APIキー、OS権限（アクセシビリティ/入力監視）を一括チェック。

---

## 2. 最新のディレクトリ構成 (v2.0)

- `AquaVoiceLauncher.command`: ワンクリックで全環境（UI + エンジン）を立ち上げるランチャー。
- `src/`: 機能ごとに洗練されたソースコード群。
  - `main.py`: エンジンのオーケストレーター。
  - `settings_server.py`: 設定 UI サーバー（API 実装）。
  - `polisher.py`: GPT-4o による高度な文章校正。
  - `transcriber.py`: Whisper API による高精度文字起こし。
  - `bar_gui.py`: 美しいプログレスバーのフロントエンド。
  - `diagnose.py`: トラブルシューティングの要。
- `prompts/`: ユーザーが作成した AI 指示書の格納場所。
- `dictionary.json`: カスタム専門用語辞書。

---

## 3. 技術スタック

- **Language**: Python 3.10+
- **AI Engine**: OpenAI Whisper (Speech-to-Text), GPT-4o (Text Polishing)
- **UI Framework**: Vanilla JS / HTML5 / CSS3 (Settings UI), Tkinter (Progress Bar)
- **OS Integration**: AppleScript (Auto Paste), pynput (Global Hotkeys)

---

## 4. 運用・メンテナンス

- **基本操作**: `Option + Space` で思考を言葉に変え、自動でドキュメントへ流し込みます。
- **デバッグ**: 異常時は `aqua_debug.log` を確認、または `python3 src/diagnose.py` を実行してください。


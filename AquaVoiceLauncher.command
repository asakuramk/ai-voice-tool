#!/bin/bash

# スクリプトのディレクトリに移動
cd "$(dirname "$0")"

echo "------------------------------------------"
echo "  🌊 Aqua Voice Clone Launcher 🌊"
echo "------------------------------------------"
echo "システムをチェックしています..."

# Python3 の確認
if ! command -v python3 &> /dev/null
then
    echo "❌ エラー: Python3 が見つかりません。Python をインストールしてください。"
    exit 1
fi

# 環境構築スクリプト（ライブラリチェック）を実行
python3 src/setup_env.py

# 設定 UI をバックグラウンドで起動
echo "📡 ブラウザで設定画面を起動しています..."
python3 -m src.settings_ui &

# コントロール GUI を起動 (これの中でメインエンジンも自動起動されます)
echo "🎧 コントロールパネルを起動しています..."
python3 -m src.control_gui

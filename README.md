# リアルタイム株価トラッカー

日本語対応の Streamlit アプリ（`app.py`）。Yahoo Finance（日本株は `.T` を付ける）を `yfinance` で取得し、Plotly でローソク足・出来高・移動平均を表示します。

**必須ファイル**
- `app.py`（本アプリ本体）
- `requirements.txt`（依存ライブラリ）

**ローカル実行（Windows / PowerShell）**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run "C:\Users\User\Documents\パイソン（Day５）\app.py"
```

**Streamlit Community Cloud にデプロイ**
1. GitHub にリポジトリを作成して `app.py` と `requirements.txt` をプッシュします。
2. https://share.streamlit.io にログインしてリポジトリを接続します。
3. アプリを選択して起動。必要に応じてブランチやファイルパスを指定します。

**注意事項**
- `yfinance` の分足データは API 側の制限で取得できない場合があります。
- 日本株はティッカー末尾に `.T` を付けてください（例: 7203.T）。

**ファイル**
- アプリ: [app.py](app.py)
- 依存: [requirements.txt](requirements.txt)

ご希望なら、Streamlit Cloud 用の `secrets.toml` や `Procfile`（必要時）も作成します。

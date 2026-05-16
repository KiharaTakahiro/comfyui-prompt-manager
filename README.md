# comfyui-prompt-manager

## インストール

このリポジトリは `install.bat` を使って、Poetry が使える環境では `poetry install` を、Poetry がない環境ではローカル仮想環境 `.venv` を作成して `pip install -e .` を実行するようになっています。

### Poetry がある場合

1. `install.bat` を実行します。
2. `run.bat` でアプリを起動します。

### Poetry がない場合

1. `install.bat` を実行します。
   - `.venv` がなければ自動で作成します。
   - その後、依存関係と本パッケージをインストールします。
2. `run.bat` でアプリを起動します。

## 起動

- `run.bat` で実行します。
- `run.bat` は Poetry が使えるときは `poetry run` を使い、そうでない場合は `.venv\Scripts\uvicorn.exe` を使います。

## 備考

- `.venv/` は `.gitignore` に含まれています。
- Python 3.13 以上が必要です。

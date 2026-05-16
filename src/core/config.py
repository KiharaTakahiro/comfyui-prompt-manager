"""アプリケーション全体の設定値を定義するモジュール。"""

import os

# Database
DATABASE_URL = "sqlite:///./prompts.db"
"""SQLite データベースへの接続 URL。"""

# Upload
UPLOAD_DIR = "src/uploads"
"""アップロード画像の保存先ディレクトリ。"""
os.makedirs(UPLOAD_DIR, exist_ok=True)
"""ディレクトリが存在しない場合は作成する。"""

# Pagination
PAGE_SIZE = 50
"""一覧表示のページあたり件数。"""

# Templates
TEMPLATE_DIR = "src/templates"
"""Jinja2 テンプレートファイルのディレクトリ。"""

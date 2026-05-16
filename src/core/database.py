"""SQLAlchemy を使ったデータベース接続とセッション設定を管理するモジュール。"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

from .config import DATABASE_URL

# SQLAlchemy 用のエンジンを作成する。SQLite 用にスレッドチェックを無効にしている。
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# セッションを生成するファクトリ。
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# 全モデルのベースクラス。
Base = declarative_base()

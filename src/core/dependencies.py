"""FastAPI の依存性注入で使うデータベースセッションを提供するモジュール。"""

from __future__ import annotations

from sqlalchemy.orm import Session
from src.core.database import SessionLocal


def get_db() -> Session:
    """データベースセッションを生成し、処理完了後に必ずクローズするジェネレータ。

    Returns:
        Session: SQLAlchemy のデータベースセッション。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

"""タグ情報を表現する SQLAlchemy モデル定義。"""

from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text

from src.core.database import Base


class Tag(Base):
    """タグ名とカテゴリ、説明を保持するテーブル。"""
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    name_ja = Column(String)
    category = Column(String, default="unknown")
    description = Column(Text)

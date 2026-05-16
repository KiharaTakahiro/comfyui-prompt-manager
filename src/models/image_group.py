"""画像グループ情報を表現する SQLAlchemy モデル定義。"""

from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text

from src.core.database import Base


class ImageGroup(Base):
    """画像のグループを表すテーブル。タイトルと説明を保持する。"""
    __tablename__ = "image_groups"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text)

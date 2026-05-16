"""画像とタグの関連情報を表現する SQLAlchemy モデル定義。"""

from sqlalchemy import Boolean
from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer

from src.core.database import Base


class ImageTag(Base):
    """画像とタグの関連付けを保持するテーブル。

    is_negative と tag_order でタグの役割を補足する。
    """
    __tablename__ = "image_tags"

    id = Column(Integer, primary_key=True)
    image_id = Column(
        Integer,
        ForeignKey("images.id")
    )
    tag_id = Column(
        Integer,
        ForeignKey("tags.id")
    )
    is_negative = Column(Boolean, default=False)
    tag_order = Column(Integer)

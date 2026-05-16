"""画像情報を表現する SQLAlchemy モデル定義。"""

from sqlalchemy import Column
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text

from src.core.database import Base


class Image(Base):
    """画像メタデータとファイルパスを格納するテーブル。

    raw_prompt と raw_metadata は元のメタデータをそのまま JSON 形式で保持する。
    """
    __tablename__ = "images"

    id = Column(Integer, primary_key=True)
    image_group_id = Column(
        Integer,
        ForeignKey("image_groups.id")
    )
    file_path = Column(String, nullable=False)
    width = Column(Integer)
    height = Column(Integer)
    model_name = Column(String)
    sampler = Column(String)
    scheduler = Column(String)
    steps = Column(Integer)
    cfg = Column(Float)
    seed = Column(Integer)
    positive_prompt = Column(Text)
    negative_prompt = Column(Text)
    raw_prompt = Column(Text)
    raw_metadata = Column(Text)

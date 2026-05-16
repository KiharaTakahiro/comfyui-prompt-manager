"""FastAPI アプリケーションを構築するエントリポイント。

ここではモデルの読み込み、ルーターの登録、静的ファイルとアップロードディレクトリのマウントを行う。
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.core.database import Base
from src.core.database import engine
from src.core.config import UPLOAD_DIR

# モデルをインポートして、SQLAlchemy がテーブル定義を認識できるようにする。
import src.models.tag
import src.models.image
import src.models.image_group
import src.models.image_tag

# ルーターの登録
from src.routes.home import router as home_router
from src.routes.upload import router as upload_router
from src.routes.images import router as images_router
from src.routes.image_groups import router as image_groups_router
from src.routes.tags import router as tags_router

app = FastAPI(
    title="ComfyUI Prompt Manager"
)

# テーブルを自動作成する。初回起動時に DB が存在しない場合に必要。
Base.metadata.create_all(bind=engine)

# ルーターを FastAPI に登録する。
app.include_router(home_router)
app.include_router(upload_router)
app.include_router(images_router)
app.include_router(image_groups_router)
app.include_router(tags_router)

# 静的ファイルのマウント
app.mount(
    "/static",
    StaticFiles(directory="src/static"),
    name="static"
)

# アップロード画像を配信するためのパス
app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads"
)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

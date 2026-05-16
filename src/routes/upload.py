"""ファイルアップロード画面とアップロード処理を提供するルーティング。

アップロードされた画像を保存し、必要に応じて新しいグループを作成する。
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import File
from fastapi import Form
from fastapi import Request
from fastapi import UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional

from src.core.config import TEMPLATE_DIR
from src.core.dependencies import get_db
from src.models.image_group import ImageGroup
from src.services.image_service import ImageService

router = APIRouter()

templates = Jinja2Templates(directory=TEMPLATE_DIR)


@router.get("/upload")
def upload_page(
    request: Request,
    db: Session = Depends(get_db)
):
    """アップロードページを表示する。

    Args:
        request (Request): FastAPI のリクエストオブジェクト。
        db (Session): データベースセッション。

    Returns:
        TemplateResponse: アップロード画面を返却。
    """
    groups = db.query(ImageGroup).all()

    return templates.TemplateResponse(
        request=request,
        name="upload.html",
        context={
            "groups": groups
        }
    )


@router.post("/upload")
def upload(
    files: List[UploadFile] = File(...),
    image_group_id: Optional[int] = Form(None),
    new_group_title: Optional[str] = Form(None),
    new_group_description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
) -> RedirectResponse:
    """アップロードされたファイルを保存し、グループを更新する。

    Args:
        files (List[UploadFile]): アップロードされた画像ファイルのリスト。
        image_group_id (Optional[int]): 既存グループの ID。
        new_group_title (Optional[str]): 新規グループ名。
        new_group_description (Optional[str]): 新規グループの説明。
        db (Session): データベースセッション。

    Returns:
        RedirectResponse: アップロード完了後に画像一覧ページへリダイレクトする。
    """
    # 新しいグループが指定された場合は作成する
    if new_group_title:
        group = ImageGroup(
            title=new_group_title,
            description=new_group_description
        )

        db.add(group)
        db.commit()
        db.refresh(group)

        image_group_id = group.id

    # 各ファイルを保存し、メタデータをパースしてタグを登録する
    for file in files:
        ImageService.save_upload(
            db,
            file,
            image_group_id
        )

    return RedirectResponse(
        url="/images",
        status_code=303
    )

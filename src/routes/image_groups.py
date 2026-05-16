"""画像グループ関連の一覧表示と詳細表示を提供するルーティング。"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Query
from fastapi import Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from src.core.config import TEMPLATE_DIR
from src.core.dependencies import get_db
from src.models.image_group import ImageGroup
from src.models.image import Image
from src.services.image_service import ImageService

router = APIRouter()

templates = Jinja2Templates(
    directory=TEMPLATE_DIR
)


@router.get("/image-groups")
def image_group_list(
    request: Request,
    db: Session = Depends(get_db)
):
    """画像グループの一覧ページを表示する。

    Args:
        request (Request): FastAPI のリクエストオブジェクト。
        db (Session): データベースセッション。

    Returns:
        TemplateResponse: 画像グループ一覧ページ。
    """
    groups = ImageService.get_groups_with_thumbnails(db)

    return templates.TemplateResponse(
        request=request,
        name="image_groups/list.html",
        context={
            "groups": groups
        }
    )


@router.get("/image-groups/{group_id}")
def image_group_detail(
    request: Request,
    group_id: int,
    page: int = Query(1),
    db: Session = Depends(get_db)
):
    """指定した画像グループの詳細ページを表示する。

    Args:
        request (Request): FastAPI のリクエストオブジェクト。
        group_id (int): 画像グループの ID。
        page (int): 表示するページ番号。
        db (Session): データベースセッション。

    Returns:
        TemplateResponse: グループ詳細ページ。
    """
    group = db.query(ImageGroup).filter(
        ImageGroup.id == group_id
    ).first()

    images = ImageService.get_images_paginated(db, page, group_id=group_id)

    # ファイルパスを URL に変換する
    for image in images:
        image.file_path = ImageService._file_path_to_url(image.file_path)

    return templates.TemplateResponse(
        request=request,
        name="images/list.html",
        context={
            "group": group,
            "images": images,
            "page": page
        }
    )

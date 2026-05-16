"""タグ一覧、タグ詳細、タグ更新を管理するルーティング。"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from fastapi import Query
from typing import Optional

from src.core.config import TEMPLATE_DIR, PAGE_SIZE
from src.core.dependencies import get_db
from src.models.tag import Tag
from src.models.image import Image
from src.models.image_tag import ImageTag
from fastapi import Form
from fastapi.responses import RedirectResponse
from src.services.tag_service import TagService
from src.services.image_service import ImageService

router = APIRouter()

templates = Jinja2Templates(
    directory=TEMPLATE_DIR
)


@router.get("/tags")
def tag_list(
    request: Request,
    page: int = Query(1),
    db: Session = Depends(get_db)
):
    """タグ一覧ページを表示する。

    Args:
        request (Request): FastAPI のリクエストオブジェクト。
        page (int): 表示するページ番号。
        db (Session): データベースセッション。

    Returns:
        TemplateResponse: タグ一覧ページ。
    """
    tags = TagService.get_tags_paginated(db, page)

    # プレビュー用画像のパスを URL に変換する
    for item in tags:
        for image in item["preview_images"]:
            image.file_path = ImageService._file_path_to_url(image.file_path)

    return templates.TemplateResponse(
        request=request,
        name="tags/list.html",
        context={
            "tags": tags,
            "page": page
        }
    )


@router.get("/tags/{tag_id}")
def tag_detail(
    request: Request,
    tag_id: int,
    db: Session = Depends(get_db)
):
    """指定したタグの詳細ページを表示する。"""
    data = TagService.get_tag_with_images(db, tag_id)

    # 画像のパスを URL 形式に変換する
    for image in data.get("images", []):
        image.file_path = ImageService._file_path_to_url(image.file_path)

    return templates.TemplateResponse(
        request=request,
        name="tags/detail.html",
        context=data
    )


@router.post("/tags/{tag_id}/update")
def update_tag(
    tag_id: int,
    name_ja: str = Form(...),
    category: str = Form(...),
    db: Session = Depends(get_db)
):
    """タグの日本語名とカテゴリを更新する。"""
    success = TagService.update_tag(db, tag_id, name_ja, category)

    if not success:
        return RedirectResponse(
            url="/tags",
            status_code=303
        )

    return RedirectResponse(
        url=f"/tags/{tag_id}",
        status_code=303
    )

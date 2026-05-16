"""画像一覧、画像詳細、画像削除を管理するルーティング。
"""

from __future__ import annotations

import json
import os

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from fastapi import Query
from typing import Optional

from src.core.config import TEMPLATE_DIR, PAGE_SIZE
from src.core.dependencies import get_db
from src.models.image import Image
from src.models.image_tag import ImageTag
from src.services.image_service import ImageService
from src.services.workflow_parser import WorkflowParser

router = APIRouter()

templates = Jinja2Templates(
    directory=TEMPLATE_DIR
)


@router.get("/images")
def image_list(
    request: Request,
    page: int = Query(1),
    db: Session = Depends(get_db)
):
    """画像一覧をページング付きで表示する。

    Args:
        request (Request): FastAPI のリクエストオブジェクト。
        page (int): 表示するページ番号。
        db (Session): データベースセッション。

    Returns:
        TemplateResponse: 画像一覧ページ。
    """
    images = ImageService.get_images_paginated(db, page)

    # ファイルパスを URL 表示用に変換する
    for image in images:
        image.file_path = ImageService._file_path_to_url(image.file_path)

    return templates.TemplateResponse(
        request=request,
        name="images/list.html",
        context={
            "images": images,
            "page": page
        }
    )


@router.get("/images/{image_id}")
def image_detail(
    request: Request,
    image_id: int,
    db: Session = Depends(get_db)
):
    """画像の詳細ページを表示する。

    Args:
        request (Request): FastAPI のリクエストオブジェクト。
        image_id (int): 画像 ID。
        db (Session): データベースセッション。

    Returns:
        TemplateResponse: 画像詳細ページ。
    """
    image = ImageService.get_image_by_id(db, image_id)
    loras = []

    if image:
        image.file_path = ImageService._file_path_to_url(image.file_path)

        if image.raw_prompt:
            try:
                parsed_prompt = json.loads(image.raw_prompt)
                loras = parsed_prompt.get("loras", []) or []
            except json.JSONDecodeError:
                loras = []

        if not loras and image.raw_metadata:
            try:
                metadata = json.loads(image.raw_metadata)
                loras = WorkflowParser(metadata).parse().get("loras", [])
            except json.JSONDecodeError:
                loras = []

    return templates.TemplateResponse(
        request=request,
        name="images/detail.html",
        context={
            "image": image,
            "loras": loras
        }
    )


@router.post("/images/{image_id}/delete")
def delete_image(
    image_id: int,
    db: Session = Depends(get_db)
) -> RedirectResponse:
    """指定された画像を削除するエンドポイント。

    Args:
        image_id (int): 削除対象の画像 ID。
        db (Session): データベースセッション。

    Returns:
        RedirectResponse: 画像一覧ページへリダイレクト。
    """
    image = ImageService.get_image_by_id(db, image_id)

    if not image:
        return RedirectResponse(
            url="/images",
            status_code=303
        )

    ImageService.delete_image(db, image)

    return RedirectResponse(
        url="/images",
        status_code=303
    )

"""ホームページの閲覧用ルートを定義するモジュール。"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi import Request
from fastapi.templating import Jinja2Templates

from src.core.config import TEMPLATE_DIR

router = APIRouter()

templates = Jinja2Templates(directory=TEMPLATE_DIR)


@router.get("/")
def home(request: Request):
    """トップ画面を表示するエンドポイント。

    Args:
        request (Request): FastAPI のリクエストオブジェクト。

    Returns:
        TemplateResponse: ホームページのテンプレートを返却する。
    """
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={}
    )

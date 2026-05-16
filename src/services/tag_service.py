"""タグ関連の取得と更新を行うサービスモジュール。"""

from __future__ import annotations

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any

from src.models.tag import Tag
from src.models.image import Image
from src.models.image_tag import ImageTag
from src.core.config import PAGE_SIZE


class TagService:
    """タグ一覧やタグ詳細を取得するための静的メソッドを提供するクラス。"""

    @staticmethod
    def get_tags_paginated(db: Session, page: int = 1) -> List[Dict[str, Any]]:
        """ページング付きでタグ一覧とプレビュー画像を取得する。"""
        offset = (page - 1) * PAGE_SIZE

        tag_rows = (
            db.query(
                Tag,
                func.count(ImageTag.id).label("count")
            )
            .outerjoin(
                ImageTag,
                ImageTag.tag_id == Tag.id
            )
            .group_by(Tag.id)
            .order_by(
                func.count(ImageTag.id).desc()
            )
            .offset(offset)
            .limit(PAGE_SIZE)
            .all()
        )

        tags = []
        for tag, count in tag_rows:
            preview_image_tags = (
                db.query(ImageTag)
                .filter(ImageTag.tag_id == tag.id)
                .limit(3)
                .all()
            )

            preview_ids = [
                item.image_id
                for item in preview_image_tags
            ]

            preview_images = db.query(Image).filter(
                Image.id.in_(preview_ids)
            ).all()

            tags.append({
                "tag": tag,
                "count": count,
                "preview_images": preview_images
            })

        return tags

    @staticmethod
    def get_tag_with_images(db: Session, tag_id: int) -> Dict[str, Any]:
        """タグとその関連画像を取得する。"""
        tag = db.query(Tag).filter(Tag.id == tag_id).first()

        image_tags = db.query(ImageTag).filter(
            ImageTag.tag_id == tag_id
        ).all()

        image_ids = [
            item.image_id
            for item in image_tags
        ]

        images = db.query(Image).filter(
            Image.id.in_(image_ids)
        ).all()

        return {
            "tag": tag,
            "images": images,
            "count": len(images)
        }

    @staticmethod
    def update_tag(db: Session, tag_id: int, name_ja: str, category: str) -> bool:
        """タグの日本語名とカテゴリを更新する。"""
        tag = db.query(Tag).filter(Tag.id == tag_id).first()
        if not tag:
            return False

        tag.name_ja = name_ja
        tag.category = category
        db.commit()
        return True

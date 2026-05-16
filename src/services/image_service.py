"""画像アップロードと画像情報の取得 / 更新ロジックを提供するサービスモジュール。"""

from __future__ import annotations

import json
import os
import shutil

from PIL import Image as PILImage
from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi import UploadFile

from src.models.image import Image
from src.models.image_tag import ImageTag
from src.models.tag import Tag
from src.models.image_group import ImageGroup

from src.services.prompt_parser import split_prompt_tags
from src.services.workflow_parser import WorkflowParser
from src.core.config import UPLOAD_DIR, PAGE_SIZE


class ImageService:
    """画像関連の永続化処理やユーティリティをまとめたサービスクラス。"""

    @staticmethod
    def _file_path_to_url(file_path: Optional[str]) -> Optional[str]:
        """ファイルシステム上のパスを Web 表示用の URL パスに変換する。"""
        if not file_path:
            return None
        # Windows のバックスラッシュをスラッシュに置換し、src/ を / に変換する
        url_path = file_path.replace("\\", "/").replace("src/", "/")
        # 先頭に / がなければ付与する
        if not url_path.startswith("/"):
            url_path = "/" + url_path
        return url_path

    @staticmethod
    def get_images_paginated(
        db: Session,
        page: int = 1,
        group_id: Optional[int] = None
    ) -> List[Image]:
        """ページング付きで画像一覧を取得する。

        Args:
            db (Session): データベースセッション。
            page (int): ページ番号。
            group_id (Optional[int]): グループ ID による絞り込み。

        Returns:
            List[Image]: 取得した画像のリスト。
        """
        query = db.query(Image)
        if group_id:
            query = query.filter(Image.image_group_id == group_id)

        offset = (page - 1) * PAGE_SIZE
        return (
            query.order_by(Image.id.desc())
            .offset(offset)
            .limit(PAGE_SIZE)
            .all()
        )

    @staticmethod
    def get_image_by_id(db: Session, image_id: int) -> Optional[Image]:
        """ID から画像エンティティを取得する。"""
        return db.query(Image).filter(Image.id == image_id).first()

    @staticmethod
    def delete_image(db: Session, image: Image) -> None:
        """画像と関連するタグ付けデータを削除する。"""
        # 画像タグ関連テーブルのレコードを先に削除する
        db.query(ImageTag).filter(ImageTag.image_id == image.id).delete()

        # 画像ファイル本体を削除する
        if os.path.exists(image.file_path):
            os.remove(image.file_path)

        # データベースから画像情報を削除してコミット
        db.delete(image)
        db.commit()

    @staticmethod
    def save_upload(
        db: Session,
        file: UploadFile,
        image_group_id: Optional[int] = None
    ) -> Image:
        """アップロードファイルを保存し、画像情報をデータベースに登録する。"""
        save_path = os.path.join(
            UPLOAD_DIR,
            file.filename
        )

        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        pil_image = PILImage.open(save_path)
        metadata = pil_image.info

        parsed = WorkflowParser(metadata).parse()

        image = Image(
            image_group_id=image_group_id,
            file_path=save_path,
            width=parsed.get("width"),
            height=parsed.get("height"),
            model_name=parsed.get("model_name"),
            sampler=parsed.get("sampler"),
            scheduler=parsed.get("scheduler"),
            steps=parsed.get("steps"),
            cfg=parsed.get("cfg"),
            seed=parsed.get("seed"),
            positive_prompt=parsed.get("positive_prompt"),
            negative_prompt=parsed.get("negative_prompt"),
            raw_prompt=json.dumps(parsed, ensure_ascii=False),
            raw_metadata=json.dumps(metadata, ensure_ascii=False)
        )

        db.add(image)
        db.commit()
        db.refresh(image)

        # ポジティブ / ネガティブプロンプトについてタグを登録する
        ImageService.register_prompt_tags(
            db,
            image.id,
            parsed.get("positive_prompt", ""),
            False
        )

        ImageService.register_prompt_tags(
            db,
            image.id,
            parsed.get("negative_prompt", ""),
            True
        )

        return image

    @staticmethod
    def register_prompt_tags(
        db: Session,
        image_id: int,
        prompt: str,
        is_negative: bool
    ) -> None:
        """プロンプト文字列からタグを抽出して、画像に関連付ける。"""
        tags = split_prompt_tags(prompt)

        for index, tag_name in enumerate(tags):
            tag = db.query(Tag).filter(
                Tag.name == tag_name
            ).first()

            if not tag:
                tag = Tag(
                    name=tag_name,
                    name_ja=tag_name,
                    category="unknown"
                )
                db.add(tag)
                db.commit()
                db.refresh(tag)

            image_tag = ImageTag(
                image_id=image_id,
                tag_id=tag.id,
                is_negative=is_negative,
                tag_order=index
            )

            db.add(image_tag)

    @staticmethod
    def get_groups_with_thumbnails(db: Session) -> List[ImageGroup]:
        """すべての画像グループとサムネイル画像を取得する。"""
        groups = db.query(ImageGroup).all()
        for group in groups:
            thumbnail = db.query(Image).filter(
                Image.image_group_id == group.id
            ).first()
            group.thumbnail = (
                ImageService._file_path_to_url(thumbnail.file_path) if thumbnail else None
            )
        return groups

"""プロンプト文字列からタグを抽出するユーティリティ。
"""

import re


def split_prompt_tags(prompt: str):
    """プロンプトをカンマ区切りで分割し、タグのリストを返す。

    Args:
        prompt (str): 元のプロンプト文字列。

    Returns:
        list[str]: 正規化されたタグ文字列のリスト。
    """
    if not prompt:
        return []

    tags = []

    for raw in prompt.split(","):
        tag = raw.strip()

        if not tag:
            continue

        # 連続する空白を単一スペースに置換して正規化する
        tag = re.sub(r"\s+", " ", tag)

        tags.append(tag)

    return tags

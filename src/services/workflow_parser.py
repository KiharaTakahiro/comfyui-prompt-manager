"""画像メタデータからプロンプトと生成パラメータを抽出するパーサー。"""

import json


class WorkflowParser:
    """ComfyUI のワークフローエンジンメタデータを扱うパーサークラス。"""

    def __init__(self, metadata: dict):
        """WorkflowParser を初期化する。

        Args:
            metadata (dict): 画像に埋め込まれたメタデータ。
        """
        self.metadata = metadata

    def parse(self):
        """メタデータから生成プロンプトとパラメータを解析する。"""
        prompt = self.metadata.get("prompt")

        if not prompt:
            return {}

        if isinstance(prompt, str):
            prompt = json.loads(prompt)

        result = {
            "positive_prompt": "",
            "negative_prompt": "",
            "model_name": None,
            "sampler": None,
            "scheduler": None,
            "steps": None,
            "cfg": None,
            "seed": None,
            "width": None,
            "height": None,
            "loras": [],
        }

        ksampler_node = None

        for node_id, node in prompt.items():
            class_type = node.get("class_type", "")
            inputs = node.get("inputs", {})

            if class_type == "CheckpointLoaderSimple":
                # モデル名を抽出
                result["model_name"] = inputs.get("ckpt_name")

            elif class_type == "KSampler":
                # Sampler / Scheduler / ステップ数 / cfg / seed を抽出
                ksampler_node = node

                result["sampler"] = inputs.get("sampler_name")
                result["scheduler"] = inputs.get("scheduler")
                result["steps"] = inputs.get("steps")
                result["cfg"] = inputs.get("cfg")
                result["seed"] = inputs.get("seed")

            elif "lora" in class_type.lower():
                # LoRAノードを抽出
                lora_name = inputs.get("lora_name") or inputs.get("name") or inputs.get("checkpoint_name")
                lora_weight = (
                    inputs.get("weight")
                    or inputs.get("scale")
                    or inputs.get("multiplier")
                    or inputs.get("alpha")
                    or inputs.get("strength")
                )
                if lora_name:
                    result["loras"].append({
                        "name": lora_name,
                        "weight": lora_weight
                    })

            elif class_type == "EmptyLatentImage":
                # 画像サイズを抽出
                result["width"] = inputs.get("width")
                result["height"] = inputs.get("height")

        # KSampler から接続されているポジティブ / ネガティブプロンプトを解決する
        if ksampler_node:
            positive_node_id = (
                ksampler_node["inputs"]["positive"][0]
            )

            negative_node_id = (
                ksampler_node["inputs"]["negative"][0]
            )

            positive_node = prompt.get(
                str(positive_node_id),
                {}
            )

            negative_node = prompt.get(
                str(negative_node_id),
                {}
            )

            result["positive_prompt"] = (
                positive_node.get("inputs", {})
                .get("text", "")
            )

            result["negative_prompt"] = (
                negative_node.get("inputs", {})
                .get("text", "")
            )

        # プロンプトから <lora:...:weight> 形式を検出し、存在するLoRAノードに重みを補完する
        prompt_loras = []
        prompt_loras.extend(
            self._extract_loras_from_prompt_text(result["positive_prompt"])
        )
        prompt_loras.extend(
            self._extract_loras_from_prompt_text(result["negative_prompt"])
        )

        if prompt_loras:
            prompt_weight_map = {
                (lora["name"] or "").strip().lower(): lora.get("weight")
                for lora in prompt_loras
                if lora.get("name")
            }
            for lora in result["loras"]:
                name = (lora.get("name") or "").strip().lower()
                if name and lora.get("weight") is None:
                    weight = prompt_weight_map.get(name)
                    if weight is not None:
                        lora["weight"] = weight

        # 同じLoRAが重複して登録されるのを防ぐ
        unique_loras = []
        seen = set()
        for lora in result["loras"]:
            name = (lora.get("name") or "").strip().lower()
            weight = lora.get("weight")
            if weight is not None:
                try:
                    weight = float(weight)
                except (TypeError, ValueError):
                    weight = None

            key = (name, weight)
            if name and key not in seen:
                seen.add(key)
                unique_loras.append({
                    "name": lora.get("name"),
                    "weight": weight
                })

        result["loras"] = unique_loras
        return result

    def _extract_loras_from_prompt_text(self, prompt: str):
        """プロンプト文字列からLoRAタグを抽出する。"""
        if not prompt or not isinstance(prompt, str):
            return []

        loras = []
        import re

        for match in re.finditer(r"<lora:([^:>]+)(?::([0-9.]+))?>", prompt):
            name, weight = match.groups()
            loras.append({
                "name": name,
                "weight": float(weight) if weight else None
            })

        return loras

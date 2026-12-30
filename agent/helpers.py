# -*- coding: utf-8 -*-
import json


def 取识别detail(reco) -> dict:
    """把识别结果的 detail 统一解析成 dict，兼容多层 JSON 字符串。"""
    if not reco or not reco.hit or reco.best_result is None:
        return {}
    d = reco.best_result.detail
    for _ in range(3):
        if isinstance(d, dict):
            return d
        if isinstance(d, str) and d:
            d = json.loads(d)
        else:
            break
    return d if isinstance(d, dict) else {}


def 解析参数(raw) -> dict:
    """解析 custom_action_param / custom_recognition_param（JSON 字符串或 dict），失败返回空 dict。"""
    if isinstance(raw, dict):
        return raw
    if not raw:
        return {}
    try:
        d = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return {}
    return d if isinstance(d, dict) else {}


def 识别文字(context, image, node: str, override: dict):
    """按 override 对指定识别节点跑一次识别，命中返回原始文字（不 strip），未命中返回 None。"""
    reco = context.run_recognition(node, image, pipeline_override={node: override})
    if reco is None or not reco.hit:
        return None
    return str(reco.best_result.text)

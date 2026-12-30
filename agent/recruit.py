# -*- coding: utf-8 -*-
"""决战招募统一扫描：开局招募、凹开局、随机招募、标准招募、普通招募。

流程规则集中在本文件，按 MaaFramework 的 next 候选优先级逐条求值：
CustomRecognition 只返回“下一步该点的框”，真正的点击仍由 Pipeline 的 Click 完成；
CustomAction 只负责按规则把后继改回本流程或放行到外部节点。
"""
from maa.agent.agent_server import AgentServer
from maa.custom_recognition import CustomRecognition
from maa.custom_action import CustomAction
from maa.context import Context
from helpers import 解析参数
from logger import logger

# 四个卡槽：整卡 OCR 区域、角标区域、加号对应的固定点击区域
卡槽 = [
    {"卡roi": [250, 165, 143, 355], "加号roi": [244, 172, 48, 35], "加号点击": [260, 489, 117, 25]},
    {"卡roi": [410, 166, 142, 353], "加号roi": [405, 172, 46, 33], "加号点击": [424, 490, 113, 23]},
    {"卡roi": [571, 166, 141, 352], "加号roi": [567, 174, 48, 35], "加号点击": [584, 490, 115, 24]},
    {"卡roi": [732, 167, 141, 352], "加号roi": [726, 173, 45, 32], "加号点击": [742, 489, 119, 26]},
]
放弃固定框 = [907, 490, 109, 24]


def 识别框(reco):
    if reco is None or not reco.hit or reco.best_result is None:
        return (False, None)
    b = reco.box
    if b is None:
        b = getattr(reco.best_result, "box", None)
    if b is None:
        return (False, None)
    if hasattr(b, "x"):
        return (True, [b.x, b.y, b.w, b.h])
    return (True, list(b))


class 屏幕:
    """一次扫描内的识别结果缓存，避免同一帧重复调用识别节点。"""

    def __init__(self, context: Context, image, flow: str):
        self.context = context
        self.image = image
        self.flow = flow
        self.缓存 = {}
        self.上次节点 = ""

    def _识别(self, node: str, override: dict | None = None):
        pil_override = {node: override} if override else None
        reco = self.context.run_recognition(node, self.image, pipeline_override=pil_override)
        self.上次节点 = node
        return 识别框(reco)

    def 取(self, prim):
        if prim in self.缓存:
            return self.缓存[prim]
        hit, box = self._算(prim)
        self.缓存[prim] = (hit, box)
        return hit, box

    def _算(self, prim):
        kind = prim[0]
        if kind == "DIRECT":
            return True, None
        if kind == "界面":
            return self._识别("招募界面识别")
        if kind == "关闭":
            return self._识别("关闭招募")
        if kind == "关键一击":
            return self._识别("招募关键一击识别")
        if kind == "确定":
            return self._识别("招募确定识别")
        if kind == "刷新":
            if self.flow == "开局":
                return self._识别("招募刷新识别开局")
            return self._识别("招募刷新识别")
        if kind == "撤退":
            return self._识别("招募撤退识别")
        if kind == "确认退出":
            return self._识别("招募确认退出识别")
        if kind == "船1":
            return self._识别("检查开局舰船1")
        if kind == "船2":
            return self._识别("检查开局舰船2")
        if kind == "目标船":
            return self._识别("决战寻找特定舰船")
        if kind == "可用":
            return self._识别("招募可用识别")
        if kind == "卡":
            n = prim[1]
            return self._识别("招募卡识别", {"roi": 卡槽[n - 1]["卡roi"]})
        if kind == "加号":
            n, mode = prim[1], prim[2]
            roi = 卡槽[n - 1]["卡roi"] if mode == "卡roi" else 卡槽[n - 1]["加号roi"]
            return self._识别("招募加号识别", {"roi": roi})
        if kind == "无加号":
            hit, _ = self.取(("加号", prim[1], prim[2]))
            return (not hit), None
        raise KeyError(prim)


def _流程规范(initial, scan_node, nodes):
    return {"initial": initial, "scan_node": scan_node, "nodes": nodes}


def _建标准招募():
    nodes = {}
    nodes["决战招募识别"] = {
        "recog": ("界面",),
        "next": ["重新连接"] + [f"决战招募识别{n}" for n in range(1, 5)] + ["决战招募刷新", "关闭招募"],
    }
    for n in range(1, 5):
        后面 = [f"决战招募识别{k}" for k in range(n + 1, 5)]
        nodes[f"决战招募识别{n}"] = {
            "recog": ("卡", n),
            "next": ["重新连接", f"检查重复{n}", f"招募可用{n}"] + 后面
            + (["战备舰队获取确定"] if n >= 2 else []) + ["决战招募刷新", "关闭招募"],
        }
        nodes[f"检查重复{n}"] = {
            "recog": ("无加号", n, "加号roi"),
            "action": ("点识别", ("卡", n)),
            "next": ["重新连接", f"招募可用{n}"] + 后面 + ["战备舰队获取确定", "决战招募刷新", "关闭招募"],
        }
        nodes[f"招募可用{n}"] = {
            "recog": ("可用",),
            "next": ["重新连接"] + 后面 + ["战备舰队获取确定", "决战招募刷新", "关闭招募"],
        }
    nodes["战备舰队获取确定"] = {"recog": ("确定",), "action": ("点识别", ("确定",)), "next": []}
    nodes["决战招募刷新"] = {
        "recog": ("刷新",),
        "action": ("点识别", ("刷新",)),
        "next": ["重新连接", "决战招募识别"],
    }
    nodes["关闭招募"] = {"recog": ("关闭",), "action": ("点识别", ("关闭",)), "next": []}
    return _流程规范("决战招募识别", "标准招募扫描", nodes)


def _建普通招募():
    nodes = {}
    nodes["决战招募"] = {
        "recog": ("界面",),
        "next": ["重新连接"] + [f"决战招募{n}" for n in range(1, 5)] + ["决战招募刷新3", "决战招募5", "关闭招募"],
    }
    for n in range(1, 5):
        后面 = [f"决战招募{k}" for k in range(n + 1, 5)]
        nodes[f"决战招募{n}"] = {
            "recog": ("加号", n, "加号roi"),
            "action": ("点固定", 卡槽[n - 1]["加号点击"]),
            "next": ["重新连接", f"决战招募可用{n}"] + 后面 + ["决战招募刷新3", "决战招募5", "关闭招募", "决战招募确定"],
        }
        nodes[f"决战招募可用{n}"] = {
            "recog": ("可用",),
            "next": ["重新连接"] + 后面 + ["决战招募5", "决战招募确定"],
        }
    nodes["决战招募5"] = {
        "recog": ("关键一击",),
        "action": ("点识别", ("关键一击",)),
        "next": ["重新连接", "决战招募确定", "决战招募刷新3", "关闭招募"],
    }
    nodes["决战招募刷新3"] = {
        "recog": ("刷新",),
        "action": ("点识别", ("刷新",)),
        "next": ["重新连接", "决战招募"],
    }
    nodes["决战招募确定"] = {"recog": ("确定",), "action": ("点识别", ("确定",)), "next": []}
    nodes["关闭招募"] = {"recog": ("关闭",), "action": ("点识别", ("关闭",)), "next": []}
    return _流程规范("决战招募", "普通招募扫描", nodes)


def _建随机招募():
    nodes = {}
    nodes["决战E6-2凹开局2"] = {"next": ["重新连接", "决战随机招募"]}
    nodes["决战随机招募"] = {
        "recog": ("界面",),
        "next": ["重新连接", "决战招募识别12", "决战招募识别22", "决战招募识别32", "决战招募识别42",
                 "决战招募刷新2", "决战寻找+15", "放弃重开3"],
    }
    for n in range(1, 5):
        if n == 4:
            后面 = []
        else:
            后面 = [f"决战招募识别{k}2" for k in range(n + 1, 5)]
        nodes[f"决战招募识别{n}2"] = {
            "recog": ("卡", n),
            "next": ["重新连接", f"检查重复{n}2"] + 后面 + ["决战招募刷新2", "放弃重开3"],
        }
        其它角标 = [f"决战招募识别{k}-12" for k in range(1, 5) if k != n]
        nodes[f"检查重复{n}2"] = {
            "recog": ("无加号", n, "加号roi"),
            "action": ("点识别", ("卡", n)),
            "next": ["重新连接"] + 其它角标 + ["决战寻找+15", "决战凹开局确定"],
        }
        nodes[f"决战招募识别{n}-12"] = {
            "recog": ("加号", n, "加号roi"),
            "action": ("点固定", 卡槽[n - 1]["加号点击"]),
            "next": ["重新连接"] + [f"决战招募识别{k}-12" for k in range(n + 1, 5)]
            + ["决战寻找+15", "决战凹开局确定"],
        }
    nodes["决战招募刷新2"] = {
        "recog": ("刷新",),
        "action": ("点识别", ("刷新",)),
        "next": ["重新连接", "决战随机招募"],
    }
    nodes["放弃重开3"] = {"recog": ("关闭",), "action": ("点识别", ("关闭",)), "next": ["重新连接", "放弃撤退3"]}
    nodes["放弃撤退3"] = {"recog": ("撤退",), "action": ("点识别", ("撤退",)), "next": ["重新连接", "确认退出3"]}
    nodes["确认退出3"] = {
        "recog": ("确认退出",),
        "action": ("点识别", ("确认退出",)),
        "next": ["重新连接", "决战沉默战士E6-22"],
    }
    nodes["决战寻找+15"] = {
        "recog": ("关键一击",),
        "action": ("点识别", ("关键一击",)),
        "next": ["重新连接", "决战凹开局确定"],
    }
    nodes["决战凹开局确定"] = {
        "recog": ("确定",),
        "action": ("点识别", ("确定",)),
        "next": ["重新连接", "决战决策3"],
    }
    return _流程规范("决战E6-2凹开局2", "随机招募扫描", nodes)


def _建凹开局():
    nodes = {}
    nodes["决战E6-2凹开局"] = {
        "next": ["重新连接", "决战寻找特定舰船", "决战凹开局刷新", "放弃重开2"],
    }
    nodes["决战寻找特定舰船"] = {
        "recog": ("目标船",),
        "action": ("点识别", ("目标船",)),
        "next": ["重新连接"] + [f"决战寻找+1{n}" for n in range(1, 6)] + ["决战凹开局确定"],
    }
    for n in range(1, 5):
        nodes[f"决战寻找+1{n}"] = {
            "recog": ("加号", n, "卡roi"),
            "action": ("点固定", 卡槽[n - 1]["加号点击"]),
            "next": ["重新连接"] + [f"决战寻找+1{k}" for k in range(n + 1, 6)] + ["决战凹开局确定"],
        }
    nodes["决战寻找+15"] = {
        "recog": ("关键一击",),
        "action": ("点识别", ("关键一击",)),
        "next": ["重新连接", "决战凹开局确定"],
    }
    nodes["决战凹开局确定"] = {
        "recog": ("确定",),
        "action": ("点识别", ("确定",)),
        "next": ["重新连接", "决战决策3"],
    }
    nodes["决战凹开局刷新"] = {
        "recog": ("刷新",),
        "action": ("点识别", ("刷新",)),
        "next": ["重新连接", "决战寻找特定舰船", "放弃重开2"],
    }
    nodes["放弃重开2"] = {"recog": ("关闭",), "action": ("点识别", ("关闭",)), "next": ["重新连接", "放弃撤退2"]}
    nodes["放弃撤退2"] = {"recog": ("撤退",), "action": ("点识别", ("撤退",)), "next": ["重新连接", "确认退出2"]}
    nodes["确认退出2"] = {
        "recog": ("确认退出",),
        "action": ("点识别", ("确认退出",)),
        "next": ["重新连接", "决战沉默战士E6-2"],
    }
    return _流程规范("决战E6-2凹开局", "凹开局扫描", nodes)


def _建开局():
    nodes = {}
    nodes["战备舰队获取"] = {"next": ["重新连接", "检查开局舰船1", "战备舰队获取刷新"]}
    nodes["检查开局舰船1"] = {
        "recog": ("船1",),
        "action": ("点识别", ("船1",)),
        "focus_node": "开局提示_船1",
        "next": ["重新连接", "检查开局舰船2", "战备舰队获取刷新", "放弃重开"],
    }
    nodes["检查开局舰船2"] = {
        "recog": ("船2",),
        "action": ("点识别", ("船2",)),
        "focus_node": "开局提示_船2",
        "next": ["重新连接", "初始确定"],
    }
    nodes["战备舰队获取刷新"] = {
        "recog": ("刷新",),
        "action": ("点识别", ("刷新",)),
        "focus_node": "开局提示_刷新",
        "next": ["重新连接", "检查开局舰船1", "放弃重开"],
    }
    nodes["放弃重开"] = {
        "recog": ("DIRECT",),
        "action": ("点固定", 放弃固定框),
        "focus_node": "开局提示_SL",
        "next": ["重新连接", "放弃确定", "放弃重开"],
    }
    nodes["放弃确定"] = {"recog": ("确定",), "action": ("点识别", ("确定",)), "next": ["重新连接", "放弃撤退"]}
    nodes["放弃撤退"] = {"recog": ("撤退",), "action": ("点识别", ("撤退",)), "next": ["重新连接", "确认退出"]}
    nodes["确认退出"] = {
        "recog": ("确认退出",),
        "action": ("点识别", ("确认退出",)),
        "next": ["重新连接", "进入沉默战士决战E6-1"],
    }
    nodes["初始确定"] = {
        "recog": ("确定",),
        "action": ("点识别", ("确定",)),
        "focus_node": "开局提示_初始确定",
        "next": ["重新连接", "决战决策1"],
    }
    return _流程规范("战备舰队获取", "开局招募扫描", nodes)


流程规范 = {
    "开局": _建开局(),
    "凹开局": _建凹开局(),
    "随机招募": _建随机招募(),
    "标准招募": _建标准招募(),
    "普通招募": _建普通招募(),
}

_状态 = {}   # (task_id, flow) -> 当前节点名
_路由 = {}   # task_id -> {"flow", "targets", "keep"}


def _评估(spec, owner, screen: 屏幕):
    """从 owner 的 next 开始按候选顺序求值，返回首个需要点击的节点名或 None。"""
    nodes = spec["nodes"]
    for _ in range(128):
        命中 = None
        for cand in nodes[owner].get("next", []):
            if cand == "重新连接":
                continue
            if cand not in nodes:
                raise KeyError(f"未定义节点 {cand} in {owner}")
            prim = nodes[cand]["recog"]
            hit, _ = screen.取(prim)
            if hit:
                命中 = cand
                break
        if 命中 is None:
            return None
        if nodes[命中].get("action") is not None:
            return 命中
        owner = 命中
    return None


def _算点击框(spec, node_name, screen: 屏幕):
    action = spec["nodes"][node_name]["action"]
    种类, 参数 = action
    if 种类 == "点固定":
        return list(参数)
    if 种类 == "点识别":
        hit, box = screen.取(参数)
        if not hit or box is None:
            return None
        return box
    raise KeyError(action)


def _算路由(spec, node_name):
    """根据点击节点的 next 静态判断：继续本流程 / 结束回跳 / 放行外部节点。"""
    nodes = spec["nodes"]
    node = nodes[node_name]
    nexts = [x for x in node.get("next", []) if x != "重新连接"]
    if not nexts:
        targets, keep = ["招募_结束"], False
    elif all(x not in nodes for x in nexts):
        targets, keep = ["[JumpBack]重新连接"] + nexts, False
    else:
        targets, keep = ["[JumpBack]重新连接", spec["scan_node"]], True
    focus_node = node.get("focus_node")
    if focus_node:
        return ["[JumpBack]重新连接", focus_node], keep
    return targets, keep


@AgentServer.custom_recognition("recruit_scan")
class RecruitScan(CustomRecognition):
    def analyze(self, context: Context, argv: CustomRecognition.AnalyzeArg):
        param = 解析参数(argv.custom_recognition_param)
        flow = param.get("flow")
        spec = 流程规范.get(flow)
        if not spec:
            logger.error(f"recruit_scan 未知流程: {flow}")
            return None
        task_id = argv.task_detail.task_id
        key = (task_id, flow)
        owner = _状态.get(key, spec["initial"])
        screen = 屏幕(context, argv.image, flow)
        动作节点 = _评估(spec, owner, screen)
        if 动作节点 is None:
            return None
        box = _算点击框(spec, 动作节点, screen)
        if box is None:
            return None
        targets, keep = _算路由(spec, 动作节点)
        if keep:
            _状态[key] = 动作节点
        else:
            _状态.pop(key, None)
        _路由[task_id] = {"flow": flow, "targets": targets}
        logger.debug(f"[招募] {flow}: {owner} -> {动作节点}，下一步 {targets}")
        return CustomRecognition.AnalyzeResult(
            box=box,
            detail={"flow": flow, "owner": owner, "step": 动作节点, "targets": targets},
        )


@AgentServer.custom_action("recruit_route")
class RecruitRoute(CustomAction):
    def run(self, context: Context, argv: CustomAction.RunArg) -> bool:
        info = _路由.pop(argv.task_detail.task_id, None)
        if not info:
            logger.warning("[招募] recruit_route 没有待处理的路由信息")
            return True
        context.override_next(argv.node_name, info["targets"])
        return True

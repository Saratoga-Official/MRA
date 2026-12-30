# Python Agent 层

MRA 的绝大部分逻辑由声明式 Pipeline 描述，但有两类事情 Pipeline 表达不了：**跨节点的记忆**（这艘船哪些属性素材已耗尽）、**基于 OCR 结果的动态决策**（能不能强化、该跳到哪个节点）。这两类逻辑由 `agent/` 下的 Python 代码以「自定义识别 / 自定义动作」的形式提供，并被 `assets/resource/pipeline` 中的节点通过 name 引用。

- 入口：[agent/main.py](../../../agent/main.py)
- 注册表：[agent/my_reco.py](../../../agent/my_reco.py)、[agent/my_action.py](../../../agent/my_action.py)
- 决战招募：[agent/recruit.py](../../../agent/recruit.py)
- 公共 helper：[agent/helpers.py](../../../agent/helpers.py)
- 状态：[agent/enhance_state.py](../../../agent/enhance_state.py)
- 日志：[agent/logger.py](../../../agent/logger.py)

---

## 1. 模块职责

| 文件 | 职责 |
| --- | --- |
| `main.py` | Agent 进程入口：初始化 Toolkit、校验 socket 参数、启动/关闭 AgentServer |
| `my_reco.py` | 6 个自定义识别（CustomRecognition），负责"看懂画面" |
| `my_action.py` | 6 个自定义动作（CustomAction），负责"根据画面做决定" |
| `recruit.py` | 决战招募统一扫描：`recruit_scan`（CustomRecognition）按候选表返回下一步点击框，`recruit_route`（CustomAction）负责回环或放行；覆盖开局、凹开局、随机招募、标准招募、普通招募五种流程 |
| `helpers.py` | 公共 helper：`取识别detail`、`解析参数`（解析 custom_*_param）、`识别文字`（按 ROI 覆写调用识别节点） |
| `enhance_state.py` | 进程内全局记忆：已耗尽属性、当前船名、累加器、识别缓存 |
| `logger.py` | 日志封装：优先 loguru，写出 `debug/custom/*.log`；缺失时回退标准库 logging |

> 约定：Python 侧只"读画面 + 下结论 + 改跳转"，真正的点击仍由 Pipeline 的 `action` 节点完成。识别/动作返回的 `box` 只用于向 MaaFramework 声明命中区域，不直接触发点击。

---

## 2. Agent 生命周期

```text
MaaPiCli / MFAAvalonia
        │  以 child_exec + child_args 启动 python main.py <socket_id>
        ▼
main.py
        │  Toolkit.init_option("./")        # 读取 option 配置
        │  校验 sys.argv[1] 存在（socket_id）
        ▼
AgentServer.start_up(socket_id)            # 连接 MaaFramework 的 IPC
        │  ← 运行期由框架回调注册的 CustomRecognition / CustomAction
        ▼
AgentServer.join()      # 阻塞，跟随任务生命周期
        │
AgentServer.shut_down()
```

关键点：

- `sys.argv[-1]` 就是 socket id，由 MaaFramework 在拉起子进程时注入；缺少参数时 `main.py` 会直接报错退出。
- `Toolkit.init_option("./")` 把工作目录固定在 agent 包目录，保证相对路径（日志、模型）解析正确。
- 注册发生在 **import 时**：`my_reco.py` / `my_action.py` / `recruit.py` 顶层的 `@AgentServer.custom_recognition(...)` / `@AgentServer.custom_action(...)` 装饰器完成注册，因此 `main.py` 顶部显式 `import my_action` / `import recruit` / `import my_reco`，否则资源里的自定义节点会因找不到实现而失败。
- 决战招募规则集中在 `recruit.py`：五种流程的候选表、四槽 ROI（`卡槽`）、固定点击框都在该文件；新增/调整招募逻辑只改这里，Pipeline 只保留入口门与叶识别节点。叶节点（`招募卡识别`、`招募加号识别` 等）不要加动作/后继，它们只被 `run_recognition` 调用；选项仍通过覆盖 `检查开局舰船1/2`、`决战寻找特定舰船` 的 `expected` 生效。

---

## 3. 自定义识别（my_reco.py）

识别类统一实现 `analyze(context, argv) -> AnalyzeResult(box, detail)`：

- `argv.image`：当前帧图像，可直接传给 `context.run_recognition`。
- `argv.custom_recognition_param`：资源节点里 `custom_recognition_param` 的 JSON 字符串。
- 返回的 `detail` 会被动作层通过 `helpers.取识别detail()` 解析成 dict。

| 注册名 | 作用 | 输入 | 输出 detail | 副作用 |
| --- | --- | --- | --- | --- |
| `select_ship_to_enhance` | 在选船界面挑一艘"还有可强化属性"的船 | 无 | `{"船名","可强化","有效"}`，`box` 为船位点击框；无命中时 `box=None` | 写 `当前船可强化属性`、`当前船名` |
| `read_material_values` | 读素材界面右上角四属性数值 | 无 | `{"火力":int,"鱼雷":int,"装甲":int,"对空":int}` | 无 |
| `read_enhance_result` | 读强化确认界面右侧四行状态 | 无 | 每项 `"MAX"` / `"可强化"` / `"不可强化"` | 无 |
| `select_ship_to_upgrade` | 挑一艘"四格都无可强化标记"的船（用于技能升级） | 无 | `{"船名","状态":"已强化满","识别详情"}` | 写 `当前船名` |
| `read_skill_level` | 读技能升级后的技能等级 | 无 | `{"技能等级": str}` | 无 |
| `dynamic_ocr` | 通用多区域 OCR + 数字校验 + 格式化输出 | `custom_recognition_param` 见下 | `{"texts","values","valid"}` | 可按 `save_keys` 写识别缓存 |

### 3.1 船位布局常量

`船位表` 硬编码了 1280×720 坐标系下的 5 个船位，每个船位含：

- `点击框`：整行点击区域（如 `[59,347,124,27]`）
- `格子`：火力 / 鱼雷 / 装甲 / 对空 四个 OCR 小框（如 `[70,282,23,16]`）

`读一艘船详情()` 对每个格子调用 `context.run_recognition("读强化格子", image, pipeline_override={"读强化格子": {"roi": roi}})`，只要 OCR 文本含 `+` 或任意数字就判定该属性"可强化"。`读一艘船()` 是只返回可强化列表的薄封装。

> 复用 `读强化格子` 这个 Pipeline 节点做 OCR，意味着 OCR 模型/参数只在资源里维护一份，Python 侧只负责换 ROI。

### 3.2 强化 / 升级为何是两套识别

两个场景在同一个界面，但判断逻辑相反：

- **强化**：格子有 `+`/数字 → 值得进入强化流程。
- **升级技能**：格子全无标记 → 说明四维已满，才进阶到技能升级。

因此拆成 `select_ship_to_enhance` 与 `select_ship_to_upgrade` 两个识别，互不干扰地读同一套 ROI。

### 3.3 dynamic_ocr 参数契约

```json
{
  "base_node": "读强化格子",
  "line_formats": [
    "掉落物A：<yellow>{A_物品名}</yellow> 数量：<cyan>{A_数量}</cyan>"
  ],
  "items": [
    {"key": "A_物品名", "roi": [1,2,3,4], "digit_mode": "none"},
    {"key": "A_数量",   "roi": [5,6,7,8], "digit_mode": "strict"}
  ],
  "save_keys": ["A_数量"],
  "silent": false
}
```

- `items[].base_node` 可覆盖全局 `base_node`；`roi` 缺失则该 key 判为无效。
- `digit_mode`：`none`（不校验）、`strict`（必须整串是数字）、`loose`（宽松匹配）；不满足则回落到 `default_value`（默认 0）并标记无效。
- `line_formats` 里每行模板独立判断，**它引用的所有 key 都 valid 才输出该行**；支持 loguru 颜色标记（`<yellow>...</yellow>`）。
- `save_keys` 会把对应文本写入 `enhance_state.识别缓存`，供后续 `from_cache` 项读取。

---

## 4. 自定义动作（my_action.py）

动作类统一实现 `run(context, argv) -> bool`，返回 `True` 表示"动作本身执行成功"（不代表业务流程一定继续）。动作层的核心手段是 `context.override_next(argv.node_name, [...])` —— **改写当前节点的后继**，从而在不回改资源文件的前提下做动态分支。

| 注册名 | 作用 | 参数 | 决策 / 副作用 |
| --- | --- | --- | --- |
| `reset_enhance_state` | 任务开始时清空记忆 | 无 | `st.重置()` |
| `judge_material` | 读完素材数值后决定去强化还是换船 | 无 | 见 4.1 |
| `judge_enhance_result` | 读强化确认结果并播报 | 无 | 见 4.2 |
| `report_upgrade_done` | 技能升级完成播报 | 无 | 读 `技能升级完成播报`，日志输出船名 + 等级 |
| `clear_node_hit` | 重置某节点命中计数 | `{"target_node": "..."}` | `context.clear_hit_count(target_node)` |
| `accumulate_value` | 累加 dynamic_ocr 的数值并输出 | 见 4.3 | 写 `累加值` |

### 4.1 judge_material 的分支

```text
读 "读素材数值并判断"（ROI 四属性）
  ├─ 某属性数值=0 且此前未标记耗尽 → 记入 已耗尽属性 并播报
  ├─ 四属性全部耗尽           → override_next → ["返回选船界面3"]
  ├─ 本船仍有 未耗尽且数值>0   → override_next → ["点确定进强化确认"]
  └─ 否则                     → override_next → ["返回选船界面2"]
```

`helpers.取识别detail()` 兼容 `detail` 为 dict 或被多层 JSON 字符串包裹的情况（最多解析 3 层），这是为了兼容不同版本 MaaFramework 的回传形态；`helpers.解析参数()` 统一解析 `custom_action_param` / `custom_recognition_param`；`helpers.识别文字()` 封装“带 ROI 覆写调用识别节点并取文字”。

### 4.2 judge_enhance_result 的判定

把"能强化但强化后仍非 MAX"的属性视为素材不足、直接判耗尽。因为 OCR 可能漏读，宁可保守地跳过该属性，也不在同一属性上无限循环。最后统一输出 `可强化属性已强化满 / 未强化满` 的结构化日志。

### 4.3 accumulate_value 参数

```json
{
  "reco_node": "读掉落物",
  "mode": "each",
  "reset": false,
  "prefix": "累计",
  "only_keys": ["A_数量", "C_数量"]
}
```

- 参数统一从 `argv.custom_action_param` 读取（JSON 字符串，`helpers.解析参数` 解析）；`reco_node` 必填，指向一个使用 `dynamic_ocr` 的识别节点。
- `mode: "each"` 按 key 分别累加；`"sum"` 把所有 key 求和成一个"总和"。
- `reset: true` 先清空累加器；`only_keys` 精确过滤。

---

## 5. 状态模型（enhance_state.py）

`enhance_state` 是**模块级全局变量**，进程存活期间常驻，跨任务、跨 Pipeline 循环都不会自动清空——这正是它存在的意义。

| 变量 | 含义 | 谁写 | 谁读 |
| --- | --- | --- | --- |
| `属性列表` | 固定四属性 `["火力","鱼雷","装甲","对空"]` | 常量 | judge_material |
| `已耗尽属性` | 本次任务中素材已耗尽、应跳过的属性集合 | judge_material / judge_enhance_result | select_ship_to_enhance |
| `当前船可强化属性` | 当前选中船的可强化属性 | select_ship_to_enhance | judge_material / judge_enhance_result |
| `当前船名` | 当前选中船的船名 | select / upgrade 识别 | 各播报动作 |
| `累加值` | `{key: 累计值}`，用于掉落统计 | accumulate_value | accumulate_value |
| `识别缓存` | `{key: 文本}`，dynamic_ocr 的 from_cache 数据源 | dynamic_ocr(save_keys) | dynamic_ocr(from_cache) |

重置边界：

- `重置()`：清空全部（含累加值与识别缓存），由 `reset_enhance_state` 动作在**任务开始**时调用。
- `重置累加()`：只清 `累加值`。
- `重置缓存()`：只清 `识别缓存`。

> 排查提示：如果"某属性莫名其妙一直被跳过"，先怀疑 `已耗尽属性` 里残留了上一轮的值——确认任务开头是否执行了 `reset_enhance_state`。

---

## 6. 日志与排查

`logger.py` 的行为：

| 场景 | 输出位置 | 级别 |
| --- | --- | --- |
| 控制台（stderr） | 实时 | `INFO`（可用 `change_console_level()` 调整） |
| 文件 `debug/custom/YYYY-MM-DD.log` | 每日 00:00 切分，保留 2 周，zip 压缩 | `DEBUG`（含 backtrace / diagnose） |
| loguru 缺失 | 回退标准库 logging | `INFO` |

常用排查顺序：

1. 看 `debug/custom/*.log` 中 `[识别]` 前缀行：`select_ship_to_enhance` 会逐船位打印"可强化=… 格子=…"，能直接定位是 ROI 偏移还是 OCR 掉字。
2. 看 `XXX属性素材已耗尽` 行，确认耗尽判定是否过早。
3. 若动作分支与预期不符，检查 `override_next` 的目标节点在当前资源文件里是否存在（节点名区分繁简）。

---

## 7. 依赖

见 [agent/requirements.txt](../../../agent/requirements.txt)：

- `MaaFw==5.16.1`：MaaFramework Python 绑定（导入名 `maa`）。**必须与 workflow 下载的 MaaFramework 二进制版本一致**，否则 IPC 接口可能不匹配。
- `loguru`：日志美化；缺失时自动回退，不阻塞运行。

发布包中 Python 运行时与依赖随包内嵌，终端用户无需自行 `pip install`。

---

返回 [开发文档](开发入门.md)

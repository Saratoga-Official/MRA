# Python Agent

[Developer documentation](README.md) · [简体中文](../../zh_cn/开发文档/PythonAgent.md)

Most of MRA's logic is declared in the Pipeline. The Python Agent handles state that must be shared across nodes (such as which Enhancement materials have run out) and decisions based on OCR results (such as whether to enhance a ship or switch to another). Nodes in `assets/resource/pipeline/` refer to custom recognitions and actions by their registered names.

## 1. Modules

| File | Responsibility |
| --- | --- |
| [main.py](../../../agent/main.py) | Initializes the Toolkit, reads the socket argument, and starts and stops `AgentServer`. |
| [my_reco.py](../../../agent/my_reco.py) | Registers six `CustomRecognition` implementations that interpret the screen. |
| [my_action.py](../../../agent/my_action.py) | Registers six `CustomAction` implementations that make decisions or update state. |
| [recruit.py](../../../agent/recruit.py) | Unified Decisive Battle recruitment scanner: `recruit_scan` (CustomRecognition) evaluates candidate tables and returns the next click box; `recruit_route` (CustomAction) loops or releases control; covers opening, opening SL, random, standard, and regular recruitment. |
| [helpers.py](../../../agent/helpers.py) | Shared helpers: `取识别detail`, `解析参数` (parses `custom_*_param`), and `识别文字` (runs a recognition node with an ROI override). |
| [enhance_state.py](../../../agent/enhance_state.py) | Stores depleted attributes, the selected ship, counters, and cached recognition results in the Agent process. |
| [logger.py](../../../agent/logger.py) | Uses Loguru to write `debug/custom/*.log` and falls back to standard `logging` if Loguru is unavailable. |

A recognition result's `box` tells MaaFramework where the recognition matched; returning a box does not tap it. The Enhancement flow generally uses the Agent to read and choose a branch, and Pipeline action nodes to tap.

## 2. Agent lifecycle

```text
Desktop client (MaaPiCli / MFAAvalonia / MXU)
  └─ child_exec + child_args + socket identifier
       └─ main.py
            ├─ Toolkit.init_option("./")
            ├─ Check the socket argument and read sys.argv[-1]
            ├─ AgentServer.start_up(socket_id)
            ├─ AgentServer.join()
            │    └─ Framework invokes registered recognition/action callbacks
            └─ AgentServer.shut_down()
```

- The host supplies the socket ID as the final argument. Without it, `main.py` prints usage and exits.
- `Toolkit.init_option("./")` initializes the Toolkit with a path relative to the process working directory. It does not change the working directory itself.
- Registration takes place **at import time** through `@AgentServer.custom_recognition(...)` and `@AgentServer.custom_action(...)`. `main.py` explicitly imports `my_reco`, `recruit`, and `my_action` so that the names are available when the framework calls them.
- Recruitment rules live in `recruit.py`: candidate tables, slot ROIs (`卡槽`), and fixed click boxes are all in that file. Change recruitment behavior there; Pipelines keep only entry gates and leaf recognition nodes. Leaf nodes (`招募卡识别`, `招募加号识别`, etc.) must not have actions or `next` lists because they are only invoked through `run_recognition`. Options still work by overriding `expected` on `检查开局舰船1/2` and `决战寻找特定舰船`.

## 3. Custom recognition (`my_reco.py`)

Each class implements `analyze(context, argv)` and returns an `AnalyzeResult` with `box` and `detail`. `argv.image` contains the current frame and can be passed to `context.run_recognition`. `argv.custom_recognition_param` carries the JSON parameter text from the node. The action layer uses `helpers.取识别detail()` to parse recognition details into a dictionary.

| Registered name | Purpose | Parameters | `detail` and side effects |
| --- | --- | --- | --- |
| `select_ship_to_enhance` | Finds a ship with at least one Enhanceable attribute. | None | Returns `船名`, `可强化`, and `有效`. The box identifies the ship row; `box=None` means no match. Updates `当前船可强化属性` and `当前船名`. |
| `read_material_values` | Reads the four attribute values in the top-right of the materials screen. | None | Integer values for `火力`, `鱼雷`, `装甲`, and `对空`. |
| `read_enhance_result` | Reads four status rows in the Enhancement confirmation screen. | None | Reports `MAX`, `可强化`, or `不可强化` for each attribute. |
| `select_ship_to_upgrade` | Finds a ship with no Enhanceable attribute marks, for skill upgrading. | None | Returns `船名`, `状态` (`已强化满`), and `识别详情`; updates `当前船名`. |
| `read_skill_level` | Reads the skill level after an upgrade. | None | `技能等级` as a string. |
| `dynamic_ocr` | Runs OCR across multiple regions, validates numbers, and formats output. | See below. | Returns `texts`, `values`, and `valid`; can save text to the recognition cache with `save_keys`. |

### 3.1 Ship positions

`船位表` defines five positions in a 1280×720 coordinate system. Each position has a `点击框` for the whole row (for example, `[59,347,124,27]`) and four small OCR `格子` regions for Firepower, Torpedo, Armor, and Anti-Air (for example, `[70,282,23,16]`).

`读一艘船详情()` reads each region by calling `context.run_recognition("读强化格子", image, pipeline_override={"读强化格子": {"roi": roi}})`. A `+` or digit in the OCR result marks the attribute as Enhanceable. `读一艘船()` returns just the list of Enhanceable attributes. Reusing `读强化格子` keeps OCR models and settings in the Pipeline; Python only changes the ROI.

### 3.2 Enhancement vs. skill upgrade

Both operations start on the same screen but use opposite criteria. `select_ship_to_enhance` looks for at least one `+` or digit. `select_ship_to_upgrade` looks for ships with no such marks in any of the four slots, indicating that the four attributes are already maxed out.

### 3.3 `dynamic_ocr` parameters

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

- `items[].base_node` overrides the global `base_node`. An OCR item without `roi` is invalid.
- `digit_mode` can be `none` (no numeric validation), `strict` (the whole string must be numeric), or `loose` (accepts a partial match). A result that fails validation is marked invalid and uses `default_value` (zero by default).
- A line in `line_formats` is emitted only if every key it references is valid. Loguru color tags such as `<yellow>...</yellow>` are supported.
- `save_keys` writes the corresponding text to `enhance_state.识别缓存`; later `from_cache` items can read it.

## 4. Custom actions (`my_action.py`)

Actions implement `run(context, argv) -> bool`. `True` means the action itself succeeded, not that it chose to continue the current game flow. Actions can call `context.override_next(argv.node_name, [...])` to select the next node without changing the resource files.

| Registered name | Purpose | Parameters and effects |
| --- | --- | --- |
| `reset_enhance_state` | Clears shared state at task start. | No parameters; calls `st.重置()`. |
| `judge_material` | Decides whether to enhance or select another ship. | No parameters; see below. |
| `judge_enhance_result` | Reads and reports the Enhancement result. | No parameters; see below. |
| `report_upgrade_done` | Reports a finished skill upgrade. | Reads `技能升级完成播报` and logs the ship name and level. |
| `clear_node_hit` | Resets a node's hit count. | `{"target_node": "..."}`; calls `context.clear_hit_count(target_node)`. |
| `accumulate_value` | Adds and reports values from `dynamic_ocr`. | See below; updates `累加值`. |

### 4.1 `judge_material` branches

```text
Read the four material values via 读素材数值并判断
  ├─ An attribute reaches zero → add to 已耗尽属性 and log it, if not already marked
  ├─ All four are depleted → override_next → ["返回选船界面3"]
  ├─ A usable attribute for this ship has materials left → override_next → ["点确定进强化确认"]
  └─ Otherwise → override_next → ["返回选船界面2"]
```

`helpers.取识别detail()` accepts either a dictionary or a JSON string wrapped in additional JSON strings. It decodes up to three layers to accommodate different MaaFramework result formats. `helpers.解析参数()` parses `custom_action_param` / `custom_recognition_param`, and `helpers.识别文字()` wraps running a recognition node with an ROI override and returning its text.

### 4.2 `judge_enhance_result` decisions

If an attribute could be enhanced but is still not `MAX` after Enhancement, treat its materials as depleted. This avoids repeatedly trying one attribute if OCR misses a value. The structured result log reports `可强化属性已强化满` or `未强化满`.

### 4.3 `accumulate_value` parameters

```json
{
  "reco_node": "读掉落物",
  "mode": "each",
  "reset": false,
  "prefix": "累计",
  "only_keys": ["A_数量", "C_数量"]
}
```

- Parameters are read from `argv.custom_action_param` (a JSON string parsed by `helpers.解析参数`). `reco_node` is required and names a node using `dynamic_ocr`.
- `mode: "each"` keeps a total for each key; `"sum"` combines the keys into one total.
- `reset: true` clears previous totals before adding new values. `only_keys` filters by exact key names.

## 5. Shared state (`enhance_state.py`)

These variables live at module level. They persist across Pipeline loops and tasks while the process is running unless a reset clears them.

| Variable | Meaning | Writer | Reader |
| --- | --- | --- | --- |
| `属性列表` | Fixed list `["火力","鱼雷","装甲","对空"]`. | Constant | `judge_material` |
| `已耗尽属性` | Attributes whose materials were depleted in this task. | `judge_material`, `judge_enhance_result` | `select_ship_to_enhance` |
| `当前船可强化属性` | Enhanceable attributes of the selected ship. | `select_ship_to_enhance` | `judge_material`, `judge_enhance_result` |
| `当前船名` | Selected ship's name. | Enhancement and upgrade recognition | Reporting actions |
| `累加值` | Per-key totals, such as drop counts. | `accumulate_value` | `accumulate_value` |
| `识别缓存` | Text keyed for reuse by `from_cache`. | `dynamic_ocr` with `save_keys` | `dynamic_ocr` with `from_cache` |

`重置()` clears all mutable state, including counters and recognition cache. `reset_enhance_state` calls it at task start. `重置累加()` and `重置缓存()` clear only the counters and recognition cache respectively. If an attribute is repeatedly skipped, check for a stale value in `已耗尽属性` and confirm that task startup ran `reset_enhance_state`.

## 6. Logs and troubleshooting

| Output | Behavior | Level |
| --- | --- | --- |
| Console (`stderr`) | Written as events occur; adjust with `change_console_level()`. | `INFO` |
| `debug/custom/YYYY-MM-DD.log` | Rotates at midnight, retains two weeks, and compresses older logs to ZIP. Includes backtraces and diagnostics. | `DEBUG` |
| Standard `logging` | Fallback when Loguru is missing. | `INFO` |

1. Check `[识别]` lines in `debug/custom/*.log`. `select_ship_to_enhance` logs `可强化=… 格子=…` for each ship position, which helps distinguish an incorrect ROI from an OCR miss.
2. Check `XXX属性素材已耗尽` messages for attributes marked depleted too early.
3. If a branch is wrong, verify the exact `override_next` target in the loaded resources. Simplified and Traditional spellings are not interchangeable in node names.

## 7. Dependencies

[requirements.txt](../../../agent/requirements.txt) pins `MaaFw==5.16.1`, the Python binding imported as `maa`. The desktop binding must match the MaaFramework binaries used in the package. Loguru supplies structured logging, with standard logging as a fallback. Release packages bundle Python and the runtime dependencies, so users do not need to run `pip install`.

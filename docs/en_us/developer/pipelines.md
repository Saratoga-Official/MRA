# Tasks and Pipelines

[Developer documentation](README.md) · Next: [Python Agent](agent.md) · [简体中文](../../zh_cn/开发文档/任务与Pipeline.md)

## Task entry points

The following tasks appear in the order of the `import` list in [interface.json](../../../assets/interface.json#L33-L48). Task filenames use Simplified Chinese; some Pipeline filenames use Traditional Chinese. Use the exact strings declared in the repository for filenames, `entry`, and node references.

| Task in the client | Configuration | `entry` node | Purpose |
| --- | --- | --- | --- |
| 开始前任务 (Startup) | [开始前任务.json](../../../assets/resource/tasks/开始前任务.json#L1-L24) | [开始唤醒](../../../assets/resource/pipeline/開始前任務.json#L2) | Starts the game, logs in, and prepares the port screen. Options control server-related steps. |
| 自动远征 (Auto Expedition) | [远征.json](../../../assets/resource/tasks/远征.json#L1-L38) | [开始自动远征](../../../assets/resource/pipeline/遠征.json#L2) | Collects completed expeditions and dispatches fleets. Can wait and repeat. |
| 自动战役 (Auto Campaign) | [战役.json](../../../assets/resource/tasks/战役.json#L1-L30) | [开始自动战役](../../../assets/resource/pipeline/戰役.json#L2) | Navigates to the selected campaign and reuses battle nodes. |
| 自动演习 (Auto Exercise) | [演习.json](../../../assets/resource/tasks/演习.json#L1-L30) | [开始自动演习](../../../assets/resource/pipeline/演習.json#L2) | Recognizes the Exercise screen, refreshes or selects opponents, fights, and handles results. |
| 自动出征 (Auto Sortie) | [出征.json](../../../assets/resource/tasks/出征.json#L1-L51) | [开始出征](../../../assets/resource/pipeline/關卡導航.json#L2) | Navigates by chapter and map; supports fleet selections, repeat counts, individual battle nodes, and full dock handling. |
| 自动出征Lite (Auto Sortie Lite) | [简易出征.json](../../../assets/resource/tasks/简易出征.json#L1-L47) | [开始出征](../../../assets/resource/pipeline/關卡導航.json#L2) | Reuses Sortie nodes with fewer configuration options. |
| 自动决战 (Auto Decisive Battle) | [决战.json](../../../assets/resource/tasks/决战.json#L1-L30) | [开始自动决战](../../../assets/resource/pipeline/決戰.json#L2) | Navigates, recruits ships, and fights using the Decisive Battle flow. |
| 自动造船 (Auto Construction) | [造船.json](../../../assets/resource/tasks/造船.json#L1-L28) | [开始自动建造](../../../assets/resource/pipeline/建造.json#L2) | Opens construction, manages slots and recipes, and repeats builds. |
| 结束前任务 (Shutdown) | [结束前任务.json](../../../assets/resource/tasks/结束前任务.json#L1-L25) | [收尾工作](../../../assets/resource/pipeline/結束前任務.json#L2) | Claims rewards and can repair, enhance, upgrade skills, dismantle ships, or close the game. |
| 无消耗刷1-1 (1-1 farming) | [刷1-1.json](../../../assets/resource/tasks/刷1-1.json#L1-L62) | [开始出征](../../../assets/resource/pipeline/關卡導航.json#L2) | Pins navigation to 1-1 and overrides fleet selection, battle, and Expedition transitions. |
| 刷活动 (Event farming) | [活动.json](../../../assets/resource/tasks/活动.json#L1-L118) | [进入活动](../../../assets/resource/pipeline/活動.json#L2) | Switches between regular events, `立体强袭`, and automatic quiz answers. |

[interface.json](../../../assets/interface.json#L48) also defines four presets: `默认` (10 entries), `日常配置` (11), `周常配置` (11), and `无限等待收远征` (1). A preset does not define tasks. Each entry's `enabled` controls whether that instance runs, and `label` can give an instance of an existing task an alias.

## Pipeline modules

Counts reflect top-level node definitions, not defaults or runtime overrides. Dependencies between files are node references, not Python imports. This table lists the main links, not every branch.

| Pipeline file | Nodes | Responsibility and main connections |
| --- | ---: | --- |
| [關卡導航.json](../../../assets/resource/pipeline/關卡導航.json#L2-L119) | 47 | Finds the chapter and map from the port or Sortie screen, then branches to counting or map entry. |
| [戰鬥.json](../../../assets/resource/pipeline/戰鬥.json#L56-L127) | 169 | Handles Sortie counts, map entry, fleets, supplies, scouting, formations, pursuit, results, and return to port. Connects to navigation, Expedition, fleet presets, and common nodes. |
| [通用.json](../../../assets/resource/pipeline/通用.json#L1-L60) | 53 | Shared reconnect, reward, exit, error, formation anchor, and dynamic OCR nodes. |
| [预设编队.json](../../../assets/resource/pipeline/预设编队.json#L2) | 9 | Opens, selects, and applies fleet presets for Sortie preparation. |
| [開始前任務.json](../../../assets/resource/pipeline/開始前任務.json#L2) | 21 | Wakes and logs into the game, handles notices and rewards, then returns to a usable screen. |
| [結束前任務.json](../../../assets/resource/pipeline/結束前任務.json#L2-L114) | 9 | Dispatches shutdown subflows and handles rewards, port, dock, and game exit. |
| [修船.json](../../../assets/resource/pipeline/修船.json) | 10 | Shared bath repair subflow, called from shutdown and other flows. |
| [拆船与强化.json](../../../assets/resource/pipeline/拆船与强化.json#L2) | 44 | Handles dismantling, Enhancement, and skill upgrades, then returns to battle, navigation, or shutdown. Enhancement uses the Agent. |
| [遠征.json](../../../assets/resource/pipeline/遠征.json#L2-L48) | 11 | Collects and redispatches expeditions, returns, or waits. Can run between battles. |
| [戰役.json](../../../assets/resource/pipeline/戰役.json#L2) | 22 | Navigates the Campaign list and handles attempts using common and battle nodes. |
| [演習.json](../../../assets/resource/pipeline/演習.json#L2) | 33 | Refreshes opponents, enters battles, and handles results using common and battle nodes; all rounds share one base chain. |
| [決戰.json](../../../assets/resource/pipeline/決戰.json#L2) | 137 | Tracks Decisive Battle maps and stages, battles, supplies, and completion; stage differences are driven by `anchor` maps on entry nodes, and recruitment is handled by the Agent scanner. |
| [決戰招募.json](../../../assets/resource/pipeline/決戰招募.json#L2) | 26 | Recruitment gates, leaf recognition nodes, Agent scan/route nodes, and opening focus prompt nodes; rules live in [recruit.py](../../../agent/recruit.py). |
| [建造.json](../../../assets/resource/pipeline/建造.json#L2) | 32 | Enters construction, handles slots, recipes, counts, and return navigation. |
| [刷1-1.json](../../../assets/resource/pipeline/刷1-1.json#L2) | 38 | Assigns recently acquired ships for 1-1, fights, and returns to the map. |
| [活動.json](../../../assets/resource/pipeline/活動.json#L2) | 23 | Recognizes and navigates event entrances, hands off to shared battle logic, and handles the quiz. |
| [立體強襲.json](../../../assets/resource/pipeline/立體強襲.json#L2) | 21 | Handles entry, formation, damage, results, and repeat logic for `立体强袭`. The event task injects its entry through an override. |

## Node and option contracts

| Field | What to check when editing |
| --- | --- |
| `recognition` / `action` | All nodes use the explicit `{ "type": ..., "param": { ... } }` form; recognition fields (`roi`/`template`/`expected`/`lower`/`upper`, etc.) live in `recognition.param`, action fields (`target`/`target_offset`/`begin`/`end`/`custom_action`, etc.) live in `action.param`, and `param` is omitted when empty; node attributes such as `next`/`enabled`/`inverse`/`focus` stay at the top level. Common recognition types are `TemplateMatch`, `OCR`, `ColorMatch`, and `Custom`; common actions are `Click`, `Swipe`, and `Custom`. Task `pipeline_override` fragments may still use flat field names; the framework maps them into the corresponding `param`. |
| `roi` / `template` / `expected` | The usual ROI format is `[x, y, width, height]`. Template paths are relative to `resource/image`; OCR `expected` can be a regular expression. Verify the area, match, and threshold against actual screenshots. |
| `next` / `on_error` | Order matters: the first matching node runs. The default error successor is `任务出错`, but individual nodes can use their own recovery path. |
| `[JumpBack]` / `[Anchor]` | `[JumpBack]` runs a callable branch such as a reconnect or reward flow and then returns. `[Anchor]` resolves a runtime `anchor` binding, for example to dispatch a formation. The prefix is not part of the node definition name. |
| `enabled` / `max_hit` | Disabled nodes are skipped. `max_hit` caps successful matches of a node; it is not a general count of completed battles. Check which node acts as the loop counter. |
| `timeout` / `rate_limit` / `post_wait_freezes` / `focus` | Control waiting, polling, screen stabilization, and client feedback. Time values are in milliseconds. Recognition time and client output do not prove a game action completed. |
| `option` / `pipeline_override` | `cases` can reference nested options and options in other task files. The tasks use `switch`, `checkbox`, `input`, and selections without an explicit `type`. Overrides commonly set `next`, `enabled`, `max_hit`, recognition criteria, or action coordinates. Input options can substitute `{…}` placeholders. |

See the [Pipeline schema](../../../deps/tools/pipeline.schema.json#L4072-L4141), [Interface schema](../../../deps/tools/interface.schema.json), [defaults](../../../assets/resource/default_pipeline.json#L1-L13), and [通用.json](../../../assets/resource/pipeline/通用.json#L480-L505).

## Key execution paths

### Regular Sortie: choose a map, fight, and count runs

- The [chapter option](../../../assets/resource/tasks/出征.json#L53-L90) overrides `开始导航.next`; the [map option](../../../assets/resource/tasks/出征.json#L257-L307) overrides `找关卡.next`. These base nodes are insertion points. Read their selected overrides to determine the actual route.
- The [battle counter](../../../assets/resource/pipeline/戰鬥.json#L56-L127) is the loop gate. It can detect daily limits, check expeditions, or navigate again. [Fixed counts](../../../assets/resource/tasks/出征.json#L753-L779) override `战斗次数.max_hit`. [Unlimited runs and stop conditions](../../../assets/resource/tasks/出征.json#L521-L595) can stop at the daily limit of 500 ship drops or 50 loot drops. These limits are distinct from a full dock.
- [进入战斗节点1](../../../assets/resource/pipeline/戰鬥.json#L1172-L1220) dispatches the first battle. Scouting and formation selection lead to [节点1战斗开始](../../../assets/resource/pipeline/戰鬥.json#L1554-L1589). After results, the flow checks the ship drop limit, resupplies, returns to port, or goes back to the map and the counter. Read the [formation anchors](../../../assets/resource/pipeline/通用.json#L480-L505) together with the per-node overrides to understand formations and pursuit.
- [Auto Sortie Lite](../../../assets/resource/tasks/简易出征.json#L1-L47) uses the same entry point. [1-1 farming](../../../assets/resource/tasks/刷1-1.json#L1-L62) pins the map to 1-1 and assigns recently acquired ships in a separate fleet. Reserve a fleet rather than copying your normal Sortie setup.

### Expedition, Decisive Battle, and events

- **Expedition:** [遠征.json](../../../assets/resource/pipeline/遠征.json#L2-L104) runs directly as a task or from the battle node `检查远征`. Normal mode returns when done. [Waiting mode](../../../assets/resource/pipeline/遠征.json#L166-L235) uses its own exit branch with a 60-second `post_delay`, then tries to return to the Sortie screen and check expeditions again.
- **Decisive Battle:** [決戰.json](../../../assets/resource/pipeline/決戰.json#L2) handles maps, stages, and supplies. [決戰招募.json](../../../assets/resource/pipeline/決戰招募.json#L2) handles recruitment and hands back control. For prerequisites, recruitment strategy, and starting screens, see the [Decisive Battle guide (Chinese)](../../zh_cn/用户文档/刷决战.md). Stage variants are consolidated into shared nodes (`决战进入编队界面`, `决战自动补给`, `决战快速修理`, `决战开始出征`, `决战阵型`, `决战点击继续`, `决战再点继续`, `决战修理舰船`, `决战大破修理`, `决战中破修理`, `决战大破检测`, `决战确认通关`, `决战点击确认通关`, `决战再次确认通关`, `决战奖励舰船`). Entry nodes (`决战决策1/2/3/4`, `决战识别boss点/2/3`, `决战检查舰船BOSS`, `决战切换策略`, `决战进入BOSS2流程`) declare each stage's continuations through an object-form `anchor` map; edit the entry map instead of copying variants. `决战检查舰船BOSS2` routes through `决战进入BOSS2流程` to apply the BOSS2 map, and the `No` case of option `第二关指定开局潜艇` points to that same node.
- **Decisive Battle recruitment (unified Agent scan):** opening recruitment, E6-2 opening SL, random recruitment, standard recruitment (after decision 1/2), and regular recruitment (after decision 3/4) are all driven by `recruit_scan` (CustomRecognition) and `recruit_route` (CustomAction) in [recruit.py](../../../agent/recruit.py). Pipelines keep only entry gates (`战备舰队获取`, `前进点确认A1`, `决战E6-2凹开局/2`, `决战招募识别`, `决战招募`), leaf recognition nodes (`招募界面识别`, `招募卡识别`, `招募加号识别`, `招募可用识别`, `招募刷新识别`, `招募刷新识别开局`, `招募确定识别`, `招募撤退识别`, `招募确认退出识别`, `招募关键一击识别`), and `*招募扫描` / `决战_招募路由` / `招募_结束`. The five opening recruitment prompts are preserved through the `开局提示_船1/船2/刷新/SL/初始确定` nodes (`focus` field), which `recruit_route` forwards to after clicking. `recruit_scan` evaluates the candidate tables in Python and returns the next click box; the actual click is still performed by the Pipeline `Click` action. `recruit_route` only rewrites the continuation back into the scan loop or releases control to external nodes (`决战决策1/3`, `进入沉默战士决战E6-1`, `决战沉默战士E6-2/22`). The option-overridden `检查开局舰船1`, `检查开局舰船2`, and `决战寻找特定舰船` are now leaf OCR nodes (keep `expected`, actions and next lists removed) invoked by the Agent through `run_recognition`. Slot ROIs, badge templates, and click coordinates live in the `卡槽` table in `recruit.py`; change recruitment rules only there.
- **Exercise:** [演習.json](../../../assets/resource/pipeline/演習.json#L2) rounds share one base chain (`演习开始挑战 → 演习开始出征 → 演习重置识别器 → 演习点击继续 → 演习再点继续 → 演习结束 → 演习向下滑`); `演习刷新失败1/2/3` and `演习挑战2` enter the base nodes directly, and the base `focus` messages apply to all rounds.
- **Events:** [活动.json](../../../assets/resource/tasks/活动.json#L21-L118) selects regular events, `立体强袭`, or the quiz. Regular events reuse battle options and reach `确认进入关卡` through the event and map entrances. Custom navigation supports OCR, PNG templates, and coordinates; enter template filenames without `.png`. See [Custom navigation (Chinese)](../../zh_cn/用户文档/自定义导航.md#L1-L25) for collecting templates and coordinates. `立体强袭` overrides `进入活动.next` with a separate flow; the quiz switches to [检查题目](../../../assets/resource/pipeline/活動.json#L170).

### Shared shutdown behavior

[收尾工作](../../../assets/resource/pipeline/結束前任務.json#L2-L114) handles leaving screens, claiming rewards, and opening the mission screen. Selected options can then invoke dismantling, Enhancement, repairs, or stopping the game. The Sortie [full dock option](../../../assets/resource/tasks/出征.json#L850) can also branch to dismantling or Enhancement. When editing a shared branch, check the [shutdown options](../../../assets/resource/tasks/结束前任务.json#L1-L25), the destination node, and the return path to battle or shutdown. Dismantling ships, consuming materials, and construction are not reversible in-game; check your options and fleet before testing.

## Troubleshooting a task

1. Confirm the task, preset entry, and selected options. Read `task.entry` and the selected `cases`' `pipeline_override` to reconstruct the effective configuration.
2. Find the logged node name across the Pipeline files. Trace `next`, `on_error`, and `anchor`, checking candidate order, `enabled`, and `max_hit`.
3. If recognition fails, check the screenshot, ROI, template, and OCR model. If the failure follows a `Custom` call, inspect the [Agent parameters and logs](agent.md).
4. Run [resource validation](desktop.md#7-resource-validation), then test one task on a device with a low repeat count and irreversible options turned off. Pipeline resources are currently strict JSON; if JSONC (comments or trailing commas) is introduced later, MaaFramework can parse it while strict JSON tools cannot, so preserve compatibility when batch-rewriting.

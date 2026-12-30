# 任务与 Pipeline

[返回开发文档](开发入门.md) · 下一页：[Python Agent API](PythonAgent.md)

## 任务入口索引

以下任务来自 [interface.json](../../../assets/interface.json#L33-L48) 的 `import`，顺序与导入清单一致。任务文件使用简体文件名，而部分 Pipeline 文件使用繁体文件名；**引用和搜索时按仓库原字形，`entry` 和其他节点引用按声明中的精确字符串。**

| 客户端任务 | 配置文件 | `entry` 节点 | 主要作用 |
| --- | --- | --- | --- |
| 开始前任务 | [开始前任务.json](../../../assets/resource/tasks/开始前任务.json#L1-L24) | [开始唤醒](../../../assets/resource/pipeline/開始前任務.json#L2) | 启动、登录与回港准备；选项控制区服相关步骤。 |
| 自动远征 | [远征.json](../../../assets/resource/tasks/远征.json#L1-L38) | [开始自动远征](../../../assets/resource/pipeline/遠征.json#L2) | 收取已完成远征、重新派发；可选循环等待。 |
| 自动战役 | [战役.json](../../../assets/resource/tasks/战役.json#L1-L30) | [开始自动战役](../../../assets/resource/pipeline/戰役.json#L2) | 导航到指定战役，并复用部分战斗节点。 |
| 自动演习 | [演习.json](../../../assets/resource/tasks/演习.json#L1-L30) | [开始自动演习](../../../assets/resource/pipeline/演習.json#L2) | 识别演习页面、刷新与选择对手、执行战斗和结算。 |
| 自动出征 | [出征.json](../../../assets/resource/tasks/出征.json#L1-L51) | [开始出征](../../../assets/resource/pipeline/關卡導航.json#L2) | 按章节与关卡导航；支持编队、次数、各点位策略和船舱处理。 |
| 自动出征Lite | [简易出征.json](../../../assets/resource/tasks/简易出征.json#L1-L47) | [开始出征](../../../assets/resource/pipeline/關卡導航.json#L2) | 复用出征节点，减少配置项，以较简化的选项驱动战斗。 |
| 自动决战 | [决战.json](../../../assets/resource/tasks/决战.json#L1-L30) | [开始自动决战](../../../assets/resource/pipeline/決戰.json#L2) | 决战导航、招募和战斗，自带决战流程与招募策略。 |
| 自动造船 | [造船.json](../../../assets/resource/tasks/造船.json#L1-L28) | [开始自动建造](../../../assets/resource/pipeline/建造.json#L2) | 打开建造区，处理工位、配方和连续建造。 |
| 结束前任务 | [结束前任务.json](../../../assets/resource/tasks/结束前任务.json#L1-L25) | [收尾工作](../../../assets/resource/pipeline/結束前任務.json#L2) | 领取奖励，可选修船、强化、技能升级、拆解或关闭游戏。 |
| 无消耗刷1-1 | [刷1-1.json](../../../assets/resource/tasks/刷1-1.json#L1-L62) | [开始出征](../../../assets/resource/pipeline/關卡導航.json#L2) | 固定导航到 1-1，并改写编队、作战和远征衔接节点。 |
| 刷活动 | [活动.json](../../../assets/resource/tasks/活动.json#L1-L114) | [进入活动](../../../assets/resource/pipeline/活動.json#L2) | 在常规活动、立体强袭、自动答题之间切换。 |

[interface.json](../../../assets/interface.json#L48) 内有四套预设：`默认`（列出 10 项）、`日常配置`（11 项）、`周常配置`（11 项）及 `无限等待收远征`（1 项）。预设不是任务定义清单；每个条目的 `enabled` 才决定该预设下是否执行，`label` 可为同一任务实例起别名。

## 流程图模块

节点数为该文件顶层的节点定义数，不包含默认配置和运行时覆盖。跨文件依赖是节点之间的引用，而不是 Python 导入；下表列主要连接，不穷举所有分支。

| Pipeline 文件 | 节点 | 职责与主要连接 |
| --- | ---: | --- |
| [關卡導航.json](../../../assets/resource/pipeline/關卡導航.json#L2-L119) | 47 | 由港口/出征页面定位章节和关卡；向战斗计次或进入关卡分流。 |
| [戰鬥.json](../../../assets/resource/pipeline/戰鬥.json#L56-L127) | 169 | 出征计次，进入关卡、编队、补给、索敌、阵型、追击、结算与回港；关联导航、远征、预设编队和通用流程。 |
| [通用.json](../../../assets/resource/pipeline/通用.json#L1-L60) | 53 | 重连、领奖、退出、错误处理、阵型锚点、动态 OCR 入口等共享节点。 |
| [预设编队.json](../../../assets/resource/pipeline/预设编队.json#L2) | 9 | 打开预设编队、选择并应用编队，供出征准备流程使用。 |
| [開始前任務.json](../../../assets/resource/pipeline/開始前任務.json#L2) | 21 | 唤醒与登录、公告与奖励处理，回到任务可用界面。 |
| [結束前任務.json](../../../assets/resource/pipeline/結束前任務.json#L2-L114) | 9 | 派发收尾子流程，处理任务奖励、返回港口、进入船坞或退出游戏。 |
| [修船.json](../../../assets/resource/pipeline/修船.json) | 10 | 通用入浴修理子流程，由收尾等流程进入。 |
| [拆船与强化.json](../../../assets/resource/pipeline/拆船与强化.json#L2) | 44 | 船舱拆解、强化、技能升级；回到战斗/导航或收尾，强化分支调用 Agent。 |
| [遠征.json](../../../assets/resource/pipeline/遠征.json#L2-L48) | 11 | 收取、派发、返回和等待远征；可由战斗间隙调用。 |
| [戰役.json](../../../assets/resource/pipeline/戰役.json#L2) | 22 | 导航战役列表和处理次数，复用通用节点与战斗流程。 |
| [演習.json](../../../assets/resource/pipeline/演習.json#L2) | 33 | 演习对手刷新、进入、战斗和结束，复用通用与战斗节点；各回合并入同一条基础链。 |
| [決戰.json](../../../assets/resource/pipeline/決戰.json#L2) | 137 | 决战关卡与阶段状态、战斗、补给和完成处理；阶段差异由入口 `anchor` 映射驱动，招募由 Agent 扫描承担。 |
| [決戰招募.json](../../../assets/resource/pipeline/決戰招募.json#L2) | 26 | 招募流程入口门、叶识别节点、Agent 扫描/路由节点与开局 focus 提示节点；规则集中在 [recruit.py](../../../agent/recruit.py)。 |
| [建造.json](../../../assets/resource/pipeline/建造.json#L2) | 32 | 进入建造和处理工位、配方、建造次数与返回。 |
| [刷1-1.json](../../../assets/resource/pipeline/刷1-1.json#L2) | 38 | 1-1 专用最近获得舰船编队、作战和回到关卡逻辑。 |
| [活動.json](../../../assets/resource/pipeline/活動.json#L2) | 23 | 活动入口识别与导航、交给通用战斗；也包含自动答题节点。 |
| [立體強襲.json](../../../assets/resource/pipeline/立體強襲.json#L2) | 21 | 立体强袭专用的入场、阵型、伤势处理、结算和循环。入口由活动任务覆盖注入。 |

## 节点与选项契约

| 字段 | 维护时最容易混淆的地方 |
| --- | --- |
| `recognition` / `action` | 全部节点统一使用显式写法：`{ "type": ..., "param": { ... } }`；识别参数（`roi`/`template`/`expected`/`lower`/`upper` 等）写在 `recognition.param` 内，动作参数（`target`/`target_offset`/`begin`/`end`/`custom_action` 等）写在 `action.param` 内，无参数时省略 `param`；`next`/`enabled`/`inverse`/`focus` 等节点属性留在顶层。常见识别为 `TemplateMatch`、`OCR`、`ColorMatch`、`Custom`；动作有 `Click`、`Swipe`、`Custom` 等。任务的 `pipeline_override` 片段仍可按字段名平铺覆盖（框架会映射到对应 `param`）。 |
| `roi` / `template` / `expected` | ROI 常用 `[x, y, 宽, 高]`。模板路径相对于 `resource/image`；OCR 的 `expected` 可用正则。应根据真实截图检查区域、匹配项和阈值。 |
| `next` / `on_error` | 候选有优先级，首个识别成功者被执行；重排列表可能改变行为。默认失败转到 `任务出错`；局部节点可以接上专门恢复路径。 |
| `[JumpBack]` / `[Anchor]` | 前者用于重连、领奖等可回跳分支；后者按运行中的 `anchor` 绑定选择实际目标，例如通用阵型分派。不能将带这些前缀的完整文本当作节点定义名。 |
| `enabled` / `max_hit` | 禁用节点从候选中跳过；`max_hit` 限制节点识别成功次数，不等同于任意战斗节点的结算次数。限次时应检查实际用作计数关口的节点。 |
| `timeout` / `rate_limit` / `post_wait_freezes` / `focus` | 控制等待、轮询间隔、画面稳定与前端反馈。时间字段按毫秒配置；识别时间和前端显示不能视作实际动作已经成功。 |
| `option` / `pipeline_override` | `cases` 可引用下级 `option`，也可复用别的任务文件中声明的选项。`switch`、`checkbox`、`input` 与未显式给出 `type` 的选择型选项都存在。覆盖常修改 `next`、`enabled`、`max_hit`、识别条件、动作位置等；输入可替换 `{…}` 占位符。 |

来源：[pipeline.schema.json](../../../deps/tools/pipeline.schema.json#L4072-L4141) · [interface.schema.json](../../../deps/tools/interface.schema.json) · [default_pipeline.json](../../../assets/resource/default_pipeline.json#L1-L13) · [通用.json](../../../assets/resource/pipeline/通用.json#L480-L505)。

## 关键执行路径

### 普通出征：选图、战斗、计次

- [出征.json 的章节选项](../../../assets/resource/tasks/出征.json#L53-L90) 改写 `开始导航.next`，[关卡选项](../../../assets/resource/tasks/出征.json#L257-L307) 改写 `找关卡.next`：先定位章，再定位章内的关卡。Base Pipeline 里的 `开始导航`、`找关卡` 是插入点，不应脱离任务覆盖单独判断真实走向。
- [戰鬥.json 的战斗次数](../../../assets/resource/pipeline/戰鬥.json#L56-L127) 是循环关口，按需尝试当日上限识别、远征或再导航。[指定次数](../../../assets/resource/tasks/出征.json#L753-L779) 改写 `战斗次数.max_hit`；[无限次数和终止条件](../../../assets/resource/tasks/出征.json#L521-L595) 可开启 500/500 捞船、50/50 战利品等结束检测，不能把它们和“船舱已满”混为一谈。
- [戰鬥.json 的进入战斗节点1](../../../assets/resource/pipeline/戰鬥.json#L1172-L1220) 是第一站分派入口；索敌和阵型后进入 [节点1战斗开始](../../../assets/resource/pipeline/戰鬥.json#L1554-L1589)。结算继续后面临 500 船限制、补给、回港或回关卡，回关卡再接计次。阵型/追击等选择要结合 [通用阵型锚点](../../../assets/resource/pipeline/通用.json#L480-L505) 和各点位覆盖来读。
- [简易出征配置](../../../assets/resource/tasks/简易出征.json#L1-L47) 继续使用同一个入口。 [刷1-1 配置](../../../assets/resource/tasks/刷1-1.json#L1-L62) 则把章/关卡钉在 1-1 并切入专用编队流程；它会调整最近获得舰船的编入，需要独立预留编队，不能把普通任务编队设置照搬过去。

### 远征、决战与活动

- **远征**：[遠征.json](../../../assets/resource/pipeline/遠征.json#L2-L104) 可从任务入口或战斗的 `检查远征` 进入。普通模式处理完即返回；[等待模式](../../../assets/resource/pipeline/遠征.json#L166-L235) 启用专用退出分支，等待节点配置有 60 秒 `post_delay`，再尝试回到出征页和检查远征。
- **决战**：[決戰.json](../../../assets/resource/pipeline/決戰.json#L2) 维护关卡、阶段与补给等流程，[決戰招募.json](../../../assets/resource/pipeline/決戰招募.json#L2) 管理招募页并返回决战。操作前置条件、招募策略和准备界面见 [刷决战.md](../用户文档/刷决战.md)。阶段变体已收敛为共享节点（`决战进入编队界面`、`决战自动补给`、`决战快速修理`、`决战开始出征`、`决战阵型`、`决战点击继续`、`决战再点继续`、`决战修理舰船`、`决战大破修理`、`决战中破修理`、`决战大破检测`、`决战确认通关`、`决战点击确认通关`、`决战再次确认通关`、`决战奖励舰船` 各一份），由阶段入口节点（`决战决策1/2/3/4`、`决战识别boss点/2/3`、`决战检查舰船BOSS`、`决战切换策略`、`决战进入BOSS2流程`）用 `anchor` 对象声明该阶段的续行目标；新增或调整阶段时改对应入口的锚点映射，不要再复制变体。`决战检查舰船BOSS2` 需经 `决战进入BOSS2流程` 套用 BOSS2 映射；选项 `第二关指定开局潜艇` 的 `No` 分支同样指向该节点。
- **决战招募（Agent 统一扫描）**：开局招募、E6-2 凹开局、随机招募、标准招募（决策 1/2 后）、普通招募（决策 3/4 后）五种流程统一由 [recruit.py](../../../agent/recruit.py) 的 `recruit_scan`（CustomRecognition）+ `recruit_route`（CustomAction）驱动。Pipeline 只保留入口门（`战备舰队获取`、`前进点确认A1`、`决战E6-2凹开局/2`、`决战招募识别`、`决战招募`）、叶识别节点（`招募界面识别`、`招募卡识别`、`招募加号识别`、`招募可用识别`、`招募刷新识别`、`招募刷新识别开局`、`招募确定识别`、`招募撤退识别`、`招募确认退出识别`、`招募关键一击识别`）以及 `*招募扫描` / `决战_招募路由` / `招募_结束`。开局招募的 5 条提示由 `开局提示_船1/船2/刷新/SL/初始确定` 节点保留（`focus` 字段），由 `recruit_route` 在点击后转交。`recruit_scan` 按 Python 内的候选表求值并返回“下一步点击框”，点击仍由 Pipeline 的 `Click` 完成；`recruit_route` 只负责把后继改回本流程或放行到 `决战决策1/3`、`进入沉默战士决战E6-1`、`决战沉默战士E6-2/22` 等外部节点。选项覆盖的 `检查开局舰船1`、`检查开局舰船2`、`决战寻找特定舰船` 现在只是叶 OCR 节点（保留 `expected`，去掉动作/后继），由 Agent 通过 `run_recognition` 调用；四槽 ROI、加号与点击坐标在 `recruit.py` 的 `卡槽` 表里，改招募规则只改该文件。
- **演习**：[演習.json](../../../assets/resource/pipeline/演習.json#L2) 的各回合共用一条基础链（`演习开始挑战 → 演习开始出征 → 演习重置识别器 → 演习点击继续 → 演习再点继续 → 演习结束 → 演习向下滑`）；`演习刷新失败1/2/3` 与 `演习挑战2` 直接进入基础节点，回合提示统一走基础节点的 `focus`。
- **活动**：[活动.json](../../../assets/resource/tasks/活动.json#L21-L114) 区分常规、立体强袭和答题。常规活动复用战斗选项，从活动入口、关卡入口到 `确认进入关卡` 再进入作战；自定义导航支持 OCR、PNG 模板和坐标相关选项，模板文件名输入不含 `.png`。素材采集和坐标基准见 [自定义导航.md](../用户文档/自定义导航.md#L1-L25)。立体强袭覆盖 `进入活动.next` 走独立流程；答题切到 [检查题目](../../../assets/resource/pipeline/活動.json#L170)。

### 共用收尾与风险边界

[收尾工作](../../../assets/resource/pipeline/結束前任務.json#L2-L114) 先处理退出、领奖和任务页，再按选项串到拆船、强化、入浴或停止游戏。出征的[船舱满后操作](../../../assets/resource/tasks/出征.json#L850)也能改接拆解或强化；收尾和出征可能因此共享同一段节点。修改这些分支时，应同时核对 [结束前任务选项](../../../assets/resource/tasks/结束前任务.json#L1-L25)、目标节点以及返回战斗/收尾的路径。拆解、材料消耗和造船可能造成不可撤销的游戏内变化，实测前先确认选项和目标编队。

## 如何定位一个任务问题

1. 先确认任务名、预设条目和实际选项，从 `task.entry` 与选中 `cases` 的 `pipeline_override` 还原有效配置。
2. 用日志中的节点名在所有 Pipeline 文件中定位，顺着 `next`、`on_error` 以及 `anchor` 追踪；同时检查候选优先级、`enabled`、`max_hit`。
3. 若节点没有识别成功，先核对截图、ROI、模板、OCR 模型是否正确；若进入 `Custom` 后失败，再查 [Agent 参数和日志](PythonAgent.md)。
4. 修改后先跑[资源加载校验](桌面构建.md)，再用单任务、低次数和禁用破坏性选项的配置做设备验证。当前 Pipeline 资源均为严格 JSON；若后续引入 JSONC（注释/尾随逗号），MaaFramework 可解析但通用严格解析器不可，批量改写时注意保留兼容格式。

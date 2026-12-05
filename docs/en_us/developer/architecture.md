# Architecture and dependencies

[Developer documentation](README.md) · Next: [Tasks and Pipelines](pipelines.md) · [简体中文](../../zh_cn/开发文档/系统架构.md)

## System boundaries

MRA provides game-specific logic, image templates, task options, and Python extensions, and assembles them into runnable distributions. It does not implement the general-purpose recognition engine, the desktop or Android clients, or the game. The current [interface](../../../assets/interface.json#L13-L47) has one resource, `国服` (Mainland China server), at `./resource`. The desktop client connects to an emulator or device over ADB. MRA interacts with the game through its interface rather than reading or modifying game files; see the [project statement](../../../README.md#声明).

```text
Desktop: MFAAvalonia / MXU / MaaPiCli       Android: MaaFwApp (APK)
                          ↓ Load project configuration and resources
  interface → task imports → options / presets → entry + pipeline_override
                          ↓
  MaaFramework Tasker → match candidate Pipeline nodes against the screen
      ├─ Template / OCR → screenshot, tap, swipe, or start/stop game
      └─ Custom → Python Agent → recognition result, action, or runtime override
```

## Repository layout

| Layer | Entry points and responsibilities |
| --- | --- |
| Project Interface | [interface.json](../../../assets/interface.json#L1-L48) declares Project Interface v2, version, controllers, resources, Agent launch command, task imports, and presets. Packaging replaces the source value `DEBUG_VERSION`. |
| Task configuration | Eleven task files, such as [出征.json](../../../assets/resource/tasks/出征.json#L1-L51), define task names, entry nodes, options, and `pipeline_override`. They connect the client UI to Pipeline nodes; they are not recognition nodes themselves. |
| Pipeline resources | Seventeen files, including [關卡導航.json](../../../assets/resource/pipeline/關卡導航.json#L1-L119) and [戰鬥.json](../../../assets/resource/pipeline/戰鬥.json#L1-L127), define 833 nodes. Node references can cross file boundaries within the resource bundle. See the [module table](pipelines.md#pipeline-modules). |
| Recognition assets and defaults | Templates are in `assets/resource/image/`; packaging stages OCR models into `assets/resource/model/ocr/`. [default_pipeline.json](../../../assets/resource/default_pipeline.json#L1-L13) supplies shared defaults. [Announcement.md](../../../assets/resource/announcement/Announcement.md) supplies the welcome text. |
| Python extensions | [main.py](../../../agent/main.py) starts the Agent, imports registration modules, and manages the server lifecycle. The other modules provide structured OCR, counters, positional recognition, and Enhancement decisions. |
| Example client configuration | [maa_pi_config.json](../../../assets/config/maa_pi_config.json#L1-L18) sets `安卓端` and `国服`, gives an example Windows MuMu ADB configuration, and starts with an empty `task` list. Use the actual device settings in your client or package. |
| Build and validation | The root [configure.py](../../../configure.py) and [install.py](../../../install.py) are setup and legacy packaging entry points. The current desktop release scripts are under `tools/`. [check_resource.py](../../../check_resource.py) tests whether MaaFramework can load resources. |
| Android integration | [profile.yaml](../../../Android/profile.yaml), [stage_android.py](../../../tools/stage_android.py), and [android.yml](../../../.github/workflows/android.yml) package the same resources and game logic through MaaFwApp. |
| Schemas and editor setup | [settings.json](../../../.vscode/settings.json#L1-L27) treats resource JSON as JSONC and points to `pipeline.schema.json`, `interface.schema.json`, and `interface_config.schema.json` under `deps/tools/` after unpacking MaaFramework. |

## From a task option to a tap

1. **Load the project and device.** The desktop client reads the interface, selects `安卓端` (`Adb`) and `国服`, then prepares the resource bundle, the device connection, and the Agent.
2. **Build the effective task configuration.** Imports supply `task` and `option`. A preset is an ordered list of tasks and option values. The client applies task-level and selected option `pipeline_override` values to the matching nodes. Tasks that share an `entry` can still use different effective settings.
3. **Follow the graph based on the screen.** The framework tries `next` candidates in order against the screenshot. It executes the action of the first successful match and advances. On a timeout or action failure it follows `on_error`. The resource defaults use `post_wait_freezes` of `1000` milliseconds and the error successor `任务出错`; individual nodes can override both.
4. **Call the Agent when needed.** On desktop the interface describes the Python child process through `child_exec` and `child_args`. Packaging points `child_exec` at the platform's embedded interpreter. A `Custom` node calls the Agent by registration name and passes its parameters. The Agent can return recognition results or call framework APIs through `Context`, for example to change the next node. Android uses the same game logic and resources but gets its interpreter from the APK, not from the Windows `python.exe`.

See [interface.json](../../../assets/interface.json#L13-L48), [default_pipeline.json](../../../assets/resource/default_pipeline.json#L1-L13), [main.py](../../../agent/main.py), and [profile.yaml](../../../Android/profile.yaml).

## Dependencies

| Dependency | Role in MRA | Source or configuration |
| --- | --- | --- |
| MaaFramework | Native resource loading, task execution, image recognition and OCR, device control, and the Agent protocol. Native libraries and the Python distribution `maafw` (imported as `maa`) are separate deliverables. | [configure.py](../../../configure.py), [check_resource.py](../../../check_resource.py), [main.py](../../../agent/main.py) |
| MFAAvalonia / MXU / MaaPiCli | Desktop Project Interface hosts. The first two are graphical; MaaPiCli is command-line. | [Project README](../../../README.md#mra), [MaaPiCli guide](../user/maapicli.md) |
| MaaCommonAssets | Git submodule supplying OCR models. `resource/model/ocr` is staged, not ordinary checked-in source. | [.gitmodules](../../../.gitmodules#L1-L3), [model ignore rules](../../../assets/resource/model/.gitignore) |
| MaaFwApp | Git submodule providing the Android app, build system, and Agent runtime integration. | [.gitmodules](../../../.gitmodules#L4-L7), [profile.yaml](../../../Android/profile.yaml) |
| ADB and a compatible device | Desktop screenshots and input depend on a connection to a device or emulator. Paths, addresses, and screenshot methods are environment-specific. | [Connection settings](../user/connection.md), [maa_pi_config.json](../../../assets/config/maa_pi_config.json#L1-L18) |
| MirrorChyan | Distribution and updates, not task execution. The interface declares the project ID `MaaJR`. | [interface.json](../../../assets/interface.json#L9-L12), [MirrorChyan guide](../user/mirrorchyan.md) |

The desktop downloader, release workflow, resource checker, and Android runtime can select different versions of their dependencies. See the [desktop](desktop.md) and [Android](android.md) build instructions for the relevant pins.

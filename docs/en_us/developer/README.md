# Developer documentation

[简体中文](../../zh_cn/开发文档/开发入门.md)

> [!NOTE]
> This guide is for contributors to MRA. If you just want to run MRA, see [Getting started](../user/getting-started.md). For work on MaaFramework itself or on your own project, see [MaaXYZ/MaaFramework](https://github.com/MaaXYZ/MaaFramework).

MRA automates the user interface of Warship Girls R. Most of the game flow lives in JSON Pipelines, not in the Python entry point. The client selects tasks, applies options, and connects to the device. MaaFramework recognizes what's on screen and executes actions. The Python Agent handles operations that need runtime calculation or state.

## Documentation map

| To learn about | Start here |
| --- | --- |
| How the client, framework, game, and Agent work together, and what each directory contains | [Architecture and dependencies](architecture.md) |
| Where tasks start and how Sortie, Expedition, Decisive Battle, and event nodes connect | [Tasks and Pipelines](pipelines.md) |
| Custom recognition and action registration, parameters, results, and Enhancement state | [Python Agent](agent.md) |
| Assembling desktop packages, validating resources, and troubleshooting startup | [Desktop packaging and runtime](desktop.md) |
| Building Android APKs, loading the Agent, and releasing through CI | [Android packaging with MaaFwApp](android.md) |

Suggested reading order for the source:

1. Start with [interface.json](../../../assets/interface.json#L13-L47) to find the `controller`, `resource`, `agent`, and `import` declarations. Task entry points are in the imported files, not in the empty top-level `task` array.
2. For Auto Sortie, follow `entry` and `option` from [出征.json](../../../assets/resource/tasks/出征.json#L1-L51) to the entry node in [關卡導航.json](../../../assets/resource/pipeline/關卡導航.json#L1-L119). Then read [戰鬥.json](../../../assets/resource/pipeline/戰鬥.json#L56-L127) for counting and stopping conditions.
3. For a `Custom` node, look up the exact `custom_action` or `custom_recognition` string in the [Agent reference](agent.md). Do not infer the registration name from a Python class name.
4. Follow the [desktop](desktop.md) or [Android](android.md) guide to run or package MRA. The install scripts assemble distributions; they do not run the game automation.

## Development environment

### 1. Clone the repository and submodules

```bash
git clone --recursive https://github.com/Saratoga-Official/MRA.git
cd MRA
```

> [!WARNING]
> Do not omit `--recursive`. The `MaaCommonAssets` submodule supplies the OCR models. In an existing clone, run `git submodule update --init --recursive` if the submodules are missing.

### 2. Prepare MaaFramework

Download the [MaaFramework release](https://github.com/MaaXYZ/MaaFramework/releases) that matches the target platform and the project's runtime version. Extract it into `deps/`.

### 3. Choose development tools

| Tool | Purpose |
| --- | --- |
| [Maa Pipeline Support](https://marketplace.visualstudio.com/items?itemName=nekosu.maa-support) | VS Code extension for debugging, capturing screenshots, selecting ROIs, and sampling colors. |
| [MFA Tools](https://github.com/MaaXYZ/MFATools) | Standalone screenshot, ROI, and color tools. |
| [ImageCropper](https://github.com/MaaXYZ/MaaFramework/tree/main/tools/ImageCropper) | Standalone screenshot and ROI tool; the other two options are preferred. |

### 4. Install embedded Python and validate resources

Run the download on the target platform. The executable path below is for Windows; use `./python-embed/bin/python3` on macOS or Linux.

```bash
python ./tools/install_python.py ./python-embed
./python-embed/python.exe -m pip install -r ./agent/requirements.txt
```

See [Resource validation](desktop.md#7-resource-validation) for installing the validation dependencies, preparing OCR models, and running `python ./check_resource.py ./assets/resource/`.

## Debugging

- **MaaDebugger:** Download the [standalone debugger](https://github.com/MaaXYZ/MaaDebugger/releases) and follow its repository instructions.
- **Local package:** Prepare `python-embed/`, run `python ./tools/install.py <version> <os> <arch>` (for example, `v0.0.0 win x86_64`), then add the graphical client as described in [Desktop packaging and runtime](desktop.md#6-assemble-a-local-mfaa-package).
- **Graphical client:** Use an unpacked [MFAAvalonia release](https://github.com/MaaXYZ/MFAAvalonia/releases) as the host. When testing imported tasks, keep `interface.json` and `resource/` in the layout it declares; when testing `Custom` nodes, also make sure `agent/` and the configured Python interpreter are present. The local packaging procedure assembles these pieces together.

## GitHub pull requests

### For a small JSON or documentation change

See the [GitHub pull request tutorial (Chinese)](https://maa.plus/docs/zh-cn/develop/pr-tutorial.html).

### For changes from a local checkout

1. Fork the [MRA repository](https://github.com/Saratoga-Official/MRA). If you already have a fork, sync it with upstream before starting.
2. Clone your fork with its submodules. Replace `<your-user>` with your GitHub username:

   ```bash
   git clone --recursive https://github.com/<your-user>/MRA.git
   ```

3. Prepare `deps/` and the development environment above. Consult the [MaaFramework documentation](https://github.com/MaaXYZ/MaaFramework) when editing Pipeline resources.
4. Run [resource validation](desktop.md#7-resource-validation) before submitting changes.

Common Git commands:

```bash
git checkout -b <branch-name>
git add <file>
git commit -m "message"
git pull origin <branch>
git push origin <branch>
```

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) for clear commit messages. To bring upstream changes into your branch, add `upstream` once, fetch, then rebase or merge:

```bash
git remote add upstream https://github.com/Saratoga-Official/MRA.git
git fetch upstream
git rebase upstream/main
# Alternatively: git merge upstream/main
```

Push your branch to your fork and open a pull request against the MRA repository for review.

## User guides

[Getting started](../user/getting-started.md) · [Features](../user/features.md) · [FAQ](../user/faq.md)

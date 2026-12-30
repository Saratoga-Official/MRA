# Desktop packaging and runtime

[Developer documentation](README.md) · [简体中文](../../zh_cn/开发文档/桌面构建.md)

Desktop packaging does not compile MRA. Its game logic consists of Pipeline resources and Python code. The release workflow assembles a client (MFAAvalonia, MaaPiCli, or MXU), MaaFramework binaries, resources, Agent code, and an embedded Python into a runnable directory.

The main entry point is [tools/install.py](../../../tools/install.py); the original [install.py](../../../install.py) at the repository root is a legacy script. See also [install_python.py](../../../tools/install_python.py), [tools/configure.py](../../../tools/configure.py), [check_resource.py](../../../check_resource.py), and the [desktop workflow](../../../.github/workflows/install.yml).

## 1. Release packages

All three clients share the same `resource/` and `agent/` content.

| Artifact | Client | Script | Output directory |
| --- | --- | --- | --- |
| `MRA-<os>-<arch>-MFAA` | MFAAvalonia (GUI) | [install.py](../../../tools/install.py) | `install/` |
| `MRA-<os>-<arch>-PiCLI` | MaaPiCli (CLI) | [install_cli.py](../../../tools/install_cli.py) | `install-cli/` |
| `MRA-<os>-<arch>-MXU` | MXU (GUI) | [install_mxu.py](../../../tools/install_mxu.py) | `install-mxu/` |

The matrix covers Windows, macOS, and Linux on x86_64 and aarch64. MXU is not packaged for Linux aarch64. Each release ZIP contains one output directory's contents, for example `MRA-win-x86_64-MFAA-v1.2.3.zip`.

## 2. Package layout

Example layout for MFAAvalonia after the installer and CI steps:

```text
install/
├─ MRA.exe / MRA / MRA.app        # Client renamed by CI
├─ interface.json                 # Version, title, and Agent executable set for the package
├─ resource/
│  ├─ pipeline/*.json
│  ├─ image/
│  └─ model/ocr/
├─ agent/
│  ├─ main.py  my_reco.py  my_action.py
│  ├─ recruit.py  helpers.py  enhance_state.py  logger.py
│  └─ requirements.txt
├─ python/                        # Copied from python-embed/
├─ runtimes/<platform_tag>/native/
├─ libs/MaaAgentBinary/
├─ plugins/<platform_tag>/
├─ docs/
│  ├─ zh_cn/用户文档/
│  └─ en_us/user/
├─ logo.ico
├─ README.md
└─ LICENSE
```

`get_dotnet_platform_tag()` maps OS and architecture to `win-x64`, `win-arm64`, `osx-x64`, `osx-arm64`, `linux-x64`, or `linux-arm64`. Only user guides are bundled. The `docs/` hierarchy stays intact so task descriptions can resolve paths such as `./docs/zh_cn/用户文档/造船.md` from the package root.

## 3. What `tools/install.py` does

```bash
python tools/install.py <version> <os> <arch>
# Example: python tools/install.py v1.2.3 win x86_64
```

| Function | Behavior |
| --- | --- |
| `install_deps()` | Checks `deps/bin`, then copies native MaaFramework libraries to `runtimes/<platform_tag>/native/`, `MaaAgentBinary` to `libs/`, and plugins to `plugins/<platform_tag>/`. |
| `install_resource()` | Calls `configure_ocr_model()`, copies `assets/resource` and `assets/interface.json`, and sets `version` and `title`. |
| `install_chores()` | Copies `README.md`, `LICENSE`, and the Chinese and English user guides via `copy_user_docs()`. |
| `install_agent()` | Copies `agent/`. If `python-embed/` exists, also copies it to `python/` and updates the Agent launch configuration. |

The main installer excludes debug and remote-control libraries and other files not used by the client:

```text
*MaaDbgControlUnit*  *MaaThriftControlUnit*  *MaaRpc*  *MaaHttp*
plugins  *.node  *MaaPiCli*
```

The Agent configuration for an embedded Windows interpreter looks like this:

```jsonc
"agent": {
  "child_exec": "./python/python.exe", // ./python/bin/python3 on macOS and Linux
  "child_args": ["-u", "./agent/main.py"]
}
```

If `python-embed/` is absent, the script leaves the Agent configuration from the source unchanged. A release bundle includes the interpreter and does not require a separate Python installation.

## 4. Differences between installers

| Detail | Root `install.py` (legacy) | `tools/install.py` (MFAA) | `tools/install_cli.py` (PiCLI) | `tools/install_mxu.py` (MXU) |
| --- | --- | --- | --- | --- |
| Arguments | `[version]` | `version os arch` | `version os arch` | `version os arch` |
| Output | `install/` | `install/` | `install-cli/` | `install-mxu/` |
| Native libraries | Package root | `runtimes/<platform_tag>/native/` | Package root | `maafw/` |
| Excludes `MaaWin32ControlUnit` | No | No | Yes | Yes |
| Rewrites `agent` | No | If `python-embed/` exists | Same | Same |
| Other `interface.json` changes | `version` | `version` and `title` | `version` and `title` | Also sets `mirrorchyan_rid` to `MaaJR-MXU`. |
| User guides | Not copied | Both languages | Both languages | Both languages |

The legacy script uses the root `configure.py` and `ppocr_v4`. The three `tools/` scripts import their sibling [configure.py](../../../tools/configure.py), which stages `ppocr_v5` and copies the user guides. Use the `tools/` versions to reproduce current CI packaging.

## 5. Embedded Python

[install_python.py](../../../tools/install_python.py) downloads python-build-standalone with `RELEASE_TAG = "20251209"` and `PYTHON_VERSION = "3.12.12"`. It chooses a target triple based on the running OS and architecture, such as `x86_64-pc-windows-msvc`, `aarch64-apple-darwin`, or `x86_64-unknown-linux-gnu`. It flattens the extracted archive with `--strip-components=1` and runs `get-pip.py` to prepare pip. **Run it on the target platform**; it does not cross-download.

```bash
python ./tools/install_python.py ./python-embed
./python-embed/python.exe -m pip install -r ./agent/requirements.txt   # Windows
# macOS/Linux: ./python-embed/bin/python3 -m pip install -r ./agent/requirements.txt
```

See [Development environment](README.md#development-environment) for the rest of the setup.

## 6. Assemble a local MFAA package

Clone with `--recursive` so that MaaCommonAssets supplies the OCR assets. Install Python 3.12, unpack the matching MaaFramework release into `deps/`, and install the JSONC parser used by the installer.

```bash
python -m pip install json-with-comments
python ./tools/install_python.py ./python-embed
./python-embed/python.exe -m pip install -r ./agent/requirements.txt
python ./tools/install.py v0.0.0 win x86_64
```

For a runnable GUI package, add a matching [MFAAvalonia release](https://github.com/MaaXYZ/MFAAvalonia/releases). The [desktop workflow](../../../.github/workflows/install.yml) removes the client's bundled `runtimes`, merges the client into `install/` without replacing the MRA files, renames its launcher where applicable, and copies `logo.ico`. The installer already copies `docs/`; the workflow does not stage those guides a second time.

After changing Pipeline files, Agent source, or user guides, rerun the installer. If Agent dependencies change, first install the updated requirements into `python-embed/`.

## 7. Resource validation

[check_resource.py](../../../check_resource.py) uses the MaaFramework Python binding to load the resource bundle. Run from the repository root:

```bash
python -m pip install --upgrade maafw --pre
python tools/configure.py
python ./check_resource.py ./assets/resource/
```

A failed `post_bundle(...).status` returns a nonzero exit code. The [resource check workflow](../../../.github/workflows/check.yml) also checks resource loading. This can catch invalid resources and missing references, but it does not measure ROI accuracy or OCR success. For those, test on a device and inspect the logs.

## 8. Run the desktop client

### Graphical client (MFAAvalonia or MXU)

1. Start the emulator and make sure ADB is available.
2. Auto-detect or enter the ADB path and address under [Connection settings](../user/connection.md).
3. Select the `国服` resource, currently the only one.
4. Select tasks and options, then start the queue.

### Command line (MaaPiCli)

Select ADB, the device, and the tasks, then start execution. You can also edit `config/maa_pi_config.json` directly; escape backslashes in JSON paths. See [Using MaaPiCli](../user/maapicli.md).

## 9. Troubleshooting

| Symptom | What to check |
| --- | --- |
| Startup says `resource` is missing. | `interface.json` points at `./resource`. Check that the resource directory is beside the executable in the extracted package. |
| Enhancement or drop counting does not work. | Verify `agent.child_exec` and the copied `agent/` directory. Check whether `debug/custom/*.log` was created. |
| MaaFramework reports a version mismatch. | Compare the Python `MaaFw` version in `python-embed/` with the version of the bundled native libraries. |
| Modified resources still run the old flow. | Restart the graphical client. If it is using cached data, save useful logs before clearing the `debug/` directory and retrying. |
| OCR does not match anything. | Check the MaaCommonAssets submodule and `resource/model/ocr`. Rerun `python tools/configure.py` and reassemble the package if the OCR model is missing. |
| The launcher still has the original MFAAvalonia name. | Renaming is a workflow step, not a function of `tools/install.py`. |

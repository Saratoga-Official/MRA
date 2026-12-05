# FAQ

[简体中文](../../zh_cn/用户文档/常见问题.md)

## MRA will not start, crashes, or displays an error

Most startup problems involve missing runtimes or a failed emulator connection. Use the sections below to narrow down the cause.

### Download and install problems

Use a complete MRA archive from [GitHub Releases](https://github.com/Saratoga-Official/MRA/releases), not an individual component or the source-code ZIP. Most Windows PCs need a `win-x86_64` package; `win-aarch64` is for Windows on Arm. See [Getting started](getting-started.md#3-download-the-right-package) for the package names and client options.

### Crashes while running

If you have a discrete GPU and GPU acceleration is enabled, try turning it off:

- **MaaPiCli:** Set `gpu` to `-2` in `config/maa_pi_config.json`.
- **Graphical clients:** Clear `启用GPU加速` (Enable GPU acceleration) under `设置` → `性能设置` (Settings → Performance settings), if available.

### Missing runtimes on Windows

The following errors often indicate that a Windows runtime is missing or outdated:

- A graphical client fails with `Unable to load DLL 'MaaToolkit' or one of its dependencies`, possibly with error `0x8007045A`. Older MFAWPF builds can also show `System.Windows.Markup.XamlParseException` when constructing `MFAWPF.Views.MainWindow`.
- MaaPiCli shows a Windows application error saying the application could not start correctly.

[Install or update the runtimes](getting-started.md#2-install-the-runtimes). If both clients still crash on startup and no logs appear in the working folder, [open a GitHub issue](https://github.com/Saratoga-Official/MRA/issues) to report the dependency problem.

### The Agent takes too long to start on Windows

If a client such as MFAAvalonia hangs when launching the Agent or reports `No such file or directory`, download and re-extract the full MRA package.

### Resources failed to load

When MRA reports `资源加载失败` (Failed to load resources), [download a fresh copy](https://github.com/Saratoga-Official/MRA/releases) and extract it into a new folder rather than installing on top of the old files.

### Cannot connect to the emulator

If MRA reports `连接模拟器时发生错误` (Error connecting to the emulator), try these steps in order:

1. **Check the ADB path and address.** Follow [Connection settings](connection.md) and verify that the address belongs to the intended device or emulator instance.
2. **Stop old ADB processes.** Close MRA. In **Task Manager → Details**, look for processes with `adb` in their names. If other tools are not using them, end those processes and reconnect.
3. **Use matching ADB versions.** A newly started ADB process can stop a different version already running. If MRA, MAA, Android Studio, Alas, or a phone manager are in use together, use matching ADB versions.
4. **Change the touch method.** Some emulator releases, including versions of BlueStacks China and NoxPlayer, ship older ADB builds. Try another copy of ADB or [another touch mode](connection.md#touch-modes).
5. **Try MaaPiCli.** If an older graphical client such as MFAWPF cannot connect, try the [command-line client](maapicli.md).
6. **Check any game network accelerator.** Starting or stopping some accelerators requires restarting MRA, ADB, and the emulator before reconnecting. For UU and MuMu 12, see [MuMu's instructions (Chinese)](https://mumu.163.com/help/20240321/35047_1144608.html).
7. **Restart the computer.** This clears out stale emulator and ADB processes.
8. **Try a different emulator.** See the [upstream emulator and device guide (Chinese)](https://maa.plus/docs/zh-cn/manual/device/). MuMu 12 and LDPlayer 9 are common choices.

## Downloads are slow

- Try [MirrorChyan](mirrorchyan.md) for desktop packages and updates.
- If you still have trouble downloading, ask in the MRA community.

## Other problems

If the steps above do not resolve the problem, [open an issue](https://github.com/Saratoga-Official/MRA/issues) and follow the issue template, including the requested logs. You can also ask in the MRA QQ group: `457094182`.

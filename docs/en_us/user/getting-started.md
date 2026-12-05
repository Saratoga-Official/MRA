# Getting started

[简体中文](../../zh_cn/用户文档/新手上路.md)

MRA automates tasks in Warship Girls R. On desktop, MRA connects to a running Android emulator or device. The Android APK runs directly on the device.

## 1. Check your platform

- **Windows:** MRA supports Windows 10 and 11. For older versions, see the [upstream system FAQ (Chinese)](https://maa.plus/docs/zh-cn/manual/faq.html#%E7%B3%BB%E7%BB%9F%E9%97%AE%E9%A2%98).
- **macOS:** Both Intel and Apple Silicon builds are available. The [upstream macOS guide (Chinese)](https://maa.plus/docs/zh-cn/manual/device/macos.html) covers emulator options; not all of its instructions apply to MRA. MRA currently ships only an ADB controller, so connect to an Android emulator or device on macOS over ADB.
- **Linux:** Choose the build that matches your CPU architecture.
- **Android:** You can install the MRA APK and run it on a phone or tablet, or connect a phone to desktop MRA over ADB. See [Android](#android) below. The ADB route requires debugging access and a computer.

## 2. Install the runtimes

### Windows

Install the [Microsoft Visual C++ Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist) for your package architecture. MFAAvalonia also requires the [.NET 8 Desktop Runtime](https://dotnet.microsoft.com/en-us/download/dotnet/8.0). These commands install both for a typical x64 system:

```powershell
winget install Microsoft.VCRedist.2017.x64 Microsoft.DotNet.DesktopRuntime.8
```

### Other systems

See the prerequisites for the client you downloaded; the Windows runtimes above do not apply.

## 3. Download the right package

Download MRA from [GitHub Releases](https://github.com/Saratoga-Official/MRA/releases) or use [MirrorChyan](mirrorchyan.md) for desktop downloads. Desktop packages follow the pattern `MRA-<os>-<arch>-<client>-<tag>.zip`, where `<client>` is `MFAA` or `MXU` for a graphical client, or `PiCLI` for the command line.

### Windows

Use a `win-x86_64` package on most PCs. Use `win-aarch64` only on Windows on Arm. After extracting the package, start `MRA.exe` (graphical client) or `MaaPiCli.exe` (command-line client).

### macOS

Open the Apple menu and choose **About This Mac** to check the processor. Download `macos-x86_64` for Intel or `macos-aarch64` for Apple Silicon (M1, M2, and newer). For the command-line package, open a terminal in the extracted folder and run:

```bash
chmod +x MaaPiCli
./MaaPiCli
```

For a graphical package, open `MRA.app` if provided or run the `MRA` executable in the extracted folder. If an extracted executable lacks permission, apply `chmod +x` to that executable.

### Linux

Download the `linux-x86_64` or `linux-aarch64` package, extract it, and run the appropriate client from the extracted folder. Use `chmod +x` if the executable is not marked executable. MXU is not packaged for Linux ARM64.

### Android

Download the APK from [GitHub Releases](https://github.com/Saratoga-Official/MRA/releases). Resources are bundled into the APK, so install a new APK to update them. Building or signing your own APK is covered in the [developer Android guide](https://github.com/Saratoga-Official/MRA/blob/main/docs/en_us/developer/android.md).

To control a physical Android device from desktop MRA over ADB, see the [MaaFramework instructions](https://github.com/MaaXYZ/MaaFramework/issues/475).

## 4. Extract the complete archive

Extract the ZIP into its own folder before opening the program. On Windows, choose a location where your account can write files without an elevation prompt; avoid the root of `C:\` and `C:\Program Files\`.

> [!CAUTION]
> Do not run the executable from inside the archive viewer.

## 5. Configure your emulator

- Check the [supported emulators and devices (Chinese)](https://maa.plus/docs/zh-cn/manual/device/) and see [Connection settings](connection.md) for ADB setup.
- Make sure the game runs smoothly without severe lag.
- Use a 16:9 display with a resolution of at least `1280x720`.
- Enable ADB debugging and disable any emulator setting that keeps the game running in the background when minimized.
- Finish downloading all in-game assets before starting MRA.

## Related guides

- [Features](features.md)
- [MaaPiCli](maapicli.md)
- [Connection settings](connection.md)
- [FAQ](faq.md)
- [MirrorChyan](mirrorchyan.md)

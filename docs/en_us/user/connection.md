# Connection settings

[简体中文](../../zh_cn/用户文档/连接设置.md)

## Auto detection

With one emulator instance running, MRA can usually detect the ADB executable, connection address, and controller configuration. Common addresses are:

| Emulator | Common ADB addresses |
| --- | --- |
| MuMu Player 12 | `127.0.0.1:16384`, `:16416`, `:16448`, `:16480`, `:16512`, `:16544`, `:16576` |
| LDPlayer 9 | `emulator-5554`, `emulator-5556`, `emulator-5558`, `emulator-5560`; `127.0.0.1:5555`, `:5557`, `:5559`, `:5561` |
| BlueStacks 5 | `127.0.0.1:5555`, `:5556`, `:5565`, `:5575`, `:5585`, `:5595`, `:5554` |
| NoxPlayer | `127.0.0.1:62001`, `:59865` |
| MEmu | `127.0.0.1:21503` |

> [!NOTE]
> Each port is an alternative. Enter one complete address, such as `127.0.0.1:16416`, not the entire list.

If detection fails, check that the emulator is running and follow the manual setup below. On Windows, the original detection instructions also suggest retrying as administrator if the emulator itself runs elevated.

## ADB path

> [!NOTE]
> Auto detection normally uses the emulator's copy of ADB. If it fails, set an explicit path. Some clients offer `强制替换 ADB` (Replace ADB), which downloads Google's copy; you can also point the client to that copy yourself.

### Use the emulator's ADB

Open the emulator install directory. On Windows, while the emulator is running, right-click its process in Task Manager and choose **Open file location**. Look for an executable with `adb` in its name in that folder or its subfolders.

Examples: `adb.exe`, `HD-adb.exe`, `adb_server.exe`, and `nox_adb.exe`.

### Use Google's ADB

[Download Android SDK Platform Tools for Windows](https://dl.google.com/android/repository/platform-tools-latest-windows.zip), extract the archive, and select `adb.exe`. If you extract `platform-tools` inside the MRA folder, you can set the ADB path to `.\platform-tools\adb.exe` and move the folders together later.

## Connection address

A local emulator address usually looks like `127.0.0.1:<port>` or `emulator-<four digits>`.

### Emulator instructions and default addresses

- [BlueStacks 5](https://support.bluestacks.com/hc/zh-tw/articles/360061342631-%E5%A6%82%E4%BD%95%E5%B0%87%E6%82%A8%E7%9A%84%E6%87%89%E7%94%A8%E5%BE%9EBlueStacks-4%E8%BD%89%E7%A7%BB%E5%88%B0BlueStacks-5#%E2%80%9C2%E2%80%9D): `127.0.0.1:5555`
- [MuMu Player Pro](https://mumu.163.com/mac/function/20240126/40028_1134600.html): `127.0.0.1:16384`
- [MuMu Player 12](https://mumu.163.com/help/20230214/35047_1073151.html): `127.0.0.1:16384`
- [LDPlayer 9](https://help.ldmnq.com/docs/LD9adbserver): `emulator-5554`
- [NoxPlayer](https://support.yeshen.com/zh-CN/qt/ml): `127.0.0.1:62001`
- [MEmu](https://bbs.xyaz.cn/forum.php?mod=viewthread&tid=365537): `127.0.0.1:21503`

For other emulators, see [this reference list (Chinese)](https://www.cnblogs.com/zhaoqingqing/p/15238464.html).

### Find the port for a different instance

- **MuMu Player 12:** The upper-right area of the multi-instance manager shows the running instances' ports.
- **BlueStacks 5:** The emulator settings show the current instance's port.

**Using ADB:** Start one emulator instance and disconnect other Android devices. Open a terminal in the directory containing ADB:

```text
# Windows Command Prompt
adb devices
# Windows PowerShell
.\adb devices
```

Typical output (the list can contain either kind of address):

```text
List of devices attached
127.0.0.1:<port>        device
emulator-<four digits>  device
```

Use the address from the first column for the intended instance.

**Using Windows Resource Monitor:** After running the ADB command, open **Resource Monitor** (`Win+S` to search). On the **Network** tab, find the emulator process (for example, `HD-Player.exe`) under **Listening Ports**, then look up `adb.exe` under **TCP Connections**. A remote port matching one of the emulator's listening ports is its ADB port.

## Touch modes

1. [Minitouch](https://github.com/DeviceFarmer/minitouch) works with Android's `evdev` devices and exposes a socket for touch events and gestures. [It does not work under SELinux enforcing mode on Android 10 and later](https://github.com/DeviceFarmer/minitouch?tab=readme-ov-file#for-android-10-and-up).
2. [MaaTouch](https://github.com/MaaAssistantArknights/MaaTouch) is MAA's Java reimplementation of Minitouch. It uses Android's `InputDevice` and adds extra features. Compatibility varies with Android versions and emulators.
3. **Adb Input** issues Android's `input` command directly over ADB. It is the most compatible but also the slowest; try it when the other methods do not work.

## Running multiple MRA and emulator instances

If you need to control several emulator instances at once, use separate copies of the MRA folder. They can share one `adb.exe`, but each must use the connection address of its own emulator instance.

## MFAWPF and MFAAvalonia settings

### Extra ADB parameters

In most cases, leave these parameters set to `{}`. They correspond to the `AdbDevice` → `Config` value in `debug/config.json`. Examples:

```json
{"extras":{"mumu":{"enable":true,"index":0,"path":"D:/Program Files/Netease/MuMu Player 12"}}}
```

```json
{"extras":{"ld":{"enable":true,"index":1,"path":"C:/leidian/LDPlayer9","pid":7524}}}
```

### Optional emulator launch arguments

Set these in `设置` → `启动设置` (Settings → Startup settings) if you want the client to start or stop a particular emulator instance.

| Emulator | Argument |
| --- | --- |
| MuMu | `-v <instance>` |
| LDPlayer | `index=<instance>` |

> [!NOTE]
> Replace the entire `<instance>` placeholder with the zero-based instance number, including removing the angle brackets. Keep the space in the MuMu argument.

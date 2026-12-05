# Using MaaPiCli

[简体中文](../../zh_cn/用户文档/MaaPiCli.md)

This guide is for the command-line package. If you use a graphical client, see [Connection settings](connection.md) instead.

## 1. Select ADB and a device

The first prompt looks like this:

```text
Welcome to use Maa Project Interface CLI!

Version: v0.0.1

### Select ADB ###

        1. Auto detect
        2. Manual input

Please input [1-2]:
```

### Auto detect

Choose `1` if an emulator is already running on the same machine. MaaPiCli lists the instances it finds, for example:

```text
### Select ADB ###

        1. Auto detect
        2. Manual input

Please input [1-2]: 1

Finding device...

## Select Device ##

        1. MuMuPlayer12
                H:/Program Files/Netease/MuMuPlayer-12.0/shell/adb.exe
                127.0.0.1:16672

Please input [1-1]: 1
```

Select the instance you want MRA to control.

### Manual input

Choose `2` to enter the connection details yourself. If the CLI cannot accept an ADB path containing spaces, close MaaPiCli, edit or create `config/maa_pi_config.json`, and restart it. For example:

```json
{
    "controller": {
        "adb_path": "H:\\Program Files\\Netease\\MuMuPlayer-12.0\\shell\\adb.exe",
        "address": "127.0.0.1:16672",
        "name": "ADB 默认方式"
    },
    "resource": "XXXX",
    "task": [
        {
            "name": "XXXX",
            "option": []
        }
    ]
}
```

- `adb_path` is the path to the ADB executable. The emulator's install directory usually contains `adb.exe`. Escape each Windows backslash as `\\` in JSON, as in the example.
- `address` is the ADB address of the particular emulator instance. See [Connection settings](connection.md#connection-address) to find it.
- `XXXX` is a placeholder. Keep the resource and task names from your actual configuration, or select them in the CLI.

## 2. Add a task

On the first run, MaaPiCli asks you to pick a task:

```text
### Add task ###

        1. XXXX
        2. XXXX
        .......

Please input [1-X]:
```

Enter the number of the task you want to run.

## 3. Organize and run tasks

The menu repeats and displays the tasks currently queued:

```text
Tasks:

<The queued tasks are listed here>

### Select action ###

        1. Switch controller
        2. Switch resource
        3. Add task
        4. Move task
        5. Delete task
        6. Run tasks
```

1. **Switch controller:** Change the device, ADB address, or other controller settings.
2. **Switch resource:** Select a resource bundle. MRA currently provides one, so you usually do not need this option.
3. **Add task:** Choose another task as in the previous step.
4. **Move task:** Change the order of tasks.
5. **Delete task:** Remove a queued task.
6. **Run tasks:** Start controlling the device and execute the queue.

You can also edit `config/maa_pi_config.json` directly instead of navigating the menus.

## 4. Run on macOS

Open a terminal in the extracted package folder:

```bash
chmod a+x MaaPiCli
./MaaPiCli
```

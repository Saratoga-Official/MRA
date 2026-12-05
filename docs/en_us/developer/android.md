# Android packaging with MaaFwApp

[Developer documentation](README.md) · [简体中文](../../zh_cn/开发文档/安卓打包.md)

MaaFwApp bundles the Project Interface resources, MaaFramework native libraries, and embedded Python Agent into one APK. At runtime it uses Shizuku or root to start a privileged process. Screenshots and touch input use the Android native controller rather than ADB.

Regular users do not need to build anything: download the APK from the [GitHub releases](https://github.com/Saratoga-Official/MRA/releases).

- Packaging profile: [profile.yaml](../../../Android/profile.yaml)
- Asset staging: [stage_android.py](../../../tools/stage_android.py)
- Automation and release: [android.yml](../../../.github/workflows/android.yml)

## 1. Integration model

```text
Android/
├─ MaaFwApp/          # Git submodule with the Android host and Gradle project
└─ profile.yaml       # MRA's Android packaging profile
```

MaaFwApp is the generic host. MRA supplies `profile.yaml` to select files, set the package ID, label and icon, and specify how to launch the Agent. To update game resources, edit the assets and rebuild the APK. To update the host, update the submodule. Android does not apply the desktop resource updater; MirrorChyan can distribute the APK itself.

## 2. Profile fields

| Field | Value | Meaning |
| --- | --- | --- |
| `assets` | `../assets` | Directory containing `interface.json`. |
| `include` | `interface.json`, `resource/**`, `agent/**`, `docs/**`, `logo.png`, `LICENSE` | Allowlist relative to `assets`. |
| `exclude` | `[]` | Excludes nothing. Keep `resource/announcement/Announcement.md`, which supplies the welcome text. |
| `agent.sourceDir` | `agent-dist` | Embedded runtime output from `build_agent_bundle.py`, relative to the profile. |
| `agent.runtimes[0].executable` | `bin/python3` | MaaFwApp runs the executable with `args` and appends the Agent identifier. |
| `agent.runtimes[0].args` | `[-u, agent/main.py]` | The working directory is the extracted resource root. |
| `agent.runtimes[0].env` | `PYTHONHOME`, `PYTHONPATH`, `LD_LIBRARY_PATH`, `MAAFW_BINARY_PATH` | Runtime environment, with bundle paths and native library paths set by the profile. |
| `app.id` | `mra` | Produces the application ID `com.aliothmoon.maafw.mra`. |
| `app.label` | `MRA` | Launcher label. |
| `app.icon` | `../assets/logo.png` | PNG generated from `logo.ico`. |

The runtime declarations correspond to the interface's Agent configuration. MRA uses one Agent and one `agent.runtimes` entry. `include` cannot pick up files outside `assets/`, so stage the Agent, user guides, license, and icon before building.

## 3. Stage assets

Install Pillow first. Run from the repository root:

```bash
python tools/stage_android.py
python tools/stage_android.py --version v1.2.3  # CI: also stamp the release version
```

| Function | Behavior |
| --- | --- |
| `stage_agent()` | Copies `agent/` to `assets/agent/`, ignoring `__pycache__` and `*.pyc`. |
| `stage_license()` | Copies `LICENSE` to `assets/LICENSE`. |
| `stage_icon()` | Uses Pillow to convert `logo.ico` to `assets/logo.png`. Android does not decode the ICO file. |
| `stage_docs()` | Uses the desktop `copy_user_docs()` helper to stage only `docs/zh_cn/用户文档` and `docs/en_us/user` under `assets/docs/`, preserving both paths from the resource root. |

The staged outputs are Git-ignored. `--version` also updates `version` and `title` in `assets/interface.json`, using the same title format as the desktop installer.

## 4. Match MaaFramework versions

[MaaAgentCoreAndroid](https://github.com/Aliothmoon/MaaAgentCoreAndroid) provides the Android `maa` binding and the MaaFramework runtime used by the Agent. The client `.so` libraries inside the APK must use the same version or the protocol may be incompatible.

```yaml
AGENT_CORE_TAG: "3.13.15-maafw5.16.1"
```

The [Android workflow](../../../.github/workflows/android.yml) derives the client library tag `v5.16.1` from the `maafw5.16.1` suffix. To upgrade, update the core tag there or pass `agent_core_tag` when dispatching the workflow. `build_agent_bundle.py` drops the desktop `MaaFw==5.16.1` requirement from `agent/requirements.txt`; the Android binding comes from the core, not from PyPI.

## 5. CI builds and releases

```text
meta: compute the release or CI tag
  └─ build
       ├─ Check out MaaCommonAssets and MaaFwApp recursively
       ├─ Prepare JDK 17 and Android SDK tooling
       ├─ Resolve the core tag and MAAFW_TAG
       ├─ Install Pillow; run python configure.py
       ├─ Run python tools/stage_android.py --version <tag>
       ├─ Run setup_maa_framework.py for arm64-v8a (and x86_64 for release)
       ├─ Build Android/agent-dist for the same ABIs using agent/requirements.txt
       ├─ Write local.properties with sdk.dir, pi.profile, and ABI settings
       ├─ Decode the keystore if release signing is configured
       └─ Run Gradle assembleDebug or assembleRelease and upload the APK
  └─ release (v* tags): attach the APK and trigger MirrorChyan distribution
```

| Trigger | Output |
| --- | --- |
| Push or pull request changing Android build inputs | Debug APK for `arm64-v8a`. |
| `workflow_dispatch` | Choose debug or release via `assemble` and optionally override `agent_core_tag`. |
| `v*` tag | Release APK for `arm64-v8a` and `x86_64`, attached to the GitHub release and eligible for MirrorChyan distribution. |

Debug APKs use `MRA-android-arm64-v8a-MFWAPP-<tag>.apk`; release APKs use `MRA-android-universal-MFWAPP-<tag>.apk`. The workflow uses `android-${{ github.ref }}` as its concurrency group and cancels older runs in the same group.

## 6. Build locally

Use JDK 17, the Android SDK, Python 3 with Pillow, and a recursive checkout. These commands assume a Bash-compatible shell. Keep the tags in sync with the workflow.

```bash
python configure.py
python tools/stage_android.py

cd Android/MaaFwApp
python scripts/setup_maa_framework.py --abi arm64-v8a --tag v5.16.1
python scripts/build_agent_bundle.py --out ../agent-dist \
    --core-tag 3.13.15-maafw5.16.1 --abi arm64-v8a \
    --requirements ../../agent/requirements.txt

# Replace the placeholders with your absolute paths.
cat > local.properties <<'EOF'
sdk.dir=<absolute path to your Android SDK>
pi.profile=<absolute path to the MRA repository>/Android/profile.yaml
build.debugAbi=arm64-v8a
EOF

./gradlew :app:assembleDebug
```

The APK is under `Android/MaaFwApp/app/build/outputs/apk/`. For a release with both ABIs, run the native library setup once per ABI, pass both `--abi arm64-v8a --abi x86_64` to `build_agent_bundle.py`, and set `build.releaseAbi=arm64-v8a,x86_64` before running `./gradlew :app:assembleRelease`.

| Change | Rerun before the next Gradle build |
| --- | --- |
| Original resources inside `assets/` | Nothing extra; rebuild the APK. |
| `agent/`, user guides, `LICENSE`, or `logo.ico` | `python tools/stage_android.py`. |
| `agent/requirements.txt` | `build_agent_bundle.py`. |
| Core version | Both `setup_maa_framework.py` and `build_agent_bundle.py` with matching versions. |

## 7. Release signing

`assembleRelease` produces an unsigned APK unless a keystore is configured. CI maps its secrets to the signing environment as follows:

| Environment variable | CI secret |
| --- | --- |
| `KEYSTORE_PATH` | `ANDROID_KEYSTORE_BASE64`, decoded to `release.jks`. |
| `KEYSTORE_PASSWORD` | `ANDROID_KEYSTORE_PASSWORD` |
| `KEY_ALIAS` | `ANDROID_KEY_ALIAS` |
| `KEY_PASSWORD` | `ANDROID_KEY_PASSWORD` |

Use a debug build for local testing when you do not need release signing.

## 8. Troubleshooting

| Symptom | What to check |
| --- | --- |
| Native libraries fail to load at startup. | Run `setup_maa_framework.py` and make sure the library ABI matches the APK. |
| The Agent runtime is missing. | Check `Android/agent-dist` and make sure its ABIs match `build.debugAbi` or `build.releaseAbi`. |
| The Agent connects but reports a protocol error. | Check that `AGENT_CORE_TAG` and the client MaaFramework `.so` version match. |
| A new APK still shows old resources. | Clear app data to force a new extraction; this also resets local app settings. |
| The default icon is still used. | Rerun `stage_android.py` with Pillow installed and check that the generated `assets/logo.png` is present. |
| You need logs. | Use `adb logcat -s MaaFw` for runtime output. Agent logs are under `debug/custom/` in the app's data directory. |

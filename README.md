<div align="center">

# 🔊 AryaHub Offline Reader

**Select English text in any app, press a global hotkey, and hear it** — read aloud by a local neural TTS model,
with nothing sent to online services.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/Qt-PySide6-41CD52?logo=qt&logoColor=white)
![ONNX](https://img.shields.io/badge/ONNX-Runtime-005CED?logo=onnx&logoColor=white)

<img src="docs/social-preview.png" alt="AryaHub Offline Reader — overview" width="760">

</div>

## ✨ At a glance

| | |
|---|---|
| **What** | Windows app that reads selected text aloud with Kokoro-82M (ONNX), fully offline |
| **How** | global hotkey → grab selection → chunk text → local TTS → playback |
| **UI** | English / Persian (RTL), light and dark themes, tray icon |
| **Licensing** | see LICENSE and LICENSING.md before distributing builds |

A Windows desktop app that reads **selected English text aloud with a local neural text-to-speech model**.
Select text in any application (e.g. a PDF in Chrome, Edge or Acrobat), press a global hotkey, and it is spoken —
without copy-pasting into another tool and without sending the text to any online service.

© 2026 آریا عزیزی (Arya Azizi) | AryaHub — All Rights Reserved · <https://aryahub.ir> · [LICENSE](LICENSE)

![Main window, dark theme, reading state](docs/screenshots/main-en-dark.png)

> Screenshots are renders of the real UI code (Qt offscreen platform, Linux). Window chrome and fonts on
> Windows differ slightly. See [docs/testing.md](docs/testing.md) for what was and was not verified.

## Problem
Reading long English PDFs with a text-to-speech tool normally means selecting text, copying it, switching to
another window and pasting it. Many TTS options are online services, which means document text leaves the machine.

## Context
The project brief was a personal tool for English PDFs opened in any viewer, working with the Internet disconnected.
It is a personal project; no client, customer or production deployment is involved.

## Solution
The app registers a global hotkey (default `Ctrl+Shift+Space`), copies the current selection from the foreground
application, cleans typical PDF text artefacts, synthesizes speech with **Kokoro-82M running on ONNX Runtime**
from model files stored next to the program, and plays it with pause / resume / stop controls.
Nothing is trained or fine-tuned here: the model is an unmodified pre-trained third-party model.

## How it works
```
Hotkey (RegisterHotKey) → capture selection (clipboard snapshot → Ctrl+C → read → restore clipboard)
  → normalize text → sentence-aware chunks → background synthesis (ONNX) → audio queue → speakers
```
Details: [docs/architecture.md](docs/architecture.md).

## Key components
| Path | Responsibility |
|---|---|
| `app/hotkeys/win_hotkey.py` | Global hotkey via Win32 `RegisterHotKey` on its own thread; conflict detection (error 1409) |
| `app/clipboard/` | Selection capture, clipboard snapshot/restore (Win32 via `ctypes`) |
| `app/utils/text_normalize.py`, `chunking.py` | PDF clean-up rules; sentence splitting and chunking |
| `app/tts/kokoro_engine.py` | Local model discovery, ONNX session (CPU, optional CUDA/DirectML), synthesis |
| `app/core/reader.py`, `controller.py` | Synthesis worker with look-ahead; wiring of hotkey, engine, UI and settings |
| `app/audio/player.py` | Thread-safe mixer + `sounddevice` output stream |
| `app/ui/` | PySide6 window, settings, about dialog, tray, theming, watermark |
| `app/offline_guard.py` | Blocks non-loopback Python socket/DNS calls at runtime |
| `build.py`, `*.spec`, `installer/` | PyInstaller (onedir) build, Windows version resource, Inno Setup script |

## Technologies (all present in the code)
Python 3.12 · PySide6 (Qt 6) · ONNX Runtime · `kokoro-onnx` + Kokoro-82M voices · NumPy · `sounddevice` ·
Win32 API through `ctypes` · PyInstaller · Inno Setup · pytest.

## Setup
Windows 10/11 x64. **Easiest:** double-click `setup.bat` (installs Python 3.12 via winget if missing, creates `.venv`,
installs libraries, downloads the model once, runs a self-test, starts the app). Afterwards use `run.bat`.

Manual:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements-dev.txt
python tools/fetch_models.py --variant int8     # one-time download (needs Internet) → models/kokoro/
python main.py
```
The model is **not** in the repository (≈120 MB). After the one-time download the app needs no Internet.

## Usage
1. Select English text in any application. 2. Press `Ctrl+Shift+Space`. 3. Control playback in the window or tray.
`Space` pause/resume (window focused), `Esc` stop, `Ctrl+Shift+S` settings. Hotkey, voice, speed, volume, theme,
language (Persian/English) are configurable in the settings dialog.

## Configuration
No secrets or `.env` file are needed. Optional environment variables:

| Variable | Meaning |
|---|---|
| `ARYAHUB_MODELS_DIR` | Extra folder searched for `kokoro/` model files |
| `ARYAHUB_THREADS` | ONNX intra-op thread count (default: CPU count, max 8) |
| `ARYAHUB_ALLOW_NETWORK=1` | Disables the offline guard (developer tooling only) |

Settings: `%APPDATA%\AryaHub\OfflineReader\settings.json` · Logs: `%LOCALAPPDATA%\AryaHub\OfflineReader\logs\app.log`.
Model choice: if several files exist the app prefers `fp32 > fp16 > int8`; `python tools/diagnose.py` measures which is fastest on your CPU.

## Build
`build_exe.bat` (or `python build.py`) → `release/portable/AryaHubOfflineReader/` (PyInstaller **onedir**; models are copied next to the EXE).
`build_installer.bat` (or `python build.py --installer`) additionally needs Inno Setup 6. **Read [LICENSING.md](LICENSING.md) before
distributing a build** (GPL components in the dependency chain).

## Testing
`pytest -q tests` → **33 passed, 4 skipped** (the 4 skipped are Windows-only clipboard/hotkey tests; Linux run).
`python main.py --selftest` verifies headless offline synthesis. Full matrix of tested / reviewed / not-tested items:
[docs/testing.md](docs/testing.md). Manual offline acceptance test: [docs/offline-acceptance-test.md](docs/offline-acceptance-test.md).

## Results
No formal benchmark suite exists. Observations (single runs, `int8` model, CPU):

| Machine | Model init | Real-time factor (synthesis time ÷ audio duration) |
|---|---|---|
| Linux container used for development | ≈ 2 s | 0.75 – 1.2 over several runs |
| Maintainer's Windows machine (from pasted `selftest.json`) | 64 s | 4.64 |

A factor above 1.0 means synthesis is slower than speech; the app then pre-buffers passages before playing.
These numbers are not representative of other hardware. No audio-quality evaluation was performed.

## Limitations
- Slow CPUs: on the maintainer's machine synthesis was ~4.6× slower than real time (see Results).
- No seeking inside audio (audio is generated incrementally); *Next passage* / *Restart* are provided instead.
- Speed changes apply to passages synthesized after the change. No pitch control (not supported by the engine).
- English text only is supported by the selected voices; other languages are not implemented.
- Elevated (administrator) windows or protected viewers may ignore the synthetic copy command.
- The offline guard covers **Python-level** sockets only; it is not a firewall (see [docs/security-privacy.md](docs/security-privacy.md)).
- Builds are unsigned (Windows SmartScreen warning). GPU/DirectML code path, installer, start-with-Windows and tray were **not verified**.
- **Licensing:** `phonemizer` and `espeak-ng` (GPL-3.0-or-later) are part of the dependency chain → see [LICENSING.md](LICENSING.md).

## Security
No credentials are used or stored. Text is not sent anywhere, not written to disk, and project code does not log it
(only character counts). Details and caveats: [docs/security-privacy.md](docs/security-privacy.md).

## Project status
Working personal project, v1.0.0. Built and used by the author on Windows; not independently field-tested.

## Future improvements
- Replace the GPL phonemizer path with a permissively licensed G2P (design allows swapping `app/tts/kokoro_engine.py`).
- Verify GPU/DirectML, installer and tray behaviour on Windows; add code signing.
- Verify model SHA-256 at runtime (currently verified at build time only).

## Development notes
The application was developed with AI assistance (Claude). Requirements, Windows integration testing, builds and
release decisions are the maintainer's. Third-party components and models keep their own licenses and copyrights
([THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt)).

## License
All Rights Reserved — see [LICENSE](LICENSE), [COPYRIGHT.txt](COPYRIGHT.txt) and [LICENSING.md](LICENSING.md).
Credits: Kokoro-82M (hexgrad), kokoro-onnx (thewh1teagle), ONNX Runtime (Microsoft), Qt for Python, espeak-ng, phonemizer.

## خلاصه فارسی
برنامه‌ی ویندوزی که متن انگلیسی انتخاب‌شده در هر برنامه (مثلاً PDF) را با یک میانبر سراسری و با مدل TTS محلی
(Kokoro-82M روی ONNX) می‌خواند؛ متن به هیچ سرویس آنلاینی ارسال نمی‌شود. اجرای سریع: `setup.bat` و سپس `run.bat`.
**پیش از توزیع EXE حتماً `LICENSING.md` (بخش GPL) را بخوانید.**

---

**Arya Azizi** — AI & ML engineer · [aryahub.ir](https://aryahub.ir) · [GitHub](https://github.com/AziziArya) — if this project is useful to you, a ⭐ helps others find it.

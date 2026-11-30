# Architecture

All statements below are taken from the code in `app/`. Constants: look-ahead = 3 passages (`app/core/reader.py`),
chunk size 320 chars / first chunk 160 chars, pauses 140 ms (sentence) and 420 ms (paragraph) (`app/utils/chunking.py`).

## Data flow
```
Global hotkey (Win32 RegisterHotKey, dedicated thread)
   │ triggered("read")
   ▼
AppController.read_selection ──(own window focused?)──► read the editor text instead
   │ else: selection thread
   ▼
capture_selection: snapshot clipboard → wait until Ctrl/Shift/Alt/Win released → send Ctrl+C
                   (Ctrl+Insert for terminal windows, and as fallback) → detect change via clipboard
                   sequence number → read CF_UNICODETEXT → restore clipboard (unless snapshot lossy)
   ▼
normalize_text → make_chunks            (pure Python, no I/O)
   ▼
ReaderService worker thread: for each chunk → KokoroEngine.synthesize (ONNX Runtime) → float32 24 kHz
   │ bounded by look-ahead; first chunk slower than 0.85× real time → hold playback until 3 passages are queued
   ▼
PlayerCore (lock-protected queue, pause/hold/gain/skip) ◄── sounddevice OutputStream callback (render)
   │ events deque (chunk started / finished) → QTimer (30 ms) in the UI thread → Qt signals
   ▼
UI (state pill, progress, buttons) and tray
```

## Threads
| Thread | Role |
|---|---|
| UI (Qt main) | Widgets, signals, event drain timer |
| `hotkeys` | `GetMessageW` loop; registration changes are marshalled to it via `WM_APP` |
| `selection` | One-shot clipboard capture per hotkey press |
| `engine-init` | Model load + warm-up at start |
| synthesis worker | One per read request; cancelled by an `Event` and a session counter |
| PortAudio callback | Calls `PlayerCore.render`; no allocation-heavy work, no Qt calls |

## Components
- **Text normalization** (`text_normalize.py`): NFKC (ligatures), invisible-character removal, quote/hyphen mapping,
  de-hyphenation of `letter-⏎letter` (lower-case continuation), removal of lines that are only page numbers
  (not for single-line input), removal of short non-sentence lines repeated ≥3 times (inputs of ≥8 lines),
  en/em-dash handling, paragraph reflow. Heuristic: such rules can occasionally alter text (e.g. `well-⏎known`
  becomes `wellknown`); each rule can be disabled in Settings.
- **Chunking** (`chunking.py`): abbreviation-aware sentence split (hand-written list), packing, long-sentence splitting.
- **Engine** (`kokoro_engine.py`): searches model folders (`ARYAHUB_MODELS_DIR`, `<exe>/models`, bundled, user dir) for
  `voices-v1.0.bin` + one of `kokoro-v1.0{,.fp16,.int8}.onnx`; builds an `onnxruntime.InferenceSession`
  (CUDA/DirectML providers if available, CPU fallback) and `Kokoro.from_session`. Only voices present in the voices
  file *and* in a curated English list are offered. Pitch is not offered (unsupported).
- **Offline guard** (`offline_guard.py`): replaces `socket.socket.connect/connect_ex` and `socket.getaddrinfo` so
  non-loopback destinations raise `OfflineViolation`; sets `HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE`.
- **Settings** (`settings/store.py`): validated dataclass → JSON, atomic write. No text is stored.
- **i18n** (`i18n.py`): `fa` / `en` dictionaries; Persian switches the Qt layout direction to RTL.
- **Branding** (`branding.py`, watermark in `ui/widgets.py`): one source of identity strings; faint rotated tiled
  `AryaHub | آریا عزیزی` background, footer, About dialog, tray, logs, EXE version resource (`build.py`).

## Packaging
`AryaHubOfflineReader.spec` (PyInstaller onedir; `collect_all` for `kokoro_onnx`, `espeakng_loader`, `phonemizer`,
`language_tags`, `segments`, `csvw`, `onnxruntime`) → `build.py` copies models/notices next to the EXE →
`installer/AryaHubOfflineReader.iss` (Inno Setup). Models intentionally live outside `_internal`.

## Design decisions (rationale, not benchmarks)
| Decision | Rationale |
|---|---|
| Kokoro-82M via ONNX Runtime | Runs on CPU without PyTorch; model files 92–310 MB (measured file sizes); Apache-2.0 model license. Alternatives (Chatterbox, Coqui) were *not* benchmarked here; they were ruled out from upstream requirements known at decision time (PyTorch dependency, weight downloads, XTTS license terms) — re-check before relying on this. |
| `RegisterHotKey` instead of a keyboard hook | Documented API, no global key capture. No antivirus testing was performed. |
| Clipboard-based capture | Works across applications without per-app integration; side effects mitigated by snapshot/restore. |
| PyInstaller onedir | Faster start than onefile; models stay replaceable. |

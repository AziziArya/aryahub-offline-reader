# Testing & validation status

Legend — **TESTED**: executed. **REPORTED**: executed by the maintainer on Windows, evidence = pasted output/logs/statements
(not reproduced by the packaging pass). **REVIEWED**: code inspected only. **NOT TESTED**.

## Environments
| Env | Details |
|---|---|
| Packaging pass (Linux container) | Python 3.12.3; PySide6-Essentials 6.12.0, kokoro-onnx 0.6.1, onnxruntime 1.31.0, numpy 2.5.4, sounddevice 0.5.6, phonemizer 3.6.0, espeakng-loader 0.2.4, pytest 9.2.0, PyInstaller 6.22.3 |
| Maintainer's Windows machine | Python 3.12 venv created by `setup.ps1`; exact package versions not recorded (run `pip freeze` and add here) |

## Automated tests (`pytest -q tests`) — Linux container
**33 passed, 4 skipped.** Skipped = Windows-only (`tests/test_platform_win.py`: clipboard round-trip, snapshot/restore,
empty clipboard, hotkey register/unregister/conflict) → **NOT TESTED** by the packaging pass; run them on Windows.

| File | Covers |
|---|---|
| `test_text.py` (11) | normalization rules, abbreviations, chunk limits/pauses, long sentences, option toggles |
| `test_player.py` (7) | mixer: play-to-finish, pause/resume, stop, skip, stale session, gain/clipping, hold |
| `test_settings_hotkey_guard.py` (11) | settings round-trip/clamping/corruption, hotkey parser (valid/invalid), offline guard, `exc_summary` |
| `test_tts_pipeline.py` (4) | real model: synthesis, speed vs duration, voices, reader play/pause/resume/stop (fake audio device) |

Static check: `pyflakes` clean after the packaging pass.

## Evidence matrix
| Claim | Evidence | Status |
|---|---|---|
| Local Kokoro-82M ONNX synthesis works | `test_tts_pipeline.py`, `--selftest` (Linux source + Linux frozen build) | TESTED |
| Works on Windows, offline guard blocks network | maintainer's `selftest.json`: `ok: true, network_blocked: true` | REPORTED |
| 16 English voices exposed | log line `voices=16` (Windows) and test run | REPORTED / TESTED |
| Hotkey capture → read works on Windows | log `Selection captured: 94 chars` followed by `Read requested` | REPORTED |
| Terminal `Ctrl+C` problem fixed (Ctrl+Insert for consoles) | cause seen in log (`KeyboardInterrupt` in event filter); fix is code-reviewed only | REVIEWED |
| Windows EXE builds with `build_exe.bat` and is used daily | maintainer statement | REPORTED |
| Pre-buffering on slow CPUs | unit test of `hold`; behaviour on Windows not re-measured | TESTED (unit) |
| Persian RTL UI, dark/light themes | offscreen renders in `docs/screenshots/` (Linux) | TESTED (render only) |
| Clipboard restore preserves user content | logic reviewed; Windows tests not run | NOT TESTED |
| Hotkey conflict message | logic reviewed (error 1409); Windows test not run | NOT TESTED |
| Tray, start-with-Windows, installer (`Setup.exe`), GPU (CUDA/DirectML) | — | NOT TESTED |
| Antivirus/SmartScreen behaviour | — | NOT TESTED |
| Speech quality / naturalness | no evaluation performed | NOT AVAILABLE |
| Performance | see table below; no benchmark suite | single observations |

## Performance observations (int8 model, CPU)
| Machine | Init | Real-time factor |
|---|---|---|
| Linux container (several runs) | ≈ 2 s | 0.75 – 1.2 |
| Maintainer's Windows machine | 64 s (selftest) | 4.64 |

Measured with `main.py --selftest` / `tools/diagnose.py`. Cause of the Windows slowness was not isolated
(CPU capability, antivirus scanning and thread count are candidates). Run `python tools/diagnose.py --sweep`.

## Manual acceptance test
[offline-acceptance-test.md](offline-acceptance-test.md) — disconnect the network, run `--selftest`, read a PDF selection.

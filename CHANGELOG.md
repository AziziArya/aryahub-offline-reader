# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/). This is the **first packaging release**; earlier
history was not tracked in version control, so no prior versions are claimed.

## [1.0.0] - 2026-11-29

### Added
- Windows desktop reader (PySide6): global hotkey → selection capture → text clean-up → local TTS → playback.
- Local neural TTS engine adapter for Kokoro-82M (ONNX Runtime), 16 English (US/UK) voices exposed.
- Text normalization for PDF artefacts (de-hyphenation, ligatures/NFKC, page numbers, repeated headers/footers,
  quotes/dashes) and sentence-aware chunking.
- Background synthesis queue with bounded look-ahead; thread-safe audio mixer (pause/resume/stop/next/restart).
- System tray, settings dialog, Persian (RTL) + English UI, dark/light themes, 4 accents.
- Offline guard (blocks non-loopback Python sockets/DNS), `--selftest`, `tools/diagnose.py`.
- Build tooling: `build.py`, PyInstaller spec (onedir), Inno Setup script, one-click `setup.bat`/`run.bat`/`build_exe.bat`/`build_installer.bat`.
- Tests (33 passing + 4 Windows-only), documentation, licensing notes.

### Fixed (found during maintainer testing on Windows)
- Synthetic `Ctrl+C` interrupted the launching terminal (`KeyboardInterrupt`): terminals now use `Ctrl+Insert`;
  terminal `Ctrl+C` exits the app cleanly.
- Choppy playback on slow CPUs: adaptive pre-buffering when the first passage synthesizes slower than real time.
- Engine thread count now follows CPU count (override: `ARYAHUB_THREADS`).

### Changed (packaging pass)
- Removed unused imports/variable; replaced a cross-class private attribute access with a public property.
- Synthesis-path error logging now records exception type and location only (never the message, which could echo text).
- `requirements.txt` uses lower bounds instead of exact pins (see docs/testing.md for the verified versions).

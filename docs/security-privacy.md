# Security & privacy review

Scope: repository contents at v1.0.0. Method: manual code review plus pattern scans. Not a penetration test.

## Secrets and personal data
- Scan for API keys / tokens / passwords / private keys / e-mail addresses / phone numbers / local user paths:
  **no findings** in the repository (matches were only "design tokens" in theming code and the word "password" in
  documentation). The app uses no credentials and needs no `.env`.
- The only personal data in the repo is the author's name, brand and website (intentional attribution).

## Network behaviour
- Reviewed: `app/` contains **no network client code**. The only `socket` imports are in `offline_guard.py`
  (to block connections) and in `--selftest` (to prove the block works).
- `tools/fetch_models.py` (developer tool, outside `app/`) downloads model files from the official
  kokoro-onnx GitHub release over HTTPS and verifies SHA-256 (hashes for `int8` and voices were measured from
  that release; others are trust-on-first-use via `MANIFEST.json`).
- **Offline guard limitation:** it patches Python's `socket` module only. Native code (Qt, ONNX Runtime, PortAudio)
  could in principle use the network without passing through it. No such behaviour was observed, and no
  network-traffic capture was performed; use Resource Monitor / a firewall rule to confirm on your machine.

## Input and clipboard handling
- Global hotkey: `RegisterHotKey` (no low-level keyboard hook, no key logging).
- Synthetic input: a single `Ctrl+C` (or `Ctrl+Insert`) via `SendInput`, only after the hotkey modifiers are released.
- Clipboard contents are held **in memory only** during capture and restored afterwards. If the previous clipboard held
  formats that cannot be copied losslessly (e.g. GDI-handle formats), it is **not** restored (to avoid destroying it)
  and the selected text remains on the clipboard.
- Selected text is kept in RAM for the current/last read (`Restart` needs it) and is never written to disk.

## Logging
- Project code logs only counts/timings/state (e.g. "Selection captured: 94 chars"). Synthesis-path exceptions are
  logged as type + file:line only (`exc_summary`), because third-party messages could echo input text.
- Caveat: the global unhandled-exception hook (`app/main.py`) writes a full traceback; messages inside such
  tracebacks are not filtered.

## Persistence / system changes
- Settings JSON in `%APPDATA%`, logs in `%LOCALAPPDATA%` (1 MB × 3 rotation).
- "Start with Windows" (off by default, EXE only) writes one visible per-user `Run` value; the installer's
  uninstall step deletes it. No services, no scheduled tasks, no admin rights required.

## Supply chain / distribution
- Dependency versions are lower-bounded, not pinned (see docs/testing.md for verified versions).
- Model integrity is checked at build time (`build.py` vs `MANIFEST.json`), **not at runtime**.
- EXE/installer are unsigned. Not scanned with any antivirus product.
- **Licensing risk:** GPL-3.0-or-later components (`phonemizer`, `espeak-ng`) — see `LICENSING.md`.

# Offline acceptance test (Windows)
Copyright © 2026 Arya Azizi | AryaHub — https://aryahub.ir

1. Build: `python build.py --installer` → `release/portable/AryaHubOfflineReader/` and `AryaHubOfflineReader-Setup.exe`.
2. Confirm `models/kokoro/` is next to the EXE (≈ 120 MB for int8).
3. **Disconnect the machine from the Internet** (airplane mode / unplug Ethernet).
4. Headless proof: `AryaHubOfflineReader.exe --selftest` → open `%LOCALAPPDATA%\AryaHub\OfflineReader\logs\selftest.json`:
   expect `"ok": true`, `"network_blocked": true`.
5. Launch the EXE; status becomes **Ready** (green).
6. Open an English PDF (Chrome / Edge / Acrobat Reader), select a paragraph, press **Ctrl+Shift+Space**.
   Expect speech within ~1–3 s; passage counter advances through long selections.
7. Press **Space** (window focused) or the tray *Pause* → pauses; again → resumes; **Esc** → stops.
8. Move the Speech-Rate slider; the next passage is spoken faster/slower.
9. Close the window → app stays in the tray; hotkey still works; tray *Exit* quits.
10. Check `logs/app.log`: it must contain no document text (only character counts).
Optional: Resource Monitor → Network: the process shows no connections.

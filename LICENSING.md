# Licensing — read before distributing a build

**Owner of original code/branding:** © 2026 آریا عزیزی (Arya Azizi) | AryaHub — https://aryahub.ir

## The GPL issue (important)
`kokoro-onnx` needs a phonemizer. In the verified dependency set it pulls:

| Component | License |
|---|---|
| `phonemizer` 3.6.0 (Python package, imported by the app's engine) | **GPL-3.0-or-later** |
| `espeak-ng` shared library shipped by `espeakng-loader` | **GPL-3.0-or-later** |

A PyInstaller build that bundles and imports these is, in the common reading of the GPL, a *combined work*.
Distributing it under "All Rights Reserved / no source" is **not compatible** with the GPL.
This only matters when you **distribute** builds to other people; private use is unaffected.
This is not legal advice — consult a lawyer for a final decision.

### Your options
1. **Release the app under GPL-3.0-or-later** (publish source with the EXE). GPL §7 still lets you
   keep attribution: the author notices, the "AryaHub | آریا عزیزی" branding and the About dialog may be
   required to be preserved by downstream users as *reasonable author attributions*. You remain the copyright holder
   and can additionally license your own code differently to others (dual-licensing).
2. **Replace the phonemizer** with a permissively licensed G2P (e.g. `misaki[en]`, Apache-2.0, a dictionary-based
   English G2P) and feed phonemes to the Kokoro ONNX model (`create(..., is_phonemes=True)`). This removes
   `phonemizer`; verify that no GPL espeak fallback is bundled. *Not implemented in v1.0 — the engine layer
   (`app/tts/base.py`) is designed so this is a drop-in change in `kokoro_engine.py`.*
3. **Keep the software private/internal** (no distribution) — no license obligation.

## Other obligations
* **Qt / PySide6 (LGPL-3.0):** ship as dynamic libraries (PyInstaller *onedir* does) and include the LGPL notice
  (`THIRD_PARTY_NOTICES.txt`). Do not use `--onefile` if you want users to be able to replace the Qt libs.
* **Kokoro-82M (Apache-2.0):** keep the notice; do not claim the model as yours.
* **Never remove third-party copyright notices.**

## Publishing checklist (GitHub / website)
* Keep the **repository private** unless you have decided on a license (see options above): with "All Rights Reserved" and a
  public repository, others may view/fork on GitHub but have no right to use the code.
* **Do not attach the EXE / installer** to GitHub Releases, the website or messages to other people while the GPL components
  are bundled (option 1 or 2 above must be resolved first). The source repository itself does not bundle GPL code; it only
  lists the dependency in `requirements.txt`.
* Never commit `models/kokoro/*.onnx|*.bin` (ignored by `.gitignore`).

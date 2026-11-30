"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Build script (run on Windows):
    python build.py                 # clean, deps, validate model, build EXE, assemble release
    python build.py --skip-deps     # don't pip install
    python build.py --installer     # also compile the Inno Setup installer (needs ISCC.exe)
Output:  release/portable/AryaHubOfflineReader/   (+ zip)   and   release/AryaHubOfflineReader-Setup.exe
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app import branding  # noqa: E402

BUILD, DIST, RELEASE = ROOT / "build", ROOT / "dist", ROOT / "release"
MODEL_DIR = ROOT / "models" / "kokoro"
APP_DIR_NAME = "AryaHubOfflineReader"


def log(msg: str) -> None:
    print(f"[build] {msg}", flush=True)


def clean() -> None:
    for d in (BUILD, DIST, RELEASE):
        shutil.rmtree(d, ignore_errors=True)
    BUILD.mkdir(exist_ok=True)
    log("cleaned build/ dist/ release/")


def install_deps() -> None:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(ROOT / "requirements-dev.txt")])


def ensure_icons() -> None:
    if not (ROOT / "assets" / "icons" / "app.ico").exists() or not (ROOT / "assets" / "icons" / "check.png").exists():
        subprocess.check_call([sys.executable, str(ROOT / "tools" / "make_icon.py")])


def validate_model() -> Path:
    """Fail the build if the model is missing, truncated or differs from MANIFEST.json."""
    voices = MODEL_DIR / "voices-v1.0.bin"
    models = [p for p in MODEL_DIR.glob("kokoro-v1.0*.onnx")]
    if not voices.is_file() or not models:
        sys.exit("Model missing. Run: python tools/fetch_models.py --variant int8")
    manifest = json.loads((MODEL_DIR / "MANIFEST.json").read_text()) if (MODEL_DIR / "MANIFEST.json").exists() else {}
    for f in [voices, *models]:
        if f.stat().st_size < 1_000_000:
            sys.exit(f"{f.name} looks truncated")
        if f.name in manifest:
            h = hashlib.sha256()
            with f.open("rb") as fh:
                for b in iter(lambda: fh.read(1 << 20), b""):
                    h.update(b)
            if h.hexdigest() != manifest[f.name]["sha256"]:
                sys.exit(f"{f.name}: SHA-256 differs from MANIFEST.json")
    log("model OK: " + ", ".join(f"{f.name} ({f.stat().st_size / 1e6:.0f} MB)" for f in [*models, voices]))
    return MODEL_DIR


def write_version_info() -> Path:
    v = branding.VERSION_TUPLE
    vs = ".".join(map(str, v[:3]))
    strings = {
        "CompanyName": branding.COMPANY, "FileDescription": branding.APP_NAME, "FileVersion": vs,
        "InternalName": branding.APP_ID, "LegalCopyright": f"© {branding.YEAR} {branding.AUTHOR_EN} | {branding.COMPANY}",
        "OriginalFilename": f"{branding.APP_ID}.exe", "ProductName": branding.APP_NAME, "ProductVersion": vs,
        "Comments": f"{branding.URL} — All Rights Reserved.",
    }
    kv = ",\n        ".join(f"StringStruct({k!r}, {s!r})" for k, s in strings.items())
    text = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(filevers={v}, prodvers={v}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
        {kv}])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""
    p = BUILD / "version_info.txt"
    p.write_text(text, encoding="utf-8")
    log("version resource written")
    return p


def run_pyinstaller() -> None:
    subprocess.check_call([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                           "--distpath", str(DIST), "--workpath", str(BUILD / "pyi"), str(ROOT / "AryaHubOfflineReader.spec")])


def assemble() -> Path:
    src = DIST / APP_DIR_NAME
    out = RELEASE / "portable" / APP_DIR_NAME
    shutil.copytree(src, out)
    shutil.copytree(MODEL_DIR, out / "models" / "kokoro", ignore=shutil.ignore_patterns("*.tmp"))
    for f in ("README.md", "THIRD_PARTY_NOTICES.txt", "LICENSING.md", "COPYRIGHT.txt"):
        shutil.copy2(ROOT / f, out / f)
    shutil.copytree(ROOT / "assets" / "icons", out / "assets" / "icons", dirs_exist_ok=True)
    zpath = RELEASE / f"{APP_DIR_NAME}-{branding.VERSION}-portable.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in out.rglob("*"):
            z.write(p, p.relative_to(out.parent))
    log(f"portable: {out}\n[build] zip: {zpath}")
    return out


def build_installer(portable: Path) -> None:
    iscc = shutil.which("ISCC") or next((str(p) for p in (Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
                                                         Path(r"C:\Program Files\Inno Setup 6\ISCC.exe")) if p.exists()), None)
    if not iscc:
        sys.exit("Inno Setup 6 not found (https://jrsoftware.org/isinfo.php). Install it or add ISCC.exe to PATH.")
    subprocess.check_call([iscc, f"/DAppVersion={branding.VERSION}", f"/DSourceDir={portable}",
                           f"/DOutDir={RELEASE}", str(ROOT / "installer" / "AryaHubOfflineReader.iss")])
    log(f"installer: {RELEASE / 'AryaHubOfflineReader-Setup.exe'}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-deps", action="store_true"); ap.add_argument("--installer", action="store_true")
    ap.add_argument("--no-clean", action="store_true")
    a = ap.parse_args()
    if sys.platform != "win32":
        log("WARNING: build the Windows EXE on Windows (PyInstaller does not cross-compile).")
    if not a.no_clean:
        clean()
    BUILD.mkdir(exist_ok=True)
    if not a.skip_deps:
        install_deps()
    ensure_icons(); validate_model(); write_version_info()
    run_pyinstaller()
    portable = assemble()
    if a.installer:
        build_installer(portable)
    log("done")


if __name__ == "__main__":
    main()

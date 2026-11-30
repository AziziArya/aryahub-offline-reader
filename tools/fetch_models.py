"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

DEVELOPER TOOL (needs internet, run once on the build machine). The shipped app never downloads anything.
Downloads the Kokoro ONNX model + voices into models/kokoro and verifies SHA-256.
Hashes marked KNOWN were measured from the official release; others are trust-on-first-use and are
recorded in models/kokoro/MANIFEST.json so later builds can detect corruption/tampering.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
KNOWN = {
    "kokoro-v1.0.int8.onnx": "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
VARIANTS = {"int8": "kokoro-v1.0.int8.onnx", "fp16": "kokoro-v1.0.fp16.onnx", "fp32": "kokoro-v1.0.onnx"}
DEST = Path(__file__).resolve().parent.parent / "models" / "kokoro"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch(name: str) -> None:
    out = DEST / name
    if not out.exists():
        print(f"Downloading {name} ...")
        urllib.request.urlretrieve(BASE + name, out)
    digest = sha256(out)
    if name in KNOWN and KNOWN[name] != digest:
        out.unlink(); sys.exit(f"SHA-256 mismatch for {name}; file deleted")
    manifest = DEST / "MANIFEST.json"
    data = json.loads(manifest.read_text()) if manifest.exists() else {}
    if name in data and data[name]["sha256"] != digest:
        sys.exit(f"{name} differs from MANIFEST.json")
    data[name] = {"sha256": digest, "bytes": out.stat().st_size}
    manifest.write_text(json.dumps(data, indent=2))
    print(f"OK {name}  {out.stat().st_size / 1e6:.1f} MB  sha256={digest[:16]}…")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=VARIANTS, default="int8")
    a = ap.parse_args()
    DEST.mkdir(parents=True, exist_ok=True)
    fetch(VARIANTS[a.variant]); fetch("voices-v1.0.bin")


if __name__ == "__main__":
    main()

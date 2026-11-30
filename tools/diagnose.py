"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Performance diagnostic:  python tools/diagnose.py [--sweep]
Measures model load time and real-time factor (RTF; < 1.0 = faster than speech) for every model file in
models/kokoro, so you can keep the fastest one on this CPU. --sweep also tries 1/2/4/all CPU threads.
"""
from __future__ import annotations

import argparse
import os
import platform
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import offline_guard  # noqa: E402

offline_guard.install()
from app.tts.kokoro_engine import KokoroEngine, find_model_files  # noqa: E402

TEXT = "Select text in any reader and press the hotkey to hear it spoken locally on this computer."


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--sweep", action="store_true"); a = ap.parse_args()
    import onnxruntime as ort
    cpus = os.cpu_count() or 1
    print(f"Python {platform.python_version()} | {platform.processor()} | logical CPUs: {cpus} | onnxruntime {ort.__version__}")
    print("providers:", ort.get_available_providers())
    _, voices = find_model_files()
    models = sorted(voices.parent.glob("kokoro-v1.0*.onnx"))
    thread_list = sorted({1, 2, 4, cpus}) if a.sweep else [min(cpus, 8)]
    rows = []
    for m in models:
        for t in thread_list:
            if t > cpus:
                continue
            e = KokoroEngine("cpu", model=m, threads=t)
            t0 = time.perf_counter(); e.initialize(); load = time.perf_counter() - t0
            t0 = time.perf_counter(); au = e.synthesize(TEXT, "af_heart", 1.0); took = time.perf_counter() - t0
            dur = len(au) / e.sample_rate
            rows.append((m.name, t, load, took / dur))
            print(f"{m.name:28s} threads={t:2d}  load+warmup={load:5.1f}s  RTF={took / dur:4.2f}", flush=True)
    best = min(rows, key=lambda r: r[3])
    print(f"\nFastest: {best[0]} with {best[1]} threads (RTF {best[3]:.2f}). RTF < 1.0 means smooth live reading.")
    print("Keep only the model you want in models/kokoro (the app picks fp32 > fp16 > int8 if several exist).")


if __name__ == "__main__":
    main()

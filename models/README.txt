AryaHub Offline Reader — local voice model folder
Copyright © 2026 Arya Azizi | AryaHub — https://aryahub.ir

Expected layout (nothing is ever downloaded at runtime):
  models/kokoro/kokoro-v1.0.int8.onnx   (≈ 92 MB, recommended CPU default)   -- or --
  models/kokoro/kokoro-v1.0.fp16.onnx   (≈ 170 MB)                           -- or --
  models/kokoro/kokoro-v1.0.onnx        (≈ 310 MB, highest quality)
  models/kokoro/voices-v1.0.bin         (≈ 28 MB, required)

Get them once (developer machine, needs internet):   python tools/fetch_models.py --variant int8
Model: Kokoro-82M by hexgrad (Apache-2.0), ONNX export by thewh1teagle/kokoro-onnx (MIT).

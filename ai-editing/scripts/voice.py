"""Tạo giọng đọc, khẩu hình và hiệu ứng âm thanh: python scripts/voice.py episodes/<tên>.json"""
import asyncio
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import certifi
import numpy as np

# edge-tts chỉ tin kho chứng chỉ của certifi; tôn trọng SSL_CERT_FILE nếu máy đi qua proxy.
if os.environ.get("SSL_CERT_FILE"):
    certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts  # noqa: E402

FPS, SR = 30, 44100
episode = Path(sys.argv[1])
root = Path(__file__).resolve().parent.parent
out = root / "public" / episode.stem
out.mkdir(parents=True, exist_ok=True)
data = json.loads(episode.read_text(encoding="utf-8"))
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB"


def save(name, x):
    with wave.open(str(out / name), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


async def line(key, who, text):
    v = data["voices"][who]
    raw = out / f"{key}.raw.mp3"
    await edge_tts.Communicate(text, v["voice"], pitch=v["pitch"], rate=v["rate"], proxy=os.environ.get("HTTPS_PROXY")).save(str(raw))
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(raw), "-af", f"{TRIM},areverse,{TRIM},areverse,loudnorm=I=-16:TP=-1.5",
         "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], check=True, capture_output=True).stdout
    raw.unlink()
    x = np.frombuffer(pcm, np.int16) / 32768
    save(f"{key}.wav", x)
    n = SR // FPS
    amp = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)])
    return key, {"frames": len(amp), "mouth": [round(float(a), 2) for a in np.clip(amp / (np.percentile(amp, 92) + 1e-6), 0, 1)]}


async def main():
    lines = dict(await asyncio.gather(*(line(*l) for l in data["lines"])))
    (out / "voice.json").write_text(json.dumps(lines), encoding="utf-8")
    for k, *_ in data["lines"]:
        print(k, round(lines[k]["frames"] / FPS, 2), "s")


def sfx():
    t = lambda d: np.arange(int(SR * d)) / SR
    a = t(0.12)
    save("pop.wav", 0.28 * np.sin(2 * np.pi * (380 * a + 2600 * a**2)) * np.exp(-a * 32))
    a = t(0.35)
    noise = np.random.default_rng(1).normal(size=len(a))
    save("stamp.wav", 0.6 * np.sin(2 * np.pi * 85 * a) * np.exp(-a * 16) + 0.12 * noise * np.exp(-a * 60))
    a = t(0.7)
    save("ding.wav", 0.18 * (np.sin(2 * np.pi * 1047 * a) * np.exp(-a * 7) + (a > 0.1) * np.sin(2 * np.pi * 1568 * a) * np.exp(-(a - 0.1).clip(0) * 6)))
    a = t(0.5)
    save("wrong.wav", 0.16 * (np.sin(2 * np.pi * 247 * a) * (a < 0.18) + np.sin(2 * np.pi * 185 * a) * (a >= 0.18)) * np.exp(-a * 3) * np.minimum(1, (0.5 - a) * 20))


sfx()
asyncio.run(main())

"""Tạo giọng đọc, khẩu hình và hiệu ứng âm thanh: python scripts/voice.py episodes/<tên>.json"""
import asyncio
import json
import os
import re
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
data = json.loads(episode.read_text(encoding="utf-8"))
out = root / "public" / "voice" / data["slug"]
out.mkdir(parents=True, exist_ok=True)
# Chừa 0,15 giây ở đầu câu: cắt sát quá sẽ mất phụ âm đầu (きらい nghe thành ひらい, ビナ nghe thành リナ).
HEAD, TAIL = (f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence={s}" for s in (0.15, 0.06))


OLD = json.loads((out / "voice.json").read_text(encoding="utf-8"))["lines"] if (out / "voice.json").exists() else {}
# Câu làm xong được ghi riêng, để lần chạy sau khỏi làm lại khi mạng đứt giữa chừng.
for part in out.glob("*.line.json"):
    OLD[part.name.removesuffix(".line.json")] = json.loads(part.read_text(encoding="utf-8"))
GATE = asyncio.Semaphore(3)
ROBOT_JA = {"voice": "ja-JP-NanamiNeural", "pitch": "+35Hz", "rate": "+0%"}
ROBOT_VI = {"voice": "vi-VN-HoaiMyNeural", "pitch": "+35Hz", "rate": "+12%"}
PARTNER = {
    "boss": {"voice": "ja-JP-KeitaNeural", "pitch": "-8Hz", "rate": "+0%"},
    "doctor": {"voice": "ja-JP-KeitaNeural", "pitch": "-14Hz", "rate": "-6%"},
    "friend": {"voice": "ja-JP-KeitaNeural", "pitch": "+14Hz", "rate": "+4%"},
    "staff": {"voice": "ja-JP-NanamiNeural", "pitch": "-6Hz", "rate": "+4%"},
    "neighbor": {"voice": "ja-JP-NanamiNeural", "pitch": "-22Hz", "rate": "-4%"},
}


def script(e):
    """Danh sách (mã câu, giọng, lời). Mã câu khớp với hàm plan trong src/RobotEpisode.tsx."""
    if e.get("format") == "story":
        found = []
        for s, scene in enumerate(e["scenes"]):
            for b, beat in enumerate(scene["beats"]):
                if beat.get("ja"):
                    voice = PARTNER[scene["partner"]] if beat.get("who") == "partner" else ROBOT_JA
                    found.append((f"s{s}b{b}", voice, beat["ja"]))
                elif beat.get("say"):
                    found.append((f"s{s}b{b}", ROBOT_VI, beat["say"]))
        return found
    partner = PARTNER[e["partner"]]
    sit, twist, ex, ans, rep = e["situation"], e["twist"], e["explain"], e["answer"], e["replay"]
    rows = []
    for i, row in enumerate(ex["rows"]):
        rows.append((f"x{i}", ROBOT_VI, row["say"]))
        if row.get("ja"):
            rows.append((f"x{i}j", ROBOT_JA, row["ja"]))
    return [
        ("h1", ROBOT_JA, e["hook"]["ja"]), ("h2", ROBOT_VI, e["hook"]["say"]),
        ("s1", partner, sit["partner"]["ja"]), ("s2", ROBOT_JA, sit["robot"]["ja"]), ("s3", ROBOT_VI, sit["thought"]["say"]),
        ("t1", partner, twist["partner"]["ja"]), ("t2", ROBOT_VI, twist["say"]),
        ("e1", ROBOT_VI, ex["say"]), *rows,
        ("c1", ROBOT_VI, ans["intro"]), ("c2", ROBOT_JA, ans["ja"]),
        ("r1", partner, rep["partner"]["ja"]), ("r2", ROBOT_JA, rep["robot"]["ja"]), ("r3", partner, rep["reply"]["ja"]),
        ("z1", ROBOT_VI, e["outro"]["say"]),
    ]


def save(name, x):
    with wave.open(str(out / name), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


async def line(key, v, text):
    text = re.sub(r"\[[^\]]*\]", "", text)  # bỏ furigana, giọng đọc tự đọc kanji
    if v["voice"] == ROBOT_JA["voice"]:
        text = text.replace("ビナ", "びな")  # viết katakana thì giọng này đọc nghe như "Mina"
    source = f"{v['voice']}{v['pitch']}{v['rate']}|{HEAD}|{text}"
    if OLD.get(key, {}).get("source") == source and (out / f"{key}.wav").exists():
        return key, OLD[key]
    raw = out / f"{key}.raw.mp3"
    # Máy chủ giọng đọc hay ngắt khi bị gọi dồn dập: tối đa 3 câu một lúc, lỗi thì chờ rồi thử lại.
    async with GATE:
        for attempt in range(5):
            try:
                await edge_tts.Communicate(text, v["voice"], pitch=v["pitch"], rate=v["rate"], proxy=os.environ.get("HTTPS_PROXY")).save(str(raw))
                break
            except Exception:
                if attempt == 4:
                    raise
                await asyncio.sleep(3 * 2**attempt)
    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(raw), "-af", f"{HEAD},areverse,{TAIL},areverse,loudnorm=I=-16:TP=-1.5",
         "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], check=True, capture_output=True).stdout
    raw.unlink()
    x = np.frombuffer(pcm, np.int16) / 32768
    save(f"{key}.wav", x)
    n = SR // FPS
    amp = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)])
    made = {"source": source, "frames": len(amp), "mouth": [round(float(a), 2) for a in np.clip(amp / (np.percentile(amp, 92) + 1e-6), 0, 1)]}
    (out / f"{key}.line.json").write_text(json.dumps(made), encoding="utf-8")
    return key, made


async def main():
    todo = script(data)
    done = await asyncio.gather(*(line(*l) for l in todo), return_exceptions=True)
    failed = [f"{l[0]}: {l[2]} ({type(d).__name__})" for l, d in zip(todo, done) if isinstance(d, BaseException)]
    if failed:
        sys.exit("Chưa tạo được giọng, chạy lại lệnh này để làm tiếp:\n" + "\n".join(failed))
    lines = dict(done)
    (out / "voice.json").write_text(json.dumps({"episode": data, "lines": lines}, ensure_ascii=False), encoding="utf-8")
    for part in out.glob("*.line.json"):
        part.unlink()
    print(f"{len(lines)} câu, {sum(l['frames'] for l in lines.values()) / FPS:.1f}s lời nói -> {out}")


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

    # Chuông giờ nghỉ, đồ rơi, tua lại
    a = t(1.5)
    save("bell.wav", 0.13 * sum((a >= d) * np.sin(2 * np.pi * hz * a) * np.exp(-(a - d).clip(0) * 4) for d, hz in ((0, 659), (0.28, 523), (0.56, 587), (0.84, 392))))
    a = t(0.6)
    clack = lambda d, k: (a >= d) * np.exp(-(a - d).clip(0) * 60) * k * (np.sin(2 * np.pi * 1450 * a) + 0.6 * np.sin(2 * np.pi * 2300 * a))
    save("drop.wav", clack(0.36, 0.3) + clack(0.44, 0.2) + clack(0.5, 0.12))
    a = t(0.42)
    save("whoosh.wav", 0.2 * np.sin(2 * np.pi * (300 * a + 1500 * a**2)) * np.sin(np.pi * a / 0.42) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 26 * a))))


sfx()
asyncio.run(main())

"""Nghe lại từng câu bằng Whisper để bắt lỗi đọc sai kanji hay nuốt chữ: python scripts/hear.py <slug>"""
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # phải đặt trước khi nạp Whisper
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding="utf-8")
root = Path(__file__).resolve().parent.parent
folder = root / "public" / "voice" / sys.argv[1]
e = json.loads((folder / "voice.json").read_text(encoding="utf-8"))["episode"]
lines = {f"s{s}b{b}": beat.get("ja") or beat.get("say") for s, scene in enumerate(e["scenes"]) for b, beat in enumerate(scene["beats"]) if beat.get("ja") or beat.get("say")} if e.get("format") == "story" else {
    "h1": e["hook"]["ja"], "s1": e["situation"]["partner"]["ja"], "s2": e["situation"]["robot"]["ja"], "t1": e["twist"]["partner"]["ja"],
    **{f"x{i}j": r["ja"] for i, r in enumerate(e["explain"]["rows"]) if r.get("ja")},
    "c2": e["answer"]["ja"], "r2": e["replay"]["robot"]["ja"], "r3": e["replay"]["reply"]["ja"],
}
model = WhisperModel("small", device="cpu", compute_type="int8", download_root=str(root / "models"))
for key, text in lines.items():
    heard = "".join(s.text for s in model.transcribe(str(folder / f"{key}.wav"), language="ja" if re.search("[ぁ-んァ-ヶ一-龯]", text) else "vi")[0]).strip()
    print(f"{key}\n  viết: {re.sub(r'\[[^\]]*\]', '', text)}\n  nghe: {heard}")

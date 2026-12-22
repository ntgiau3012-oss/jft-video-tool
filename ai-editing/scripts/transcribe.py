"""Whisper -> JSON (stdout). Dùng qua `npm run transcribe -- <file>`."""
import json
import sys
from pathlib import Path

from faster_whisper import WhisperModel

media, model_name, language = sys.argv[1:4]
sys.stdout.reconfigure(encoding="utf-8")
model = WhisperModel(
    model_name,
    device="cpu",
    compute_type="int8",
    download_root=str(Path(__file__).resolve().parent.parent / "models"),
)
segments, info = model.transcribe(media, language=None if language == "auto" else language)
json.dump(
    {
        "language": info.language,
        "segments": [{"start": s.start, "end": s.end, "text": s.text.strip()} for s in segments],
    },
    sys.stdout,
    ensure_ascii=False,
)

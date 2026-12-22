"""Tạo kho âm thanh public/sfx (đã commit sẵn, chỉ chạy lại khi muốn đổi nhạc hay tiếng cười).

Cần: fluidsynth, soundfont FluidR3_GM (gói fluid-soundfont-gm) và pip install mido.
  python scripts/sounds.py <thư mục chứa clip FSD50K dạng <id>.wav>
Nhạc tự soạn. Tiếng cười: người thật, CC0, xem public/sfx/CREDITS.md.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import mido
import numpy as np

SR, FPS = 44100, 30
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
clips = Path(sys.argv[1])
out = Path(__file__).resolve().parent.parent / "public" / "sfx"
out.mkdir(parents=True, exist_ok=True)
tmp = Path(tempfile.mkdtemp())
NOTE = {n: i for i, n in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"])}


def pitch(name):
    return NOTE[name[:-1]] + 12 * (int(name[-1]) + 1)


def song(file, bpm, parts, seconds, lufs, fade=0.0, bends=()):
    """parts: [(kênh, nhạc cụ GM, âm lượng, [(phách, nốt hoặc số trống, độ dài, lực)])]"""
    mid = mido.MidiFile(ticks_per_beat=480)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    events = []
    rng = np.random.default_rng(3)
    for ch, program, volume, notes in parts:
        if ch != 9:
            events.append((0, mido.Message("program_change", channel=ch, program=program)))
        events.append((0, mido.Message("control_change", channel=ch, control=7, value=volume)))
        for at, note, length, power in notes:
            # Lệch nhịp và lực rất nhẹ cho giống người chơi.
            t = max(0, int(at * 480 + rng.normal(0, 4)))
            n = note if isinstance(note, int) else pitch(note)
            events.append((t, mido.Message("note_on", channel=ch, note=n, velocity=int(np.clip(power + rng.normal(0, 5), 1, 127)))))
            events.append((t + int(length * 480), mido.Message("note_off", channel=ch, note=n)))
    for at, ch, value in bends:
        events.append((int(at * 480), mido.Message("pitchwheel", channel=ch, pitch=int(value))))
    now = 0
    for t, m in sorted(events, key=lambda e: (e[0], e[1].type == "note_on")):
        track.append(m.copy(time=t - now))
        now = t
    mid.save(tmp / "a.mid")
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR), "-F", str(tmp / "a.wav"), SF2, str(tmp / "a.mid")], check=True, capture_output=True)
    finish(tmp / "a.wav", file, seconds, lufs, 0, fade)


def finish(src, file, seconds, lufs, start=0.0, fade=0.0, extra=""):
    chain = [f"atrim={start}:{start + seconds}", "asetpts=PTS-STARTPTS"] + ([extra] if extra else []) + [f"loudnorm=I={lufs}:TP=-2:LRA=11"]
    if fade:
        chain.append(f"afade=t=out:st={seconds - fade}:d={fade}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", ",".join(chain), "-ar", str(SR), "-ac", "2", "-b:a", "160k", str(out / file)], check=True)


def melody(text, start=0.0, step=0.5, power=92, length=0.4):
    """'C5 . Eb5' -> mỗi ô một móc đơn; dấu chấm là nghỉ."""
    return [(start + i * step, n, length, power) for i, n in enumerate(text.split()) if n != "."]


# ---- Nhạc nền
sneak = "C5 Eb5 D5 C5 . . G4 . B4 D5 F5 D5 . . G4 . C5 Eb5 G5 Eb5 . . F5 . Eb5 D5 B4 G4 C5 . . . "
bass = [(b * 4 + k * 2, n, 0.5, 90) for r in range(2) for b, (x, y) in enumerate([("C3", "G2"), ("D3", "G2"), ("C3", "G2"), ("G2", "C3")]) for k, n in enumerate((x, y)) for b in [b + r * 4]]
ticks = [(i + 0.5, 37, 0.1, 46) for i in range(32)] + [(i * 2 + 1, 42, 0.1, 40) for i in range(16)]
song("music-sneaky.mp3", 116, [(0, 45, 105, melody(sneak)), (1, 45, 100, bass), (2, 70, 74, melody(sneak.replace("5", "3").replace("4", "2").replace("3", "4").replace("2", "3"), 16, power=70)), (0, 45, 105, melody(sneak, 16)), (9, 0, 70, ticks)], 16.85, -20, 0.3)

tune = "E5 G5 . A5 G5 . E5 . F5 A5 . C6 A5 . F5 . G5 B5 . D6 B5 . G5 . C6 . G5 E5 C5 . . . "
chords = [("C4", "E4", "G4"), ("F4", "A4", "C5"), ("G4", "B4", "D5"), ("C4", "E4", "G4")] * 2
strum = [(b * 4 + k + 0.5, n, 0.3, 66) for b, c in enumerate(chords) for k in range(4) for n in c]
root = [(b * 4 + k * 2, n, 0.8, 88) for b, r in enumerate(["C3", "F2", "G2", "C3"] * 2) for k, n in enumerate((r, {"C3": "G2", "F2": "C3", "G2": "D3"}[r]))]
clap = [(i * 2 + 1, 39, 0.1, 50) for i in range(16)] + [(i * 0.5, 70, 0.1, 38) for i in range(64)]
song("music-bouncy.mp3", 132, [(0, 12, 110, melody(tune) + melody(tune, 16)), (1, 24, 84, strum), (2, 32, 96, root), (3, 78, 46, melody(tune, 16, power=62)), (9, 0, 70, clap)], 14.85, -20, 0.3)

pub = "A4 . C5 D5 E5 . D5 C5 D5 . E5 G5 A5 . G5 E5 G5 A5 G5 E5 D5 . C5 A4 C5 D5 E5 D5 A4 . . . "
drum = [(i * 4 + d, 36, 0.4, p) for i in range(8) for d, p in ((0, 84), (1.5, 58), (2, 74))] + [(i * 4 + 3, 76, 0.1, 60) for i in range(8)] + [(i * 4 + 3.5, 77, 0.1, 54) for i in range(8)]
koto = [(b * 4 + k * 0.5, n, 0.6, 54) for b in range(8) for k, n in enumerate(["A3", "E4", "A4", "E4", "G3", "D4", "G4", "D4"])]
song("music-izakaya.mp3", 118, [(0, 106, 112, melody(pub) + melody(pub, 16)), (1, 107, 84, koto), (9, 0, 90, drum)], 16.57, -20, 0.3)

RATE = lambda bpm: 32 * 60 / bpm + 0.3
calm = "E5 . G5 . B5 . A5 G5 E5 . D5 . . . . . D5 . E5 . G5 . E5 D5 B4 . . . D5 . . . "
pads = [(b * 4 + r * 16, n, 3.8, 58) for r in range(2) for b, c in enumerate([("C4", "E4", "B4"), ("A3", "E4", "G4"), ("D4", "F4", "A4"), ("G3", "D4", "F4")]) for n in c]
song("music-calm.mp3", 92, [(0, 4, 104, melody(calm, length=0.9, power=76) + melody(calm, 16, length=0.9, power=80)), (1, 24, 80, pads), (2, 32, 90, [(b * 4 + r * 16 + k, n, 1.6, 74) for r in range(2) for b, n in enumerate(["C3", "A2", "D3", "G2"]) for k in (0, 2.5)]), (9, 0, 58, [(i + 0.5, 70, 0.1, 40) for i in range(32)])], RATE(92), -20, 0.3)

trip = "G4 C5 E5 . D5 C5 D5 . A4 D5 F5 . E5 D5 E5 . G5 . E5 C5 A4 . C5 . D5 E5 D5 B4 C5 . . . "
strums = [(b * 4 + r * 16 + k, n, 0.35, 64) for r in range(2) for b, c in enumerate([("C4", "E4", "G4"), ("D4", "F4", "A4"), ("A3", "C4", "E4"), ("G3", "B3", "D4")]) for k in (0, 1, 1.5, 2.5, 3, 3.5) for n in c]
song("music-travel.mp3", 126, [(0, 73, 104, melody(trip, length=0.45) + melody(trip, 16, length=0.45)), (1, 25, 88, strums), (2, 33, 92, [(b * 4 + r * 16 + k, n, 0.8, 84) for r in range(2) for b, n in enumerate(["C3", "D3", "A2", "G2"]) for k in (0, 2)]), (9, 0, 66, [(i * 2 + 1, 39, 0.1, 54) for i in range(16)] + [(i * 0.5, 70, 0.1, 40) for i in range(64)])], RATE(126), -20, 0.3)

fest = "D5 . E5 G5 A5 A5 G5 A5 B5 A5 G5 E5 G5 . . . A5 . B5 A5 G5 E5 D5 E5 G5 E5 D5 B4 D5 . . . "
taiko = [(i * 4 + d, n, 0.3, p) for i in range(8) for d, n, p in ((0, 41, 96), (1, 45, 64), (1.5, 45, 70), (2, 41, 88), (3, 45, 72), (3.5, 45, 62))] + [(i * 2 + 1, 67, 0.1, 46) for i in range(16)]
song("music-festival.mp3", 138, [(0, 72, 104, melody(fest, length=0.45) + melody(fest, 16, length=0.45)), (1, 106, 80, melody(fest.replace("5", "4").replace("B4 D4", "B3 D4"), power=66) + melody(fest.replace("5", "4").replace("B4 D4", "B3 D4"), 16, power=66)), (9, 0, 86, taiko)], RATE(138), -20, 0.3)

job = "C5 . C5 E5 . G5 . E5 F5 . F5 A5 . G5 . . E5 . E5 G5 . C6 . G5 F5 E5 D5 . C5 . . . "
song("music-work.mp3", 112, [(0, 11, 104, melody(job) + melody(job, 16)), (1, 45, 84, [(b * 4 + r * 16 + k, n, 0.3, 66) for r in range(2) for b, c in enumerate([("E4", "G4"), ("F4", "A4"), ("E4", "G4"), ("F4", "B4")]) for k in (1, 3) for n in c]), (2, 32, 96, [(b * 4 + r * 16 + k, n, 0.7, 86) for r in range(2) for b, (x, y) in enumerate([("C3", "G2"), ("F2", "C3"), ("C3", "G2"), ("G2", "C3")]) for k, n in ((0, x), (2, y))]), (9, 0, 62, [(i, 76 if i % 4 else 77, 0.1, 50) for i in range(32)])], RATE(112), -20, 0.3)

# ---- Câu nhạc chọc cười
song("sad.mp3", 84, [(0, 40, 116, [(0, "E5", 0.9, 90), (1, "D5", 0.45, 84), (1.5, "C5", 0.45, 82), (2, "B4", 1.4, 88)])], 2.5, -19, 0.5)
song("suspense.mp3", 100, [(0, 44, 112, [(0, n, 3, 84) for n in ("C3", "Gb3", "C4", "Eb4")]), (9, 0, 80, [(k, 41, 0.3, 70) for k in (0, 0.5, 1.5, 2)])], 1.9, -21, 0.4)
song("sparkle.mp3", 120, [(0, 9, 110, melody("E6 G6 B6 E7", 0, 0.14, 90)), (1, 98, 60, [(0.4, "E6", 1.2, 70)])], 1.5, -20, 0.6)
song("drumroll.mp3", 120, [(9, 0, 105, [(i * 0.1, 38, 0.08, 46 + i * 1.4) for i in range(28)] + [(3, 49, 1.5, 100), (3, 36, 0.4, 110)])], 2.5, -19, 0.6)
wah = [(0, "Bb4", 0.42, 100), (0.5, "A4", 0.42, 98), (1.0, "Ab4", 0.42, 96), (1.5, "G4", 2.4, 104)]
wobble = [(1.6 + i * 0.03, 0, 1500 * np.sin(i * 0.75) - 22 * i) for i in range(74)]
song("fail.mp3", 128, [(0, 57, 120, wah), (1, 58, 70, [(a, pitch(n) - 12, d, p - 15) for a, n, d, p in wah])], 2.0, -17, 0.25, wobble)
song("tada.mp3", 150, [(0, 61, 116, [(0, "G4", 0.2, 96), (0.33, "G4", 0.2, 96), (0.66, "G4", 0.2, 100)] + [(1, n, 2.2, 108) for n in ("C4", "E4", "G4", "C5")]), (1, 9, 100, melody("G5 C6 E6 G6 C7", 1, 0.17, 96)), (9, 0, 90, [(1, 49, 2, 82)])], 1.7, -17, 0.5)
song("climb.mp3", 60, [(0, 13, 120, [(i * 5 / FPS, n, 0.2, 104 + i * 3) for i, n in enumerate(["C5", "D5", "E5", "G5", "A5", "C6"])])], 1.3, -18, 0.3)
song("huh.mp3", 120, [(0, 45, 110, [(0, "C5", 0.2, 96), (0.3, "Gb5", 0.5, 104)]), (9, 0, 105, [(0.75, 58, 1, 112)])], 1.5, -19, 0.4)

# ---- Tiếng người: (tệp, clip, từ giây, dài, LUFS, cao độ)
VOICES = [
    ("laugh-crowd", 324894, 0.45, 2.5, -19, 1), ("laugh-group", 333403, 0.1, 2.7, -20, 1), ("chuckle-crowd", 242236, 0.1, 2.2, -21, 1),
    ("gasp", 333396, 0.05, 0.9, -19, 1), ("laugh-vina", 235103, 0.04, 1.75, -18, 1.16), ("giggle-vina", 235101, 0.05, 1.9, -19, 1.16),
    ("laugh-boss", 166141, 0.2, 0.8, -18, 1), ("laugh-friend", 190627, 0.05, 0.95, -18, 1.04),
    ("laugh-vina-2", 235099, 0.04, 1.4, -18, 1.16), ("giggle-vina-2", 252218, 0, 0.45, -19, 1.1), ("laugh-boss-2", 191898, 4.25, 0.95, -18, 1),
    ("laugh-friend-2", 154507, 0.1, 1.6, -18, 1.04), ("laugh-woman", 319346, 0.1, 1.9, -18, 1), ("laugh-woman-2", 433921, 0.28, 1.6, -18, 1),
    ("laugh-crowd-2", 333400, 0.1, 3.0, -19, 1), ("laugh-party", 337795, 0, 2.6, -19, 1), ("chuckle-soft", 242239, 0.08, 1.4, -21, 1), ("cheer", 139971, 0.2, 2.4, -19, 1),
]
mouths = {}
for name, clip, start, seconds, lufs, up in VOICES:
    extra = f"asetrate={int(SR * up)},aresample={SR}" if up != 1 else ""
    src = tmp / "c.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clips / f"{clip}.wav"), "-ar", str(SR), "-ac", "1", str(src)], check=True)
    finish(src, f"{name}.mp3", seconds, lufs, start, 0.25, extra)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out / f"{name}.mp3"), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16) / 32768
    n = SR // FPS
    amp = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x) - n, n)])
    mouths[name] = [round(float(a), 2) for a in np.clip(amp / (np.percentile(amp, 92) + 1e-6), 0, 1)]
root_dir = out.parent.parent
text = "// Sinh bởi scripts/sounds.py: khẩu hình theo từng khung của mỗi tiếng cười.\n/** @type {Record<string, number[]>} */\nexport const LAUGHS = {\n"
text += "".join(f"  '{k}': {json.dumps(v)},\n" for k, v in mouths.items()) + "};\n"
(root_dir / "src" / "laughs.mjs").write_text(text, encoding="utf-8")

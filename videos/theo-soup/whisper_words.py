# Rebuild audio/words.json from real whisper word timings (the kit's own method).
# Transcribes audio/voice.mp3 with faster-whisper (medium.en, word timestamps),
# then aligns the recognised words to the 384 script words and writes words.json.
# If alignment fails, the existing proportional words.json is left untouched.
# Run: ~/workspace/whisper-venv/bin/python videos/theo-soup/whisper_words.py
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "audio", "voice.mp3")
OUT = os.path.join(HERE, "audio", "words.json")
SCRIPT_WORDS = json.load(open(os.path.join(HERE, "audio", "words.json"), encoding="utf-8"))
SCRIPT = [w["word"] for w in SCRIPT_WORDS]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


from faster_whisper import WhisperModel  # noqa: E402

print("loading model medium.en ...", flush=True)
model = WhisperModel("medium.en", device="cpu", compute_type="int8")
print("transcribing ...", flush=True)
segments, _info = model.transcribe(AUDIO, language="en", word_timestamps=True)
heard = []
for seg in segments:
    for wd in seg.words:
        heard.append({"word": wd.word.strip(), "start": round(wd.start, 3), "end": round(wd.end, 3)})
print(f"whisper heard {len(heard)} words, script has {len(SCRIPT)}", flush=True)

a = [norm(w["word"]) for w in heard]
b = [norm(w) for w in SCRIPT]
sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
ratio = sm.ratio()
print(f"alignment ratio: {ratio:.3f}", flush=True)
if ratio < 0.9:
    print("alignment too weak; keeping the proportional words.json")
    sys.exit(2)

# Map each script word to a whisper word (or interpolate between neighbours).
result = [None] * len(b)
heard_used = [None] * len(a)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1):
            result[j1 + k] = heard[i1 + k]
            heard_used[i1 + k] = True
# Fill gaps by interpolating between the nearest mapped neighbours.
for j in range(len(b)):
    if result[j] is not None:
        continue
    prev = next((result[k] for k in range(j - 1, -1, -1) if result[k]), None)
    nxt = next((result[k] for k in range(j + 1, len(b)) if result[k]), None)
    if prev and nxt:
        span = nxt["start"] - prev["end"]
        result[j] = {"word": SCRIPT[j], "start": round(prev["end"], 3),
                     "end": round(prev["end"] + span * 0.5, 3)}
    elif prev:
        result[j] = {"word": SCRIPT[j], "start": round(prev["end"], 3),
                     "end": round(prev["end"] + 0.25, 3)}
    elif nxt:
        result[j] = {"word": SCRIPT[j], "start": round(max(0.0, nxt["start"] - 0.25), 3),
                     "end": round(nxt["start"], 3)}
    else:
        result[j] = {"word": SCRIPT[j], "start": 0.0, "end": 0.25}
for j, r in enumerate(result):
    r["word"] = SCRIPT[j]
    r["start"] = round(float(r["start"]), 3)
    r["end"] = round(float(r["end"]), 3)

json.dump(result, open(OUT, "w", encoding="utf-8"), indent=1)
print(f"wrote {OUT}: {len(result)} words, last end {result[-1]['end']}s, "
      f"V.end = {result[-1]['end'] + 0.25:.2f}s")

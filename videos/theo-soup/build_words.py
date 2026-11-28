# Build videos/theo-soup/audio/words.json for the kit's Video class.
# Reads the authoritative narration from the Theo SCRIPT.md (8 sections),
# reads the measured Piper cue timings (timing-3d-v2.json, per-cue start/end
# measured from the actual narration audio), and distributes each cue's span
# across its words proportionally to word length.
# Verifies: cue words concatenated == script words, total == 384 words.
# Also prints the word-index range of every story beat (for shots.py).
# Run: python3 videos/theo-soup/build_words.py   (plain python, no Blender)
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.expanduser("~/workspace/your_files/in-this-town-theo/SCRIPT.md")
TIMING = os.path.expanduser("~/workspace/your_files/in-this-town-theo/animation-3d/timing-3d-v2.json")
OUT = os.path.join(HERE, "audio", "words.json")

BEAT_NAMES = [
    "Hook", "Sound", "The rule", "The soup",
    "The night I stayed up", "The town stops me", "The peak", "Payoff",
]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


# --- 1. script words, per beat -------------------------------------------
text = open(SCRIPT, encoding="utf-8").read()
beats = []
for m in re.finditer(r"^### \d+\. .*?\n> (.+)$", text, re.M):
    beats.append(m.group(1).strip())
assert len(beats) == 8, f"expected 8 beats, got {len(beats)}"
beat_words = [b.split() for b in beats]
script_words = [w for bw in beats for w in bw.split()]
print(f"script: {len(script_words)} words in {len(beats)} beats")
for i, bw in enumerate(beat_words):
    print(f"  beat {i + 1} ({BEAT_NAMES[i]}): {len(bw)} words")

# --- 2. cue timings --------------------------------------------------------
timing = json.load(open(TIMING, encoding="utf-8"))
cues = timing["cues"]
print(f"cues: {len(cues)}, audio total {timing['total_seconds']:.2f}s")
cue_words = [w for c in cues for w in c["text"].split()]
print(f"cue words: {len(cue_words)}")
mismatch = [(i, a, b) for i, (a, b) in enumerate(zip(script_words, cue_words)) if norm(a) != norm(b)]
assert len(script_words) == len(cue_words), (len(script_words), len(cue_words))
assert not mismatch, f"word mismatch at {mismatch[:5]}"
print("cue words match script words exactly (normalised)")

# --- 3. distribute cue spans across words ----------------------------------
words = []
for c in cues:
    ws = c["text"].split()
    span = c["end"] - c["start"]
    weights = [max(len(norm(w)), 1) for w in ws]
    total_w = sum(weights)
    t = c["start"]
    for w, wt in zip(ws, weights):
        dur = span * wt / total_w
        words.append({"word": w, "start": round(t, 3), "end": round(t + dur, 3)})
        t += dur
    words[-1]["end"] = round(c["end"], 3)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(words, open(OUT, "w", encoding="utf-8"), indent=1)
print(f"wrote {OUT}: {len(words)} words, last end {words[-1]['end']}s, "
      f"V.end = {words[-1]['end'] + 0.25:.2f}s")

# --- 4. beat word-index ranges (0-based, for @S decorators) ----------------
idx = 0
for i, bw in enumerate(beat_words):
    print(f"beat {i + 1}: words {idx}..{idx + len(bw) - 1} "
          f"({words[idx]['start']:.2f}s..{words[idx + len(bw) - 1]['end']:.2f}s)")
    idx += len(bw)

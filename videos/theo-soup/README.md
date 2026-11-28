# theo-soup — "In This Town: The Boy Who Left Soup on the Step"

Original fiction by Muse, built with the **roblox-story-kit** engine
(`rbx.chars` / `rbx.story` / `rbx.world`, Blender 5.2 + Eevee).
**Not rendered here on purpose** — this folder is rendered on GitHub
(see `../../.github/workflows/render.yml`).

## Story (384 words, ~114 s, 9:16 vertical)
Theo, 9, leaves a bowl of soup every night for Mr. Bram, the old man at the
end of the street everyone calls a monster. The town stops him; the peak is
Theo taking the soup to Bram's door and finding a house full of every kept
button, marble and flower — plus a photo of young Bram in front of his soup
shop. Payoff: every house leaves a bowl out, and nobody locks their door
at six.

## Files
- `shots.py` — 40 shots, each keyed to script word indices (`@S(i, a, b)`).
  Characters: Theo (`Char`, skin `#f2c79b`, blue shirt, spiky hair, face
  "kid"), Mr. Bram (grey hair, beard, face "plain"), Mum, young Bram
  (face "hero"), randomised townies. Sets: the kit's `W.town()` street
  (Theo's yellow house at (-8,-26), Bram's dark house at (16,-26)), a
  warm interior room, and a sepia soup-shop memory. Props built from the
  kit's primitives: soup bowls, buttons, marbles, flowers, shelves full
  of kept gifts, a photo frame.
- `script.txt` — the exact narration text (8 beats).
- `audio/voice.wav` + `audio/voice.mp3` — narration, Piper
  `en_US-danny-low`, male, ~202 wpm. Pre-recorded: no voice service is
  needed at render time (the kit's Flashloop voice step is skipped).
- `audio/words.json` — 384 words with start/end times, measured from the
  real audio with faster-whisper (`medium.en`, word timestamps, alignment
  ratio 0.98 against the script). Drives shot timing, lip-sync
  (`lips()`) and the one-word captions in `finish.py`.
- `build_words.py` — rebuilds `words.json` from the measured Piper cue
  timings (proportional fallback, kept for reference).
- `whisper_words.py` — the faster-whisper rebuild used for the shipped
  `words.json` (needs `~/workspace/whisper-venv`, not part of the repo).

## Validation done here (no render)
- `py_compile` clean on `shots.py`.
- Shot tiling replicates `Video.check()`: 40 shots tile 0.00–113.95 s
  with no gaps/overlaps (mean shot 2.9 s, longest 7.2 s — shot 14, which
  has 4 internal camera moves across the three gifts).
- All 61 `w(n)` references in range (0–383); all 18 `sfx()` names exist
  as `.wav` files in `sfx/`; every kit function, `Cam` method, `act()`
  pose, face expression and eye/mouth cell used was checked against the
  engine source (`rbx/core.py`, `rbx/world.py`, `rbx/story.py`,
  `rbx/acting.py`, `rbx/chars.py`).
- Deliberate deviations from the kit playbook: the story is calm
  (~20 cuts/min, not 50–60) because the narration is a calm story, not a
  gag reel; no music bed (`finish.py --no-music` — the house track would
  need a YouTube download at render time).

## Render (on GitHub)
1. Push this repo to GitHub.
2. Actions → "Render Theo Soup" → Run workflow (default: `final`, all
   shots, 24 samples).
3. Six parallel jobs render shot groups, then the finish job mixes
   voice + SFX, burns one-word captions, and uploads
   `videos/theo-soup/out/final.mp4` (1080×1920) and `final_phone.mp4`
   (720×1280, ~25 MB) as artifacts.

Local render (if you have Blender 5.2+ and ffmpeg):
```
python3 tools/blend.py theo-soup cues
python3 tools/blend.py theo-soup final
python3 tools/finish.py theo-soup --no-music
```
Preview one shot first: `python3 tools/blend.py theo-soup preview 1-5`.

## Known risks at first render
- The shots were validated statically, not by rendering. If a shot
  fails, `blend.py` prints `shot XX FAILED` with a traceback and keeps
  going; fix that shot and re-run `final <ids>` for just those shots.
- Eevee on GitHub runners is software rendering (llvmpipe): the full
  ~3,420 frames at 1080×1920 take a while — the workflow splits them
  across 6 parallel jobs. Use `samples: 16` for a faster first pass.

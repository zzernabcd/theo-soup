# Theo Soup — Roblox Story Kit animation

**"In This Town: The Boy Who Left Soup on the Step"** — an original Roblox-style
3D story short (9:16, ~114 s), built with the
[roblox-story-kit](https://github.com/) engine (Blender + Eevee) and rendered
on GitHub Actions. Theo leaves soup for Mr. Bram, the "monster" at the end
of the street — and finds out he used to feed the whole town.

## Render it on GitHub

1. Push this repo to GitHub (or upload the zip — see below).
2. **Actions → "Render Theo Soup" → Run workflow.**
   - `mode: final` (default) renders all 40 shots in 6 parallel jobs, then
     mixes voice + SFX, burns one-word captions, and uploads the video.
   - `mode: preview` renders one middle frame per shot first — check the
     look before committing to the full render.
   - `shots` can limit a run to one range (e.g. `29-34`) to redo just
     those shots; `samples` trades quality for speed (24 default, 16 is
     faster).
3. Download **`theo-soup-final`** from the run's artifacts:
   `final.mp4` (1080×1920) and `final_phone.mp4` (720×1280, ~25 MB).

**Time:** Eevee on GitHub runners is software rendering, so the full
~3,420 frames take a while — split across 6 jobs, expect roughly 30–90
minutes per job at 24 samples. `samples: 16` is a good first pass.

## Render it locally

Needs Blender 5.2+ and ffmpeg (and `numpy` for the audio mix):

```bash
python3 tools/blend.py theo-soup preview all   # check the look first
python3 tools/blend.py theo-soup cues          # collect SFX cues
python3 tools/blend.py theo-soup final         # every frame, full res
python3 tools/finish.py theo-soup --no-music   # mix + captions + mp4
```

## What's in the repo

| Path | What it is |
|---|---|
| `videos/theo-soup/shots.py` | The animation: 40 shots keyed to script word indices |
| `videos/theo-soup/script.txt` | The narration text (384 words, 8 beats) |
| `videos/theo-soup/audio/` | Narration (`voice.wav` / `voice.mp3`, Piper `en_US-danny-low`, male) + `words.json` (word timings from faster-whisper) |
| `videos/theo-soup/README.md` | Shot list, characters, validation notes |
| `rbx/`, `tools/`, `assets/`, `sfx/` | The roblox-story-kit engine (v2.2, Flashloop edition) |
| `.github/workflows/render.yml` | The GitHub Actions render pipeline |
| `config.json` | Blender auto-detect + caption font (DejaVu Sans, present on runners) |

## Notes

- **No Flashloop needed.** The kit's Flashloop steps (narrator voice,
  character sheets, covers) are skipped: the narration is pre-recorded
  and the characters/sets are built procedurally by the Blender engine.
- **No music bed.** `finish.py` runs with `--no-music`; add a track to
  `music/` and drop the flag if you want the house bed.
- The shots were validated statically (tiling, word indices, SFX names,
  every kit API used) but **not rendered locally** — the first GitHub
  run is the real test. If a shot fails, the workflow log says
  `shot XX FAILED` with a traceback; fix it and re-run with
  `shots` set to that range.

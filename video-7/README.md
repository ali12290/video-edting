# Video 7 — Top 1% Cinematic 3D Animations (Zane Hoyer)

**Video:** https://www.youtube.com/watch?v=2cIeQKsMo6Q
**Title:** "Top 1% Cinematic 3D Animations (50+ Claude Prompts)"
**Channel:** Zane Hoyer
**Length:** 5:57 | **Language:** English | **Views:** 264,186 (checked 9 Dec 2026)

Topic: cinematic 3D animations made with Claude skill
(/cinema-skill) + Higgsfield reference images + Blender (real 3D,
no AI video); 50+ prompts for 3D scenes, crime documentary shots,
map/globe animations and UI animations.

## The editing style

- Talking head: Zane in a dark studio, warm light, a monitor behind
  him showing the 3D scene. A pill-shaped toolbar sits at the bottom
  of the frame — "Manual Editing" and "AI" (highlighted) with a
  search icon.
- Screen recordings (Claude chat UI, Blender 3D viewport) shown on a
  DARK GRID background, with a small picture-in-picture of the
  talking head in the bottom-right corner.
- Cinematic 3D animation examples shown full screen: glass UI cards
  (a padlock, "6 digit code"), warm orange bokeh backgrounds, a
  crime-board scene in Blender.
- Fast, confident pacing, about 1 cut per 3.6 seconds. The video ends
  on a fade to WHITE.

## Files

- `cinematic-3d-style.py` — the recreation script (original code,
  written from scratch; NOT the creator's project file — that is
  not public).
- This README.

## How to use

You need: ffmpeg + ffprobe, Python 3.8+, a voiceover audio file,
a talking-head video, screen recordings, and 3D stills or clips.

```bash
python3 cinematic-3d-style.py --voice voiceover.mp3 --spec spec.txt \
    --output cinematic.mp4
```

Optional: `--music music.mp3` adds a very quiet music bed.
`--font font.ttf` changes the text font.

Example `spec.txt`:

```
talk|0|8|zane.mp4|0
screen|8|12|claude.mp4|0|zane.mp4|30
clip|20|6|padlock.png
title|26|4|TOP 1% CINEMATIC 3D ANIMATIONS
```

Segments must be in time order and must not overlap. The `screen`
segment takes an optional picture-in-picture video (the last two
fields). The video always ends with a 1-second fade to white, like
the original. See the top of `cinematic-3d-style.py` for the full
list of segment types.

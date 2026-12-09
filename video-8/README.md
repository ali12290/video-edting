# Video 8 — How to Make AI Animation That Doesn't Look Generic (Flick)

**Video:** https://www.youtube.com/watch?v=Bf_ZGWc5l1o
**Title:** "How to Make AI Animation That Doesn't Look Generic (Full Breakdown)"
**Channel:** Flick
**Length:** 8:02 | **Language:** English | **Views:** 317,886 (checked 9 Dec 2026)

The film inside the video is "Happy Souls Alive" by Simay Ezer Pekcan,
made entirely in Flick. Chapters: Intro, Meet the Director, Tutorial
Overview, Find Your Style, Characters and Props, Build the Scene, Outro.

## The editing style

- Cinematic AI-animation clips shown full screen: extreme close-ups
  (a needle and red thread), dark candlelit scenes, stylised
  characters. Slow, film-like movement.
- White rule captions over the clips, e.g. "Overly detailed textures
  may cause pixel drift during animation".
- Mood-board grids: many animation stills tiled in a grid with a
  coloured text overlay, e.g. "Find your visual style at Flickpedia".
- Screen recordings (ChatGPT character turnaround sheet, a 3D
  viewport with grey blocks, the Flick app with clip thumbnails and
  prompt text) shown inside WHITE frames on a dark background, with
  lower-third branding: "FLICK" bottom-left and the project name
  bottom-right ("HAPPY SOULS ALIVE - SIMAY EZER PEKCAN").
- Clean white text layouts: a heading, a paragraph (one phrase
  highlighted), and a reference image on the right.

## Files

- `ai-animation-style.py` — the recreation script (original code,
  written from scratch; NOT the creator's project file — that is
  not public).
- This README.

## How to use

You need: ffmpeg + ffprobe, Python 3.8+, a voiceover audio file,
animation stills / clips, and screen recordings.

```bash
python3 ai-animation-style.py --voice voiceover.mp3 --spec spec.txt \
    --output animation.mp4
```

Optional: `--music music.mp3` adds a very quiet music bed.
`--font font.ttf` changes the text font.

Example `spec.txt`:

```
title|0|4|HOW TO MAKE AI ANIMATION THAT DOESN'T LOOK GENERIC
clip|4|8|needle.png|Overly detailed textures may cause pixel drift
board|12|6|a.png,b.png,c.png,d.png|Find your visual style
screen|18|12|flick-app.mp4|0|HAPPY SOULS ALIVE - SIMAY EZER PEKCAN
textcard|30|8|Action words shape the atmosphere|Warm natural window light fills the room|*minimal body movement*|quiet mood|room.png
```

Segments must be in time order and must not overlap. See the top of
`ai-animation-style.py` for the full list of segment types.

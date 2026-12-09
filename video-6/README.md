# Video 6 — How to Create AI Motion Graphics in Minutes (ReachMora)

**Video:** https://www.youtube.com/watch?v=n50KkoucMpU
**Title:** "How to Create AI Motion Graphics in Minutes (FREE Master Prompt)"
**Channel:** ReachMora
**Length:** 9:17 | **Language:** English | **Views:** 666,803 (checked 9 Dec 2026)

Workflow in the video description: Claude, Google Flow, ElevenLabs,
CapCut; a master prompt; 10-second AI video prompts; script broken
into visual beats.

## The editing style

- A CONSTANT BLUE FRAME around the whole video: a thick blue border
  with a thin white line inside it. Every shot sits inside it.
- AI motion-graphic scenes: neon pink/blue 3D scenes, glowing text,
  silhouettes (a businessman at a podium, a comic-style portrait).
- KINETIC CAPTIONS: big bold text over the scenes, one word in a
  bright accent colour and the rest white, e.g. "Gurus sell it."
  (pink "Gurus") or "find the STYLE." (blue "STYLE.").
- Split-screen comparisons: two vertical cards side by side on a
  light grid background (e.g. "DIGITAL MARKETING" vs "3 seconds.").
- Screen recordings of the tools (Claude dark UI showing the master
  prompt, Google Flow with generated video cards) inside the frame.
- Steady narration, about 1 cut per 3.3 seconds.

## Files

- `motion-graphics-style.py` — the recreation script (original code,
  written from scratch; NOT the creator's project file — that is
  not public).
- This README.

## How to use

You need: ffmpeg + ffprobe, Python 3.8+, a voiceover audio file,
scene images and (optionally) screen recordings.

```bash
python3 motion-graphics-style.py --voice voiceover.mp3 --spec spec.txt \
    --output motion.mp4
```

Optional: `--music music.mp3` adds a very quiet music bed.
`--accent 0x3B82F6` changes the caption accent colour (default pink).
`--font font.ttf` changes the text font.

Example `spec.txt`:

```
title|0|4|HOW TO CREATE AI MOTION GRAPHICS
scene|4|6|gurus.png|Gurus|sell it.
scene|10|6|style.png|*find the* STYLE.
split|16|5|digital-marketing.png|three-seconds.png
screen|21|12|claude.mp4|0
```

Segments must be in time order and must not overlap. A caption can
be two lines (LINE1 in the accent colour, LINE2 white) or one line
with `*stars*` around the accent word. See the top of
`motion-graphics-style.py` for the full list of segment types.

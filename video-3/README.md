# Video 3 — How to Create a Faceless Documentary YouTube Channel With AI (AI Blueprint)

**Video:** https://www.youtube.com/watch?v=zQUd0ErKpGc
**Title:** "How to Create a Faceless Documentary YouTube Channel With AI! (Full Tutorial)"
**Channel:** AI Blueprint
**Length:** 5:38 | **Language:** English | **Views:** 13,601 (checked 9 Dec 2026)

## The editing style

- Dark backgrounds everywhere (deep purple / near-black).
- AI-generated images shown inside WHITE frames on WHITE GRID cards
  over the dark background.
- Short YELLOW lowercase captions under the images (e.g. "darkness.").
- A purple rounded pill at the top for the channel name
  ("New Channel @newchannel").
- Screen recordings of the tools used (YouTube channel page in dark
  mode, Editron tool UI, render-complete page with red tag pills).
- An AI-generated presenter: a masked host in a hoodie at a microphone
  in a purple-neon studio (slow push-in on a still).
- Steady narration. About 1 cut per 4.6 seconds.

## Files

- `ai-doc-style.py` — the recreation script (original code, written
  from scratch; NOT the creator's project file — that is not public).
- This README.

## How to use

You need: ffmpeg + ffprobe, Python 3.8+, a voiceover audio file,
AI images and (optionally) screen recordings.

```bash
python3 ai-doc-style.py --voice voiceover.mp3 --spec spec.txt \
    --output ai-doc.mp4
```

Optional: `--music music.mp3` adds a very quiet music bed.
`--font font.ttf` changes the text font.

Example `spec.txt`:

```
title|0|4|HOW TO CREATE A FACELESS DOCUMENTARY CHANNEL
pill|0|6|New Channel @newchannel
card|4|6|darkness.png|darkness.
full|10|8|channel-page.png
screen|18|12|editron.mp4|0
presenter|30|8|host.png
```

Segments must be in time order and must not overlap. See the top of
`ai-doc-style.py` for the full list of segment types.

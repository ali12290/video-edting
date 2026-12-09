# Video 4 — 3 best faceless channel niche 2025 (Explaining YT) — a Short

**Video:** https://www.youtube.com/shorts/kwPXnkBeRwI
**Title:** "3 best faceless channel niche 2025"
**Channel:** Explaining YT
**Length:** 0:31 (a YouTube Short) | **Language:** Hindi | **Views:** 3,917,740 (checked 9 Dec 2026)

## The editing style

- Vertical 1080x1920 talking head, dark background, creator speaking
  straight to camera.
- Captions are KEYWORD-based, not full subtitles: one bold BLUE
  keyword line ("COMPETITIONS", "MARKET ME") with a smaller white
  line under it ("NICHE PE CHANNEL", "BHT DEMAND HAI"). A red line
  is used for emphasis ("BILKUL MISS").
- Very fast short-form pacing — the whole point lands in ~30 seconds.
- Punch-ins: the framing jumps slightly closer every couple of
  seconds to keep energy up.
- Short B-roll graphics in between (e.g. a tablet/phone mockup with
  a colourful screen on a white background).
- Ends on an end card: a collage of other video thumbnails on white.

## Files

- `short-style.py` — the recreation script (original code, written
  from scratch; NOT the creator's project file — that is not public).
- This README.

## How to use

You need: ffmpeg + ffprobe, Python 3.8+, a vertical talking-head
video (its own audio is used).

```bash
python3 short-style.py --video talk.mp4 --captions captions.txt \
    --output short.mp4
```

Example `captions.txt` (start|end|KEYWORD|rest line):

```
0|3|COMPETITIONS|NICHE PE CHANNEL
3|6|LAST WALI|MAT KARNA
6|9|!BILKUL MISS|YE GALTI
```

A `!` at the start of the keyword makes that line RED instead of blue.

Optional extras:

```bash
python3 short-style.py --video talk.mp4 --captions captions.txt \
    --broll broll.txt --endcard endcard.png --endcard-duration 2 \
    --output short.mp4
```

`broll.txt` lines look like: `broll|10|3|tablet-mockup.png`
(start|duration|image). `--no-punch` turns off the punch-in zooms.
`--font font.ttf` changes the text font (use a Nastaliq font for
Urdu/Hindi text).

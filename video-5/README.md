# Video 5 — I Made a Full Documentary Using ONLY Claude AI (Grow With Kaz)

**Video:** https://www.youtube.com/watch?v=l2_pKB1EbMQ
**Title:** "I Made a Full Documentary Using ONLY Claude AI (No Editing!)"
**Channel:** Grow With Kaz
**Length:** 10:39 | **Language:** English | **Views:** 461,363 (checked 9 Dec 2026)

The documentary inside the video is "How One Assassination Sparked
World War I".

## The editing style

Two layers, cut together:

**(A) Tutorial explainer graphics**
- Dark navy gradient background.
- Bold white title at the top with ONE word in blue
  ("From start to finish", "The plugin: Kaz Documentary").
- Centred cards/icons below: a photo + document with pill labels,
  checklist rows with blue checkmarks, a plugin card with a blue
  puzzle icon, a Claude card with the orange logo.
- Split panels with a blue "+" between them.

**(B) Vintage documentary clips**
- Sepia / black-and-white historical photos in WHITE frames on a
  dark green background, slow Ken Burns zooms.
- Small black caption labels under the photos.
- Red "FAILED" stamp overlays on some photos.
- Maps with a red circle highlight (Sarajevo).
- Dark screen recordings (Claude Code UI).
- Ends with a fade to black.

## Files

- `vintage-doc-style.py` — the recreation script (original code,
  written from scratch; NOT the creator's project file — that is
  not public).
- This README.

## How to use

You need: ffmpeg + ffprobe, Python 3.8+, a voiceover audio file,
photos and (optionally) screen recordings.

```bash
python3 vintage-doc-style.py --voice voiceover.mp3 --spec spec.txt \
    --output doc.mp4
```

Optional: `--music music.mp3` adds a very quiet music bed.
`--font font.ttf` changes the text font.

Example `spec.txt`:

```
titlecard|0|5|From *start* to finish
photo|5|8|archduke.png|Sarajevo, 1914|FAILED
map|13|6|europe-map.png|1200|500|Sarajevo
screen|19|10|claude-code.mp4|0
split|29|6|photo.png|document.png
checklist|35|7|Real photos,Real documents,Real maps
```

Segments must be in time order and must not overlap. Put `*stars*`
around the ONE word that should be blue in a titlecard. See the top
of `vintage-doc-style.py` for the full list of segment types.

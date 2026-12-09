# Video 2 — Rise of Orhan Ghazi (History With Sohail)

**Video:** https://www.youtube.com/watch?v=RXt4AgYBWbM
**Title:** "Rise of Orhan Ghazi - From Bey to Ottoman Sultan"
**Channel:** History With Sohail (History in Urdu)
**Length:** 10:03 | **Language:** Urdu | **Views:** 831,751 (checked 9 Dec 2026)

## The editing style

- One big painted map of Anatolia fills the whole video.
- The camera never sits still — slow pans and zooms across the map.
- Territory colour washes show who controls what (teal = Kayi Tribe,
  green = Ottoman Empire) and grow over time.
- Circular portrait medallions with a green ribbon name label sit on
  the map (ORHAN, OSMAN...).
- Small place labels mark cities (Sogut, Bursa, Iznik, Constantinople).
- Battle scenes: rows of coloured unit blocks (purple cavalry, green
  infantry) slide across the map and clash. Fire icons mark sieges.
- Full-screen diagrams over the map, e.g. a family tree.
- No talking head, no captions. One Urdu narration carries it.
- Ends on a flag/banner over the faded map, fade to black.

## Files

- `map-documentary.py` — the recreation script (original code, written
  from scratch; NOT the creator's project file — that is not public).
- This README.

## How to use

You need: ffmpeg + ffprobe, Python 3.8+, a map image (bigger than
1920x1080 is best), a voiceover audio file, and an events file.

```bash
python3 map-documentary.py --map anatolia.png --voice voiceover.mp3 \
    --events events.txt --output orhan-style.mp4
```

Optional: `--music music.mp3` adds a very quiet music bed under the
voice. `--font font.ttf` changes the text font (use a Nastaliq font
for Urdu labels).

Example `events.txt`:

```
# camera moves must cover the whole video
shot|0|20|1.0|1.5|0.3|0.0
shot|20|25|1.5|1.2|-0.4|0.2
portrait|12|8|orhan.png|ORHAN|1200|500|220
label|0|20|SOGUT|900|420|44
units|60|10|0x7B1FA2|6|300|700|1100|500
fire|80|6|950|600
highlight|0|20|kayi-teal.png
tree|100|8|OSMAN|ORHAN,ALAEDDIN
title|0|4|RISE OF ORHAN GHAZI
```

See the top of `map-documentary.py` for the full list of event types,
and how to make a circular portrait PNG with one ffmpeg command.

#!/usr/bin/env python3
"""
ai-animation-style.py — recreate the "Flick" AI-animation tutorial style
(video: "How to Make AI Animation That Doesn't Look Generic
(Full Breakdown)").

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of that video — it is NOT the creator's project file or code (those are
not public). Use it to make YOUR OWN AI-animation tutorial in the
same style.

THE STYLE (observed from the video, 8:02, 16:9, English)
---------------------------------------------------------
1. Cinematic AI-animation clips shown full screen: extreme close-ups
   (a needle and red thread), dark candlelit scenes, stylised
   characters. Slow, film-like movement.
2. White rule captions over the clips, e.g. "Overly detailed textures
   may cause pixel drift during animation".
3. Mood-board grids: many animation stills tiled in a grid with a
   coloured text overlay, e.g. "Find your visual style at Flickpedia".
4. Screen recordings (ChatGPT character turnaround sheet, a 3D
   viewport with grey blocks, the Flick app with clip thumbnails and
   prompt text) shown inside WHITE frames on a dark background, with
   lower-third branding: "FLICK" bottom-left and the project name
   bottom-right ("HAPPY SOULS ALIVE - SIMAY EZER PEKCAN").
5. Clean white text layouts: a heading, a paragraph (one phrase
   highlighted), and a reference image on the right.
6. Chapters: Intro, Meet the Director, Tutorial Overview, Find Your
   Style, Characters and Props, Build the Scene, Outro.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed
- Python 3.8 or newer (standard library only)
- A voiceover audio file (mp3/wav)
- Animation stills / clips (PNG/JPG/MP4), screen recordings
- Optional: background music file

HOW TO RUN
----------
    python3 ai-animation-style.py --voice voiceover.mp3 --spec spec.txt \\
        --output animation.mp4

SPEC FILE (one item per line, fields separated by | )
---------------------------------------------------
clip|start|duration|image_or_video|caption
    A cinematic clip, full screen. An image gets a slow zoom; a
    video plays as-is. caption is optional white text over it.
    Example: clip|0|8|needle.png|Overly detailed textures may cause pixel drift

board|start|duration|img1.png,img2.png,img3.png|TEXT
    A mood-board grid of your stills (up to 16 — the list is cycled
    to fill a 4x4 grid) with a coloured text overlay in the middle.
    Example: board|8|6|a.png,b.png,c.png,d.png|Find your visual style

screen|start|duration|video.mp4|offset|PROJECT NAME
    A screen recording inside a white frame on a dark background,
    with "FLICK" bottom-left and your project name bottom-right.
    The project name is optional.
    Example: screen|14|12|flick-app.mp4|0|HAPPY SOULS ALIVE - SIMAY EZER PEKCAN

textcard|start|duration|HEADING|line1|line2|line3|image.png
    Clean white layout: heading top-left, up to 3 body lines, and a
    reference image on the right. Put *stars* around a phrase in a
    line to highlight it in red. The image is optional.
    Example: textcard|26|8|Action words shape the atmosphere|Warm natural window light fills the room|*minimal body movement*|quiet mood|room.png

title|start|duration|TEXT
    Full-screen dark title card.
    Example: title|0|4|HOW TO MAKE AI ANIMATION THAT DOESN'T LOOK GENERIC

NOTES
-----
- Segments must be in time order and must not overlap; together they
  should cover the whole voiceover length.
- The highlighted phrase on a textcard is positioned with a
  per-character width table measured from DejaVu Sans Bold (see
  text_width in the script). It is accurate to 1-2 pixels for that
  font; for other fonts it can sit a few pixels off.
- For Urdu text, pass --font with a font that has those letters.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile

W = 1920
H = 1080
FPS = 25
DEFAULT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ORANGE = "0xF97316"
RED = "0xC0392B"


def run(cmd, what):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAILED: " + what, file=sys.stderr)
        print(r.stderr[-2000:], file=sys.stderr)
        sys.exit(1)
    return r


def probe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "json", path], "reading " + path)
    return float(json.loads(r.stdout)["format"]["duration"])


def esc(text):
    return (text.replace("\\", "\\\\").replace("'", "\\'")
                .replace(":", "\\:").replace("%", "\\%"))


# Width of each character as a fraction of the font size, measured from
# DejaVu Sans Bold (the default font). Used to place a highlighted
# phrase exactly over the same phrase in a line of text. For other
# fonts the placement can be a few pixels off.
CHAR_W = {'0': 0.7, '1': 0.7, '2': 0.7, '3': 0.7, '4': 0.7, '5': 0.7,
          '6': 0.7, '7': 0.7, '8': 0.7, '9': 0.7, 'a': 0.67, 'b': 0.72,
          'c': 0.59, 'd': 0.72, 'e': 0.68, 'f': 0.43, 'g': 0.72,
          'h': 0.71, 'i': 0.34, 'j': 0.34, 'k': 0.67, 'l': 0.34,
          'm': 1.04, 'n': 0.71, 'o': 0.69, 'p': 0.72, 'q': 0.72,
          'r': 0.49, 's': 0.6, 't': 0.48, 'u': 0.71, 'v': 0.65,
          'w': 0.92, 'x': 0.65, 'y': 0.65, 'z': 0.58, 'A': 0.77,
          'B': 0.76, 'C': 0.73, 'D': 0.83, 'E': 0.68, 'F': 0.68,
          'G': 0.82, 'H': 0.84, 'I': 0.37, 'J': 0.37, 'K': 0.77,
          'L': 0.64, 'M': 1.0, 'N': 0.84, 'O': 0.85, 'P': 0.73,
          'Q': 0.85, 'R': 0.77, 'S': 0.72, 'T': 0.68, 'U': 0.81,
          'V': 0.77, 'W': 1.1, 'X': 0.77, 'Y': 0.72, 'Z': 0.73,
          '!': 0.46, '"': 0.52, '#': 0.84, '$': 0.7, '%': 1.0,
          '&': 0.87, "'": 0.31, '(': 0.46, ')': 0.46, '*': 0.52,
          '+': 0.84, ',': 0.38, '-': 0.41, '.': 0.38, '/': 0.37,
          ':': 0.4, ';': 0.4, '<': 0.84, '=': 0.84, '>': 0.84,
          '?': 0.58, '@': 1.0, '[': 0.46, '\\': 0.37, ']': 0.46,
          '^': 0.84, '_': 0.5, '`': 0.5, '{': 0.71, '|': 0.37,
          '}': 0.71, '~': 0.84, ' ': 0.35}


def text_width(text, fontsize):
    """Estimated pixel width of bold text (DejaVu Sans Bold)."""
    return sum(CHAR_W.get(c, 0.55) for c in text) * fontsize


def parse_spec(path):
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            items.append([x.strip() for x in line.split("|")])
    return items


def make_bg(path, color):
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=%s:s=%dx%d:d=0.1" % (color, W, H),
         "-frames:v", "1", path], "making background")


def is_video(path):
    return path.lower().endswith((".mp4", ".mov", ".mkv", ".webm"))


def star_parts(text):
    if "*" not in text:
        return text, "", ""
    a = text.split("*", 1)
    b = a[1].split("*", 1)
    return a[0], b[0], b[1] if len(b) > 1 else ""


def main():
    ap = argparse.ArgumentParser(description="Recreate the Flick AI-animation style.")
    ap.add_argument("--voice", required=True, help="voiceover audio file")
    ap.add_argument("--spec", required=True, help="spec.txt file")
    ap.add_argument("--output", required=True, help="video to write")
    ap.add_argument("--music", help="background music file (mixed very low)")
    ap.add_argument("--font", default=DEFAULT_FONT, help="bold TTF font file")
    args = ap.parse_args()

    for p in [args.voice, args.spec, args.font]:
        if not os.path.exists(p):
            print("File not found: " + p, file=sys.stderr)
            sys.exit(1)

    items = parse_spec(args.spec)
    if not items:
        print("spec file is empty.", file=sys.stderr)
        sys.exit(1)
    duration = probe_duration(args.voice)
    print("Voiceover duration: %.1f seconds" % duration)

    tmp = tempfile.mkdtemp(prefix="ai-anim-")
    dark = os.path.join(tmp, "dark.png")
    white = os.path.join(tmp, "white.png")
    make_bg(dark, "0x0B0B12")
    make_bg(white, "0xF7F5F0")

    # ---- inputs: 0 = dark, 1 = white, 2 = voice, then media -----------
    inputs = [["-loop", "1", "-t", str(duration), "-i", dark],
              ["-loop", "1", "-t", str(duration), "-i", white],
              ["-i", args.voice]]
    media = {}
    next_in = 3

    def add_media(path):
        nonlocal next_in
        if path in media:
            return media[path]
        if is_video(path):
            inputs.append(["-i", path])
        else:
            inputs.append(["-loop", "1", "-t", str(duration), "-i", path])
        media[path] = next_in
        next_in += 1
        return media[path]

    for it in items:
        if it[0] == "clip":
            add_media(it[3])
        elif it[0] == "board":
            for p in it[3].split(","):
                if p.strip():
                    add_media(p.strip())
        elif it[0] == "screen":
            add_media(it[3])
        elif it[0] == "textcard":
            for p in it[4:]:
                if p and p.lower().endswith((".png", ".jpg", ".jpeg")):
                    add_media(p)

    music_in = None
    if args.music:
        inputs.append(["-i", args.music])
        music_in = next_in
        next_in += 1

    filt = []
    segs = []
    for i, it in enumerate(items):
        kind = it[0]
        d = float(it[2])
        frames = max(int(d * FPS), 1)
        seg = "seg%d" % i

        if kind == "clip":
            src = media[it[3]]
            caption = it[4] if len(it) > 4 else ""
            if is_video(it[3]):
                base = ("[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                        "scale=%d:%d:force_original_aspect_ratio=decrease,"
                        "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,fps=%d"
                        % (src, d, W, H, W, H, FPS))
            else:
                base = ("[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                        "zoompan=z='1.0+0.06*on/%d':x='(iw-iw/zoom)/2':"
                        "y='(ih-ih/zoom)/2':d=1:s=%dx%d:fps=%d"
                        % (src, d, frames, W, H, FPS))
            if caption:
                base += (",drawtext=fontfile=%s:text='%s':fontsize=52:"
                         "fontcolor=white:borderw=2:bordercolor=black:"
                         "x=(w-text_w)/2:y=850"
                         % (esc(args.font), esc(caption)))
            filt.append(base + "[%s]" % seg)
        elif kind == "board":
            names = [p.strip() for p in it[3].split(",") if p.strip()]
            text = it[4] if len(it) > 4 else ""
            # cycle the list to fill a 4x4 grid (16 cells)
            cells = [names[j % len(names)] for j in range(16)]
            parts = []
            for j, name in enumerate(cells):
                parts.append("[%d:v]trim=start=0:end=0.1,setpts=PTS-STARTPTS,"
                             "scale=320:180:force_original_aspect_ratio=decrease,"
                             "pad=320:180:(ow-iw)/2:(oh-ih)/2:black[c%d]"
                             % (media[name], j))
            parts.append("%sconcat=n=16:v=1:a=0,tile=4x4,"
                         "loop=loop=-1:size=1:start=0,"
                         "trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                         "scale=%d:%d,"
                         "drawtext=fontfile=%s:text='%s':fontsize=64:"
                         "fontcolor=%s:borderw=3:bordercolor=black:"
                         "x=(w-text_w)/2:y=(h-text_h)/2[%s]"
                         % ("".join("[c%d]" % j for j in range(16)), d,
                            W, H, esc(args.font), esc(text), ORANGE, seg))
            filt.append(";".join(parts))
        elif kind == "screen":
            vid = media[it[3]]
            off = float(it[4]) if len(it) > 4 else 0.0
            brand = it[5] if len(it) > 5 else "YOUR FILM - YOUR NAME"
            filt.append(
                "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[bg%d];"
                "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=1560:880:force_original_aspect_ratio=decrease,"
                "pad=1560:880:(ow-iw)/2:(oh-ih)/2:black,fps=%d[sc%d];"
                "[bg%d][sc%d]overlay=180:60,"
                "drawbox=x=170:y=50:w=1580:h=900:c=white:t=10,"
                "drawtext=fontfile=%s:text='FLICK':fontsize=36:"
                "fontcolor=white:x=40:y=1010,"
                "drawtext=fontfile=%s:text='%s':fontsize=36:fontcolor=white:"
                "x=w-text_w-40:y=1010[%s]"
                % (d, i, vid, off, off + d, FPS, i, i, i,
                   esc(args.font), esc(args.font), esc(brand), seg))
        elif kind == "textcard":
            heading = it[3]
            lines = [p for p in it[4:7] if p]
            img = None
            for p in it[4:]:
                if p and p.lower().endswith((".png", ".jpg", ".jpeg")):
                    img = p
            draws = ["drawtext=fontfile=%s:text='%s':fontsize=54:"
                     "fontcolor=0x222222:x=60:y=60"
                     % (esc(args.font), esc(heading))]
            for j, line in enumerate(lines):
                y = 220 + j * 80
                pre, word, post = star_parts(line)
                if word:
                    fs = 38
                    est = lambda t: text_width(t, fs)
                    x_word = int(60 + est(pre))
                    draws.append(
                        "drawtext=fontfile=%s:text='%s':fontsize=%d:"
                        "fontcolor=0x444444:x=60:y=%d,"
                        "drawtext=fontfile=%s:text='%s':fontsize=%d:"
                        "fontcolor=%s:x=%d:y=%d"
                        % (esc(args.font), esc(pre + word + post), fs, y,
                           esc(args.font), esc(word), fs, RED, x_word, y))
                else:
                    draws.append(
                        "drawtext=fontfile=%s:text='%s':fontsize=38:"
                        "fontcolor=0x444444:x=60:y=%d"
                        % (esc(args.font), esc(line), y))
            if img:
                src = media[img]
                filt.append(
                    "[1:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[bg%d];"
                    "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                    "scale=640:400:force_original_aspect_ratio=decrease,"
                    "pad=640:400:(ow-iw)/2:(oh-ih)/2:white[im%d];"
                    "[bg%d][im%d]overlay=1200:220,%s[%s]"
                    % (d, i, src, d, i, i, i, ",".join(draws), seg))
            else:
                filt.append(
                    "[1:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,%s[%s]"
                    % (d, ",".join(draws), seg))
        elif kind == "title":
            text = it[3]
            filt.append(
                "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "drawtext=fontfile=%s:text='%s':fontsize=84:fontcolor=white:"
                "x=(w-text_w)/2:y=(h-text_h)/2[%s]"
                % (d, esc(args.font), esc(text), seg))
        else:
            print("Unknown spec kind: " + kind, file=sys.stderr)
            sys.exit(1)
        segs.append("[%s]" % seg)

    filt.append("%sconcat=n=%d:v=1:a=0,fps=%d,format=yuv420p[vout]"
                % ("".join(segs), len(segs), FPS))

    filt.append("[2:a]loudnorm=I=-16:TP=-1.5:LRA=11[anorm]")
    if music_in is not None:
        filt.append("[%d:a]aloop=loop=-1:size=2e9,atrim=0:%.3f,volume=0.06[mu]"
                    % (music_in, duration))
        filt.append("[anorm][mu]amix=inputs=2:duration=first:normalize=0,"
                    "alimiter=limit=0.95[aout]")
    else:
        filt.append("[anorm]alimiter=limit=0.95[aout]")

    cmd = ["ffmpeg", "-y"]
    for inp in inputs:
        cmd += inp
    cmd += ["-filter_complex", ";".join(filt),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "20", "-preset", "medium",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", args.output]
    print("Running ffmpeg (%d segments)..." % len(segs))
    run(cmd, "ffmpeg edit")
    print("Done: " + args.output)


if __name__ == "__main__":
    main()

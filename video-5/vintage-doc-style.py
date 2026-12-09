#!/usr/bin/env python3
"""
vintage-doc-style.py — recreate the "Grow With Kaz" documentary style
(video: "I Made a Full Documentary Using ONLY Claude AI (No Editing!)").

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of that video — it is NOT the creator's project file or code (those are
not public). Use it to make YOUR OWN documentary in the same style.

THE STYLE (observed from the video, 10:39, 16:9, English)
----------------------------------------------------------
Two layers, cut together:

(A) TUTORIAL EXPLAINER GRAPHICS
    - Dark navy gradient background.
    - Bold white title at the top with ONE word in blue, e.g.
      "From start to finish", "The plugin: Kaz Documentary".
    - Centred cards/icons below: a photo + document with pill labels,
      checklist rows with blue checkmarks, a plugin card with a blue
      puzzle icon, a Claude card with the orange logo.
    - Split panels with a blue "+" between them.

(B) VINTAGE DOCUMENTARY CLIPS
    - Sepia / black-and-white historical photos in WHITE frames on a
      dark green background, slow Ken Burns zooms.
    - Small black caption labels under the photos.
    - Red "FAILED" stamp overlays on some photos.
    - Maps with a red circle highlight (Sarajevo).
    - Dark screen recordings (Claude Code UI).
    - Ends with a fade to black.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed
- Python 3.8 or newer (standard library only)
- A voiceover audio file (mp3/wav)
- Photos / images (PNG/JPG), a map image if you use map segments
- Optional: background music file

HOW TO RUN
----------
    python3 vintage-doc-style.py --voice voiceover.mp3 --spec spec.txt \\
        --output doc.mp4

SPEC FILE (one item per line, fields separated by | )
---------------------------------------------------
titlecard|start|duration|TITLE with *BLUE* word
    Dark navy title card. Put *asterisks* around the ONE word that
    should be blue. Example:
    titlecard|0|5|From *start* to finish

photo|start|duration|image.png|caption text|STAMP
    Vintage photo: white frame on dark green, slow zoom, small black
    caption label. STAMP is optional (e.g. FAILED) — leave empty for
    no stamp. Example:
    photo|5|8|archduke.png|Sarajevo, 1914|FAILED

map|start|duration|map.png|x|y|label
    Full-screen map with a red circle at x,y and a label next to it.
    Example: map|13|6|europe-map.png|1200|500|Sarajevo

screen|start|duration|video.mp4|offset
    Dark screen recording, full screen. offset = start inside your
    recording (default 0).
    Example: screen|19|10|claude-code.mp4|0

split|start|duration|image1.png|image2.png
    Two images side by side with a blue "+" between them.
    Example: split|29|6|photo.png|document.png

checklist|start|duration|ITEM1,ITEM2,ITEM3
    Dark navy slide with blue checkmark rows.
    Example: checklist|35|7|Real photos,Real documents,Real maps

NOTES
-----
- Segments must be in time order and must not overlap; together they
  should cover the whole voiceover length.
- The blue word position on title cards is placed with a per-character
  width table measured from DejaVu Sans Bold (see text_width in the
  script). It is accurate to 1-2 pixels for that font; for other fonts
  it can sit a few pixels off.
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
NAVY = "0x0B1B2E"
GREEN_BG = "0x0E2A1A"
BLUE = "0x2E7CF6"
RED = "0xE53935"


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
# DejaVu Sans Bold (the default font). Used to place a coloured word
# exactly over the same word in a white title. For other fonts the
# placement can be a few pixels off.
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


def make_ring(path, size=200, thick=12):
    """Red ring PNG (transparent centre) — the map highlight."""
    r = size // 2
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=black:s=%dx%d:d=0.1" % (size, size),
         "-vf", "format=rgba,geq=r=255:g=0:b=0:"
         "a='if(between(hypot(X-%d,Y-%d),%d,%d),255,0)'"
         % (r, r, r - thick, r),
         "-frames:v", "1", path], "making red ring")


def blue_word_parts(text):
    """Split 'From *start* to finish' -> ('From ', 'start', ' to finish')."""
    if "*" not in text:
        return text, "", ""
    a = text.split("*", 1)
    b = a[1].split("*", 1)
    return a[0], b[0], b[1] if len(b) > 1 else ""


def main():
    ap = argparse.ArgumentParser(description="Recreate the Grow With Kaz documentary style.")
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

    tmp = tempfile.mkdtemp(prefix="vintage-doc-")
    ring = os.path.join(tmp, "ring.png")
    make_ring(ring)
    navy = os.path.join(tmp, "navy.png")
    green = os.path.join(tmp, "green.png")
    for path, color in ((navy, NAVY), (green, GREEN_BG)):
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "color=c=%s:s=%dx%d:d=0.1" % (color, W, H),
             "-frames:v", "1", path], "making background")

    # ---- inputs: 0 = navy, 1 = green, 2 = ring, 3 = voice, then media
    inputs = [["-loop", "1", "-t", str(duration), "-i", navy],
              ["-loop", "1", "-t", str(duration), "-i", green],
              ["-loop", "1", "-t", str(duration), "-i", ring],
              ["-i", args.voice]]
    media = {}
    next_in = 4

    def add_media(path, is_video):
        nonlocal next_in
        if path in media:
            return media[path]
        if is_video:
            inputs.append(["-i", path])
        else:
            inputs.append(["-loop", "1", "-t", str(duration), "-i", path])
        media[path] = next_in
        next_in += 1
        return media[path]

    for it in items:
        if it[0] in ("photo", "map", "split"):
            for p in it[3:]:
                if p and (p.lower().endswith((".png", ".jpg", ".jpeg"))):
                    add_media(p, False)
        elif it[0] == "screen":
            add_media(it[3], True)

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

        if kind == "titlecard":
            pre, word, post = blue_word_parts(it[3])
            full = pre + word + post
            fs = 76
            # per-character width table (see text_width above)
            est = lambda t: text_width(t, fs)
            x_word = int((W - est(full)) / 2 + est(pre))
            filt.append(
                "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "drawtext=fontfile=%s:text='%s':fontsize=%d:fontcolor=white:"
                "x=(w-text_w)/2:y=120,"
                "drawtext=fontfile=%s:text='%s':fontsize=%d:fontcolor=%s:"
                "x=%d:y=120[%s]"
                % (d, esc(args.font), esc(full), fs,
                   esc(args.font), esc(word), fs, BLUE, x_word, seg))
        elif kind == "photo":
            img = media[it[3]]
            caption = it[4] if len(it) > 4 else ""
            stamp = it[5] if len(it) > 5 else ""
            extra = ""
            if stamp:
                extra = (",drawbox=x=1290:y=180:w=380:h=90:c=%s:t=5,"
                         "drawtext=fontfile=%s:text='%s':fontsize=56:"
                         "fontcolor=%s:x=1320:y=198"
                         % (RED, esc(args.font), esc(stamp), RED))
            filt.append(
                "[1:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[bg%d];"
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "zoompan=z='1.0+0.08*on/%d':x='(iw-iw/zoom)/2':"
                "y='(ih-ih/zoom)/2':d=1:s=1500x800:fps=%d[im%d];"
                "[bg%d][im%d]overlay=(W-1500)/2:130,"
                "drawbox=x=200:y=120:w=1520:h=820:c=white:t=12,"
                "drawbox=x=210:y=930:w=900:h=64:c=black:t=fill,"
                "drawtext=fontfile=%s:text='%s':fontsize=40:fontcolor=white:"
                "x=230:y=946%s[%s]"
                % (d, i, img, d, frames, FPS, i, i, i,
                   esc(args.font), esc(caption), extra, seg))
        elif kind == "map":
            img = media[it[3]]
            x, y, label = int(it[4]), int(it[5]), it[6] if len(it) > 6 else ""
            filt.append(
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black[mp%d];"
                "[2:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[rg%d];"
                "[mp%d][rg%d]overlay=x=%d:y=%d,"
                "drawtext=fontfile=%s:text='%s':fontsize=44:fontcolor=white:"
                "borderw=2:bordercolor=black:x=%d:y=%d,"
                "scale=%d:%d[%s]"
                % (img, d, W, H, W, H, i, d, i, i, i, x - 100, y - 100,
                   esc(args.font), esc(label), x + 110, y - 20, W, H, seg))
        elif kind == "screen":
            vid = media[it[3]]
            off = float(it[4]) if len(it) > 4 else 0.0
            filt.append(
                "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,fps=%d[%s]"
                % (vid, off, off + d, W, H, W, H, FPS, seg))
        elif kind == "split":
            img1, img2 = media[it[3]], media[it[4]]
            filt.append(
                "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[bg%d];"
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=820:700:force_original_aspect_ratio=decrease,"
                "pad=820:700:(ow-iw)/2:(oh-ih)/2:0x1A1A2E[p1%d];"
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=820:700:force_original_aspect_ratio=decrease,"
                "pad=820:700:(ow-iw)/2:(oh-ih)/2:0x1A1A2E[p2%d];"
                "[bg%d][p1%d]overlay=60:190[sp%d];"
                "[sp%d][p2%d]overlay=1040:190,"
                "drawtext=fontfile=%s:text='+':fontsize=140:fontcolor=%s:"
                "x=900:y=420[%s]"
                % (d, i, img1, d, i, img2, d, i, i, i, i, i, i,
                   esc(args.font), BLUE, seg))
        elif kind == "checklist":
            names = it[3].split(",")
            draws = []
            for j, name in enumerate(names):
                y = 300 + j * 110
                draws.append(
                    "drawtext=fontfile=%s:text='✓':fontsize=64:"
                    "fontcolor=%s:x=420:y=%d,"
                    "drawtext=fontfile=%s:text='%s':fontsize=56:"
                    "fontcolor=white:x=520:y=%d"
                    % (esc(args.font), BLUE, y, esc(args.font),
                       esc(name.strip()), y + 4))
            filt.append(
                "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,%s[%s]"
                % (d, ",".join(draws), seg))
        else:
            print("Unknown spec kind: " + kind, file=sys.stderr)
            sys.exit(1)
        segs.append("[%s]" % seg)

    filt.append("%sconcat=n=%d:v=1:a=0,fps=%d,format=yuv420p,"
                "fade=t=out:st=%.3f:d=1.5[vout]"
                % ("".join(segs), len(segs), FPS, duration - 1.5))

    filt.append("[3:a]loudnorm=I=-16:TP=-1.5:LRA=11[anorm]")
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

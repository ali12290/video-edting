#!/usr/bin/env python3
"""
motion-graphics-style.py — recreate the "ReachMora" AI motion-graphics
style (video: "How to Create AI Motion Graphics in Minutes
(FREE Master Prompt)").

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of that video — it is NOT the creator's project file or code (those are
not public). Use it to make YOUR OWN motion-graphics tutorial in the
same style.

THE STYLE (observed from the video, 9:17, 16:9, English)
---------------------------------------------------------
1. A CONSTANT BLUE FRAME around the whole video: a thick blue border
   with a thin white line inside it. Every shot sits inside it.
2. AI motion-graphic scenes: neon pink/blue 3D scenes, glowing text,
   silhouettes (a businessman at a podium, a comic-style portrait).
3. KINETIC CAPTIONS: big bold text over the scenes, one word in a
   bright accent colour and the rest white, e.g. "Gurus sell it."
   (pink "Gurus") or "find the STYLE." (blue "STYLE.").
4. Split-screen comparisons: two vertical cards side by side on a
   light grid background (e.g. "DIGITAL MARKETING" vs "3 seconds.").
5. Screen recordings of the tools (Claude dark UI showing the master
   prompt, Google Flow with generated video cards) inside the frame.
6. Steady narration, ~1 cut per 3.3s.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed
- Python 3.8 or newer (standard library only)
- A voiceover audio file (mp3/wav)
- Scene images (PNG/JPG) and, if you want them, screen recordings
- Optional: background music file

HOW TO RUN
----------
    python3 motion-graphics-style.py --voice voiceover.mp3 --spec spec.txt \\
        --output motion.mp4

SPEC FILE (one item per line, fields separated by | )
---------------------------------------------------
scene|start|duration|image.png|LINE1|LINE2
    Full-screen scene with a slow zoom and a big caption.
    LINE1 is drawn in the accent colour, LINE2 in white.
    Leave LINE2 empty for a one-line caption.
    Example: scene|0|6|gurus.png|Gurus|sell it.

scene|start|duration|image.png|*Gurus* sell it.
    Same as above, but with *stars* around the word that should be
    in the accent colour (one line only).

split|start|duration|image1.png|image2.png
    Two vertical cards side by side on a light grid background.
    Example: split|6|5|digital-marketing.png|three-seconds.png

screen|start|duration|video.mp4|offset
    A screen recording, shown full screen inside the blue frame.
    offset = where to start inside your recording (default 0).
    Example: screen|11|12|claude.mp4|0

title|start|duration|TEXT
    Full-screen dark title card.
    Example: title|0|4|HOW TO CREATE AI MOTION GRAPHICS

NOTES
-----
- Segments must be in time order and must not overlap; together they
  should cover the whole voiceover length.
- --accent sets the caption accent colour (default pink 0xEC4899).
  Use 0x3B82F6 for blue, 0xFACC15 for yellow.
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
# exactly over the same word in a caption. For other fonts the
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


def make_bg(path, color, grid_color=None):
    """Solid background, optionally with a faint grid."""
    vf = ""
    if grid_color:
        vf = ",drawgrid=w=iw/10:h=ih/10:c=%s:t=1" % grid_color
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=%s:s=%dx%d:d=0.1" % (color, W, H),
         "-vf", "null" + vf if vf else "null",
         "-frames:v", "1", path], "making background")


def star_parts(text):
    """' *Gurus* sell it.' -> ('', 'Gurus', ' sell it.')."""
    if "*" not in text:
        return "", text, ""
    a = text.split("*", 1)
    b = a[1].split("*", 1)
    return a[0], b[0], b[1] if len(b) > 1 else ""


def main():
    ap = argparse.ArgumentParser(description="Recreate the ReachMora motion-graphics style.")
    ap.add_argument("--voice", required=True, help="voiceover audio file")
    ap.add_argument("--spec", required=True, help="spec.txt file")
    ap.add_argument("--output", required=True, help="video to write")
    ap.add_argument("--music", help="background music file (mixed very low)")
    ap.add_argument("--accent", default="0xEC4899", help="caption accent colour, e.g. 0x3B82F6")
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

    tmp = tempfile.mkdtemp(prefix="motion-gfx-")
    dark = os.path.join(tmp, "dark.png")
    light = os.path.join(tmp, "light.png")
    make_bg(dark, "0x0B0B12")
    make_bg(light, "0xF5F0E6", "0xCFC8B8")

    # ---- inputs: 0 = dark, 1 = light grid, 2 = voice, then media -----
    inputs = [["-loop", "1", "-t", str(duration), "-i", dark],
              ["-loop", "1", "-t", str(duration), "-i", light],
              ["-i", args.voice]]
    media = {}
    next_in = 3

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
        if it[0] in ("scene", "split"):
            for p in it[3:]:
                if p and p.lower().endswith((".png", ".jpg", ".jpeg")):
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

        if kind == "scene":
            img = media[it[3]]
            # caption: either LINE1|LINE2 or one *starred* line
            line1 = it[4] if len(it) > 4 else ""
            line2 = it[5] if len(it) > 5 else ""
            if "*" in line1 and not line2:
                pre, word, post = star_parts(line1)
                fs = 92
                est = lambda t: text_width(t, fs)
                full = pre + word + post
                x_word = int((W - est(full)) / 2 + est(pre))
                cap = ("drawtext=fontfile=%s:text='%s':fontsize=%d:"
                       "fontcolor=white:borderw=3:bordercolor=black:"
                       "x=(w-text_w)/2:y=120,"
                       "drawtext=fontfile=%s:text='%s':fontsize=%d:"
                       "fontcolor=%s:borderw=3:bordercolor=black:x=%d:y=120"
                       % (esc(args.font), esc(full), fs,
                          esc(args.font), esc(word), fs, args.accent, x_word))
            else:
                cap = ""
                if line1:
                    cap = ("drawtext=fontfile=%s:text='%s':fontsize=92:"
                           "fontcolor=%s:borderw=3:bordercolor=black:"
                           "x=(w-text_w)/2:y=100"
                           % (esc(args.font), esc(line1), args.accent))
                if line2:
                    cap += (",drawtext=fontfile=%s:text='%s':fontsize=92:"
                            "fontcolor=white:borderw=3:bordercolor=black:"
                            "x=(w-text_w)/2:y=220"
                            % (esc(args.font), esc(line2)))
            filt.append(
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "zoompan=z='1.0+0.07*on/%d':x='(iw-iw/zoom)/2':"
                "y='(ih-ih/zoom)/2':d=1:s=%dx%d:fps=%d%s[%s]"
                % (img, d, frames, W, H, FPS,
                   ("," + cap) if cap else "", seg))
        elif kind == "split":
            img1, img2 = media[it[3]], media[it[4]]
            filt.append(
                "[1:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[bg%d];"
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=500:760:force_original_aspect_ratio=decrease,"
                "pad=500:760:(ow-iw)/2:(oh-ih)/2:0x111827[c1%d];"
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=500:760:force_original_aspect_ratio=decrease,"
                "pad=500:760:(ow-iw)/2:(oh-ih)/2:0x111827[c2%d];"
                "[bg%d][c1%d]overlay=300:160[sp%d];"
                "[sp%d][c2%d]overlay=1120:160,"
                "drawbox=x=290:y=150:w=520:h=780:c=white:t=10,"
                "drawbox=x=1110:y=150:w=520:h=780:c=white:t=10[%s]"
                % (d, i, img1, d, i, img2, d, i, i, i, i, i, i, seg))
        elif kind == "screen":
            vid = media[it[3]]
            off = float(it[4]) if len(it) > 4 else 0.0
            filt.append(
                "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,fps=%d[%s]"
                % (vid, off, off + d, W, H, W, H, FPS, seg))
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

    # the constant blue frame: thick blue border + thin white inner line
    filt.append("%sconcat=n=%d:v=1:a=0,fps=%d,format=yuv420p,"
                "drawbox=x=0:y=0:w=%d:h=%d:c=0x1D4ED8:t=20,"
                "drawbox=x=20:y=20:w=%d:h=%d:c=white:t=4[vout]"
                % ("".join(segs), len(segs), FPS, W, H, W - 40, H - 40))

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

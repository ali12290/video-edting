#!/usr/bin/env python3
"""
ai-doc-style.py — recreate the "AI Blueprint" faceless AI-documentary
tutorial style (video: "How to Create a Faceless Documentary YouTube
Channel With AI! (Full Tutorial)").

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of that video — it is NOT the creator's project file or code (those are
not public). Use it to make YOUR OWN AI-documentary tutorial in the
same style.

THE STYLE (observed from the video, 5:38, 16:9, English)
---------------------------------------------------------
1. Dark backgrounds everywhere (deep purple / near-black).
2. AI-generated images shown inside WHITE frames on WHITE GRID cards
   over the dark background — like a picture pinned on a board.
3. Short YELLOW lowercase captions under the images (e.g. "darkness.").
4. A purple rounded pill at the top for the channel name,
   e.g. "New Channel @newchannel".
5. Screen recordings of the tools used (YouTube channel page in dark
   mode, Editron tool UI, render-complete page with red tag pills).
6. An AI-generated presenter: a masked host in a hoodie at a
   microphone in a purple-neon studio (slow push-in on a still).
7. Steady narration, no music bed standing out. ~1 cut per 4.6s.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed
- Python 3.8 or newer (standard library only)
- A voiceover audio file (mp3/wav)
- AI images (PNG/JPG) and, if you want them, screen recordings
- Optional: background music file

HOW TO RUN
----------
    python3 ai-doc-style.py --voice voiceover.mp3 --spec spec.txt \\
        --output ai-doc.mp4

SPEC FILE (one item per line, fields separated by | )
---------------------------------------------------
card|start|duration|image.png|caption text
    AI image in a white frame on a white grid card, yellow lowercase
    caption underneath. The caption is used exactly as you write it.
    Example: card|0|6|darkness.png|darkness.

full|start|duration|image.png
    Full-screen image with a slow zoom in (Ken Burns).
    Example: full|20|8|channel-page.png

screen|start|duration|video.mp4|offset
    A screen recording, shown full screen. offset = where to start
    inside your recording (default 0).
    Example: screen|28|12|editron.mp4|0

presenter|start|duration|image.png
    Presenter still with a slow push-in and a purple edge glow.
    Example: presenter|40|8|host.png

pill|start|duration|TEXT
    Purple pill with white text at the top, over the grid card.
    Example: pill|0|6|New Channel @newchannel

title|start|duration|TEXT
    Full-screen dark title card.
    Example: title|0|4|HOW TO CREATE A FACELESS DOCUMENTARY CHANNEL

NOTES
-----
- Segment start times must be in order and must not overlap; together
  they should cover the whole voiceover length.
- Images are auto-fitted into the card; use 16:9 images for best fit.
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
YELLOW = "0xFACC15"
PURPLE = "0x7C3AED"
DARK = "0x0B0B12"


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


def parse_spec(path):
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            items.append([x.strip() for x in line.split("|")])
    return items


def make_grid(path):
    """Dark background with a faint white grid."""
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=%s:s=%dx%d:d=0.1" % (DARK, W, H),
         "-vf", "drawgrid=w=iw/12:h=ih/12:c=0x2A2A3A:t=1",
         "-frames:v", "1", path], "making grid background")


def main():
    ap = argparse.ArgumentParser(description="Recreate the AI Blueprint documentary style.")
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

    tmp = tempfile.mkdtemp(prefix="ai-doc-")
    grid = os.path.join(tmp, "grid.png")
    make_grid(grid)

    # ---- inputs -------------------------------------------------------
    # 0 = grid, 1 = voice, then one input per image/video, then music
    inputs = [["-loop", "1", "-t", str(duration), "-i", grid],
              ["-i", args.voice]]
    media = {}
    next_in = 2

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
        if it[0] in ("card", "full", "presenter"):
            add_media(it[3], False)
        elif it[0] == "screen":
            add_media(it[3], True)

    music_in = None
    if args.music:
        inputs.append(["-i", args.music])
        music_in = next_in
        next_in += 1

    # ---- build one segment per spec line, then concat -----------------
    filt = []
    segs = []
    for i, it in enumerate(items):
        kind = it[0]
        d = float(it[2])
        frames = max(int(d * FPS), 1)
        seg = "seg%d" % i

        if kind == "card":
            img = media[it[3]]
            caption = it[4] if len(it) > 4 else ""
            filt.append(
                "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[bg%d];"
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=1400:760:force_original_aspect_ratio=decrease,"
                "pad=1400:760:(ow-iw)/2:(oh-ih)/2:white[im%d];"
                "[bg%d][im%d]overlay=(W-1400)/2:150,"
                "drawbox=x=250:y=140:w=1420:h=780:c=white:t=10,"
                "drawtext=fontfile=%s:text='%s':fontsize=46:"
                "fontcolor=%s:x=(w-text_w)/2:y=960[%s]"
                % (d, i, img, d, i, i, i, esc(args.font), esc(caption),
                   YELLOW, seg))
        elif kind == "full":
            img = media[it[3]]
            filt.append(
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "zoompan=z='1.0+0.06*on/%d':x='(iw-iw/zoom)/2':"
                "y='(ih-ih/zoom)/2':d=1:s=%dx%d:fps=%d[%s]"
                % (img, d, frames, W, H, FPS, seg))
        elif kind == "presenter":
            img = media[it[3]]
            filt.append(
                "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "zoompan=z='1.0+0.10*on/%d':x='(iw-iw/zoom)/2':"
                "y='(ih-ih/zoom)/2':d=1:s=%dx%d:fps=%d,"
                "drawbox=x=0:y=0:w=%d:h=%d:c=%s:t=8[%s]"
                % (img, d, frames, W, H, FPS, W, H, PURPLE, seg))
        elif kind == "screen":
            vid = media[it[3]]
            off = float(it[4]) if len(it) > 4 else 0.0
            filt.append(
                "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,fps=%d[%s]"
                % (vid, off, off + d, W, H, W, H, FPS, seg))
        elif kind == "pill":
            text = it[3]
            filt.append(
                "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                "drawbox=x=610:y=60:w=700:h=90:c=%s:t=fill,"
                "drawtext=fontfile=%s:text='%s':fontsize=40:fontcolor=white:"
                "x=(w-text_w)/2:y=82[%s]"
                % (d, PURPLE, esc(args.font), esc(text), seg))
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

    # ---- audio ---------------------------------------------------------
    filt.append("[1:a]loudnorm=I=-16:TP=-1.5:LRA=11[anorm]")
    if music_in is not None:
        filt.append("[%d:a]aloop=loop=-1:size=2e9,atrim=0:%.3f,volume=0.05[mu]"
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

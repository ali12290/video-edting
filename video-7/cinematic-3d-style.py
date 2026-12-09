#!/usr/bin/env python3
"""
cinematic-3d-style.py — recreate the "Zane Hoyer" cinematic 3D
animation style (video: "Top 1% Cinematic 3D Animations
(50+ Claude Prompts)").

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of that video — it is NOT the creator's project file or code (those are
not public). Use it to make YOUR OWN cinematic-3D tutorial in the
same style.

THE STYLE (observed from the video, 5:57, 16:9, English)
---------------------------------------------------------
1. Talking head: Zane in a dark studio, warm light, a monitor behind
   him showing the 3D scene. A pill-shaped toolbar sits at the bottom
   of the frame — "Manual Editing" and "AI" (highlighted) with a
   search icon.
2. Screen recordings (Claude chat UI, Blender 3D viewport) shown on a
   DARK GRID background, with a small picture-in-picture of the
   talking head in the bottom-right corner.
3. Cinematic 3D animation examples shown full screen: glass UI cards
   (a padlock, "6 digit code"), warm orange bokeh backgrounds,
   a crime-board scene in Blender.
4. Fast, confident pacing, ~1 cut per 3.6s. The video ends on a fade
   to WHITE.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed
- Python 3.8 or newer (standard library only)
- A voiceover audio file (mp3/wav)
- A talking-head video (for talk segments and the PiP), screen
  recordings, and 3D stills or clips
- Optional: background music file

HOW TO RUN
----------
    python3 cinematic-3d-style.py --voice voiceover.mp3 --spec spec.txt \\
        --output cinematic.mp4

SPEC FILE (one item per line, fields separated by | )
---------------------------------------------------
talk|start|duration|video.mp4|offset
    Talking head, full screen, with the pill toolbar at the bottom.
    offset = where to start inside your video (default 0).
    Example: talk|0|8|zane.mp4|0

screen|start|duration|video.mp4|offset|pip.mp4|pip_offset
    Screen recording on a dark grid background, with a small
    picture-in-picture of the talking head bottom-right. The last two
    fields are optional — without them it is a plain full-screen
    screen recording.
    Example: screen|8|12|claude.mp4|0|zane.mp4|30

clip|start|duration|image_or_video
    A 3D animation example, full screen. An image gets a slow zoom;
    a video plays as-is.
    Example: clip|20|6|padlock.png

title|start|duration|TEXT
    Full-screen dark title card.
    Example: title|0|4|TOP 1% CINEMATIC 3D ANIMATIONS

NOTES
-----
- Segments must be in time order and must not overlap; together they
  should cover the whole voiceover length.
- The video always ends with a 1-second fade to white, like the
  original.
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
    """Dark background with a faint grid."""
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=0x0B0B12:s=%dx%d:d=0.1" % (W, H),
         "-vf", "drawgrid=w=iw/12:h=ih/12:c=0x2A2A3A:t=1",
         "-frames:v", "1", path], "making grid background")


def is_video(path):
    return path.lower().endswith((".mp4", ".mov", ".mkv", ".webm"))


def main():
    ap = argparse.ArgumentParser(description="Recreate the Zane Hoyer cinematic 3D style.")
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

    tmp = tempfile.mkdtemp(prefix="cinema-3d-")
    grid = os.path.join(tmp, "grid.png")
    make_grid(grid)

    # ---- inputs: 0 = grid, 1 = voice, then one per media file --------
    inputs = [["-loop", "1", "-t", str(duration), "-i", grid],
              ["-i", args.voice]]
    media = {}
    next_in = 2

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
        if it[0] in ("talk", "screen", "clip"):
            for p in it[3:]:
                if p and (p.lower().endswith(
                        (".png", ".jpg", ".jpeg", ".mp4", ".mov", ".mkv", ".webm"))):
                    add_media(p)

    music_in = None
    if args.music:
        inputs.append(["-i", args.music])
        music_in = next_in
        next_in += 1

    # the pill toolbar on talking-head segments
    pill = (
        "drawbox=x=610:y=940:w=700:h=80:c=black@0.55:t=fill,"
        "drawtext=fontfile=%s:text='Manual Editing':fontsize=38:"
        "fontcolor=0xCCCCCC:x=660:y=962,"
        "drawbox=x=1010:y=952:w=110:h=56:c=white@0.9:t=fill,"
        "drawtext=fontfile=%s:text='AI':fontsize=38:fontcolor=black:"
        "x=1045:y=962" % (esc(args.font), esc(args.font)))

    filt = []
    segs = []
    for i, it in enumerate(items):
        kind = it[0]
        d = float(it[2])
        frames = max(int(d * FPS), 1)
        seg = "seg%d" % i

        if kind == "talk":
            vid = media[it[3]]
            off = float(it[4]) if len(it) > 4 else 0.0
            filt.append(
                "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                "scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,fps=%d,%s[%s]"
                % (vid, off, off + d, W, H, W, H, FPS, pill, seg))
        elif kind == "screen":
            vid = media[it[3]]
            off = float(it[4]) if len(it) > 4 else 0.0
            if len(it) > 5 and it[5]:
                pip = media[it[5]]
                pip_off = float(it[6]) if len(it) > 6 else 0.0
                filt.append(
                    "[0:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS[bg%d];"
                    "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                    "scale=1560:880:force_original_aspect_ratio=decrease,"
                    "pad=1560:880:(ow-iw)/2:(oh-ih)/2:black,fps=%d[sc%d];"
                    "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                    "scale=480:270:force_original_aspect_ratio=decrease,"
                    "pad=480:270:(ow-iw)/2:(oh-ih)/2:black,fps=%d[pp%d];"
                    "[bg%d][sc%d]overlay=60:60[st%d];"
                    "[st%d][pp%d]overlay=1380:750,"
                    "drawbox=x=1372:y=742:w=496:h=286:c=white:t=6[%s]"
                    % (d, i, vid, off, off + d, FPS, i,
                       pip, pip_off, pip_off + d, FPS, i,
                       i, i, i, i, i, seg))
            else:
                filt.append(
                    "[%d:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
                    "scale=%d:%d:force_original_aspect_ratio=decrease,"
                    "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,fps=%d[%s]"
                    % (vid, off, off + d, W, H, W, H, FPS, seg))
        elif kind == "clip":
            path = it[3]
            src = media[path]
            if is_video(path):
                filt.append(
                    "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                    "scale=%d:%d:force_original_aspect_ratio=decrease,"
                    "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,fps=%d[%s]"
                    % (src, d, W, H, W, H, FPS, seg))
            else:
                filt.append(
                    "[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                    "zoompan=z='1.0+0.07*on/%d':x='(iw-iw/zoom)/2':"
                    "y='(ih-ih/zoom)/2':d=1:s=%dx%d:fps=%d[%s]"
                    % (src, d, frames, W, H, FPS, seg))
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

    filt.append("%sconcat=n=%d:v=1:a=0,fps=%d,format=yuv420p,"
                "fade=t=out:st=%.3f:d=1:color=white[vout]"
                % ("".join(segs), len(segs), FPS, duration - 1))

    filt.append("[1:a]loudnorm=I=-16:TP=-1.5:LRA=11[anorm]")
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

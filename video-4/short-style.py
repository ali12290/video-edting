#!/usr/bin/env python3
"""
short-style.py — recreate the "Explaining YT" YouTube Short style
(video: "3 best faceless channel niche 2025").

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of that Short — it is NOT the creator's project file or code (those are
not public). Use it to make YOUR OWN Short in the same style.

THE STYLE (observed from the Short, 31s, 9:16, Hindi)
------------------------------------------------------
1. Vertical 1080x1920 talking head, dark background, creator speaking
   straight to camera.
2. Captions are KEYWORD-based, not full subtitles: one bold BLUE
   keyword line ("COMPETITIONS", "MARKET ME") with a smaller white
   line under it ("NICHE PE CHANNEL", "BHT DEMAND HAI"). A red line
   is used for emphasis ("BILKUL MISS").
3. Very fast short-form pacing — the whole point lands in ~30 seconds.
4. Punch-ins: the framing jumps slightly closer every couple of
   seconds to keep energy up.
5. Short B-roll graphics in between (e.g. a tablet/phone mockup with
   a colourful screen on a white background).
6. Ends on an end card: a collage of other video thumbnails on white.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed
- Python 3.8 or newer (standard library only)
- A vertical talking-head video (1080x1920, or any size — it is
  scaled and cropped to 1080x1920). Its own audio is used.
- Optional: B-roll images, an end-card image

HOW TO RUN
----------
    python3 short-style.py --video talk.mp4 --captions captions.txt \\
        --output short.mp4

CAPTIONS FILE (one line per caption, fields separated by | )
-------------------------------------------------------------
start|end|KEYWORD|rest line
    KEYWORD = the blue line. rest line = the white line under it.
    To make the keyword RED instead, start it with ! like this:
    start|end|!BILKUL MISS|rest line

    Example:
    0|3|COMPETITIONS|NICHE PE CHANNEL
    3|6|LAST WALI|MAT KARNA
    6|9|!BILKUL MISS|YE GALTI

B-ROLL (optional, --broll spec file)
------------------------------------
One item per line, fields separated by | :
    broll|start|duration|image.png
    Example: broll|10|3|tablet-mockup.png

END CARD (optional, --endcard image.png --endcard-duration 2)
------------------------------------------------------------
The image is shown full screen for the last N seconds of the Short.

OPTIONS
-------
--no-punch   turn off the alternating punch-in zoom
--font FILE  bold TTF font (default DejaVu Sans Bold)
"""

import argparse
import json
import os
import subprocess
import sys

W = 1080
H = 1920
FPS = 30
DEFAULT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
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


def parse_lines(path, kinds):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            p = [x.strip() for x in line.split("|")]
            if p[0] in kinds:
                out.append(p)
    return out


def main():
    ap = argparse.ArgumentParser(description="Recreate the Explaining YT Short style.")
    ap.add_argument("--video", required=True, help="talking-head video (its audio is used)")
    ap.add_argument("--captions", required=True, help="captions.txt file")
    ap.add_argument("--output", required=True, help="Short to write")
    ap.add_argument("--broll", help="broll spec file (broll|start|duration|image.png)")
    ap.add_argument("--endcard", help="end-card image shown in the last seconds")
    ap.add_argument("--endcard-duration", type=float, default=2.0)
    ap.add_argument("--no-punch", action="store_true", help="turn off punch-in zooms")
    ap.add_argument("--font", default=DEFAULT_FONT, help="bold TTF font file")
    args = ap.parse_args()

    for p in [args.video, args.captions, args.font]:
        if not os.path.exists(p):
            print("File not found: " + p, file=sys.stderr)
            sys.exit(1)

    captions = parse_lines(args.captions, {"cap", "caption"})
    # allow captions file lines without a leading "cap|" too
    if not captions:
        with open(args.captions, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                p = [x.strip() for x in line.split("|")]
                if len(p) >= 4 and p[0].replace(".", "", 1).isdigit():
                    captions.append(["cap"] + p)

    brolls = parse_lines(args.broll, {"broll"}) if args.broll else []
    duration = probe_duration(args.video)
    print("Video duration: %.1f seconds" % duration)

    # ---- inputs: 0 = talking head, then broll images, then end card ---
    inputs = [["-i", args.video]]
    media = {}
    next_in = 1
    for b in brolls:
        if b[3] not in media:
            inputs.append(["-loop", "1", "-t", str(duration), "-i", b[3]])
            media[b[3]] = next_in
            next_in += 1
    end_in = None
    if args.endcard:
        inputs.append(["-loop", "1", "-t", str(duration), "-i", args.endcard])
        end_in = next_in
        next_in += 1

    # ---- video chain: scale up, then alternate between a normal and a
    # closer crop every 2 seconds (punch-in), then normalise back to
    # 1080x1920. (The crop size is a per-frame expression using t.)
    filt = []
    if args.no_punch:
        filt.append("[0:v]scale=%d:%d:force_original_aspect_ratio=increase,"
                    "crop=%d:%d,fps=%d[v0]" % (W, H, W, H, FPS))
    else:
        filt.append(
            "[0:v]scale=1296:2304:force_original_aspect_ratio=increase,"
            "crop=1296:2304,fps=%d,"
            "crop=w='if(eq(mod(floor(t/2),2),0),1080,1188)':"
            "h='if(eq(mod(floor(t/2),2),0),1920,2112)':"
            "x='(in_w-out_w)/2':y='(in_h-out_h)/2',"
            "scale=%d:%d[v0]" % (FPS, W, H))
    cur = "[v0]"
    n = 1

    for b in brolls:
        s, d = float(b[1]), float(b[2])
        src = media[b[3]]
        filt.append("[%d:v]scale=%d:%d:force_original_aspect_ratio=decrease,"
                    "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:white[br%d]"
                    % (src, W, H, W, H, n))
        filt.append("%s[br%d]overlay=0:0:enable='between(t,%.3f,%.3f)'[v%d]"
                    % (cur, n, s, s + d, n))
        cur, n = "[v%d]" % n, n + 1

    if end_in is not None:
        es = duration - args.endcard_duration
        filt.append("[%d:v]scale=%d:%d:force_original_aspect_ratio=decrease,"
                    "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:white[ec]"
                    % (end_in, W, H, W, H))
        filt.append("%s[ec]overlay=0:0:enable='gte(t,%.3f)'[v%d]"
                    % (cur, es, n))
        cur, n = "[v%d]" % n, n + 1

    # captions: blue (or red) keyword line + white line under it
    for c in captions:
        s, e = float(c[1]), float(c[2])
        keyword, rest = c[3], c[4] if len(c) > 4 else ""
        color = RED if keyword.startswith("!") else BLUE
        keyword = keyword.lstrip("!")
        filt.append(
            "%sdrawtext=fontfile=%s:text='%s':fontsize=96:fontcolor=%s:"
            "borderw=3:bordercolor=black:x=(w-text_w)/2:y=1240:"
            "enable='between(t,%.3f,%.3f)',"
            "drawtext=fontfile=%s:text='%s':fontsize=68:fontcolor=white:"
            "borderw=3:bordercolor=black:x=(w-text_w)/2:y=1360:"
            "enable='between(t,%.3f,%.3f)'[v%d]"
            % (cur, esc(args.font), esc(keyword), color, s, e,
               esc(args.font), esc(rest), s, e, n))
        cur, n = "[v%d]" % n, n + 1

    filt.append("%sformat=yuv420p[vout]" % cur)

    # ---- audio: the talking head's own voice, levelled -----------------
    filt.append("[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95[aout]")

    cmd = ["ffmpeg", "-y"]
    for inp in inputs:
        cmd += inp
    cmd += ["-filter_complex", ";".join(filt),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "20", "-preset", "medium",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", args.output]
    print("Running ffmpeg...")
    run(cmd, "ffmpeg edit")
    print("Done: " + args.output)


if __name__ == "__main__":
    main()

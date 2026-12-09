#!/usr/bin/env python3
"""
lukas-style.py — recreate the "Learn with Lukas" talking-head edit style.

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of the video "The New Rules of Faceless YouTube Are Here (GET READY NOW)"
by Learn with Lukas — it is NOT the creator's project file or code
(those are not public). Use it to edit YOUR OWN talking-head videos in
the same style.

THE STYLE (observed from the video, 12:48, 16:9, 25 fps)
---------------------------------------------------------
1. Talking head, medium close-up, dark background, one warm light bar.
2. Fast cuts: a cut about every 2 seconds (jump cuts + B-roll switches).
3. Punch-ins: the framing jumps slightly closer on alternate cuts.
4. NO word-by-word captions. Only occasional bold BLUE keyword callouts
   on the right side, e.g. "FACELESS MEANS".
5. B-roll on a white grid background: screen recordings sit inside a
   light-blue card; flat icons and slides on the same grid.
6. Full-screen flat slides: cream background, huge bold black headline,
   yellow highlight behind the key words.
7. Hard cuts only — no dissolves or fancy transitions.
8. Voice-led audio, steady level, no loud music.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed (https://ffmpeg.org)
- Python 3.8 or newer (standard library only)
- Your talking-head video (with voice audio) as the input
- Optional: B-roll images/videos, a hook image, background music

HOW TO RUN
----------
Basic (jump cuts + punch-ins + audio fix only):

    python3 lukas-style.py --input my-talk.mp4 --output my-talk-edited.mp4

Full (with keyword callouts, B-roll, slides, hook image, music bed):

    python3 lukas-style.py --input my-talk.mp4 --output my-talk-edited.mp4 \\
        --keywords keywords.txt --broll broll.txt --slides slides.txt \\
        --hook hook.png --music music.mp3

SPEC FILE FORMATS (one item per line, fields separated by | )
-------------------------------------------------------------
keywords.txt — bold blue callout text on the right side:
    start_seconds|duration_seconds|TEXT
    12.5|2.5|FACELESS MEANS
    48.0|3.0|NEW RULES

broll.txt — image or video shown on the white grid background:
    start_seconds|duration_seconds|path/to/file.png
    45.0|8.0|screen-blog.png
    120.0|6.0|clip.mp4

slides.txt — full-screen cream slide, line 2 gets the yellow highlight:
    start_seconds|duration_seconds|LINE ONE|LINE TWO
    300.0|5.0|IT TOOK|A WHOLE TEAM.

TIPS
----
- For Urdu text, pass --font with a font file that has Urdu letters,
  for example Noto Nastaliq Urdu:
      --font /usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Regular.ttf
- Change colours with --keyword-color (blue), --highlight (yellow),
  --slide-bg (cream). Use hex like 0x2563EB.
- --cut-every sets the jump-cut rhythm in seconds (default 4).
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile

W = 1920
H = 1080
DEFAULT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def run(cmd, what):
    """Run a command, stop with a clear message if it fails."""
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


def has_audio(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type",
             "-of", "json", path], "reading streams of " + path)
    return any(s["codec_type"] == "audio" for s in json.loads(r.stdout)["streams"])


def esc(text):
    """Escape text for ffmpeg drawtext (and for filter arguments)."""
    return (text.replace("\\", "\\\\").replace("'", "\\'")
                .replace(":", "\\:").replace("%", "\\%"))


def parse_spec(path, fields, name):
    """Read a | separated spec file. Lines starting with # are comments."""
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|")]
            if len(parts) < fields:
                print("Skipping bad line in %s: %s" % (name, line), file=sys.stderr)
                continue
            items.append(parts)
    return items


def make_grid(path, duration):
    """White background with a light grey grid (the B-roll backdrop)."""
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=white:s=%dx%d:d=%s" % (W, H, duration),
         "-vf", "drawgrid=w=120:h=120:c=0xE5E5E5:t=2",
         "-frames:v", "1", path], "making grid background")


def make_card(path, w, h, color):
    """Solid colour rectangle (the light-blue card behind B-roll)."""
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=%s:s=%dx%d:d=0.1" % (color, w, h),
         "-frames:v", "1", path], "making card")


def text_width(text, fontsize):
    """Rough width of bold text, for sizing the yellow highlight box."""
    return int(len(text) * fontsize * 0.58)


def make_slide(path, line1, line2, font, bg, highlight):
    """Cream slide: big bold headline, yellow box behind line 2."""
    fs1, fs2 = 110, 110
    filters = []
    if line2:
        bw = text_width(line2, fs2) + 60
        bh = int(fs2 * 1.3)
        filters.append(
            "drawbox=x=(w-%d)/2:y=470:w=%d:h=%d:c=%s:t=fill" % (bw, bw, bh, highlight))
    filters.append(
        "drawtext=fontfile=%s:text='%s':fontsize=%d:fontcolor=black:"
        "x=(w-text_w)/2:y=300" % (esc(font), esc(line1), fs1))
    if line2:
        filters.append(
            "drawtext=fontfile=%s:text='%s':fontsize=%d:fontcolor=black:"
            "x=(w-text_w)/2:y=480" % (esc(font), esc(line2), fs2))
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=%s:s=%dx%d:d=0.1" % (bg, W, H),
         "-vf", ",".join(filters), "-frames:v", "1", path],
        "making slide: " + line1)


def main():
    ap = argparse.ArgumentParser(description="Recreate the Learn with Lukas edit style.")
    ap.add_argument("--input", required=True, help="talking-head video (with audio)")
    ap.add_argument("--output", required=True, help="edited video to write")
    ap.add_argument("--keywords", help="keywords.txt spec file")
    ap.add_argument("--broll", help="broll.txt spec file")
    ap.add_argument("--slides", help="slides.txt spec file")
    ap.add_argument("--hook", help="image shown full-screen for the first 3 seconds")
    ap.add_argument("--music", help="background music file (mixed very low)")
    ap.add_argument("--font", default=DEFAULT_FONT, help="bold TTF font file")
    ap.add_argument("--cut-every", type=float, default=4.0,
                    help="seconds between jump cuts (default 4)")
    ap.add_argument("--keyword-color", default="0x2563EB",
                    help="keyword text colour, e.g. 0x2563EB")
    ap.add_argument("--highlight", default="0xFFD400",
                    help="yellow highlight colour, e.g. 0xFFD400")
    ap.add_argument("--slide-bg", default="0xF7F2E7",
                    help="slide background colour, e.g. 0xF7F2E7")
    args = ap.parse_args()

    for p in [args.input, args.font]:
        if not os.path.exists(p):
            print("File not found: " + p, file=sys.stderr)
            sys.exit(1)

    duration = probe_duration(args.input)
    print("Input duration: %.1f seconds" % duration)

    keywords = parse_spec(args.keywords, 3, "keywords") if args.keywords else []
    broll = parse_spec(args.broll, 3, "broll") if args.broll else []
    slides = parse_spec(args.slides, 4, "slides") if args.slides else []

    tmp = tempfile.mkdtemp(prefix="lukas-style-")
    grid = os.path.join(tmp, "grid.png")
    card = os.path.join(tmp, "card.png")
    make_grid(grid, duration)
    make_card(card, 1200, 700, "0xDCEBFA")

    slide_pngs = []
    for i, s in enumerate(slides):
        p = os.path.join(tmp, "slide-%d.png" % i)
        make_slide(p, s[2], s[3] if len(s) > 3 else "", args.font,
                   args.slide_bg, args.highlight)
        slide_pngs.append((float(s[0]), float(s[1]), p))

    # ---- inputs -------------------------------------------------------
    # 0 = main video, 1 = grid, 2 = card, then images/videos/slides/hook,
    # then optional music, then optional silent audio if input has none.
    inputs = [["-i", args.input],
              ["-loop", "1", "-t", str(duration), "-i", grid],
              ["-loop", "1", "-t", str(duration), "-i", card]]
    idx = {"grid": 1, "card": 2}
    next_in = 3
    broll_items = []
    for s, d, path in broll:
        is_video = path.lower().endswith((".mp4", ".mov", ".mkv", ".webm", ".avi"))
        if is_video:
            inputs.append(["-i", path])
        else:
            inputs.append(["-loop", "1", "-t", str(duration), "-i", path])
        broll_items.append((float(s), float(d), next_in, is_video))
        idx[path] = next_in
        next_in += 1
    slide_inputs = []
    for s, d, p in slide_pngs:
        inputs.append(["-loop", "1", "-t", str(duration), "-i", p])
        slide_inputs.append((s, d, next_in))
        next_in += 1
    hook_in = None
    if args.hook:
        inputs.append(["-loop", "1", "-t", str(duration), "-i", args.hook])
        hook_in = next_in
        next_in += 1
    music_in = None
    if args.music:
        inputs.append(["-i", args.music])
        music_in = next_in
        next_in += 1
    audio_in = 0
    if not has_audio(args.input):
        inputs.append(["-f", "lavfi", "-i",
                       "anullsrc=r=44100:cl=stereo:d=%s" % duration])
        audio_in = next_in
        next_in += 1

    # ---- video: jump cuts with alternating punch-in -------------------
    cuts = []
    t = 0.0
    while t < duration:
        cuts.append((t, min(t + args.cut_every, duration)))
        t += args.cut_every
    filt = []
    seg_labels = []
    for i, (s, e) in enumerate(cuts):
        zoom = 1.10 if i % 2 == 1 else 1.00
        zw, zh = int(W * zoom), int(H * zoom)
        filt.append(
            "[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
            "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,"
            "scale=%d:%d,crop=%d:%d[vseg%d]"
            % (s, e, W, H, W, H, zw, zh, W, H, i))
        seg_labels.append("[vseg%d]" % i)
    filt.append("%sconcat=n=%d:v=1:a=0[base]" % ("".join(seg_labels), len(cuts)))

    cur = "[base]"
    n = 0

    def overlay_chain(filt, cur, n, src, x, y, s, e):
        filt.append("%s[%d:v]overlay=x=%s:y=%s:enable='between(t,%.3f,%.3f)'[v%d]"
                    % (cur, src, x, y, s, e, n))
        return "[v%d]" % n, n + 1

    for s, d, src, is_video in broll_items:
        e = s + d
        if is_video:
            bi = n
            filt.append("[%d:v]trim=start=0:end=%.3f,setpts=PTS-STARTPTS,"
                        "scale=1152:648[vb%d]" % (src, d, bi))
            cur, n = overlay_chain(filt, cur, n, idx["grid"], "0", "0", s, e)
            cur, n = overlay_chain(filt, cur, n, idx["card"],
                                   "(W-1200)/2", "(H-700)/2", s, e)
            filt.append("%s[vb%d]overlay=(W-1152)/2:(H-648)/2:"
                        "enable='between(t,%.3f,%.3f)'[v%d]"
                        % (cur, bi, s, e, n))
            cur, n = "[v%d]" % n, n + 1
        else:
            bi = n
            filt.append("[%d:v]scale=1152:648[bi%d]" % (src, bi))
            cur, n = overlay_chain(filt, cur, n, idx["grid"], "0", "0", s, e)
            cur, n = overlay_chain(filt, cur, n, idx["card"],
                                   "(W-1200)/2", "(H-700)/2", s, e)
            filt.append("%s[bi%d]overlay=(W-1152)/2:(H-648)/2:"
                        "enable='between(t,%.3f,%.3f)'[v%d]"
                        % (cur, bi, s, e, n))
            cur, n = "[v%d]" % n, n + 1

    for s, d, src in slide_inputs:
        cur, n = overlay_chain(filt, cur, n, src, "0", "0", s, s + d)

    if hook_in is not None:
        cur, n = overlay_chain(filt, cur, n, hook_in, "0", "0", 0, 3)

    # keyword callouts: bold blue text on the right side
    draws = []
    for s, d, text in keywords:
        draws.append(
            "drawtext=fontfile=%s:text='%s':fontsize=64:fontcolor=%s:"
            "x=w-text_w-80:y=(h-text_h)/2:"
            "enable='between(t,%.3f,%.3f)'"
            % (esc(args.font), esc(text), args.keyword_color, float(s), float(s) + float(d)))
    if draws:
        filt.append("%s%s[vtxt]" % (cur, ",".join(draws)))
        cur = "[vtxt]"
    filt.append("%sfps=25,format=yuv420p[vout]" % cur)

    # ---- audio: level the voice, optional low music bed ---------------
    filt.append("[%d:a]loudnorm=I=-16:TP=-1.5:LRA=11[anorm]" % audio_in)
    if music_in is not None:
        filt.append("[%d:a]aloop=loop=-1:size=2e9,atrim=0:%.3f,volume=0.08[mu]"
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
    print("Running ffmpeg (%d filter steps)..." % len(filt))
    run(cmd, "ffmpeg edit")
    print("Done: " + args.output)
    print("Check it: ffprobe %s" % args.output)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
map-documentary.py — recreate the "History With Sohail" animated-map
documentary style (video: "Rise of Orhan Ghazi - From Bey to Ottoman Sultan").

WHAT THIS IS
------------
This is ORIGINAL code written from scratch. It recreates the editing STYLE
of that video — it is NOT the creator's project file or code (those are
not public). Use it to make YOUR OWN history / map documentary in the
same style.

THE STYLE (observed from the video, 10:03, 16:9)
--------------------------------------------------
1. One big painted historical map fills the whole video.
2. The camera never sits still: slow pans and zooms across the map
   (Ken Burns movement) the whole time.
3. Territory colour washes: regions are tinted (teal, green) to show
   who controls them.
4. Circular portrait medallions with a green ribbon name label sit on
   the map where the person matters (ORHAN, OSMAN...).
5. Small place labels with icons mark cities (Sogut, Bursa, Iznik...).
6. Battle scenes: rows of coloured unit blocks (purple cavalry, green
   infantry) slide across the map and clash. Fire icons mark sieges.
7. Full-screen diagrams over the map, e.g. a family tree.
8. No talking head, no captions. One Urdu narration carries it.
9. Ends on a symbolic flag/banner over the faded map, fade to black.

WHAT YOU NEED
--------------
- ffmpeg and ffprobe installed (https://ffmpeg.org)
- Python 3.8 or newer (standard library only)
- A map image (bigger than 1920x1080 is best, e.g. 3000x2000)
- A voiceover audio file (mp3/wav)
- Optional: circular portrait PNGs (transparent background), a
  coloured territory overlay PNG (transparent background)

HOW TO RUN
----------
    python3 map-documentary.py --map anatolia.png --voice voiceover.mp3 \\
        --events events.txt --output orhan-style.mp4

EVENTS FILE (one item per line, fields separated by | )
-------------------------------------------------------
shot|start|duration|zoom0|zoom1|panx|pany
    Camera move over the map. zoom 1.0 = whole map, 2.0 = close.
    panx/pany from -1 to 1: which way the camera drifts.
    Example: shot|0|12|1.0|1.6|0.4|-0.2

portrait|start|duration|face.png|NAME|x|y|size
    Circular portrait at screen position x,y (1920x1080).
    A green ribbon with NAME is drawn under it.
    Example: portrait|12|8|orhan.png|ORHAN|1200|500|220

label|start|duration|TEXT|x|y|size
    Place label in white bold text.
    Example: label|0|12|SOGUT|900|420|44

units|start|duration|colour|count|from_x|from_y|to_x|to_y
    A row of coloured blocks that slides across the map.
    Example: units|200|10|0x7B1FA2|6|300|700|1100|500

fire|start|duration|x|y
    A fire marker (siege/battle) at x,y.
    Example: fire|180|6|950|600

highlight|start|duration|overlay.png
    A transparent PNG (e.g. a tinted region) over the whole map.
    It fades in over 1 second.
    Example: highlight|0|20|kayi-teal.png

tree|start|duration|TOP|CHILD1,CHILD2,CHILD3
    A family-tree slide: TOP name on top, children in a row below.
    Example: tree|120|8|OSMAN|ORHAN,ALAEDDIN

title|start|duration|TEXT
    Full-screen dark title card.
    Example: title|0|4|RISE OF ORHAN GHAZI

MAKING A CIRCULAR PORTRAIT (one ffmpeg command)
-----------------------------------------------
    ffmpeg -i face.jpg -i circle-mask.png -filter_complex \\
        "[0][1]alphamerge" -frames:v 1 face-circle.png

Make the mask once (400x400 white circle on black):
    ffmpeg -f lavfi -i color=c=black:s=400x400 \\
        -vf "geq=lum='if(lt(hypot(X-200,Y-200),195),255,0)'" \\
        -frames:v 1 circle-mask.png

TIPS
----
- Put a shot line for the whole video first, then add the other
  events on top. Shots must cover the full duration without gaps.
- Overlays (portraits, labels, units) are placed in SCREEN space
  (1920x1080). If you want a marker locked to a map place, bake it
  into the map image itself.
- For Urdu/Arabic labels, pass --font with a font that has those
  letters, e.g. Noto Nastaliq Urdu.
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


def parse_events(path):
    """Read the events file. Returns a list of dicts."""
    events = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            p = [x.strip() for x in line.split("|")]
            events.append({"kind": p[0], "p": p})
    return events


def make_fire_marker(path):
    """Small orange disc with a white '!' — the siege/battle marker."""
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=black:s=80x80",
         "-vf", "format=rgba,geq=r=255:g=109:b=0:a='if(lt(hypot(X-40,Y-40),36),255,0)',"
         "drawtext=fontfile=%s:text='!':fontsize=52:fontcolor=white:"
         "x=(w-text_w)/2:y=(h-text_h)/2-4" % esc(DEFAULT_FONT),
         "-frames:v", "1", path], "making fire marker")


def make_units(path, color, count):
    """One row of coloured unit blocks."""
    w, h = count * 46 + 8, 44
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=%s:s=%dx%d:d=0.1" % (color, w, h),
         "-vf", "drawbox=x=0:y=0:w=%d:h=%d:c=white:t=3" % (w, h),
         "-frames:v", "1", path], "making unit blocks")


def make_tree(path, top, children, font):
    """Family-tree slide: top name, children in a row, connector lines."""
    n = len(children)
    bw, bh = 300, 90
    gap = 60
    total = n * bw + (n - 1) * gap
    x0 = (W - total) // 2
    filt = ["drawbox=x=0:y=0:w=%d:h=%d:c=0x0B2E1F:t=fill" % (W, H)]
    # top box
    filt.append("drawbox=x=%d:y=140:w=%d:h=%d:c=0x1B5E20:t=fill"
                % ((W - bw) // 2, bw, bh))
    filt.append("drawtext=fontfile=%s:text='%s':fontsize=56:fontcolor=white:"
                "x=(w-text_w)/2:y=160" % (esc(font), esc(top)))
    # vertical + horizontal connector lines
    filt.append("drawbox=x=%d:y=230:w=6:h=90:c=white:t=fill" % (W // 2 - 3))
    filt.append("drawbox=x=%d:y=320:w=%d:h=6:c=white:t=fill" % (x0 + bw // 2, total - bw))
    for i, name in enumerate(children):
        x = x0 + i * (bw + gap)
        filt.append("drawbox=x=%d:y=320:w=6:h=60:c=white:t=fill" % (x + bw // 2 - 3))
        filt.append("drawbox=x=%d:y=380:w=%d:h=%d:c=0x1B5E20:t=fill"
                    % (x, bw, bh))
        filt.append("drawtext=fontfile=%s:text='%s':fontsize=44:fontcolor=white:"
                    "x=%d:y=400" % (esc(font), esc(name), x + 20))
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=0x0B2E1F:s=%dx%d:d=0.1" % (W, H),
         "-vf", ",".join(filt), "-frames:v", "1", path], "making tree slide")


def make_title(path, text, font):
    """Full-screen dark title card."""
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=0x0B1B2E:s=%dx%d:d=0.1" % (W, H),
         "-vf", "drawtext=fontfile=%s:text='%s':fontsize=96:fontcolor=white:"
         "x=(w-text_w)/2:y=(h-text_h)/2" % (esc(font), esc(text)),
         "-frames:v", "1", path], "making title card")


def main():
    ap = argparse.ArgumentParser(description="Recreate the animated-map documentary style.")
    ap.add_argument("--map", required=True, help="map image (ideally 3000x2000 or bigger)")
    ap.add_argument("--voice", required=True, help="voiceover audio file")
    ap.add_argument("--events", required=True, help="events.txt spec file")
    ap.add_argument("--output", required=True, help="video to write")
    ap.add_argument("--music", help="background music file (mixed very low)")
    ap.add_argument("--font", default=DEFAULT_FONT, help="bold TTF font file")
    args = ap.parse_args()

    for p in [args.map, args.voice, args.events, args.font]:
        if not os.path.exists(p):
            print("File not found: " + p, file=sys.stderr)
            sys.exit(1)

    events = parse_events(args.events)
    shots = [e for e in events if e["kind"] == "shot"]
    if not shots:
        print("events file needs at least one 'shot' line.", file=sys.stderr)
        sys.exit(1)
    duration = probe_duration(args.voice)
    print("Voiceover duration: %.1f seconds" % duration)

    tmp = tempfile.mkdtemp(prefix="map-doc-")
    fire_png = os.path.join(tmp, "fire.png")
    make_fire_marker(fire_png)

    # ---- inputs -------------------------------------------------------
    # 0 = map (looped still), 1 = voice, then overlay images, then music
    inputs = [["-loop", "1", "-t", str(duration), "-i", args.map],
              ["-i", args.voice]]
    next_in = 2
    media = {}   # key -> input index

    def add_image(path):
        nonlocal next_in
        if path in media:
            return media[path]
        inputs.append(["-loop", "1", "-t", str(duration), "-i", path])
        media[path] = next_in
        next_in += 1
        return media[path]

    unit_pngs = {}
    tree_pngs = {}
    title_pngs = {}
    for e in events:
        p = e["p"]
        if e["kind"] == "portrait":
            add_image(p[3])
        elif e["kind"] == "highlight":
            add_image(p[3])
        elif e["kind"] == "units":
            key = (p[3], int(p[4]))
            if key not in unit_pngs:
                fp = os.path.join(tmp, "units-%d.png" % len(unit_pngs))
                make_units(fp, p[3], int(p[4]))
                unit_pngs[key] = fp
        elif e["kind"] == "tree":
            key = (p[3], p[4])
            if key not in tree_pngs:
                fp = os.path.join(tmp, "tree-%d.png" % len(tree_pngs))
                make_tree(fp, p[3], p[4].split(","), args.font)
                tree_pngs[key] = fp
        elif e["kind"] == "title":
            key = p[3]
            if key not in title_pngs:
                fp = os.path.join(tmp, "title-%d.png" % len(title_pngs))
                make_title(fp, p[3], args.font)
                title_pngs[key] = fp
    fire_in = add_image(fire_png)
    for fp in list(unit_pngs.values()) + list(tree_pngs.values()) + list(title_pngs.values()):
        add_image(fp)

    music_in = None
    if args.music:
        inputs.append(["-i", args.music])
        music_in = next_in
        next_in += 1

    # ---- video: one zoompan shot after another ------------------------
    filt = []
    seg = []
    for i, e in enumerate(shots):
        p = e["p"]
        s, d = float(p[1]), float(p[2])
        z0, z1 = float(p[3]), float(p[4])
        px, py = float(p[5]), float(p[6])
        frames = max(int(d * 25), 1)
        filt.append(
            "[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,"
            "zoompan=z='%.4f+(%.4f-%.4f)*on/%d':"
            "x='(iw-iw/zoom)*(0.5+%.3f*(on/%d-0.5))':"
            "y='(ih-ih/zoom)*(0.5+%.3f*(on/%d-0.5))':"
            "d=1:s=%dx%d:fps=25[shot%d]"
            % (s, s + d, z0, z1, z0, frames, px, frames, py, frames, W, H, i))
        seg.append("[shot%d]" % i)
    filt.append("%sconcat=n=%d:v=1:a=0[base]" % ("".join(seg), len(seg)))
    cur = "[base]"
    n = 0

    def overlay(filt, cur, n, src, x, y, s, e, extra=""):
        filt.append("%s[%d:v]overlay=x=%s:y=%s:enable='between(t,%.3f,%.3f)'%s[v%d]"
                    % (cur, src, x, y, s, e, extra, n))
        return "[v%d]" % n, n + 1

    for e in events:
        p = e["p"]
        k = e["kind"]
        if k == "shot":
            continue
        s, d = float(p[1]), float(p[2])
        e_end = s + d
        if k == "highlight":
            src = media[p[3]]
            filt.append(
                "[%d:v]format=rgba,fade=t=in:st=%.3f:d=1:alpha=1[hl%d]"
                % (src, s, n))
            filt.append(
                "%s[hl%d]overlay=0:0:enable='between(t,%.3f,%.3f)'[v%d]"
                % (cur, n, s, e_end, n))
            cur, n = "[v%d]" % n, n + 1
        elif k == "portrait":
            src = media[p[3]]
            x, y, size = int(p[5]), int(p[6]), int(p[7])
            filt.append("[%d:v]scale=%d:%d[por%d]" % (src, size, size, n))
            filt.append(
                "%s[por%d]overlay=x=%d:y=%d:enable='between(t,%.3f,%.3f)'[v%d]"
                % (cur, n, x, y, s, e_end, n))
            cur, n = "[v%d]" % n, n + 1
            # green ribbon + name under the portrait
            name = p[4]
            bw = max(len(name) * 34 + 40, 140)
            filt.append(
                "%sdrawbox=x=%d:y=%d:w=%d:h=44:c=0x1B5E20:t=fill:"
                "enable='between(t,%.3f,%.3f)',"
                "drawtext=fontfile=%s:text='%s':fontsize=34:fontcolor=white:"
                "x=%d:y=%d:enable='between(t,%.3f,%.3f)'[v%d]"
                % (cur, x + size // 2 - bw // 2, y + size + 6, bw,
                   s, e_end, esc(args.font), esc(name),
                   x + size // 2 - bw // 2 + 20, y + size + 12, s, e_end, n))
            cur, n = "[v%d]" % n, n + 1
        elif k == "label":
            text, x, y, fs = p[3], p[4], p[5], int(p[6])
            filt.append(
                "%sdrawtext=fontfile=%s:text='%s':fontsize=%d:fontcolor=white:"
                "borderw=2:bordercolor=black:x=%s:y=%s:"
                "enable='between(t,%.3f,%.3f)'[v%d]"
                % (cur, esc(args.font), esc(text), fs, x, y, s, e_end, n))
            cur, n = "[v%d]" % n, n + 1
        elif k == "units":
            color, count = p[3], int(p[4])
            fx0, fy0, fx1, fy1 = p[5], p[6], p[7], p[8]
            src = media[unit_pngs[(color, count)]]
            filt.append(
                "%s[%d:v]overlay=x='%s+(%s-%s)*(t-%.3f)/%.3f':"
                "y='%s+(%s-%s)*(t-%.3f)/%.3f':"
                "enable='between(t,%.3f,%.3f)'[v%d]"
                % (cur, src, fx0, fx1, fx0, s, d, fy0, fy1, fy0, s, d,
                   s, e_end, n))
            cur, n = "[v%d]" % n, n + 1
        elif k == "fire":
            x, y = p[3], p[4]
            cur, n = overlay(filt, cur, n, fire_in, x, y, s, e_end)
        elif k == "tree":
            src = media[tree_pngs[(p[3], p[4])]]
            cur, n = overlay(filt, cur, n, src, "0", "0", s, e_end)
        elif k == "title":
            src = media[title_pngs[p[3]]]
            cur, n = overlay(filt, cur, n, src, "0", "0", s, e_end)

    filt.append("%sfps=25,format=yuv420p,fade=t=out:st=%.3f:d=1.5[vout]"
                % (cur, duration - 1.5))

    # ---- audio: voice + optional low music bed ------------------------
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
    print("Running ffmpeg (%d filter steps)..." % len(filt))
    run(cmd, "ffmpeg edit")
    print("Done: " + args.output)


if __name__ == "__main__":
    main()

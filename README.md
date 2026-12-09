# Video Editing Styles

Original Python + ffmpeg code that recreates the editing style of
8 YouTube videos. Each video has its own folder with its own script
and README.

**Important — please read:** the original creators' project files
and editing code are NOT public and cannot be downloaded. The code
here is ORIGINAL, written from scratch by watching each video and
copying its STYLE (captions, cuts, zooms, colours, layouts). It is
NOT the creators' code. Use it to edit YOUR OWN videos in the same
style.

## What you need for all scripts

- ffmpeg and ffprobe installed (https://ffmpeg.org)
- Python 3.8 or newer (standard library only — nothing to install)
- A voiceover audio file (mp3/wav) for most scripts
- Your own images / video clips to put in the style

Every script has full instructions at the top of the file, and each
folder's README shows an example command and spec file.

## The 8 videos

### 1. Learn with Lukas — "The New Rules of Faceless YouTube Are Here"
- Video: https://www.youtube.com/watch?v=GUm1e8nfppM
- Length: 12:48 | English | 106,842 views
- Style: talking head with jump cuts every ~2 seconds and punch-ins,
  occasional bold BLUE keyword callouts, B-roll on a white grid in a
  light-blue card, full-screen flat-design slides (cream/white or
  dark navy, huge bold headlines, yellow highlight).
- Files: `lukas-style.py`

### 2. History With Sohail — "Rise of Orhan Ghazi"
- Video: https://www.youtube.com/watch?v=RXt4AgYBWbM
- Length: 10:03 | Urdu | 831,751 views
- Style: animated historical map documentary — slow pans/zooms over a
  painted map, territory colour washes, circular portrait medallions
  with green ribbon labels, place labels, sliding unit blocks for
  battles, fire markers, family-tree diagrams. No talking head.
- Files: `video-2/map-documentary.py`, `video-2/README.md`

### 3. AI Blueprint — "How to Create a Faceless Documentary YouTube Channel With AI!"
- Video: https://www.youtube.com/watch?v=zQUd0ErKpGc
- Length: 5:38 | English | 13,601 views
- Style: AI images in white frames on white grid cards over dark
  backgrounds, yellow lowercase captions, purple pill channel name,
  screen recordings of the tools, AI-generated masked presenter.
- Files: `video-3/ai-doc-style.py`, `video-3/README.md`

### 4. Explaining YT — "3 best faceless channel niche 2025" (a Short)
- Video: https://www.youtube.com/shorts/kwPXnkBeRwI
- Length: 0:31 | Hindi | 3,917,740 views
- Style: vertical 9:16 talking head, bold BLUE keyword captions with
  a white line under them (red for emphasis), fast pacing, punch-ins
  every 2 seconds, device-mockup B-roll, end card with a thumbnail
  collage.
- Files: `video-4/short-style.py`, `video-4/README.md`

### 5. Grow With Kaz — "I Made a Full Documentary Using ONLY Claude AI"
- Video: https://www.youtube.com/watch?v=l2_pKB1EbMQ
- Length: 10:39 | English | 461,363 views
- Style: dark navy title cards with ONE word in blue, checklist rows
  with blue checkmarks, split panels with a blue "+", vintage sepia
  photos in white frames on dark green with slow zooms, black caption
  labels, red "FAILED" stamps, maps with red circle highlights.
- Files: `video-5/vintage-doc-style.py`, `video-5/README.md`

### 6. ReachMora — "How to Create AI Motion Graphics in Minutes"
- Video: https://www.youtube.com/watch?v=n50KkoucMpU
- Length: 9:17 | English | 666,803 views
- Style: a constant BLUE frame around the whole video, neon pink/blue
  AI motion-graphic scenes, big kinetic captions with one word in a
  bright accent colour, split-screen comparison cards on a light grid,
  screen recordings of Claude and Google Flow inside the frame.
- Files: `video-6/motion-graphics-style.py`, `video-6/README.md`

### 7. Zane Hoyer — "Top 1% Cinematic 3D Animations (50+ Claude Prompts)"
- Video: https://www.youtube.com/watch?v=2cIeQKsMo6Q
- Length: 5:57 | English | 264,186 views
- Style: talking head with a pill toolbar ("Manual Editing" / "AI")
  at the bottom, screen recordings on a dark grid with a
  picture-in-picture of the talking head, cinematic 3D animation
  examples full screen (glass UI cards, orange bokeh), fade to white.
- Files: `video-7/cinematic-3d-style.py`, `video-7/README.md`

### 8. Flick — "How to Make AI Animation That Doesn't Look Generic"
- Video: https://www.youtube.com/watch?v=Bf_ZGWc5l1o
- Length: 8:02 | English | 317,886 views
- Style: cinematic AI-animation clips full screen, white rule captions
  over the clips, mood-board grids of stills with a coloured text
  overlay, screen recordings in white frames on dark backgrounds with
  "FLICK" + project-name branding at the bottom, clean white text
  layouts with a highlighted phrase.
- Files: `video-8/ai-animation-style.py`, `video-8/README.md`

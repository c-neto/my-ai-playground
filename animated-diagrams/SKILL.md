---
name: animated-diagrams
description: |
  Create step-by-step animated diagrams for a technical blog post. A Python script
  draws each frame as SVG and builds one WebP per step plus a steps.json, not a GIF.
  Use when the user asks for an animation, animated diagram, or GIF for a post or
  a section of a post, or asks to redo one after the text changed.
---

# Animated diagrams

Create step-by-step animated diagrams for a technical blog post. They are NOT GIFs and NOT screen recordings. Each animation is drawn by a Python script, frame by frame, as SVG, then converted to animated WebP files.

Get the topic and the source text from the user's request. If they point to a post or a section, read it from the file. The animation must follow that text, one step per idea, in the same order and with the same terms.

## What to deliver

1. A Python script that generates the animation (keep it in the repo, e.g.
   scripts/animations/<post-slug>.py, so it can be re-run when the text changes).
2. An output folder named <post-slug>-<animation-name>/ containing only:
   - step-1.webp, step-2.webp, ...  one animated WebP per step
   - steps.json  {"steps": [{"src": "step-1.webp", "ms": 4400}, ...]}
     where ms is the total duration of that step's frames.
3. The embed block for the post, with the alt text describing the whole animation:
   ```{animation} /_static/<YEAR>/<DATE>/<folder>/
   Alt text.
   ```

## What the animation must show

Plan the steps first. Show the user the list (step, caption, what moves) and wait for their approval before drawing. Use 4 to 6 steps. One step = one progress dot = one idea.

## How it is made (the pipeline)

1. Drawing helpers return SVG strings: text(), rect(), box(), link(), packet(),
   badge(), panel(), header(). A canvas is 1200 px wide, height set per animation
   (about 560 to 640). Transparent background, because the player shows it on a
   white card.
2. A scene is a pure function: scene(state) -> SVG string. The state is a dict
   with what is highlighted, which checks passed, what text a box shows, where
   the moving token is, and the caption. The scene keeps nothing; change the
   state and you get another drawing.
3. The story is a list of states:
   - emit(scene, state, ms): one still frame held for ms milliseconds
     (600 to 3600 ms for holds).
   - move(scene, state, path, color): animate a token along a polyline. Split the
     path into small steps (about 26 px each), compute the token position at
     each step, and emit one frame per step at 60 ms.
4. Render: write each frame as .svg, convert with `rsvg-convert -o f.png f.svg`,
   then assemble with img2webp (libwebp):
   img2webp -loop 1 -lossy -q 75 -m 6 -min_size -d <ms> frame1.png -d <ms> frame2.png ... -o step-N.webp
5. Split by step: every frame carries a dot index (its step). Group frames by dot
   and build one WebP per step, with -loop 1 (plays once and holds on the last
   frame). Sum the frame durations into steps.json.
   A full working script is in examples/kubernetes-log-shipping/generate.py, with
   the helpers in diagram_lib.py. Copy them instead of rewriting the helpers.
6. Required tools: python3, rsvg-convert, img2webp. Do not use GIF, ffmpeg
   screen capture, or a full-length looping WebP.

## Visual style (match exactly)

- Fonts: Inter, Helvetica Neue, Helvetica, Arial for text. Menlo, Monaco for
  names of things (boxes, commands, syscalls).
- Colors: ink #111827, gray #64748b, line #cbd5e1, muted #94a3b8,
  panel #f8f8fb (panel border #d6dae1).
  Blue #2563eb = a packet or normal flow. Purple #9333ea = an eBPF program, the
  verified path, the highlighted item. Orange #ea580c = state or warning (maps,
  kernel module). Green #16a34a = passed or ok. Red #dc2626 = rejected, error,
  danger (the kernel panel turns light red #fef2f2 with a red border).
- Header, on every frame:
  - top-left kicker: short UPPERCASE, 13 px, bold, purple, letter-spacing 0.6
  - below it a caption, 20 px, weight 500, ink, describing what happens in the
    current step
  - top-right progress dots, one per step, r 5.5, 19 px apart, filled purple up
    to the current step
- Panels group areas ("User space", "Linux kernel"): rounded rect (rx 12), panel
  fill, 1.5 px border, 16 px bold title.
- Boxes: rounded rect (rx 8), white with a gray 1.5 px border when idle. When
  active, a 2 px colored border and a light tint of that color. Title in mono 14
  px bold, optional second line 13 px gray.
- Arrows between boxes: dashed, gray, 1.5 px, with a small head. The moving
  token leaves a solid colored trail (5 px) along the path it travelled.
- A small purple rounded "eBPF" badge marks a hook that has a program attached.
- Idle things stay visible but dim; only the active thing is highlighted, so the
  reader's eye follows the action.

## Caption rules

English. At most 110 characters, one or two short sentences. No colon in the
middle of a sentence, no dashes, no marketing words. Say what happens in this
step, using the same terms as the post.

## Accuracy rules

Never invent numbers, versions, or behavior. Every label must match the post
text and its sources. If a detail is not in the text, leave it out or ask the user.

## Check before delivering

Render the LAST frame of each step to a PNG and look at it. Check that nothing
overlaps, text fits its box, the highlighted element is the one the caption
talks about, and the final frame closes the step. Fix and re-render before
delivering the files.

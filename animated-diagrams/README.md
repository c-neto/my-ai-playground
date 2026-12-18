# animated-diagrams

A prompt for an AI agent that writes a Python script to draw step-by-step animated diagrams for a technical blog post. The output is one WebP per step plus a `steps.json`, instead of a GIF.

## How to use

1. Open [prompt.md](prompt.md) and replace `[TOPIC]` and `[PASTE THE SECTION TEXT HERE]`.
2. Paste it into an agent that can run shell commands and view images, such as Claude Code, running in the blog repo.
3. Review the step plan the agent shows first, then let it draw.
4. Open the last frame of each step before publishing. The agent renders them as PNGs for this.
5. When the post text changes, edit the script and run it again.

## Requirements

| Tool | Used for | Install on macOS | Install on Debian or Ubuntu |
| --- | --- | --- | --- |
| `python3` | Runs the script, standard library only | `brew install python` | `sudo apt install python3` |
| `rsvg-convert` | Turns each SVG frame into a PNG | `brew install librsvg` | `sudo apt install librsvg2-bin` |
| `img2webp` | Joins the PNGs into an animated WebP | `brew install webp` | `sudo apt install webp` |

Check them with `rsvg-convert --version` and `img2webp -version`. Tested with librsvg 2.63 and libwebp 1.6.

The diagrams use Inter for text and Menlo for code. Without them, `rsvg-convert` falls back to other fonts and text widths shift slightly.

## What you get

```text
<post-slug>-<animation-name>/
├── step-1.webp
├── step-2.webp
├── ...
└── steps.json
```

Each `step-N.webp` plays once and holds on its last frame. `steps.json` lists the files in order with each step's duration, for the player.

The prompt also asks for the embed block, which assumes a Sphinx site with an `animation` directive. For another site, drop that block and use your own player.

## Changing the style

The colors, fonts, header, and caption rules live in the "Visual style" and "Caption rules" sections of [prompt.md](prompt.md). Edit them there.

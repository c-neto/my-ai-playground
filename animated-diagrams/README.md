# animated-diagrams

A Claude Code skill that makes the agent write a Python script to draw step-by-step animated diagrams for a technical blog post. The output is one WebP per step plus a `steps.json`, instead of a GIF.

## Example

Made from the "Shipping Kubernetes Logs to an External System" section of [Kubernetes Logs Simplified](https://carlosneto.dev/blog/2025/2025-06-22-kubernetes-logs-simplified/). Five steps: the runtime writes the log file, the kubelet links it, a DaemonSet mounts `/var/log` into Fluent Bit on every node, Fluent Bit adds pod labels from the Kubernetes API, and it ships the logs to OpenSearch.

![Animated diagram of Kubernetes pod logs reaching an external system](examples/kubernetes-log-shipping/preview.webp)

This preview loops all five steps in one file. A blog post gets the per-step files in [steps/](examples/kubernetes-log-shipping/steps), so the reader controls the pace. The script is [generate.py](examples/kubernetes-log-shipping/generate.py) and the drawing helpers are in [diagram_lib.py](examples/kubernetes-log-shipping/diagram_lib.py). To rebuild it:

```bash
cd animated-diagrams/examples/kubernetes-log-shipping && python3 generate.py
```

## Install

Link the folder into your skills directory:

```bash
ln -s ~/Documents/c-neto/my-ai-playground/animated-diagrams ~/.claude/skills/animated-diagrams
```

## How to use

1. In the blog repo, ask for an animation or run `/animated-diagrams`, naming the post or section to animate.
2. Review the step plan the agent shows first, then let it draw.
3. Open the last frame of each step before publishing. The agent renders them as PNGs for this.
4. When the post text changes, ask for the animation again. The agent edits the script and runs it.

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

The skill also asks for the embed block, which assumes a Sphinx site with an `animation` directive. For another site, drop that block and use your own player.

## Changing the style

The colors, fonts, header, and caption rules live in the "Visual style" and "Caption rules" sections of [SKILL.md](SKILL.md). Edit them there.

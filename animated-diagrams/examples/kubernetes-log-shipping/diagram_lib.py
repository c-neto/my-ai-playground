"""Drawing helpers and the WebP pipeline shared by the diagram scripts.

Helpers return SVG strings. render() writes every frame as SVG, converts it
with rsvg-convert, and joins the PNGs with img2webp. split() builds one WebP
per step and the steps.json that the blog player reads.
"""
import math, os, subprocess
W, H = 1200, 620
BLUE, TEAL, PURPLE, GREEN, ORANGE, RED = '#2563eb', '#0d9488', '#9333ea', '#16a34a', '#ea580c', '#dc2626'
INK, GRAY, LINE, PANEL, MUTE = '#111827', '#64748b', '#cbd5e1', '#f8f8fb', '#94a3b8'
SANS = "Inter, Helvetica Neue, Helvetica, Arial, sans-serif"; MONO = "Menlo, Monaco, monospace"
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def T(x, y, t, size=14, w=400, fill=INK, anchor='start', font=SANS, ls=None, deco=None):
    l = f' letter-spacing="{ls}"' if ls else ''
    d = f' text-decoration="{deco}"' if deco else ''
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}"{l}{d}>{esc(t)}</text>'
def R(x, y, w, h, fill='#fff', stroke=LINE, sw=1.5, rx=8, dash=None, op=1):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"{d}/>'
def badge(x, y, on, label='eBPF'):
    return R(x, y, 46, 22, PURPLE if on else '#f3e8ff', '#c084fc', 1, 11) + T(x + 23, y + 15, label, 12, 700, '#fff' if on else PURPLE, 'middle')
def box(x, y, w, h, title, lines=(), on=False, color=BLUE, mono=True, sub=None, tint=None, op=1, dash=None):
    fills = {BLUE: '#e8f5ff', PURPLE: '#f3e8ff', GREEN: '#ecfdf5', ORANGE: '#fff7ed', TEAL: '#e6f6f3'}
    s = R(x, y, w, h, (tint or fills.get(color, '#fff')) if on else '#fff', color if on else MUTE, 2 if on else 1.5, 8, dash, op)
    ty = y + h / 2 + 5 if not lines else y + 24
    s += f'<g opacity="{op}">' + T(x + 12, ty, title, 14, 700, INK, 'start', MONO if mono else SANS)
    if sub: s += T(x + w - 12, ty, sub, 11, 400, GRAY, 'end')
    for i, ln in enumerate(lines):
        if isinstance(ln, tuple): txt, col, wt = ln
        else: txt, col, wt = ln, INK, 400
        s += T(x + 12, y + 44 + i * 19, txt, 13, wt, col)
    return s + '</g>'
def arrowhead(x, y, d, col):
    p = {'down': f'{x-4},{y-7} {x+4},{y-7} {x},{y}', 'up': f'{x-4},{y+7} {x+4},{y+7} {x},{y}',
         'right': f'{x-7},{y-4} {x-7},{y+4} {x},{y}', 'left': f'{x+7},{y-4} {x+7},{y+4} {x},{y}'}[d]
    return f'<polygon points="{p}" fill="{col}"/>'
def pl(pts, col, w=5, op=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" opacity="{op}"{d}/>'
def link(pts, col=MUTE, w=1.5, dash='5 4', head=True):
    s = pl(pts, col, w, 1, dash)
    if head:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        d = 'down' if y2 > y1 else 'up' if y2 < y1 else 'right' if x2 > x1 else 'left'
        s += arrowhead(x2, y2, d, col)
    return s
def node(x, y): return f'<circle cx="{x}" cy="{y}" r="4.5" fill="#fff" stroke="{MUTE}" stroke-width="1.5"/>'
def packet(x, y, col=BLUE):
    return f'<rect x="{x-13}" y="{y-8}" width="26" height="16" rx="3" fill="{col}" stroke="#fff" stroke-width="2"/><line x1="{x-8}" y1="{y}" x2="{x+8}" y2="{y}" stroke="#fff" stroke-width="2"/>'
def event(x, y, col=PURPLE):
    return f'<circle cx="{x}" cy="{y}" r="8" fill="{col}" stroke="#fff" stroke-width="2.5"/>'
def header(kicker, cap, dot, ndots, legend=None):
    s = T(20, 30, kicker, 13, 700, PURPLE, ls='0.6') + T(20, 64, cap, 20, 500, INK)
    for i in range(ndots):
        x = 1180 - (ndots - 1 - i) * 19; on = i <= dot
        s += f'<circle cx="{x}" cy="24" r="5.5" fill="{PURPLE if on else "#fff"}" stroke="{PURPLE if on else LINE}" stroke-width="1.5"/>'
    if legend:
        x = 1180
        for label, col in reversed(legend):
            tw = len(label) * 7.2
            x -= tw; s += T(x, 61, label, 13, 400, GRAY); x -= 28
            s += pl([(x, 56), (x + 22, 56)], col, 4); x -= 18
    return s
def panel(x, y, w, h, title=None, right=None, kicker=None):
    s = R(x, y, w, h, PANEL, '#d6dae1', 1.5, 12)
    if title: s += T(x + 16, y + 26, title, 16, 700)
    if kicker: s += T(x + 16, y + 24, kicker, 11.5, 700, GRAY, ls='0.4')
    if right: s += T(x + w - 16, y + 26, right, 12, 400, GRAY, 'end')
    return s
def field(x, y, w, label, val, changed=False, dim=False, h=54):
    s = R(x, y, w, h, '#fef3c7' if changed else '#fff', ORANGE if changed else '#e2e8f0', 2 if changed else 1, 6)
    s += T(x + 10, y + h / 2 - 9, label, 11, 400, GRAY) + T(x + 10, y + h / 2 + 14, val, 14.5 if len(val) < 20 else 12.5, 700, MUTE if dim else INK, deco='line-through' if dim == 'strike' else None)
    return s
def svg(body, h=H): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">' + body + '</svg>'
def plen(pts): return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
def partial(pts, t):
    L = plen(pts) * t; out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if L <= d:
            f = L / d if d else 0; out.append((a[0] + (b[0]-a[0])*f, a[1] + (b[1]-a[1])*f)); return out
        L -= d; out.append(b)
    return out
def steps(pts, speed=26): return max(6, int(plen(pts) / speed))
def render(frames, outdir, out):
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir): os.remove(os.path.join(outdir, f))
    args = ['img2webp', '-loop', '0', '-lossy', '-q', '75', '-m', '6', '-min_size']
    for i, (s, ms) in enumerate(frames):
        sp = os.path.join(outdir, f'f{i:03d}.svg'); pp = sp[:-4] + '.png'
        open(sp, 'w').write(s); subprocess.run(['rsvg-convert', '-o', pp, sp], check=True)
        args += ['-d', str(ms), pp]
    subprocess.run(args + ['-o', out], check=True, capture_output=True)
    print(out, len(frames), 'frames', sum(m for _, m in frames) / 1000, 's', os.path.getsize(out) // 1024, 'KB')

DOTS = []
def split(frames, dots, frdir, outdir):
    import json
    assert len(frames) == len(dots), (len(frames), len(dots))
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir): os.remove(os.path.join(outdir, f))
    steps_out = []
    for k in sorted(set(dots)):
        idx = [i for i, d in enumerate(dots) if d == k]
        args = ['img2webp', '-loop', '1', '-lossy', '-q', '75', '-m', '6', '-min_size']
        for i in idx: args += ['-d', str(frames[i][1]), os.path.join(frdir, f'f{i:03d}.png')]
        fn = f'step-{k + 1}.webp'; subprocess.run(args + ['-o', os.path.join(outdir, fn)], check=True, capture_output=True)
        steps_out.append({'src': fn, 'ms': sum(frames[i][1] for i in idx)})
        print(' ', outdir.split('/')[-1], fn, len(idx), 'frames', os.path.getsize(os.path.join(outdir, fn)) // 1024, 'KB')
    json.dump({'steps': steps_out}, open(os.path.join(outdir, 'steps.json'), 'w'))

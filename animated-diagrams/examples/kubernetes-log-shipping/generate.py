"""Animated diagram: how Kubernetes pod logs reach an external system.

Source: the "Shipping Kubernetes Logs to an External System" section of
https://carlosneto.dev/blog/2025/2025-06-22-kubernetes-logs-simplified/

Run:  python3 generate.py
Out:  steps/step-N.webp + steps/steps.json   (one WebP per step, plays once)
      preview.webp                           (whole story in one looping file)
"""
import os
from diagram_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(HERE, 'build', 'frames')
STEPS_DIR = os.path.join(HERE, 'steps')
PREVIEW = os.path.join(HERE, 'preview.webp')
KICKER, NDOTS = 'SHIPPING POD LOGS TO AN EXTERNAL SYSTEM', 5

frames, dots = [], []          # frames: [(svg, ms)], dots: step index of each frame


# --- the story engine -------------------------------------------------------

def emit(scene, st, ms):
    """One still frame, held for ms milliseconds."""
    frames.append((scene(st), ms)); dots.append(st['dot'])


def move(scene, st, pts, col=BLUE, speed=26, ms=60):
    """A token travelling along a polyline, one frame per ~26 px."""
    n = max(5, int(plen(pts) / speed))
    for i in range(1, n + 1):
        part = partial(pts, i / n)
        emit(scene, dict(st, trail=part, trail_col=col, tok=(part[-1][0], part[-1][1], col)), ms)


# --- the scene: a pure function from a state dict to an SVG -----------------

def scene(st):
    on = st.get('on', set())
    s = header(KICKER, st['cap'], st['dot'], NDOTS)

    # Node 1: the app, the runtime, the log files, the kubelet, and the shipper
    s += panel(20, 88, 840, 300, 'Node 1')
    s += box(40, 130, 160, 70, 'nginx pod', [('stdout, stderr', GRAY, 400)], 'app' in on, BLUE)
    s += box(230, 130, 160, 70, 'runtime', [('containerd or CRI-O', GRAY, 400)], 'rt' in on, BLUE)
    s += box(230, 255, 160, 56, 'kubelet', on='kubelet' in on, color=TEAL)
    vl = 'varlog' in on
    s += R(420, 110, 250, 262, '#ecfeff' if vl else '#fff', TEAL if vl else '#d6dae1', 2 if vl else 1.5, 12)
    s += T(436, 136, '/var/log', 15, 700, INK, font=MONO)
    s += box(432, 150, 226, 66, 'pods/', [('nginx-container/0.log', GRAY, 400)], 'pods' in on, ORANGE)
    s += box(432, 250, 226, 66, 'containers/', [('nginx-....log (symlink)', GRAY, 400)], 'containers' in on, ORANGE)
    s += T(552, 237, 'symlink', 11, 400, GRAY, 'start')
    s += box(700, 150, 140, 110, 'fluent-bit', [('DaemonSet pod', GRAY, 400), ('mounts /var/log', GRAY, 400), st.get('fb', ('', GRAY, 400))], 'fb' in on, TEAL)

    # Node 2: the DaemonSet puts the same pod on every node
    s += R(20, 410, 840, 170, PANEL, '#d6dae1', 1.5, 12, op=0.6) + T(36, 436, 'Node 2', 16, 700, GRAY)
    s += box(40, 460, 160, 70, 'nginx pod', [('stdout, stderr', GRAY, 400)], False, BLUE, op=0.5)
    s += box(700, 460, 140, 56, 'fluent-bit', on='fb2' in on, color=TEAL, op=1 if 'fb2' in on else 0.5)

    # outside the nodes
    s += box(900, 150, 280, 80, 'Kubernetes API', [('pod labels and annotations', GRAY, 400), ('read with a ClusterRole', GRAY, 400)], 'api' in on, TEAL)
    s += box(900, 300, 280, 70, 'external system', [(st.get('ext', 'such as OpenSearch'), GRAY, 400)], 'ext' in on, BLUE, mono=False)

    # fixed arrows
    for pts in [[(200, 165), (228, 165)], [(390, 165), (410, 165), (410, 183), (430, 183)], [(390, 283), (430, 283)],
                [(545, 250), (545, 218)], [(670, 205), (698, 205)], [(840, 185), (898, 185)], [(840, 235), (870, 235), (870, 335), (898, 335)]]:
        s += link(pts, LINE)
    if st.get('trail'): s += pl(st['trail'], st['trail_col'], 5, 0.9)
    if st.get('tok'): x, y, c = st['tok']; s += packet(x, y, c)
    return svg(s, 600)


# --- the story: one block per step, one step per progress dot ---------------

def story():
    # 1. The runtime saves each log line in a file
    st = dict(cap='The app writes to stdout, and the runtime saves each line in a file under /var/log/pods.', dot=0)
    emit(scene, dict(st, on={'app'}), 900)
    move(scene, dict(st, on={'app'}), [(120, 165), (120, 150), (230, 150)])
    emit(scene, dict(st, on={'rt'}, tok=(310, 165, BLUE)), 500)
    move(scene, dict(st, on={'rt'}), [(310, 165), (410, 165), (410, 183), (630, 183)])
    emit(scene, dict(st, on={'pods'}, tok=(630, 183, BLUE)), 2600)

    # 2. The kubelet links each file into /var/log/containers
    st = dict(cap='The kubelet adds a symbolic link for each log file in /var/log/containers.', dot=1)
    emit(scene, dict(st, on={'kubelet'}), 900)
    move(scene, dict(st, on={'kubelet'}), [(310, 283), (432, 283)], TEAL)
    emit(scene, dict(st, on={'containers', 'pods'}), 2800)

    # 3. A DaemonSet runs the shipper on every node and mounts /var/log
    st = dict(cap='A DaemonSet runs one Fluent Bit pod on every node, and a hostPath volume mounts /var/log into it.', dot=2)
    emit(scene, dict(st, on={'fb'}), 1300)
    move(scene, dict(st, on={'varlog', 'fb'}), [(670, 205), (698, 205)], TEAL, speed=14)
    emit(scene, dict(st, on={'varlog', 'fb'}), 1500)
    emit(scene, dict(st, on={'varlog', 'fb', 'fb2'}), 3000)

    # 4. The shipper reads the links and adds pod metadata
    st = dict(cap='Fluent Bit reads /var/log/containers/*.log and adds pod labels it gets from the Kubernetes API.', dot=3, on={'varlog'})
    emit(scene, dict(st, on={'varlog', 'containers'}), 900)
    move(scene, dict(st, on={'varlog', 'containers'}), [(600, 283), (684, 283), (684, 205), (700, 205)], BLUE, speed=30)
    emit(scene, dict(st, on={'fb', 'varlog'}, tok=(700, 205, BLUE)), 700)
    move(scene, dict(st, on={'fb', 'varlog'}), [(840, 185), (898, 185)], TEAL, speed=20)
    emit(scene, dict(st, on={'fb', 'api', 'varlog', 'containers'}), 900)
    emit(scene, dict(st, on={'fb', 'api', 'varlog', 'containers'}, fb=('adds pod labels', TEAL, 700)), 2800)

    # 5. The shipper sends the logs out
    st = dict(cap='It ships the logs to an external system such as OpenSearch.', dot=4, fb=('adds pod labels', TEAL, 700))
    emit(scene, dict(st, on={'fb'}), 900)
    move(scene, dict(st, on={'fb'}), [(840, 235), (870, 235), (870, 335), (898, 335)], BLUE, speed=24)
    emit(scene, dict(st, on={'ext'}, ext='receives the logs'), 3400)


if __name__ == '__main__':
    story()
    render(frames, FRAMES_DIR, PREVIEW)
    split(frames, dots, FRAMES_DIR, STEPS_DIR)

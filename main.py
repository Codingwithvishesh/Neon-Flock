"""
Neon Flock - a flock of 600 birds that follows only 3 rules
Stay close to the others, fly the same way, don't crash. Out of that, a living shape appears.
Saves ONE vertical video (neon_flock.mp4) in this same folder.
Run:  python main.py
Needs: pip install numpy matplotlib pillow imageio imageio-ffmpeg
"""
import colorsys
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import imageio.v2 as imageio

import recorder                         # only used for the footer text

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                       # IDLE / Jupyter have no __file__
    HERE = os.getcwd()

# ---------- settings ----------
FPS, SECONDS = 30, 15
FRAMES = FPS * SECONDS
BIRDS = 600
TRAIL = 11                              # how long the glowing tail of every bird is
SUBSTEPS = 2                            # simulation steps per video frame
VIEW = 12                               # the picture is 2*VIEW wide
BG = "#050312"
rng = np.random.default_rng(3)

# the 3 rules
RADIUS = 3.0                            # a bird looks at neighbours closer than this
W_COHESION, W_ALIGN, W_SEPARATE = 0.022, 0.20, 0.12
MIN_SPEED, MAX_SPEED = 0.23, 0.28
W_LEADER = 0.0042                       # a slow invisible point that the flock likes to follow

pos = rng.normal(0, 3.0, (BIRDS, 2)) + np.array([0, -4.0])
angle = rng.uniform(0, 2 * np.pi, BIRDS)
vel = np.c_[np.cos(angle), np.sin(angle)] * 0.22


def leader(t):
    return np.array([5.0 * np.sin(0.55 * t + 0.4), 11.5 * np.sin(0.42 * t + 3.6)])


def step(t):
    global pos, vel
    d = pos[:, None, :] - pos[None, :, :]                   # vectors between all birds
    dist2 = (d ** 2).sum(-1)
    near = (dist2 < RADIUS ** 2) & (dist2 > 0)
    count = near.sum(1, keepdims=True).clip(min=1)
    centre = (near[:, :, None] * pos[None, :, :]).sum(1) / count
    heading = (near[:, :, None] * vel[None, :, :]).sum(1) / count
    close = dist2 < (RADIUS * 0.34) ** 2
    push = (close[:, :, None] * d).sum(1)
    has = near.any(1, keepdims=True)
    acc = (W_COHESION * (centre - pos) * has + W_ALIGN * (heading - vel) * has + W_SEPARATE * push
           + W_LEADER * (leader(t) - pos)
           - 0.012 * np.clip(np.abs(pos) - np.array([7.5, 15.0]), 0, None) * np.sign(pos))
    vel = vel + acc + rng.normal(0, 0.004, vel.shape)
    speed = np.linalg.norm(vel, axis=1, keepdims=True)
    vel = vel / speed * np.clip(speed, MIN_SPEED, MAX_SPEED)
    pos = pos + vel


# ---------- figure: 6.75 x 12 inch at 160 dpi = 1080 x 1920 ----------
fig = plt.figure(figsize=(6.75, 12), dpi=160, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_facecolor(BG)
ax.set_xlim(-VIEW, VIEW)
ax.set_ylim(-VIEW * 16 / 9, VIEW * 16 / 9)
ax.axis("off")

tails = LineCollection([], linewidths=1.5)
ax.add_collection(tails)
glow = ax.scatter([], [], s=34, alpha=0.16, linewidths=0)
heads = ax.scatter([], [], s=7, linewidths=0)
ax.text(0, 20, "N E O N   F L O C K", color="white", ha="center", va="center",
        fontsize=15, family="monospace", weight="bold")
ax.text(0, 18.3, f"{BIRDS} birds  ·  3 rules", color="#9aa0c8", ha="center", va="center",
        fontsize=12, family="monospace")

history = []
HUES = np.array([colorsys.hsv_to_rgb(h, 0.7, 1.0) for h in np.linspace(0, 1, 256)])


def frame(f):
    t = f / FPS
    for k in range(SUBSTEPS):
        step(t + k / (FPS * SUBSTEPS))
    history.append(pos.copy())
    if len(history) > TRAIL:
        history.pop(0)
    hist = np.array(history)                                # (T, birds, 2)
    if len(hist) > 1:
        seg = np.stack([hist[:-1], hist[1:]], axis=2).reshape(-1, 2, 2)
        ang = (np.arctan2(vel[:, 1], vel[:, 0]) / (2 * np.pi)) % 1
        base = HUES[(ang * 255).astype(int)]
        age = np.linspace(0.05, 1, len(hist) - 1)
        rgba = np.zeros((len(hist) - 1, BIRDS, 4))
        rgba[:, :, :3] = base[None, :, :]
        rgba[:, :, 3] = (age ** 2.2)[:, None] * 0.85
        tails.set_segments(seg)
        tails.set_color(rgba.reshape(-1, 4))
    col = HUES[(((np.arctan2(vel[:, 1], vel[:, 0]) / (2 * np.pi)) % 1) * 255).astype(int)]
    glow.set_offsets(pos)
    glow.set_color(col)
    heads.set_offsets(pos)
    heads.set_color(np.clip(col * 0.4 + 0.6, 0, 1))


# let the birds find each other before the camera starts
for k in range(120):
    step(-4 + k * 0.03)

# ---------- render every frame straight into one mp4 ----------
out = os.path.join(HERE, "neon_flock.mp4")
writer = imageio.get_writer(out, fps=FPS, codec="libx264", quality=None, macro_block_size=1,
                            pixelformat="yuv420p",
                            ffmpeg_params=["-crf", "24", "-maxrate", "10M", "-bufsize", "20M", "-preset", "medium", "-movflags", "+faststart"])
try:
    for f in range(FRAMES):
        frame(f)
        fig.canvas.draw()
        rgb = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
        writer.append_data(recorder.footer_array(rgb))
        if f % 30 == 0 or f == FRAMES - 1:
            print(f"Rendering frame {f + 1}/{FRAMES}", flush=True)
finally:
    writer.close()
print("Done ->", out)

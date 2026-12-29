# pip install numpy pillow   (also needs ffmpeg installed)
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SECONDS = 720, 1280, 24, 12
rng = np.random.default_rng(7)
pts, cols = [], []

def add(p, c):
    pts.append(p.reshape(-1, 3))
    cols.append(np.broadcast_to(c, p.shape).reshape(-1, 3))

def frame(axis):
    """Three directions so a flower can face along `axis`."""
    a = axis / np.linalg.norm(axis)
    r = np.cross(a, [0, 0, 1.0]); r /= np.linalg.norm(r)
    return np.array([r, np.cross(a, r), a])

def flower(center, axis, n, length, width, curl, inner, outer, pointed, layers=1):
    f = frame(axis)
    for layer in range(layers):
        size = 1 - 0.22 * layer
        for k in range(n):
            u, v = np.meshgrid(np.linspace(0.04, 1, 150 if pointed else 70), np.linspace(-1, 1, 120 if pointed else 55))
            shape = np.sin(np.pi * u ** 0.8) if pointed else np.sqrt(u) * np.sqrt(1.05 - u ** 4)
            ang = 2 * np.pi * k / n + layer * 2.4
            rad = u * length * size
            side = v * shape * width * size
            x = rad * np.cos(ang) - side * np.sin(ang)
            y = rad * np.sin(ang) + side * np.cos(ang)
            z = length * (curl * u ** 2 + 0.12 * v ** 2 * shape + 0.18 * layer)
            if pointed:                                      # bend tips back, ruffle edges
                z = length * (0.75 * u - 0.6 * u ** 3 + 0.2 * v ** 2 * shape
                              + 0.035 * np.sin(22 * u) * np.abs(v) ** 3)
            t = np.clip(u + 0.25 * np.abs(v), 0, 1)[..., None]
            c = np.array(inner) * (1 - t) + np.array(outer) * t
            c = c * (0.75 + 0.25 * u[..., None])            # shading
            if pointed:                                      # lily freckles
                dots = (rng.random(u.shape) > 0.94) & (u < 0.6)
                c[dots] = (110, 10, 50)
                c[np.abs(v) < 0.07] = (235, 215, 170)
                c[np.abs(v) > 0.86] = (255, 232, 240)
            add(center + np.stack([x, y, z], -1) @ f, c)
    if pointed:                                              # stamens
        for k in range(6):
            t = np.linspace(0, 1, 120)
            a = k * np.pi / 3
            p = np.stack([.3 * t * np.cos(a), .3 * t * np.sin(a), .65 * t], -1) * length
            add(center + p @ f, np.array((190, 215, 140.0)))
            add(center + p[-1] @ f + rng.normal(0, .018, (150, 3)), np.array((200, 90, 30.0)))

# flower heads spread over a dome (y is up)
N = 17
for i in range(N):
    r = np.sqrt((i + .3) / N); a = i * 2.39996
    d = np.array([r * np.cos(a), 0, r * np.sin(a)])
    c = d * 1.25 + [0, 0.75 - 0.6 * r * r, 0]
    axis = d * 0.9 + [0, 1, 0]
    if i % 3 == 0:
        flower(c + [0, .12, 0], axis, 6, .78, .22, .25, (175, 15, 85), (245, 150, 185), True)
    else:
        pale = i % 2
        flower(c, axis, 5, .36, .24, .75,
               (150, 110, 80) if pale else (100, 15, 40),
               (245, 225, 195) if pale else (215, 85, 120), False, layers=4)

# wrapping paper: a pleated cone, then a ribbon
u, a = np.meshgrid(np.linspace(0, 1, 260), np.linspace(0, 2 * np.pi, 700))
rad = 0.16 + 1.45 * u + 0.05 * u * np.sin(a * 16)
paper = np.stack([rad * np.cos(a), -1.75 + 2.2 * u + 0.12 * u * np.sin(a * 5), rad * np.sin(a)], -1)
add(paper, (np.array((205, 120, 140.0)) * (0.8 + 0.2 * np.sin(a * 16))[..., None]))
t, s = np.meshgrid(np.linspace(0, 2 * np.pi, 500), np.linspace(-.04, .04, 14))
add(np.stack([.27 * np.cos(t), -1.6 + s, .27 * np.sin(t)], -1), np.array((245, 235, 225.0)))

P = np.concatenate(pts); C = np.concatenate(cols).astype(np.uint8)
start = P + rng.normal(0, 0.7, P.shape)     # scattered dust
delay = np.clip((P[:, 1] + 1.8) / 3.2, 0, 1) * 0.55          # build bottom to top


# butterflies: dotted wings that flap
u, v = np.meshgrid(np.linspace(0, 1, 70), np.linspace(-1, 1, 70))
wing = []
for side in (-1, 1):
    x = side * u * (0.20 + 0.10 * (v > 0)) * np.sqrt(np.clip(1 - v ** 2 * 0.8, 0, 1))
    y = v * 0.20 * (0.35 + 0.65 * np.sqrt(u))
    edge = ((u > 0.82) | (np.abs(v) > 0.85))[..., None]
    c = np.where(edge, (10, 20, 60), np.stack([30 + 60 * u, 120 + 100 * u, 255 * np.ones_like(u)], -1))
    wing.append((x.ravel(), y.ravel(), c.reshape(-1, 3).astype(np.uint8)))

def butterfly(sec, phase):
    a = sec * 0.9 + phase
    center = np.array([1.5 * np.cos(a), 1.25 + 0.3 * np.sin(2.3 * a), 1.5 * np.sin(a)])
    flap = 1.1 * np.abs(np.sin(sec * 9 + phase))
    p = [center + np.stack([x * np.cos(flap), np.abs(x) * np.sin(flap), -y], -1) for x, y, _ in wing]
    return np.concatenate(p), np.concatenate([c for *_, c in wing])

# the typing code shown at the bottom is this script itself
code = open(__file__).read()
font = ImageFont.load_default(size=17)

def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)

start, P32 = start.astype(np.float32), P.astype(np.float32)
delay = delay.astype(np.float32)[:, None]

# the lily we zoom into
head_r = np.sqrt(3.3 / N); head_a = 3 * 2.39996
lily = np.array([head_r * np.cos(head_a) * 1.25, 0.87 - 0.6 * head_r ** 2, head_r * np.sin(head_a) * 1.25])

def rotate(q, spin, tilt):
    cs, sn = np.cos(spin), np.sin(spin)
    x = q[:, 0] * cs - q[:, 2] * sn
    z = q[:, 0] * sn + q[:, 2] * cs
    y = q[:, 1] * np.cos(tilt) - z * np.sin(tilt)
    z = q[:, 1] * np.sin(tilt) + z * np.cos(tilt)
    return x, y, z

video = subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
     "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "24",
     "-pix_fmt", "yuv420p", "bouquet_v2.mp4"], stdin=subprocess.PIPE)

front = np.pi / 2 - np.arctan2(lily[2], lily[0])      # spin that brings the lily forward
for n in range(FPS * SECONDS):
    sec = n / FPS
    k = ease((sec / 4.0 - delay) / 0.45).astype(np.float32)
    q = start * (1 - k) + P32 * k
    zoom = ease((sec - 4.5) / 1.5) * (1 - ease((sec - 8.5) / 1.5))
    spin = front + 0.45 * (sec - 7) * (1 - 0.8 * zoom)
    tilt = 0.45 + 0.35 * zoom
    b1, c1 = butterfly(sec, 0.6); b2, c2 = butterfly(sec, 3.6)
    x, y, z = rotate(np.concatenate([q, b1, b2]).astype(np.float32), spin, tilt)
    col = np.concatenate([C, c1, c2])
    tx, ty, tz = (t[0] for t in rotate(lily[None], spin, tilt))
    scale = 1050 / (6 - z) * (1 + 1.0 * zoom)
    focus = 1050 / (6 - tz) * (1 + 1.0 * zoom)
    px = (W / 2 + x * scale - zoom * tx * focus).astype(int)
    py = (H * 0.36 - y * scale + zoom * ty * focus).astype(int)
    size = 2 + int(round(2 * zoom))                  # bigger dots up close
    shown = np.concatenate([k[:, 0] > 0.02, np.ones(len(c1) + len(c2), bool)])
    idx = np.flatnonzero(shown & (z < 5) & (px >= 0) & (px < W - size) & (py >= 0) & (py < H - size))
    idx = idx[np.argsort(z[idx])]
    img = np.zeros((H, W, 3), np.uint8)
    for dx in range(size):
        for dy in range(size):
            img[py[idx] + dy, px[idx] + dx] = col[idx]
    img[int(H * 0.68):] = 0                          # keep room for the code
    pic = Image.fromarray(img)
    draw = ImageDraw.Draw(pic)
    lines = code[:int(sec * 420)].split("\n")
    first = max(0, len(lines) - 17)
    for i, line in enumerate(lines[first:]):
        y0 = int(H * 0.695) + i * 22
        draw.text((24, y0), str(first + i + 1), font=font, fill=(90, 90, 100))
        draw.text((68, y0), line, font=font, fill=(200, 200, 210))
    video.stdin.write(pic.tobytes())
    if n == int(FPS * 7): pic.save("close.png")
    if n == int(FPS * 11): pic.save("full.png")
video.stdin.close(); video.wait()

# pip install numpy pillow   (also needs ffmpeg installed)
import subprocess
import numpy as np
from PIL import Image

W, H, FPS, SECONDS = 720, 1280, 30, 8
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
            u, v = np.meshgrid(np.linspace(0.04, 1, 90), np.linspace(-1, 1, 60))
            shape = np.sin(np.pi * u ** 0.8) if pointed else np.sqrt(u) * np.sqrt(1.05 - u ** 4)
            ang = 2 * np.pi * k / n + layer * 2.4
            rad = u * length * size
            side = v * shape * width * size
            x = rad * np.cos(ang) - side * np.sin(ang)
            y = rad * np.sin(ang) + side * np.cos(ang)
            z = length * (curl * u ** 2 + 0.12 * v ** 2 * shape + 0.18 * layer)
            t = np.clip(u + 0.25 * np.abs(v), 0, 1)[..., None]
            c = np.array(inner) * (1 - t) + np.array(outer) * t
            c = c * (0.75 + 0.25 * u[..., None])            # shading
            if pointed:                                      # lily freckles
                dots = (rng.random(u.shape) > 0.94) & (u < 0.6)
                c[dots] = (110, 10, 50)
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
        flower(c + [0, .12, 0], axis, 6, .62, .17, .25, (150, 15, 80), (255, 215, 230), True)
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
start = P + rng.normal(0, 2.5, P.shape)                      # scattered dust
delay = np.clip((P[:, 1] + 1.8) / 3.2, 0, 1) * 0.55          # build bottom to top

video = subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
     "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "bouquet.mp4"],
    stdin=subprocess.PIPE)

total = FPS * SECONDS
for n in range(total):
    time = n / (total - 1)
    k = np.clip((time / 0.55 - delay) / 0.45, 0, 1)[:, None]
    k = k * k * (3 - 2 * k)                                  # smooth easing
    q = start * (1 - k) + P * k
    spin, tilt = time * 2.5, 0.42
    cs, sn = np.cos(spin), np.sin(spin)
    x = q[:, 0] * cs - q[:, 2] * sn
    z = q[:, 0] * sn + q[:, 2] * cs
    y = q[:, 1] * np.cos(tilt) - z * np.sin(tilt)
    z = q[:, 1] * np.sin(tilt) + z * np.cos(tilt)
    scale = 1050 / (6 - z)                                   # perspective
    px = (W / 2 + x * scale).astype(int)
    py = (H / 2 - y * scale).astype(int)
    ok = (px >= 0) & (px < W - 1) & (py >= 0) & (py < H - 1)
    idx = np.flatnonzero(ok)
    idx = idx[np.argsort(z[idx])]                            # far first, near on top
    img = np.zeros((H, W, 3), np.uint8)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        img[py[idx] + dy, px[idx] + dx] = C[idx]
    video.stdin.write(img.tobytes())
video.stdin.close(); video.wait()
Image.fromarray(img).save("bouquet.png")

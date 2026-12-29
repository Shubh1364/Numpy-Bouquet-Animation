# NumPy Bouquet

A 3D flower bouquet drawn with **nothing but NumPy**. No 3D engine, no meshes, no shaders: every petal is a mathematical surface sampled into about 1.7 million coloured points, rotated, projected and painted into an image, frame by frame. A few lines of ffmpeg turn the frames into a video.

<p align="center">
  <img src="assets/preview.gif" alt="Bouquet assembling from dust, spinning, and zooming into a lily while the source code types out below" width="270">
</p>

<p align="center">
  <a href="assets/bouquet.mp4">Watch the full-quality video</a>
</p>

The code you see typing at the bottom of the video is the script that made it.

## What happens in the video

1. **0 to 4 s:** thousands of scattered dust points fly into place and build the bouquet from the bottom up.
2. **4.5 to 8.5 s:** the camera glides into a lily and back out.
3. **Throughout:** two butterflies flap around the flowers while the source code types out in the panel below.

| Zoomed in on a lily | The full bouquet |
|---|---|
| <img src="assets/close.png" width="300" alt="Close-up of a lily"> | <img src="assets/full.png" width="300" alt="Full bouquet with butterflies"> |

## How it works

| Step | Where | Idea |
|------|-------|------|
| 1. Model | `add_flower`, `add_wrapping` | A petal is a surface `(x, y, z) = f(u, v)`. Roses use cupped, layered petals; lilies use pointed petals that bend back, with ruffled edges, freckles, stamens and anthers. The wrapping paper is a pleated cone. |
| 2. Arrange | `head_placement` | Flower heads sit on a dome, spaced by the golden angle (like sunflower seeds) so they never line up. |
| 3. Animate | `render_frame` | Each point has a random start position and a delay based on its height. Smooth easing moves it to its final spot. |
| 4. Project | `rotate`, `render_frame` | Spin and tilt the cloud, then divide by depth for perspective. |
| 5. Paint | `render_frame` | Sort points far to near (painter's algorithm) and write them into a pixel array as 2x2 to 4x4 dots. |
| 6. Encode | `main` | Raw frames are piped straight into ffmpeg. |

Every frame is a pure function of its frame number, so you can render any frame without rendering the ones before it.

## Quick start

**Requirements:** Python 3.9+, [ffmpeg](https://ffmpeg.org/download.html) on your `PATH`, and the packages below.

```bash
git clone https://github.com/<your-username>/numpy-bouquet.git
cd numpy-bouquet
pip install -r requirements.txt

python bouquet.py
```

This writes `bouquet.mp4` (720 x 1280, 24 fps, 12 seconds). Expect a few minutes on a normal laptop and under 1 GB of RAM.

### Options

| Option | Default | Meaning |
|--------|---------|---------|
| `-o`, `--output` | `bouquet.mp4` | Output video path |
| `--stills DIR` | off | Also save `close.png` (7 s) and `full.png` (11 s) into `DIR` |
| `--no-code` | off | Leave the bottom panel empty |
| `--seed N` | `7` | Random seed for lily freckles and dust. Try other values for a different look |
| `--crf N` | `24` | x264 quality; lower is better and bigger (the default gives a file of about 25 MB) |

## Make it your own

Most of the look is controlled by a few constants and styles at the top of `bouquet.py`:

| What | Where | Try |
|------|-------|-----|
| Flower colours and petal shapes | `LILY`, `ROSE_RED`, `ROSE_CREAM` | Change the `inner` / `outer` RGB tuples, or `petals`, `length`, `width`, `curl` |
| Number of flowers | `FLOWER_COUNT` | Fewer is faster and sparser |
| Which flower the camera visits | `FEATURED_LILY` | Any index that is a multiple of 3 is a lily |
| Build speed | `BUILD_SECONDS` | Slower or faster assembly |
| Camera | `FOCAL_LENGTH`, `CAMERA_DISTANCE` | Wider or tighter view |
| Butterflies | `BUTTERFLY_PHASES` | Add a number to add a butterfly |
| Typing speed | `CODE_CHARS_PER_SECOND` | Faster or slower code |

## Project structure

```
numpy-bouquet/
├── bouquet.py            # the final version (butterflies, zoom, typing code)
├── legacy/
│   └── bouquet_v1.py     # the first version: dust assembles and spins
├── assets/               # video, GIF and stills shown in this README
├── requirements.txt
└── LICENSE
```

## The first version

<img src="assets/bouquet_v1.png" width="240" align="right" alt="Final frame of the first version">

`legacy/bouquet_v1.py` is the first draft: plain petals, a simple spin, no butterflies or zoom. It is kept to show how the idea grew.

```bash
cd legacy
python bouquet_v1.py -o bouquet_v1.mp4 --still bouquet_v1.png
```

<br clear="right">

## Troubleshooting

- **`ffmpeg was not found`**: install ffmpeg (`brew install ffmpeg`, `sudo apt install ffmpeg`, or `winget install ffmpeg`) and reopen your terminal.
- **Tiny, pixelated code text**: your Pillow is older than 10.1. Run `pip install -U pillow`.
- **Slow render**: lower `FLOWER_COUNT`, or reduce the petal grid sizes (`nu`, `nv`) in `add_flower`.

## License

[MIT](LICENSE)

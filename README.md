# City-Animation

**Status:** Completed — delivered as a computer-graphics course project in December 2026.

A short animated scene written in Python with NumPy and Matplotlib. Every shape on screen is drawn pixel by pixel by the routines in `algorithms.py`; Matplotlib is only used to display the resulting pixel buffer, so no built-in plotting primitive ever touches the canvas.

The scene: a sun with eight rotating rays, a drifting cloud, a curved road with a dashed centre line, a car driving along that road with spinning wheels, and a few flowers on the grass.

## Algorithms and where they are used

| Algorithm | Function | Where it appears |
|---|---|---|
| DDA line | `dda_line` | flower stems, dashed centre line |
| Bresenham line | `bresenham_line` | sun rays, wheel spokes, road edges |
| Midpoint circle | `midpoint_circle` | sun, wheels, flowers |
| Midpoint ellipse | `midpoint_ellipse` | cloud (three ellipses) |
| Hermite curve | `hermite_curve` | road shape and the car's path |
| Scanline fill | `scanline_fill` | road body, car body, car windows |

Each routine is implemented once and reused for the shapes it fits, which keeps the code short enough to explain line by line.

## How the motion works

- The road is a Hermite curve sampled into 240 points, and its cumulative arc length drives the car. Speed stays constant through the bend instead of racing where the curve is tight.
- The tangent at the car's position sets the angle it is drawn at, so the body leans with the road.
- Wheel rotation follows `s = rθ`: the angle is the distance travelled divided by the wheel radius.
- The sun rays rotate, the cloud drifts sideways, and the centre dashes crawl backwards to suggest forward speed.

## Preview

| | |
|---|---|
| ![Frame 1](preview_01.png) | ![Frame 2](preview_02.png) |
| ![Frame 3](preview_03.png) | ![Frame 4](preview_04.png) |

Full video: [`simple_animation.mp4`](simple_animation.mp4) — 6 seconds, 960×540, 24 fps.

## Running

```bash
pip install -r requirements.txt

python simple_animation.py                     # live preview
python simple_animation.py --gif out.gif       # save a GIF instead
python simple_animation.py --frames 0 40 80    # still frames into output/
```

The scene is drawn at 320×180 and scaled 3× to 960×540. At 24 fps for 6 seconds that is 144 frames. `--seconds`, `--fps` and `--scale` override these.

## Project layout

```
├── algorithms.py        # line, circle, ellipse, curve and fill routines
├── raster.py            # the pixel frame (a NumPy array) and shape filling
├── simple_animation.py  # scene composition and motion
├── requirements.txt
├── simple_animation.mp4 # rendered preview
├── preview_01.png … preview_04.png
└── README.md
```

## Notes

The sky and the grass are plain rectangle fills; everything else — sun, cloud, road, car, wheels, flowers — comes out of the algorithms above.

## Team

| Name | Seat number |
|---|---:|
| احمد عبدالظاهر حسن احمد حسن | 2024021 |
| احمد عبدالرحيم حسن رضوان | 2024020 |
| محمد صلاح عبدالعليم حسن | 2024233 |
| يوسف خالد فرحات محمد ادريس | 2024348 |

## What I would improve next

- Antialias the circle and ellipse edges, which still show the stair steps of the pixel grid
- Add a small test that draws one frame and compares it against expected pixels
- Export the frame sequence to a video file from the same code path that draws the preview

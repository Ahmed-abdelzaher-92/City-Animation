"""
simple_animation.py
===================
نسخة بسيطة من مشهد المدينة: كل خوارزمية من السكاشن داخلة مرة واحدة وبس،
عشان تقدر تشرح المشروع سطر سطر من غير تعقيد.

اللي في المشهد:
  شمس        -> دايرة Midpoint مليانة + 8 أشعة Bresenham بتدور
  سحابة      -> 3 إهليجات Midpoint مليانة
  طريق       -> منحنى Hermite (نقطتين + مماس عند كل نقطة)
  جسم الطريق -> تلوين Scanline بين حدّين مزاحين عن المنحنى
  عربية      -> جسم متلوّن بـ Scanline + عجل دواير Midpoint وأذرع Bresenham بتلف
  ورد        -> ساق DDA + وردة دايرة Midpoint

التشغيل:
    python simple_animation.py                    # عرض لايف بـ Matplotlib
    python simple_animation.py --gif out.gif      # حفظ GIF بدل العرض
    python simple_animation.py --frames 0 40 80   # لقطات PNG ثابتة
"""

import argparse
import os
from math import atan2, cos, pi, sin

import matplotlib
import matplotlib.image as mpimg

from algorithms import (bresenham_line, dda_line, hermite_curve,
                        midpoint_circle, midpoint_ellipse)
from raster import Frame

WIDTH, HEIGHT = 320, 180
GROUND_Y = 110

SKY = (135, 206, 250)
SKY_LOW = (186, 224, 244)
GRASS = (86, 160, 86)
GRASS_DARK = (64, 132, 68)
ROAD_COLOR = (70, 70, 80)
ROAD_EDGE = (226, 228, 232)
ROAD_DASH = (250, 240, 180)
SUN = (255, 214, 80)
SUN_RAY = (255, 186, 56)
CLOUD = (250, 252, 255)
CAR_BODY = (216, 60, 60)
CAR_WINDOW = (172, 220, 240)
CAR_WHEEL = (32, 32, 38)
CAR_HUB = (212, 212, 218)
FLOWER = (240, 130, 170)

# ---------------------------------------------------------------------------
# الطريق: منحنى Hermite واحد من أول الشاشة لآخرها.
# P0 و P1 نقطتي البداية والنهاية، و M0 و M1 المماس عند كل نقطة.
# ---------------------------------------------------------------------------
ROAD = hermite_curve((-24, 152), (344, 140), (150, -170), (150, -60), steps=240)
ROAD_HALF = 14

# طول المنحنى تراكميًا: منه بنعرف مكان العربية بسرعة ثابتة،
# وزاوية العجلة = المسافة المقطوعة ÷ نصف قطر العجلة.
_arc = [0.0]
for _i in range(1, len(ROAD)):
    _dx = ROAD[_i][0] - ROAD[_i - 1][0]
    _dy = ROAD[_i][1] - ROAD[_i - 1][1]
    _arc.append(_arc[-1] + (_dx * _dx + _dy * _dy) ** 0.5)
ROAD_LENGTH = _arc[-1]


def road_point(distance):
    """نقطة على الطريق بعد مسافة معينة (بالبيكسل) من بدايته + زاوية المماس."""
    d = distance % ROAD_LENGTH
    for i in range(1, len(_arc)):
        if _arc[i] >= d:
            seg = _arc[i] - _arc[i - 1]
            f = 0.0 if seg == 0 else (d - _arc[i - 1]) / seg
            (x0, y0), (x1, y1) = ROAD[i - 1], ROAD[i]
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            return x, y, atan2(y1 - y0, x1 - x0)
    x, y = ROAD[-1]
    return x, y, 0.0


def road_edges():
    """حدّين الطريق: بنزاح عن المنحنى في اتجاه العمودي على المماس."""
    upper, lower = [], []
    for i, (x, y) in enumerate(ROAD):
        j0, j1 = max(0, i - 1), min(len(ROAD) - 1, i + 1)
        tx, ty = ROAD[j1][0] - ROAD[j0][0], ROAD[j1][1] - ROAD[j0][1]
        length = (tx * tx + ty * ty) ** 0.5 or 1.0
        nx, ny = -ty / length, tx / length
        upper.append((x + nx * ROAD_HALF, y + ny * ROAD_HALF))
        lower.append((x - nx * ROAD_HALF, y - ny * ROAD_HALF))
    return upper, lower


UPPER, LOWER = road_edges()


def draw_sky(frame):
    frame.fill_rect(0, 0, WIDTH - 1, GROUND_Y - 1, SKY)
    frame.fill_rect(0, GROUND_Y - 16, WIDTH - 1, GROUND_Y - 1, SKY_LOW)


def draw_sun(frame, t):
    cx, cy, r = 268, 34, 14
    frame.plot(midpoint_circle(cx, cy, r, filled=True), SUN)
    frame.plot(midpoint_circle(cx, cy, r), SUN_RAY)
    for k in range(8):
        a = 2 * pi * t + k * pi / 4
        frame.plot(bresenham_line(cx + (r + 3) * cos(a), cy + (r + 3) * sin(a),
                                  cx + (r + 9) * cos(a), cy + (r + 9) * sin(a)),
                   SUN_RAY)


def draw_cloud(frame, t):
    cx, cy = 58 + 14 * t, 34
    frame.plot(midpoint_ellipse(cx, cy, 16, 7, filled=True), CLOUD)
    frame.plot(midpoint_ellipse(cx - 12, cy + 2, 9, 5, filled=True), CLOUD)
    frame.plot(midpoint_ellipse(cx + 13, cy + 2, 10, 6, filled=True), CLOUD)


def draw_ground(frame):
    frame.fill_rect(0, GROUND_Y, WIDTH - 1, HEIGHT - 1, GRASS)
    frame.fill_rect(0, GROUND_Y, WIDTH - 1, GROUND_Y + 3, GRASS_DARK)
    for fx, fy in ((18, 124), (98, 166), (232, 126), (302, 170)):
        frame.plot(dda_line(fx, fy, fx, fy + 5), GRASS_DARK)          # الساق
        frame.plot(midpoint_circle(fx, fy, 2, filled=True), FLOWER)   # الوردة


def draw_road(frame, t):
    # جسم الطريق: مضلع مقفول بين الحدّين، متلوّن بخوارزمية Scanline
    frame.fill_polygon(UPPER + list(reversed(LOWER)), ROAD_COLOR)
    # حرف الطريق: خطوط Bresenham على الحدّين
    for edge in (UPPER, LOWER):
        for i in range(len(edge) - 1):
            frame.plot(bresenham_line(*edge[i], *edge[i + 1]), ROAD_EDGE)
    # الخطوط المتقطعة في النص، بتتحرك مع حركة العربية
    dash, gap = 10, 12
    d = -(t * 40) % (dash + gap)
    while d < ROAD_LENGTH:
        x0, y0, _ = road_point(d)
        x1, y1, _ = road_point(d + dash)
        frame.plot(dda_line(x0, y0, x1, y1), ROAD_DASH)
        d += dash + gap


# شكل العربية في إحداثيات محلية: نقطة الأصل على خط نص الطريق، و y لفوق بالسالب
CAR_SHAPE = [(-18, -6), (18, -6), (18, -14), (9, -14),
             (5, -22), (-9, -22), (-13, -14), (-18, -14)]
CAR_WINDOWS = [[(-7, -20), (-2, -20), (-2, -15), (-7, -15)],
               [(2, -20), (7, -20), (7, -15), (2, -15)]]
WHEELS = [(-11, -5), (11, -5)]
WHEEL_R = 5


def rotate(points, angle, cx, cy):
    """لف نقاط حوالين (cx, cy) بزاوية الميل بتاعة الطريق."""
    c, s = cos(angle), sin(angle)
    return [(cx + px * c - py * s, cy + px * s + py * c) for px, py in points]


def draw_car(frame, t):
    dist = t * (ROAD_LENGTH + 80) - 40
    cx, cy, ang = road_point(dist)
    frame.fill_polygon(rotate(CAR_SHAPE, ang, cx, cy), CAR_BODY)
    for win in CAR_WINDOWS:
        frame.fill_polygon(rotate(win, ang, cx, cy), CAR_WINDOW)
    spin = dist / WHEEL_R  # زاوية العجلة = المسافة المقطوعة ÷ نصف القطر
    for wx, wy in WHEELS:
        px, py = rotate([(wx, wy)], ang, cx, cy)[0]
        frame.plot(midpoint_circle(px, py, WHEEL_R, filled=True), CAR_WHEEL)
        frame.plot(midpoint_circle(px, py, WHEEL_R), (14, 14, 18))
        frame.plot(midpoint_circle(px, py, 1, filled=True), CAR_HUB)
        for k in range(3):
            a = spin + ang + k * pi / 3
            frame.plot(bresenham_line(px, py,
                                      px + (WHEEL_R - 1) * cos(a),
                                      py + (WHEEL_R - 1) * sin(a)), CAR_HUB)


def render_frame(t, scale=3):
    """إطار كامل عند اللحظة t (من 0 لـ 1)."""
    frame = Frame(WIDTH, HEIGHT)
    draw_sky(frame)
    draw_sun(frame, t)
    draw_cloud(frame, t)
    draw_ground(frame)
    draw_road(frame, t)
    draw_car(frame, t)
    return frame.to_image(scale)


def main():
    parser = argparse.ArgumentParser(description="Simple city animation")
    parser.add_argument("--seconds", type=float, default=6)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--scale", type=int, default=3)
    parser.add_argument("--gif", type=str, default=None)
    parser.add_argument("--frames", type=int, nargs="*", default=None)
    args = parser.parse_args()
    total = int(args.seconds * args.fps)

    if args.frames is not None or args.gif:
        matplotlib.use("Agg")

    if args.frames is not None:
        os.makedirs("output", exist_ok=True)
        for i in args.frames:
            path = os.path.join("output", f"simple_{i:04d}.png")
            mpimg.imsave(path, render_frame(i / total, args.scale))
            print(path)
        return

    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.axis("off")
    ax.set_title("Simple animation - every algorithm once")
    img = ax.imshow(render_frame(0, args.scale), interpolation="nearest")

    def update(i):
        img.set_data(render_frame((i % total) / total, args.scale))
        return [img]

    anim = FuncAnimation(fig, update, frames=total,
                         interval=1000 / args.fps, blit=True)
    if args.gif:
        anim.save(args.gif, writer="pillow", fps=args.fps)
        print("Saved:", args.gif)
    else:
        plt.show()


if __name__ == "__main__":
    main()

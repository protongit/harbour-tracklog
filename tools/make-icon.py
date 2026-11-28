#!/usr/bin/env python3
"""Generate the TrackLog launcher icon.

Sailfish OS style: full-bleed rounded square with a vertical gradient and a
soft, simple glyph (route + location pin). Requires Pillow.

Usage: python3 tools/make-icon.py
"""
import os

from PIL import Image, ImageDraw

S = 1024          # logical size
SS = 4            # supersampling factor
F = S * SS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sc(value):
    return int(round(value * SS))


def bezier(p0, p1, p2, p3, steps=260):
    points = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] \
            + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] \
            + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        points.append((sc(x), sc(y)))
    return points


def vertical_gradient(top, bottom):
    gradient = Image.new("RGBA", (1, F))
    for y in range(F):
        t = y / (F - 1)
        gradient.putpixel((0, y), (
            int(top[0] + (bottom[0] - top[0]) * t),
            int(top[1] + (bottom[1] - top[1]) * t),
            int(top[2] + (bottom[2] - top[2]) * t),
            255,
        ))
    return gradient.resize((F, F))


def build():
    background = vertical_gradient((86, 178, 210), (20, 86, 124))

    shape = Image.new("L", (F, F), 0)
    ImageDraw.Draw(shape).rounded_rectangle(
        [0, 0, F - 1, F - 1], radius=sc(232), fill=255)

    canvas = Image.new("RGBA", (F, F), (0, 0, 0, 0))
    canvas.paste(background, (0, 0), shape)

    pin_x, pin_y, pin_r = 630, 372, 146
    route_color = (184, 226, 244, 255)
    pin_color = (240, 250, 255, 255)

    # Route drawn first so it disappears behind the pin.
    route = Image.new("RGBA", (F, F), (0, 0, 0, 0))
    rd = ImageDraw.Draw(route)
    path = bezier((238, 798), (392, 812), (498, 588), (pin_x - 6, pin_y + 108))
    rd.line(path, fill=route_color, width=sc(56), joint="curve")
    for point in (path[0], path[-1]):
        radius = sc(28)
        rd.ellipse([point[0] - radius, point[1] - radius,
                    point[0] + radius, point[1] + radius], fill=route_color)

    r_out, r_in = sc(58), sc(25)
    sx, sy = sc(238), sc(798)
    rd.ellipse([sx - r_out, sy - r_out, sx + r_out, sy + r_out], fill=route_color)
    rd.ellipse([sx - r_in, sy - r_in, sx + r_in, sy + r_in], fill=(0, 0, 0, 0))
    canvas.alpha_composite(route)

    pin = Image.new("L", (F, F), 0)
    pd = ImageDraw.Draw(pin)
    px, py, pr = sc(pin_x), sc(pin_y), sc(pin_r)
    pd.ellipse([px - pr, py - pr, px + pr, py + pr], fill=255)
    pd.polygon([
        (px - int(pr * 0.66), py + int(pr * 0.66)),
        (px + int(pr * 0.66), py + int(pr * 0.66)),
        (px, py + int(pr * 1.92)),
    ], fill=255)
    hole = sc(54)
    pd.ellipse([px - hole, py - hole, px + hole, py + hole], fill=0)

    canvas.paste(Image.new("RGBA", (F, F), pin_color), (0, 0), pin)

    master = canvas.resize((S, S), Image.LANCZOS)
    for size in (86, 108, 128, 172, 256):
        target = os.path.join(ROOT, "app", "icons", f"{size}x{size}",
                              "harbour-tracklog.png")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        master.resize((size, size), Image.LANCZOS).save(target)
    print("icons written to app/icons")


if __name__ == "__main__":
    build()

"""Draw a wordless comedy picture: a tiny hamster dragging a giant croissant.

Pure standard library. The scene is rasterised at 2x and box-downsampled
to 1024x1024 for clean edges, then written as a PNG to /output/entry.png
(or ./entry.png on local runs where /output is not writable).
No text, captions or lettering anywhere in the picture.
"""

import math
import os
import struct
import zlib

SS = 2
W = H = 1024
CW = CH = W * SS
buf = bytearray(CW * CH * 3)


def S(v):
    return v * SS


def put(x, y, rgb):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = rgb


def blend(x, y, rgb, a):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        for k in range(3):
            buf[i + k] = int(buf[i + k] * (1 - a) + rgb[k] * a)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(S(y0)), int(S(y1))):
        for x in range(int(S(x0)), int(S(x1))):
            put(x, y, rgb)


def vgrad(x0, y0, x1, y1, top, bottom):
    for y in range(int(S(y0)), int(S(y1))):
        t = (y / SS - y0) / max(1, y1 - y0)
        rgb = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        for x in range(int(S(x0)), int(S(x1))):
            put(x, y, rgb)


def ellipse(cx, cy, rx, ry, rgb, rot=0.0, alpha=1.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int(S(cy - R)), int(S(cy + R)) + 1):
        for x in range(int(S(cx - R)), int(S(cx + R)) + 1):
            dx, dy = x / SS - cx, y / SS - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                if alpha >= 1.0:
                    put(x, y, rgb)
                else:
                    blend(x, y, rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, 0.0, alpha)


def line(x0, y0, x1, y1, width, rgb, alpha=1.0):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist * SS * 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, rgb, alpha)


def arc(cx, cy, r, a0, a1, width, rgb, alpha=1.0, ry=None):
    ry = r if ry is None else ry
    steps = max(8, int(abs(a1 - a0) * r * SS))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + ry * math.sin(a), width / 2, rgb, alpha)


def polygon(pts, rgb, alpha=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(S(min(ys))), int(S(max(ys))) + 1):
        fy = y / SS
        nodes = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= fy < y1) or (y1 <= fy < y0):
                nodes.append(x0 + (fy - y0) / (y1 - y0) * (x1 - x0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(S(nodes[i])), int(S(nodes[i + 1])) + 1):
                if alpha >= 1.0:
                    put(x, y, rgb)
                else:
                    blend(x, y, rgb, alpha)


def kitchen():
    vgrad(0, 0, W, 700, (250, 231, 199), (243, 205, 160))       # warm wall
    # tiled backsplash
    rect(0, 470, W, 700, (196, 216, 205))
    for tx in range(0, W, 128):
        rect(tx, 470, tx + 4, 700, (170, 196, 184))
    for ty in (545, 620):
        rect(0, ty, W, ty + 4, (170, 196, 184))
    # window with morning light, top left
    rect(70, 60, 350, 380, (146, 96, 62))
    vgrad(92, 82, 328, 358, (190, 226, 240), (252, 236, 190))
    circle(150, 150, 42, (255, 214, 110))                        # sun
    ellipse(255, 140, 62, 24, (255, 252, 244))
    ellipse(215, 165, 48, 20, (255, 252, 244))
    rect(202, 82, 218, 358, (146, 96, 62))
    rect(92, 212, 328, 228, (146, 96, 62))
    polygon([(350, 380), (760, 700), (430, 700), (120, 380)],
            (255, 240, 200), alpha=0.20)                          # light shaft
    # shelf with jars, top right
    rect(640, 210, 980, 232, (146, 96, 62))
    for jx, jc, jh in [(675, (214, 92, 84), 95), (760, (240, 183, 92), 120),
                       (855, (140, 178, 150), 85), (925, (214, 92, 84), 105)]:
        rect(jx, 210 - jh, jx + 58, 210, jc)
        rect(jx - 3, 210 - jh - 16, jx + 61, 210 - jh, (110, 72, 46))
        rect(jx + 8, 210 - jh + 14, jx + 20, 196, (255, 255, 255))
    # hanging utensils fill the bare wall between window and shelf
    rect(452, 120, 612, 134, (146, 96, 62))
    for ux in (482, 532, 582):
        circle(ux, 146, 6, (110, 72, 46))
    line(482, 150, 482, 238, 11, (176, 120, 74))          # wooden spoon
    ellipse(482, 268, 24, 36, (196, 138, 84))
    ellipse(482, 268, 14, 24, (172, 112, 64))
    line(532, 150, 532, 246, 11, (150, 160, 168))         # ladle
    circle(532, 278, 31, (170, 182, 190))
    circle(532, 278, 21, (138, 152, 162))
    line(582, 150, 582, 240, 11, (176, 120, 74))          # spatula
    rect(556, 240, 608, 306, (214, 92, 84))
    for sx in (570, 582, 594):
        rect(sx, 252, sx + 5, 294, (243, 205, 160))
    # wooden counter
    vgrad(0, 700, W, H, (186, 128, 80), (150, 96, 58))
    rect(0, 692, W, 706, (120, 76, 44))
    for gy, ga in [(760, 0.18), (830, 0.14), (905, 0.18), (965, 0.12)]:
        for x in range(0, W, 6):
            yy = gy + 7 * math.sin(x / 140.0 + gy)
            ellipse(x, yy, 5, 2.2, (110, 68, 38), alpha=ga)


def props():
    # jam jar (scale cue) far right
    ellipse(938, 700, 52, 14, (0, 0, 0), alpha=0.18)
    rect(892, 578, 984, 700, (196, 54, 66))
    rect(892, 578, 984, 606, (226, 96, 104))
    rect(902, 616, 918, 692, (255, 255, 255), )
    for y in range(int(S(616)), int(S(692))):
        for x in range(int(S(902)), int(S(918))):
            blend(x, y, (255, 255, 255), 0.35)
    rect(884, 548, 992, 580, (240, 200, 90))
    for lx in range(892, 988, 16):
        rect(lx, 548, lx + 6, 580, (214, 168, 64))
    # mug, left
    ellipse(105, 712, 62, 15, (0, 0, 0), alpha=0.18)
    arc(158, 648, 34, -1.25, 1.25, 15, (84, 140, 168))
    rect(48, 592, 162, 712, (96, 160, 190))
    ellipse(105, 592, 57, 15, (70, 120, 148))
    ellipse(105, 592, 46, 11, (92, 58, 36))                      # coffee
    rect(62, 612, 76, 700, (255, 255, 255))
    for y in range(int(S(612)), int(S(700))):
        for x in range(int(S(62)), int(S(76))):
            blend(x, y, (255, 255, 255), 0.30)
    # two wavy steam wisps rising from the coffee
    for sx, sa in [(86, 0.55), (124, 0.42)]:
        for i in range(26):
            t = i / 25
            circle(sx + 11 * math.sin(t * 5.2), 574 - 62 * t,
                   4.5 - 1.6 * t, (255, 255, 255), alpha=sa * (1 - 0.55 * t))


def croissant():
    # The plate has been left behind, tipped up at the right edge, with
    # drag grooves and a crumb trail showing the pastry is being hauled
    # off it toward the hamster -- not sitting on it any more.
    ellipse(720, 828, 300, 42, (0, 0, 0), alpha=0.20)
    ellipse(730, 812, 305, 48, (246, 244, 238), rot=-0.045)
    ellipse(730, 806, 268, 38, (224, 222, 214), rot=-0.045)
    # short pale skid dashes on the counter where the pastry slid off
    for sx, sy, ln, ga in [(352, 852, 64, 0.20), (438, 862, 52, 0.16),
                           (316, 872, 44, 0.15)]:
        line(sx, sy, sx + ln, sy - 3, 6, (255, 226, 190), alpha=ga)
    # classic crescent: rolled segments along a deep arc, fat in the
    # middle, both tips tapering sharply and curling down to the counter
    segs = []
    for i in range(9):
        t = i / 8
        fat = math.sin(math.pi * (0.04 + 0.92 * t)) ** 1.35
        x = 388 + t * 512
        y = 728 - 102 * math.sin(math.pi * t)
        segs.append((x, y, 24 + 58 * fat, 30 + 122 * fat, (t - 0.5) * 1.25))
    for x, y, rx, ry, ang in segs:             # shadowed base layer
        ellipse(x, y + 14, rx, ry, (168, 96, 40), rot=ang)
    for x, y, rx, ry, ang in segs:             # golden body
        ellipse(x, y, rx, ry, (222, 148, 66), rot=ang)
    for x, y, rx, ry, ang in segs:             # toasted top + highlight
        ellipse(x - rx * 0.12, y - ry * 0.30, rx * 0.72, ry * 0.55,
                (238, 178, 92), rot=ang)
        ellipse(x - rx * 0.22, y - ry * 0.52, rx * 0.42, ry * 0.16,
                (252, 214, 140), rot=ang, alpha=0.55)
    for x, y, rx, ry, ang in segs[1:-1]:       # flaky ridge between rolls
        arc(x - rx * 0.35, y, rx * 0.95, -1.25, 1.25, 7, (176, 104, 44),
            alpha=0.42, ry=ry * 0.86)
    # pointed curled tips, the unmistakable croissant silhouette
    ellipse(388, 738, 46, 19, (206, 128, 54), rot=0.58)
    ellipse(382, 744, 32, 12, (238, 178, 92), rot=0.58)
    ellipse(884, 734, 50, 21, (206, 128, 54), rot=-0.52)
    ellipse(890, 740, 35, 13, (238, 178, 92), rot=-0.52)
    # diagonal flake scores across the fat middle rolls
    for x, y, rx, ry, ang in segs[2:-2]:
        line(x - rx * 0.45, y - ry * 0.52, x + rx * 0.30, y - ry * 0.08,
             6, (176, 104, 44), alpha=0.35)
    # crumbs trailing toward the hamster
    for x, y, r in [(330, 812, 9), (372, 828, 7), (420, 818, 11),
                    (468, 836, 6), (300, 838, 6), (520, 842, 8), (255, 820, 5)]:
        ellipse(x, y, r, r * 0.7, (222, 158, 84))
        ellipse(x - r * 0.3, y - r * 0.3, r * 0.45, r * 0.3, (244, 196, 120))


def hamster_and_rope():
    # rope looped twice around the croissant's left tip, then pulled taut
    # to the hamster's paws, so the hauling read is unmistakable
    # two rope bands wrapped diagonally across the tip
    line(378, 682, 414, 752, 11, (150, 110, 70))
    line(394, 676, 430, 746, 9, (128, 92, 56))
    line(398, 688, 302, 736, 9, (150, 110, 70))
    line(398, 698, 302, 746, 9, (128, 92, 56))
    # dust puffs kicked up by the braced, skidding feet
    for x, y, r, a in [(108, 836, 20, 0.30), (82, 848, 14, 0.22),
                       (292, 844, 16, 0.24), (318, 852, 11, 0.18)]:
        ellipse(x, y, r, r * 0.55, (255, 232, 204), alpha=a)
    # dark skid grooves gouged behind both braced feet, so the feet read
    # as sliding forward under the load rather than standing still
    line(72, 840, 148, 846, 7, (96, 58, 32), alpha=0.45)
    line(196, 848, 268, 852, 7, (96, 58, 32), alpha=0.40)
    line(84, 856, 140, 860, 5, (96, 58, 32), alpha=0.28)
    for t in [i / 9 for i in range(10)]:       # rope twists
        x = 398 + (302 - 398) * t
        y = 693 + (741 - 693) * t
        line(x - 5, y - 7, x + 5, y + 7, 4, (176, 138, 92))
    ellipse(225, 838, 95, 20, (0, 0, 0), alpha=0.20)   # ground shadow
    fur, cream, dark = (238, 170, 96), (255, 240, 218), (74, 48, 34)
    # braced back legs, feet dug in
    ellipse(168, 800, 34, 20, fur, rot=0.5)
    ellipse(238, 812, 36, 20, fur, rot=-0.4)
    ellipse(140, 824, 30, 13, (246, 196, 150))
    ellipse(262, 830, 30, 13, (246, 196, 150))
    for tx in (122, 138, 154, 244, 260, 276):  # toes
        circle(tx, 832, 6, (246, 196, 150))
    # body leaning back against the pull
    ellipse(215, 730, 82, 96, fur, rot=-0.42)
    ellipse(228, 756, 54, 68, cream, rot=-0.42)
    ellipse(150, 690, 26, 40, (222, 146, 76), rot=-0.5)        # back patch
    circle(132, 772, 17, cream)                                 # tail puff
    # head, cheeks puffed with effort
    circle(262, 640, 66, fur)
    ellipse(302, 670, 42, 34, cream)                            # snout / cheek
    circle(224, 584, 25, fur)                                   # ear
    circle(224, 584, 11, (246, 178, 168))
    circle(298, 590, 19, fur)
    circle(298, 590, 8, (246, 178, 168))
    ellipse(246, 662, 17, 11, (248, 170, 150), alpha=0.75)      # blush of effort
    arc(272, 632, 17, 3.5, 6.1, 7, dark)                        # eye squeezed shut
    line(246, 606, 282, 618, 8, dark)                           # determined brow
    ellipse(326, 656, 11, 8, (226, 120, 128))                   # nose
    arc(306, 676, 16, 0.3, 2.2, 6, dark)                        # gritted mouth
    rect(308, 684, 330, 702, (255, 255, 255))                   # buck teeth
    rect(318, 684, 321, 702, (210, 200, 190))
    # arms stretched forward, paws gripping the rope
    line(278, 706, 302, 736, 26, fur)
    line(252, 718, 292, 750, 24, (222, 146, 76))
    circle(304, 740, 17, (246, 196, 150))
    circle(294, 754, 16, (246, 196, 150))
    for fx, fy in [(292, 728), (308, 726), (282, 744), (296, 742)]:
        circle(fx, fy, 6, (246, 196, 150))
    # sweat drops flying off
    for x, y, r in [(196, 560, 13), (150, 600, 10), (238, 528, 9), (300, 548, 8)]:
        polygon([(x, y - r * 1.7), (x - r * 0.8, y + r * 0.5),
                 (x + r * 0.8, y + r * 0.5)], (120, 196, 232))
        circle(x, y + r * 0.35, r * 0.78, (120, 196, 232))
        circle(x - r * 0.3, y + r * 0.1, r * 0.3, (220, 242, 252))
    # strain / motion arcs behind the hamster
    for r, a in [(112, 0.42), (140, 0.30), (168, 0.20)]:
        arc(230, 720, r, 2.55, 3.75, 8, (146, 96, 62), alpha=a)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += buf[i]
                    acc[1] += buf[i + 1]
                    acc[2] += buf[i + 2]
            raw += bytes((acc[0] // 4, acc[1] // 4, acc[2] // 4))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    kitchen()
    props()
    croissant()
    hamster_and_rope()
    # Gate: exactly 1024x1024, at most 1 MiB (checked after encoding).
    out_dir = "/output" if os.access("/output", os.W_OK) else "."
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    assert size <= 1_048_576, size
    print(f"{W}x{H} PNG, {size} bytes -> {path}")


if __name__ == "__main__":
    main()

"""Draws the homepage's stamped prints, the ResortPass pool and the Beatstack clapperboard, to match Avery's hand.
Run from the repo root: pip install numpy opencv-python-headless resvg-py && python3 tools/homepage-art/prints.py

Each ink is its own plate, drawn clean in black on white. stamp() then roughs up the edges and lets the paper show through.
The specks are tuned to the ones in img/avery/hand.svg, at the same scale: about 11 units to a pixel on the homepage's shelf."""
import re
import cv2
import numpy as np
import resvg_py

LIGHT = {"teal": "#4bb8c3", "navy": "#1a1330", "red": "#ff4b2e", "yellow": "#f4b928", "rust": "#b5532e"}
DARK = {**LIGHT, "navy": "#dcd4f7", "rust": "#d87b50"}
# How specked each ink is, next to the navy in the hand.
SPECKS = {"red": .45, "yellow": .6}
K, W = 'fill="#000"', 'fill="#fff"'
RESORTPASS = re.findall(r' d="([^"]+)"', open("tools/homepage-art/resortpass.svg").read())
BEATSTACK = re.findall(r' d="([^"]+)"', open("img/beatstack/logo.svg").read())


def line(d, width, color="#000", cap="round"):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="{cap}" stroke-linejoin="round"/>'


def waves(x0, x1, y, length, sag):
    return f"M{x0:.0f} {y}" + f"q{length / 2:.1f} {sag * 2} {length:.1f} 0" * round((x1 - x0) / length)


def logo(d, box, x, y, width, rule="evenodd"):
    """Part of a logo, `width` wide with its top left corner at x, y. `box` is its left, top and width in its own file."""
    k = width / box[2]
    return lambda style, spread=0: (f'<path transform="translate({x - box[0] * k:.2f} {y - box[1] * k:.2f}) scale({k:.5f})" fill-rule="{rule}" d="{d}" {style}'
                                    + (f' stroke="#000" stroke-width="{spread / k:.2f}"/>' if spread else "/>"))


def pool():
    w, h = 2416, 2060
    deck, water, wall, board = 1000, 1120, 440, 636
    swell = (w - wall) / 7
    teal = f'<path {K} d="{waves(wall, w, water, swell, 34)}V{h}H{wall}Z"/><path {W} d="M{w - 12} 0H{w}V{h}H{w - 12}Z"/>'
    for x, y, n in ((.75, 158, 2), (4, 134, 2), (2.45, 246, 1), (5.75, 238, 1)):
        teal += line(waves(wall + swell * x, wall + swell * (x + n), water + y, swell, 30), 30, "#fff")
    # The badge is the sun, and the name is in the water. Both stay free of specks, so they read when they're small.
    badge = logo(RESORTPASS[0], (3402, 4, 2855), 1756, 181, 526)
    name = logo(RESORTPASS[1], (4, 3097, 9594), 610, 1590, 1660)
    teal += f'<circle cx="2024" cy="388" r="372" {K}/>' + badge(W) + name(W)
    clean = badge(K, 44) + name(K, 64)

    navy = f'<path {K} d="M12 {deck}H486V{deck + 84}H12Z M12 {deck + 112}H414V{h}H12Z"/>'
    navy += "".join(line(f"M0 {deck + 112 + i * 138}H414", 24, "#fff", "butt") for i in range(1, 8))
    navy += "".join(line(f"M{i * 138} {deck + 112}V{h}", 24, "#fff", "butt") for i in (1, 2))
    navy += line(f"M150 {deck}V{board}", 54, cap="butt") + line(f"M470 {deck}V{board + 90}", 54, cap="butt")
    navy += f'<circle cx="470" cy="{board + 88}" r="56" {K}/>'
    navy += line(f"M112 {board}V330q0-92 92-92H556q92 0 92 92V{board}", 42) + line(f"M112 {board - 196}H648", 34)
    plank = f"M36 {board}H620C980 {board} 1240 {board + 4} 1500 {board + 56}"
    navy += line(plank, 116, "#fff", "butt")
    navy += "".join(line(d, 27) for d in ("M1392 548l20-84", "M1462 566l34-80", "M1528 598l52-64", "M1386 800l-14 82", "M1452 812l2 86", "M1520 812l22 80"))

    x, y = 2010, water - 6
    teal += f'<ellipse cx="{x}" cy="{y}" rx="273" ry="120" {W}/>'
    red = line(plank, 76, cap="butt") + f'<ellipse cx="{x}" cy="{y}" rx="215" ry="62" fill="none" stroke="#000" stroke-width="66"/>'
    red += "".join(line(f"M{x + a * 120} {y + b * 130}L{x + a * 60} {y}", 70, "#fff", "butt") for a in (-1, 1) for b in (-1, 1))
    return w, h, {"teal": teal, "navy": navy, "red": red}, clean


def clapper():
    w = h = 2060
    rust = f'<rect x="40" y="912" width="1980" height="{h}" rx="52" {K}/><rect x="40" y="716" width="1980" height="162" rx="26" {K}/>'
    rust += "".join(f'<path {W} d="M{x + 23} 878L{x + 122} 716H{x + 283}L{x + 183} 878Z"/>' for x in range(150, 1800, 318))
    inks = {"yellow": "", "red": ""}
    for y, cards in ((1010, ((170, 990, "yellow"), (1036, 1890, "red"))),
                     (1326, ((170, 640, "red"), (686, 1890, "yellow"))),
                     (1642, ((170, 1330, "yellow"), (1376, 1890, "red")))):
        for a, b, ink in cards:
            rust += f'<rect x="{a}" y="{y}" width="{b - a}" height="268" rx="30" {W}/>'
            rust += f'<rect x="{a + 52}" y="{y + 104}" width="{min(330, (b - a) * .52):.0f}" height="46" rx="12" {K}/>'
            rust += f'<rect x="{a + 52}" y="{y + 182}" width="{(b - a) * .66:.0f}" height="26" rx="10" {K}/>'
            inks[ink] += f'<path {K} d="M{a + 4} {y + 62}V{y + 34}q0-30 30-30H{b - 34}q30 0 30 30V{y + 62}Z"/>'
    # The clapper is a pencil, t thick and lying along the top of its own little drawing.
    t = 188
    open_ = f'<g transform="rotate(-14 150 700) translate(40 {700 - t})">'
    inks["yellow"] += open_ + f'<path {K} d="M210 0H1650Q1618 {t / 6} 1650 {t / 3}Q1610 {t / 2} 1650 {t * 2 / 3}Q1618 {t * 5 / 6} 1650 {t}H210Z"/>'
    inks["yellow"] += line(f"M210 {t / 3}H1628", 16, "#fff", "butt") + line(f"M210 {t * 2 / 3}H1628", 16, "#fff", "butt") + "</g>"
    inks["red"] += open_ + f'<path {K} d="M88 0H40Q0 0 0 {t / 2}T40 {t}H88Z"/></g>'
    navy = open_ + f'<rect x="104" width="90" height="{t}" {K}/>' + line(f"M134 0V{t}", 12, "#fff") + line(f"M164 0V{t}", 12, "#fff")
    navy += line(f"M1652 11L1900 {t / 2 - 22}", 26) + line(f"M1652 {t - 11}L1900 {t / 2 + 22}", 26)
    navy += f'<path {K} d="M1880 {t / 2 - 44}L1990 {t / 2}L1880 {t / 2 + 44}Z"/></g>'
    navy += "".join(line(d, 28) for d in ("M1470 140l-20-82", "M1556 118l0-86", "M1642 98l22-80", "M1478 432l-18 84", "M1566 412l2 88", "M1652 392l24 82"))
    # The logo sits above all that, so everything else moves down to make room.
    size, room = 1420, 337
    box = (4, 4, 411.5)
    mark, name = logo(BEATSTACK[0], box, (w - size) / 2, 12, size), logo("".join(BEATSTACK[1:]), box, (w - size) / 2, 12, size, "nonzero")
    plates = {ink: f'<g transform="translate(0 {room})">{shapes}</g>' for ink, shapes in {"rust": rust, **inks, "navy": navy}.items()}
    plates["rust"] += mark(K)
    plates["navy"] += name(K)
    return w, h + room, plates, mark(K, 40) + name(K, 40)


def raster(shapes, w, h):
    """1 where there's ink, 0 where there's paper."""
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{shapes}</svg>'
    png = np.frombuffer(bytes(resvg_py.svg_to_bytes(svg_string=svg, background="#fff")), np.uint8)
    return 1 - cv2.imdecode(png, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255


def noise(shape, sigma, rng, sx=None):
    q = max(1, int(sigma // 3))  # slow waves don't need the full resolution
    n = rng.standard_normal((shape[0] // q + 2, shape[1] // q + 2)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=(sx or sigma) / q, sigmaY=sigma / q)
    n = cv2.resize(n, None, fx=q, fy=q, interpolation=cv2.INTER_CUBIC)[:shape[0], :shape[1]]
    return n / n.std()


def stamp(plate, seed, speck, clean):
    rng, s, k = np.random.default_rng(seed), plate.shape, 1 - clean
    y, x = np.mgrid[0:s[0], 0:s[1]].astype(np.float32)
    dx, dy = ((noise(s, 55, rng) * 3.85 + noise(s, 13, rng) * 2.1) * (.35 + .65 * k) for _ in "xy")
    soft = cv2.GaussianBlur(cv2.remap(plate, x + dx, y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (0, 0), 3.2)
    ink = soft + .085 * noise(s, 6.5, rng) * (.25 + .75 * k) > .5
    patchy = noise(s, 230, rng) * .1 - (1 - speck) * .7 - 3 * clean
    small = noise(s, 8.5, rng) + .35 * noise(s, 3.2, rng) + patchy
    large = noise(s, 11, rng, 13) + .35 * noise(s, 4.5, rng) + patchy
    return (ink & (small < 1.8) & (large < 1.8)).astype(np.uint8)


def trace(ink):
    """Straight lines between whole numbers. They look torn rather than drawn, and the files stay small."""
    h, w = ink.shape
    d, at = "", np.zeros(2, int)
    for c in cv2.findContours(cv2.copyMakeBorder(ink, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
        p = cv2.approxPolyDP(c, 1.5, True)[:, 0].astype(int) - 1
        if cv2.contourArea(c) < 26 or len(p) < 3:
            continue
        p[p[:, 0] >= w - 1, 0], p[p[:, 1] >= h - 1, 1] = w, h  # out to the very edge
        d += "m" + " ".join(map(str, np.diff(np.vstack([at, p]), axis=0).ravel())).replace(" -", "-") + "z"
        at = p[0]
    return d


for path, (w, h, plates, clean) in {"img/work/resortpass-pool": pool(), "img/beatstack/clapper": clapper()}.items():
    clean = cv2.GaussianBlur(raster(clean, w, h), (0, 0), 14)
    prints = {ink: trace(stamp(raster(shapes, w, h), 11 + 7 * i, SPECKS.get(ink, 1), clean)) for i, (ink, shapes) in enumerate(plates.items())}
    for end, colors in (("", LIGHT), ("-dark", DARK)):
        with open(f"{path}{end}.svg", "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w // 4}" height="{h // 4}">'
                    + "".join(f'<path fill="{colors[ink]}" fill-rule="evenodd" d="{d}"/>' for ink, d in prints.items()) + "</svg>\n")

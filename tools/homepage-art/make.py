"""Builds the homepage's pictures from the full-size art and photos. Run from the repo root: python3 tools/homepage-art/make.py"""
from PIL import Image

ART = "tools/a-walk-in-the-park-assets/"
# Each world, and where across its painting to look (0 is the left edge, 1 the right).
WORLDS = [("1 The Park", .075), ("2 The Picnic", .27), ("3 The Quarry", .045), ("4 The Factory", .055),
          ("5 The Scrapyard", .765), ("6 The Canal", .075), ("7 The Canyon", .20), ("8 The Coast", .30)]


def lem(name, height):
    im = Image.open(f"{ART}Lem/{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def walk(width, height, columns, gap, lem_height, zoom=1.0, drop=0.0):
    """Lem in every world, always standing on the bottom edge: the page's own line is his ground."""
    out = Image.new("RGB", (width, height), (18, 18, 18))
    rows = len(WORLDS) // columns
    w, h = width // columns, (height - gap * (rows - 1)) // rows
    bird = lem("lemStandKey", lem_height)
    for i, (world, at) in enumerate(WORLDS):
        im = Image.open(f"{ART}Backgrounds/4K/{world}.png").convert("RGB")
        im = im.resize((round(im.width * h * zoom / im.height), round(h * zoom)), Image.LANCZOS)
        left = min(max(round(at * im.width - w / 2), 0), im.width - w)
        top = round((im.height - h) * drop)
        x, y = (i % columns) * w, (i // columns) * (h + gap)
        out.paste(im.crop((left, top, left + w, top + h)), (x, y))
        out.paste(bird, (x + (w - bird.width) // 2, y + h - bird.height), bird)
    return out


def save(im, path, quality=80):
    im.save(path, quality=quality, method=6)


strip = walk(2560, 1440, 8, 0, 356)
save(strip, "img/lem/walk.webp")
save(strip.resize((1280, 720), Image.LANCZOS), "img/lem/walk-1280.webp", 90)
save(walk(1200, 1200, 4, 6, 262, 1.273, .55), "img/lem/walk-phone.webp")

coast = Image.open(f"{ART}Backgrounds/4K/8 The Coast.png").convert("RGB")
save(coast.resize((2560, round(coast.height * 2560 / coast.width)), Image.LANCZOS), "img/lem/coast.webp", 78)
save(lem("lemStandKey", 700), "img/lem/lem-key.webp", 90)
save(lem("lemStand", 700), "img/lem/lem.webp", 90)

for n in (1, 4, 5, 8):
    photo = Image.open(f"img/photo-{n}.jpg")
    width = 640 if n == 8 else 960
    save(photo.resize((width, round(photo.height * width / photo.width)), Image.LANCZOS), f"img/photo-{n}-small.webp", 80)

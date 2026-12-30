"""Builds the homepage's pictures from the full-size art and photos. Run from the repo root: python3 tools/homepage-art/make.py"""
from PIL import Image

ART = "tools/a-walk-in-the-park-assets/"
# Each world, where across its painting to look (0 is the left edge, 1 the right) and how far to zoom in on the bottom of it.
WORLDS = [("1 The Park", .05, 1), ("2 The Picnic", .93, 1.22), ("3 The Quarry", .05, 1), ("4 The Factory", .95, 1),
          ("5 The Scrapyard", .75, 1.25), ("6 The Canal", .05, 1), ("7 The Canyon", .95, 1), ("8 The Coast", .05, 1)]


def lem(name, height):
    im = Image.open(f"{ART}Lem/{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def walk(width, height):
    """A strip of every world, side by side. The page puts the game's logo and the play button on top."""
    out = Image.new("RGB", (width, height))
    w = width // len(WORLDS)
    for i, (world, at, zoom) in enumerate(WORLDS):
        im = Image.open(f"{ART}Backgrounds/4K/{world}.png").convert("RGB")
        im = im.resize((round(im.width * height * zoom / im.height), round(height * zoom)), Image.LANCZOS)
        left = min(max(round(at * im.width - w / 2), 0), im.width - w)
        out.paste(im.crop((left, im.height - height, left + w, im.height)), (i * w, 0))
    return out


def save(im, path, quality=80):
    im.save(path, quality=quality, method=6)


save(walk(2560, 1440), "img/lem/walk.webp")
save(walk(1280, 720), "img/lem/walk-1280.webp", 90)

coast = Image.open(f"{ART}Backgrounds/4K/8 The Coast.png").convert("RGB")
save(coast.resize((2560, round(coast.height * 2560 / coast.width)), Image.LANCZOS), "img/lem/coast.webp", 78)
save(lem("lemStandKey", 700), "img/lem/lem-key.webp", 90)
save(lem("lemStand", 700), "img/lem/lem.webp", 90)

for n in (1, 4, 5, 8):
    photo = Image.open(f"img/photo-{n}.jpg")
    width = 640 if n == 8 else 960
    save(photo.resize((width, round(photo.height * width / photo.width)), Image.LANCZOS), f"img/photo-{n}-small.webp", 80)

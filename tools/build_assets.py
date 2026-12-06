#!/usr/bin/env python3
"""
Essentials (essentials-es-de) asset builder.

Regenerates everything under systems/ from the CSV files in tools/ plus the
source artwork. Nothing here touches the user's scraped media; it only builds
theme assets.

  python3 tools/build_assets.py \
      --logos       "<Art Book Next>/_inc/systems/logos" \
      --consoles    "<Console Images>/systems" \
      --controllers "<Console Images>/controllers"

Outputs (relative to the theme root):
  systems/art/logo/<sys>.webp        logo art, fits 624x154 (rendered 1.5x)
  systems/art/controller/<sys>.webp  controller art, fits 720x528
  systems/art/console/<sys>.webp     console art, fits 800x800
  systems/tiles/<kind>/<sys>.webp        528x528 coloured rounded tile
  systems/float/<kind>/<sys>.webp    528x528 transparent, art only
  systems/data/<sys>.xml             per-system variables
  systems/data/_default.xml          fallback variables for unknown systems

Where a system has no art of a kind, the builder renders the system name in
Bebas Neue instead, so every known system has every kind.

Requires: Pillow (with WebP), cairosvg.
"""
import argparse, csv, os, sys, io
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
BEBAS = os.path.join(ROOT, "core", "fonts", "BebasNeue-Regular.ttf")

# Always shown as text, never as a logo (collections, per the Fallback board)
# ROM-hack systems borrow their parent system's artwork
ART_ALIAS = {"snesh": "snes", "snesnah": "snesna", "nesh": "nes", "genh": "genesis",
             "gbh": "gb", "gbch": "gbc", "gbah": "gba"}

FORCE_TEXT = {"auto-allgames", "auto-favorites", "auto-lastplayed", "custom-collections"}

# Display boxes (px at 1920x1080) used by the layouts, and render sizes.
KIND_CANVAS = {"logo": (936, 231), "controller": (720, 528), "console": (800, 800)}
TILE = 528
TILE_RADIUS = 16
TILE_ART_BOX = {"logo": (380, 122), "controller": (433, 317), "console": (486, 486)}
NAME_PX = 145  # Bebas Neue size for name fallbacks at display scale


def read_csv(name):
    with open(os.path.join(TOOLS, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "".join("%02X" % max(0, min(255, int(v + 0.5))) for v in c)


def fit(w, h, bw, bh):
    s = min(bw / w, bh / h)
    return max(1, round(w * s)), max(1, round(h * s))


def contain(im, bw, bh):
    w, h = fit(im.width, im.height, bw, bh)
    return im.resize((w, h), Image.LANCZOS)


def trim(im):
    bbox = im.getchannel("A").getbbox()
    return im.crop(bbox) if bbox else im


def load_svg(path, bw, bh):
    import cairosvg
    # render big, then contain into the box
    png = cairosvg.svg2png(url=path, output_width=bw * 2)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    return contain(trim(im), bw, bh)


def wrap_lines(text, font, maxw, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def name_image(text, cw, ch, px, pad=0.05):
    """White Bebas Neue text centred on a transparent cw x ch canvas.
    Starts at px and shrinks until it fits."""
    text = text.upper()
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    maxw, maxh = cw * (1 - 2 * pad), ch * (1 - 2 * pad)
    size = px
    while size > 10:
        font = ImageFont.truetype(BEBAS, size)
        lines = wrap_lines(text, font, maxw, d)
        lh = size * 0.9
        tw = max(d.textlength(l, font=font) for l in lines)
        if tw <= maxw and lh * len(lines) <= maxh:
            break
        size -= 4
    y = (ch - lh * len(lines)) / 2
    for l in lines:
        tw = d.textlength(l, font=font)
        d.text(((cw - tw) / 2, y), l, font=font, fill=(255, 255, 255, 255), anchor="la")
        y += lh
    # vertical optical centring: re-centre on actual ink
    bbox = im.getchannel("A").getbbox()
    if bbox:
        ink = im.crop(bbox)
        out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        out.paste(ink, ((cw - ink.width) // 2, (ch - ink.height) // 2), ink)
        return out
    return im


def save_webp(im, path, q=90):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "WEBP", quality=q, method=4)


def rounded_tile(colour):
    s = 4  # supersample for smooth corners
    big = Image.new("RGBA", (TILE * s, TILE * s), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle([0, 0, TILE * s - 1, TILE * s - 1],
                                          radius=TILE_RADIUS * s, fill=hex2rgb(colour) + (255,))
    return big.resize((TILE, TILE), Image.LANCZOS)


def build_art(sysid, name, kind, args):
    """Return (image, is_fallback) sized for KIND_CANVAS[kind]."""
    cw, ch = KIND_CANVAS[kind]
    src = None
    artid = ART_ALIAS.get(sysid, sysid)
    if sysid not in FORCE_TEXT:
        if kind == "logo":
            p = os.path.join(args.logos, artid + ".svg")
            if os.path.exists(p):
                try:
                    return load_svg(p, cw, ch), False
                except Exception as e:
                    print("  svg failed", sysid, e)
        elif kind == "console":
            src = os.path.join(args.consoles, artid + ".webp")
        elif kind == "controller":
            src = os.path.join(args.controllers, artid + ".png")
        if src and os.path.exists(src):
            im = Image.open(src).convert("RGBA")
            return contain(trim(im), cw, ch), False
    # Bebas Neue name fallback
    px = NAME_PX * (ch / 796 if kind == "console" else 1)
    if kind == "logo":
        px = NAME_PX * 1.5
    return name_image(name, cw, ch, int(px)), True


def tile_with(art, kind, colour):
    bw, bh = TILE_ART_BOX[kind]
    a = contain(art if art.getchannel("A").getbbox() is None else trim(art), bw, bh)
    base = rounded_tile(colour) if colour else Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
    base.alpha_composite(a, ((TILE - a.width) // 2, (TILE - a.height) // 2))
    return base


# ---------------------------------------------------------------- data files
def f6(v):
    return ("%.6f" % v).rstrip("0").rstrip(".")


def pair(x, y):
    return f"{f6(x / 1920)} {f6(y / 1080)}"


def cover_geometry(r):
    """Badge / rating anchors for box layouts from cover ratio r = w/h."""
    g = {}
    # Box + Metadata: contain 768x576, anchored bottom-left at (888, 696)
    w = min(768, 576 * r); h = w / r
    g["badgeBoxMeta"] = pair(888 + w - 16, 696 - h + 16)
    # Box only: contain 912x744 centred at (1344, 492)
    w = min(912, 744 * r); h = w / r
    g["badgeBoxOnly"] = pair(1344 + w / 2 - 16, 492 - h / 2 + 16)
    g["ratingBoxOnly"] = pair(1344, 492 + h / 2 + 24)
    return g


def data_xml(colour, years, ratio, known=True):
    c = hex2rgb(colour)
    dim = tuple(v * 0.75 for v in c)                       # random-media tint
    tint = tuple(21 * 0.95 + v * 0.05 for v in c)          # game Color, list layouts: #1D1515 for SNES
    car = tuple(21 * 0.88 + v * 0.12 for v in c)          # carousels (Color): #271414 for SNES
    v = {
        "sysColor": colour.lstrip("#").upper(),
        "sysColorDim": rgb2hex(dim),
        "sysTint": rgb2hex(tint),
        "sysTintCarousel": rgb2hex(car),
        "nameTextOpacity": "0" if known else "1",
    }
    if years:
        nb = "\u00a0"  # non-breaking spaces survive XML whitespace trimming
        v.update({"sysYears": years + nb * 2 + "\u00b7" + nb * 2, "sysYearsPlain": years, "sysYearsOpacity": "1",
                  "sysCountOrigin": "0 0", "sysCountAlign": "left",
                  "sysCountPosCarousel": pair(360, 816)})
    else:
        v.update({"sysYears": "-", "sysYearsPlain": "-", "sysYearsOpacity": "0",
                  "sysCountOrigin": "0.5 0", "sysCountAlign": "center",
                  "sysCountPosCarousel": pair(360, 768)})
    v.update(cover_geometry(ratio))
    body = "\n".join(f"        <{k}>{val}</{k}>" for k, val in v.items())
    return f"<!-- Generated by tools/build_assets.py. Do not edit by hand. -->\n<theme>\n    <variables>\n{body}\n    </variables>\n</theme>\n"


def build_one(job):
    sysid, name, colour, args, out = job
    fbs = []
    for kind in ("logo", "controller", "console"):
        art, fb = build_art(sysid, name, kind, args)
        if fb:
            fbs.append(kind)
        save_webp(art, os.path.join(out, "art", kind, sysid + ".webp"))
        save_webp(tile_with(art, kind, colour), os.path.join(out, "tiles", kind, sysid + ".webp"))
        save_webp(tile_with(art, kind, None), os.path.join(out, "float", kind, sysid + ".webp"))
    return sysid, fbs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logos", required=True)
    ap.add_argument("--consoles", required=True)
    ap.add_argument("--controllers", required=True)
    ap.add_argument("--only", nargs="*", help="limit to these system ids")
    ap.add_argument("--skip-art", action="store_true", help="only rewrite data XML")
    args = ap.parse_args()

    colours = {r["system"]: r["colour"] for r in read_csv("colours.csv")}
    years = {r["system"]: r["years"] for r in read_csv("years.csv")}
    info = {r["system"]: r for r in read_csv("systems.csv")}

    out = os.path.join(ROOT, "systems")
    jobs = []
    for sysid, colour in sorted(colours.items()):
        if args.only and sysid not in args.only:
            continue
        meta = info.get(sysid, {})
        name = meta.get("name") or sysid
        ratio = float(meta.get("ratio") or 0.75)
        if sysid == "_default":
            xml = data_xml(colour, "", 0.75, known=False)
        else:
            xml = data_xml(colour, years.get(sysid, ""), ratio)
        os.makedirs(os.path.join(out, "data"), exist_ok=True)
        with open(os.path.join(out, "data", sysid + ".xml"), "w", encoding="utf-8") as f:
            f.write(xml)
        if not args.skip_art and sysid != "_default":
            jobs.append((sysid, name, colour, args, out))

    report = {"logo": [], "controller": [], "console": []}
    from multiprocessing import Pool
    with Pool(os.cpu_count() or 2) as pool:
        for sysid, fbs in pool.imap_unordered(build_one, jobs):
            for k in fbs:
                report[k].append(sysid)
            print("built", sysid, flush=True)
    report = {"fallback": {k: sorted(v) for k, v in report.items()}}

    if args.skip_art:
        print("done (data only)")
        return
    with open(os.path.join(TOOLS, "fallback-report.txt"), "w") as f:
        for k, l in report["fallback"].items():
            f.write(f"{k} ({len(l)} name fallbacks): {' '.join(l)}\n")
    print("done")


if __name__ == "__main__":
    main()

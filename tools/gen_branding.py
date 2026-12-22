# Voltkit: generates the pack's branding images (pixel-art logo, menu background, window icons).
# Shared by all editions; the edition decides the icon colours and the badge under the logo.
#
# Usage (from the instance folder):
#   python3 -I tools/gen_branding.py                   # config/fancymenu/assets/voltkit_*.png
#   python3 -I tools/gen_branding.py --page <folder>   # icon.png, banner.png and card.png for the
#                                                      # project page and launchers
#
# Everything is drawn at "pixel-art" resolution and scaled up with nearest-neighbour, so it
# stays crisp and matches Minecraft's look. The logo face uses the vanilla copper block texture.
import io, math, os, random, sys, zipfile
from PIL import Image, ImageDraw, ImageFilter

INSTANCE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(INSTANCE, "config", "fancymenu", "assets")
VANILLA_JAR = os.path.abspath(os.path.join(INSTANCE, "..", "..", "libraries",
                                           "net/minecraft/client/1.21.1/client-1.21.1.jar"))

# ---------------------------------------------------------------- logo --------------------------
GLYPHS = {
    "V": ["XX...XX", "XX...XX", "XX...XX", "XX...XX", ".XX.XX.", "..XXX..", "...X..."],
    "O": [".XXXXX.", "XX...XX", "XX...XX", "XX...XX", "XX...XX", "XX...XX", ".XXXXX."],
    "L": ["XX....", "XX....", "XX....", "XX....", "XX....", "XX....", "XXXXXX"],
    "T": ["XXXXXX", "..XX..", "..XX..", "..XX..", "..XX..", "..XX..", "..XX.."],
    "K": ["XX..XX", "XX.XX.", "XXXX..", "XXX...", "XXXX..", "XX.XX.", "XX..XX"],
    "I": ["XXXX", ".XX.", ".XX.", ".XX.", ".XX.", ".XX.", "XXXX"],
    "E": ["XXXXXX", "XX....", "XX....", "XXXXX.", "XX....", "XX....", "XXXXXX"],
    "X": ["XX..XX", "XX..XX", ".XXXX.", "..XX..", ".XXXX.", "XX..XX", "XX..XX"],
    "P": ["XXXXX.", "XX..XX", "XX..XX", "XXXXX.", "XX....", "XX....", "XX...."],
    "A": [".XXXX.", "XX..XX", "XX..XX", "XXXXXX", "XX..XX", "XX..XX", "XX..XX"],
    "N": ["XX...XX", "XXX..XX", "XXXX.XX", "XX.XXXX", "XX..XXX", "XX...XX", "XX...XX"],
    "D": ["XXXXX.", "XX..XX", "XX..XX", "XX..XX", "XX..XX", "XX..XX", "XXXXX."],
}
# a small lightning bolt that sits inside the hollow of the "O" (3 x 5 cells)
BOLT = ["..X", ".XX", "XXX", "XX.", "X.."]


def vanilla_texture(name):
    with zipfile.ZipFile(VANILLA_JAR) as z:
        return Image.open(io.BytesIO(z.read(f"assets/minecraft/textures/block/{name}.png"))).convert("RGB")


def shade(rgb, f):
    return tuple(max(0, min(255, int(c * f))) for c in rgb)


def make_logo(word="VOLTKIT", cell=20, depth=2, texture="copper_block", side=(140, 70, 42), bolt=True):
    tex = vanilla_texture(texture)
    cols = []
    bolt_at = None
    for i, ch in enumerate(word):
        g = GLYPHS[ch]
        if ch == "O" and bolt_at is None and bolt:
            bolt_at = len(cols)
        for x in range(len(g[0])):
            cols.append([row[x] == "X" for row in g])
        if i < len(word) - 1:
            cols.append([False] * 7)
    w_cells, h_cells = len(cols), 7
    face = [[cols[x][y] for x in range(w_cells)] for y in range(h_cells)]

    pad = cell  # room for outline
    W = w_cells * cell + 2 * pad
    H = (h_cells + depth) * cell + 2 * pad
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def cell_box(x, y, dy=0):
        x0 = pad + x * cell
        y0 = pad + (y + dy) * cell
        return [x0, y0, x0 + cell - 1, y0 + cell - 1]

    # extrusion (the dark "side" below each letter, like the Minecraft title)
    for dy in range(depth, 0, -1):
        for y in range(h_cells):
            for x in range(w_cells):
                if face[y][x]:
                    d.rectangle(cell_box(x, y, dy), fill=shade(side, 0.55 + 0.1 * (depth - dy)) + (255,))
    # face, textured with vanilla copper and shaded top-to-bottom
    for y in range(h_cells):
        f = 1.18 - 0.07 * y
        for x in range(w_cells):
            if face[y][x]:
                px = tex.getpixel(((x * 3 + y * 5) % 16, (y * 2 + x) % 16))
                d.rectangle(cell_box(x, y), fill=shade(px, f) + (255,))
                # bright top edge on cells that have nothing above them
                if y == 0 or not face[y - 1][x]:
                    b = cell_box(x, y)
                    d.rectangle([b[0], b[1], b[2], b[1] + max(1, cell // 6)], fill=shade(px, 1.45) + (255,))
    # lightning bolt on a dark recessed panel inside the "O"
    if bolt_at is not None:
        for by in range(5):
            for bx in range(3):
                d.rectangle(cell_box(bolt_at + 2 + bx, 1 + by), fill=(44, 22, 14, 255))
        for by, row in enumerate(BOLT):
            for bx, c in enumerate(row):
                if c == "X":
                    col = (255, 226, 92, 255) if bx + by < 5 else (240, 170, 50, 255)
                    d.rectangle(cell_box(bolt_at + 2 + bx, 1 + by), fill=col)
        b = cell_box(bolt_at + 4, 1)
        d.rectangle([b[0], b[1], b[2], b[1] + max(1, cell // 4)], fill=(255, 255, 230, 255))

    # dark outline around the whole shape
    alpha = img.split()[3]
    grown = alpha.filter(ImageFilter.MaxFilter(2 * (cell // 4) + 1))
    outline = Image.new("RGBA", img.size, (24, 12, 8, 255))
    outline.putalpha(grown)
    return Image.alpha_composite(outline, img)


# ---------------------------------------------------------------- background --------------------
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ridge(rng, w, base, amp, smooth):
    pts = [rng.uniform(-1, 1) for _ in range(w // smooth + 3)]
    out = []
    for x in range(w):
        i, t = divmod(x, smooth)
        t /= smooth
        t = t * t * (3 - 2 * t)
        out.append(int(base + amp * (pts[i] * (1 - t) + pts[i + 1] * t)))
    return out


def make_background(w=480, h=270, scale=4, seed=7):
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    # dusk sky
    top, mid, horizon = (12, 16, 36), (52, 46, 88), (226, 128, 70)
    for y in range(h):
        t = y / (h * 0.78)
        c = lerp(top, mid, min(1, t * 1.4)) if t < 0.7 else lerp(mid, horizon, min(1, (t - 0.7) / 0.3))
        d.line([(0, y), (w, y)], fill=c)
    for _ in range(140):
        x, y = rng.randrange(w), rng.randrange(int(h * 0.45))
        b = rng.choice([150, 190, 235])
        d.point((x, y), fill=(b, b, min(255, b + 15)))
    # far mountains, mid hills
    for layer, (col, base, amp, sm) in enumerate([((58, 58, 92), 190, 22, 40), ((38, 38, 62), 205, 12, 24)]):
        r = ridge(rng, w, base, amp, sm)
        for x in range(w):
            d.line([(x, r[x]), (x, h)], fill=col)
    # spruce silhouettes on the hills
    hill = ridge(random.Random(seed + 1), w, 212, 6, 30)
    for x in range(0, w, 3):
        if rng.random() < 0.35:
            th = rng.randint(6, 12)
            for k in range(th):
                half = max(0, (th - k) // 3)
                d.line([(x - half, hill[x] - k), (x + half, hill[x] - k)], fill=(24, 26, 40))
    ground_y = 230
    sil = (18, 19, 30)
    # factory complex
    fx = 250
    blocks = [(fx, 200, 70, 30), (fx + 70, 186, 46, 44), (fx + 116, 205, 60, 25), (fx + 176, 194, 40, 36)]
    for x0, y0, bw, bh in blocks:
        d.rectangle([x0, y0, x0 + bw, ground_y], fill=sil)
    for i in range(6):  # sawtooth roof
        x0 = fx + i * 11
        d.polygon([(x0, 200), (x0 + 11, 200), (x0 + 11, 193)], fill=sil)
    chimneys = [(fx + 78, 150), (fx + 92, 158), (fx + 190, 166)]
    for cx, cy in chimneys:
        d.rectangle([cx, cy, cx + 5, 200], fill=sil)
        d.rectangle([cx - 1, cy, cx + 6, cy + 2], fill=(28, 28, 42))
    # water tower
    d.rectangle([fx - 22, 178, fx - 6, 190], fill=sil)
    for lx in (fx - 20, fx - 9):
        d.line([(lx, 190), (lx, ground_y)], fill=sil)
    # lit windows
    for x0, y0, bw, bh in blocks:
        for wy in range(y0 + 5, ground_y - 4, 6):
            for wx in range(x0 + 4, x0 + bw - 3, 6):
                if rng.random() < 0.45:
                    d.rectangle([wx, wy, wx + 1, wy + 1], fill=rng.choice([(255, 200, 97), (255, 176, 72), (240, 220, 150)]))
    # power pylons with wires leading to the factory
    pylons = [(28, 150), (102, 158), (176, 166), (fx - 2, 176)]
    for px, py in pylons[:-1]:
        d.polygon([(px - 7, ground_y), (px - 1, py), (px + 1, py), (px + 7, ground_y)], outline=sil)
        for k in range(py + 6, ground_y, 8):
            t = (k - py) / (ground_y - py)
            half = int(1 + 6 * t)
            d.line([(px - half, k), (px + half, k + 6)], fill=sil)
            d.line([(px + half, k), (px - half, k + 6)], fill=sil)
        d.line([(px - 9, py + 4), (px + 9, py + 4)], fill=sil)
        d.line([(px - 6, py + 10), (px + 6, py + 10)], fill=sil)
    for (ax, ay), (bx, by) in zip(pylons, pylons[1:]):
        for off in (4, 10):
            for x in range(ax, min(bx, fx - 23) + 1):  # the last wire ends at the water tower
                t = (x - ax) / max(1, bx - ax)
                y = ay + off + (by - ay) * t + 9 * math.sin(math.pi * t)
                d.point((x, int(y)), fill=(30, 30, 46))
    # foreground with a railway
    d.rectangle([0, ground_y, w, h], fill=(13, 14, 22))
    rail_y = ground_y + 14
    for x in range(0, w, 6):
        d.rectangle([x, rail_y, x + 3, rail_y + 3], fill=(40, 30, 26))
    d.line([(0, rail_y), (w, rail_y)], fill=(70, 70, 80))
    d.line([(0, rail_y + 3), (w, rail_y + 3)], fill=(70, 70, 80))
    big = img.resize((w * scale, h * scale), Image.NEAREST).convert("RGBA")
    # smoke from the chimneys, soft and semi-transparent
    smoke = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(smoke)
    for cx, cy in chimneys:
        x, y, r = (cx + 2.5) * scale, cy * scale, 3 * scale
        for i in range(14):
            a = max(0, 120 - i * 8)
            sd.ellipse([x - r, y - r, x + r, y + r], fill=(150, 150, 170, a))
            x += scale * (2.5 + i * 0.4)
            y -= scale * (3.2 - i * 0.12)
            r += scale * 0.6
    smoke = smoke.filter(ImageFilter.GaussianBlur(scale * 2))
    big = Image.alpha_composite(big, smoke)
    # vignette + a darker band at the top so the logo and buttons stay readable
    vig = Image.new("L", big.size, 0)
    vd = ImageDraw.Draw(vig)
    W, H = big.size
    for i in range(60):
        a = int(150 * (1 - i / 60) ** 2)
        vd.rectangle([i * W // 120, i * H // 120, W - i * W // 120, H - i * H // 120], outline=a, width=max(1, W // 120))
    vig = vig.filter(ImageFilter.GaussianBlur(W // 40))
    dark = Image.new("RGBA", big.size, (5, 6, 12, 255))
    dark.putalpha(vig)
    big = Image.alpha_composite(big, dark)
    return big.convert("RGB")


# ---------------------------------------------------------------- icon --------------------------
# Same materials as the badges under the logo, so every edition is recognisable even at 16 px.
ICONS = {
    "lite": dict(texture="oxidized_copper", frame=(52, 110, 92), bolt=(255, 226, 92)),
    "standard": dict(texture="copper_block", frame=(140, 70, 42), bolt=(255, 226, 92)),
    # yellow would disappear on gold, so the Expanded bolt is electric blue
    "expanded": dict(texture="gold_block", frame=(170, 125, 25), bolt=(150, 235, 255)),
}


def make_icon(size, edition_name):
    # a "V" with the bolt, on a dark rounded tile with a frame in the edition's colour
    style = ICONS[edition_name]
    base = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    for inset, colour in ((0, style["frame"]), (1, (30, 22, 20))):
        lo, hi = inset, 15 - inset
        d.rectangle([lo + 1, lo + 1, hi - 1, hi - 1], fill=colour + (255,))
        d.rectangle([lo, lo + 2, hi, hi - 2], fill=colour + (255,))
        d.rectangle([lo + 2, lo, hi - 2, hi], fill=colour + (255,))
    tex = vanilla_texture(style["texture"])
    for y, row in enumerate(GLYPHS["V"]):
        for x, c in enumerate(row):
            if c == "X":
                px = tex.getpixel(((x * 3 + y * 5) % 16, (y * 2 + x) % 16))
                d.point((4 + x, 6 + y), fill=shade(px, 1.15 - 0.05 * y) + (255,))
    for x, y in [(11, 4), (10, 5), (9, 6), (10, 6), (11, 6), (10, 7), (9, 8)]:
        d.point((x, y), fill=style["bolt"] + (255,))
    return base.resize((size, size), Image.NEAREST)


# ---------------------------------------------------------------- buttons -----------------------
# Modern, flat Minecraft-style widgets. Drawn 1:1 in GUI pixels (vanilla button = 200 x 20) and
# used as nine-slice textures with a 3 px border, so any button size keeps crisp edges.
STYLES = {
    # light: like Bedrock Edition / the modern launcher - light face, dark label, 3D bottom edge
    "light": dict(
        outline=(30, 30, 31), label="#313233", label_hover="#1A1A1A", shadow=False,
        normal=dict(face=(208, 209, 212), top=(236, 237, 238), edge=(88, 88, 90)),
        hover=dict(face=(232, 233, 236), top=(255, 255, 255), edge=(231, 124, 86)),
        inactive=dict(face=(140, 141, 144), top=(160, 161, 164), edge=(70, 70, 72)),
    ),
    # dark: deep slate panels with a copper accent on hover
    "dark": dict(
        outline=(11, 12, 18), label="#EDEDF0", label_hover="#FFD2B0", shadow=True,
        normal=dict(face=(38, 42, 56), top=(62, 68, 88), edge=(21, 24, 33)),
        hover=dict(face=(58, 42, 36), top=(231, 124, 86), edge=(120, 58, 36)),
        inactive=dict(face=(26, 28, 36), top=(34, 37, 48), edge=(18, 20, 26)),
    ),
}


# glass: flat translucent panels like Sodium's video settings, Iris or Jade tooltips (the default)
GLASS = dict(
    label_hover="#FFD9BF",
    normal=dict(fill=(8, 10, 16, 150), border=(255, 255, 255, 38), accent=None),
    hover=dict(fill=(48, 50, 62, 185), border=(231, 124, 86, 255), accent=(231, 124, 86, 255)),
    inactive=dict(fill=(8, 10, 16, 95), border=(255, 255, 255, 16), accent=None),
)


def make_glass(state, w, h):
    c = GLASS[state]
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], fill=c["border"])
    d.rectangle([1, 1, w - 2, h - 2], fill=c["fill"])
    if c["accent"]:  # a slightly stronger line at the bottom, like a focus underline
        d.line([(1, h - 2), (w - 2, h - 2)], fill=c["accent"])
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:  # softened corners
        d.point((x, y), fill=(0, 0, 0, 0))
    return img


def make_button(style, state, w=200, h=20):
    if style == "glass":
        return make_glass(state, w, h)
    s = STYLES[style]
    c = s[state]
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], fill=s["outline"] + (255,))
    d.rectangle([1, 1, w - 2, h - 2], fill=c["face"] + (255,))
    d.line([(1, 1), (w - 2, 1)], fill=c["top"] + (255,))
    d.rectangle([1, h - 3, w - 2, h - 2], fill=c["edge"] + (255,))
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:  # softened corners
        d.point((x, y), fill=(0, 0, 0, 0))
    return img


def make_slider_handle(style, state, w=8, h=20):
    if style == "glass":  # a light bar that stands out on the translucent track
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        col = {"normal": (225, 226, 232, 230), "hover": (231, 124, 86, 255), "inactive": (120, 122, 130, 160)}[state]
        d.rectangle([1, 0, w - 2, h - 1], fill=col)
        d.rectangle([0, 1, w - 1, h - 2], fill=col)
        return img
    return make_button(style, "hover" if state == "hover" else ("inactive" if state == "inactive" else "normal"), w, h)


def write_buttons(style, out=OUT):
    for state in ("normal", "hover", "inactive"):
        make_button(style, state).save(os.path.join(out, f"voltkit_button_{state}.png"))
        make_slider_handle(style, state).save(os.path.join(out, f"voltkit_slider_handle_{state}.png"))
    make_button(style, "normal" if style == "glass" else "inactive").save(os.path.join(out, "voltkit_slider_background.png"))


# ---------------------------------------------------------------- title layout panel ------------
def make_side_panel(w=270, h=16):
    # dark gradient behind the left-hand menu column; stretched to screen height in the layout
    img = Image.new("RGBA", (w, h))
    for x in range(w):
        t = x / (w - 1)
        a = int(200 * (1 - t) ** 1.6)
        for y in range(h):
            img.putpixel((x, y), (8, 9, 16, a))
    return img


def edition():
    """VOLTKIT_EDITION=lite|standard|expanded, otherwise Lite when IC2 isn't installed (same rule as
    gen_quests.py) and Expanded when Immersive Engineering is (it is only in Expanded)."""
    e = os.environ.get("VOLTKIT_EDITION")
    if e:
        return e
    mods = os.listdir(os.path.join(INSTANCE, "mods"))
    if any(f.startswith("ImmersiveEngineering-") for f in mods):
        return "expanded"
    return "standard" if any(f.startswith("ic2-") for f in mods) else "lite"


# "LITE" / "EXPANDED" badge under the logo: same pixel style, own metal so the editions differ at first sight
BADGES = {
    "lite": dict(word="LITE", depth=1, texture="oxidized_copper", side=(52, 110, 92), bolt=False),
    "expanded": dict(word="EXPANDED", depth=1, texture="gold_block", side=(150, 110, 20), bolt=False),
}
BADGE_LOADING_X = {"lite": 63, "expanded": 1}  # right-aligned with the logo


def make_banner(edition_name, gui=4):
    """The loading screen without its progress bar, at GUI scale 4 on 1920 x 1080.
    Offsets from the screen centre are the ones in customization/voltkit_loading.txt."""
    img = make_background().convert("RGBA")
    cx, cy = img.width // 2, img.height // 2
    img.alpha_composite(make_logo(cell=5 * gui), (cx - 125 * gui, cy - 45 * gui))
    if edition_name in BADGES:
        badge = make_logo(cell=2 * gui, **BADGES[edition_name])
        img.alpha_composite(badge, (cx + BADGE_LOADING_X[edition_name] * gui, cy - 5 * gui))
    return img.convert("RGB")


def write_page_images(folder, edition_name):
    os.makedirs(folder, exist_ok=True)
    make_icon(512, edition_name).save(os.path.join(folder, "icon.png"))
    banner = make_banner(edition_name)
    banner.save(os.path.join(folder, "banner.png"), optimize=True)
    # ATLauncher stretches instance images to 2:1, so give it exactly that: the banner without its bottom edge
    card = banner.crop((0, 0, banner.width, banner.width // 2)).resize((960, 480), Image.NEAREST)
    card.save(os.path.join(folder, "card.png"), optimize=True)
    print("written to", folder)


def main():
    name = edition()
    if "--page" in sys.argv:
        write_page_images(sys.argv[sys.argv.index("--page") + 1], name)
        return
    os.makedirs(OUT, exist_ok=True)
    style = os.environ.get("VOLTKIT_BUTTON_STYLE", "glass")  # glass (default), dark or light
    write_buttons(style)
    make_side_panel().save(os.path.join(OUT, "voltkit_side_panel.png"))
    make_logo().save(os.path.join(OUT, "voltkit_logo.png"))  # large, for sharing
    # menu version: one logo pixel = one GUI pixel, so the game only ever scales it by whole numbers
    make_logo(cell=5).save(os.path.join(OUT, "voltkit_logo_gui.png"))
    if name in BADGES:
        make_logo(cell=20, **BADGES[name]).save(os.path.join(OUT, f"voltkit_{name}_badge.png"))
        make_logo(cell=2, **BADGES[name]).save(os.path.join(OUT, f"voltkit_{name}_badge_gui.png"))
    make_background().save(os.path.join(OUT, "voltkit_background.png"))
    for s in (16, 32, 48, 128, 256):
        make_icon(s, name).save(os.path.join(OUT, f"voltkit_icon_{s}.png"))
    print(f"{name}: written to {OUT}")


if __name__ == "__main__":
    main()

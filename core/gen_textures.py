# Voltkit Core: generates the EU/FE converter overlay textures (pixel art, drawn on top of IC2's
# machine casing texture, which the models only reference).
# Usage: python3 -I gen_textures.py   (writes src/main/resources/assets/voltkit/textures/block/)
from PIL import Image
import os
GOLD = [(255, 226, 110), (240, 190, 40), (190, 140, 20)]   # highlight, base, shade (IC2 EU gold)
RED = [(255, 110, 90), (200, 30, 20), (130, 15, 10)]        # redstone / FE
DARK, EDGE, WHITE = (30, 30, 30), (60, 60, 60), (245, 245, 245)

def overlay(source, target):
    """Same picture on every side face: source colour at the bottom, target colour at the top and a
    white arrow pointing up (a horizontal arrow would point the other way on the opposite face)."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    # cable terminals to the four edges (IC2 style)
    for i in range(0, 3):
        for j in (7, 8):
            px[i, j] = px[15 - i, j] = px[j, i] = px[j, 15 - i] = DARK + (255,)
    # dark panel 10x10 at 3..12
    for x in range(3, 13):
        for y in range(3, 13):
            px[x, y] = (EDGE if x in (3, 12) or y in (3, 12) else DARK) + (255,)
    # two colour halves 4..11: target on top, source at the bottom
    for x in range(4, 12):
        for y in range(4, 12):
            pal = target if y < 8 else source
            c = pal[0] if x == 4 else pal[2] if x == 11 else pal[1]
            px[x, y] = c + (255,)
    # arrow pointing up: shaft x=7..8 y=6..10, head rows y=5 (x 6..9) and y=6 (x 5..10)
    for y in range(6, 11):
        for x in (7, 8):
            px[x, y] = WHITE + (255,)
    for y, xs in ((4, (7, 8)), (5, range(6, 10)), (6, range(5, 11))):
        for x in xs:
            px[x, y] = WHITE + (255,)
    return im

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src/main/resources/assets/voltkit/textures/block")
overlay(GOLD, RED).save(f"{out}/eu_to_fe_converter_overlay.png")
overlay(RED, GOLD).save(f"{out}/fe_to_eu_converter_overlay.png")

import json, math, os
from PIL import Image, ImageDraw

JSON_PATH = "devgarden/garden.json"
OUT_GIF = "devgarden/garden-cyber.gif"
W, H = 384, 240
FRAMES = 16

data = {}
if os.path.exists(JSON_PATH):
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

prog = data.get("progression", {})
totals = data.get("activity", {}).get("totals", {})
commits = int(totals.get("commits", 97))
repos = int(totals.get("ownedRepos", 3))
level = int(prog.get("level", 16))
stage = int(prog.get("stage", 2))

# Fixed cyber palette (no alpha-blend quantization artifacts)
BG_TOP = (9, 11, 26)
BG_MID = (22, 16, 48)
SCANLINE = (14, 18, 38)
GRID_PINK = (165, 34, 118)
GRID_CYAN = (24, 130, 155)
ISO_TOP = (20, 42, 62)
ISO_LEFT = (15, 23, 44)
ISO_RIGHT = (9, 14, 29)
NEON_CYAN = (45, 235, 220)
NEON_PINK = (245, 66, 155)
POND_FILL = (16, 96, 156)
POND_RIM = (90, 245, 235)
HUD_BG = (11, 15, 30)
HUD_TEXT = (140, 250, 240)

frames = []
for t in range(FRAMES):
    phase = (2 * math.pi * t) / FRAMES
    img = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(img)

    # Smooth-ish cyber sky bands
    for y in range(0, 148, 4):
        mix = y / 148.0
        r = int(BG_TOP[0] + (BG_MID[0] - BG_TOP[0]) * mix)
        g = int(BG_TOP[1] + (BG_MID[1] - BG_TOP[1]) * mix)
        b = int(BG_TOP[2] + (BG_MID[2] - BG_TOP[2]) * mix)
        d.rectangle([0, y, W, y + 3], fill=(r, g, b))

    # Subtle scanlines
    for y in range(0, H, 4):
        d.line([(0, y), (W, y)], fill=SCANLINE)

    # Perspective-ish synthwave grid below horizon
    horizon = 148
    d.line([(0, horizon), (W, horizon)], fill=NEON_PINK, width=2)
    for i in range(-10, 11):
        top_x = W // 2 + i * 22
        bot_x = W // 2 + i * 56
        d.line([(top_x, horizon), (bot_x, H)], fill=GRID_PINK, width=1)
    for row in range(1, 7):
        y = horizon + int((row ** 1.65) * 3.1)
        if y < H:
            d.line([(0, y), (W, y)], fill=GRID_CYAN, width=1)

    bob = int(round(math.sin(phase) * 2))
    ox, oy = 96, 46 + bob

    # Floating isometric island
    poly_top = [(ox + 96, oy + 22), (ox + 196, oy + 72), (ox + 96, oy + 124), (ox - 4, oy + 72)]
    poly_left = [(ox - 4, oy + 72), (ox + 96, oy + 124), (ox + 96, oy + 164), (ox - 4, oy + 114)]
    poly_right = [(ox + 96, oy + 124), (ox + 196, oy + 72), (ox + 196, oy + 114), (ox + 96, oy + 164)]

    d.polygon(poly_left, fill=ISO_LEFT)
    d.polygon(poly_right, fill=ISO_RIGHT)
    d.polygon(poly_top, fill=ISO_TOP)
    d.line(poly_top + [poly_top[0]], fill=NEON_CYAN, width=2)

    # Subtle circuit traces on island top
    d.line([(ox + 44, oy + 74), (ox + 92, oy + 98)], fill=GRID_CYAN, width=1)
    d.line([(ox + 92, oy + 98), (ox + 118, oy + 85)], fill=GRID_CYAN, width=1)

    # Glowing cyber pond
    d.ellipse([ox + 110, oy + 74, ox + 162, oy + 102], fill=POND_FILL, outline=POND_RIM, width=2)

    # Stylized cyber trees / spires (scaled by repo count)
    spots = [(ox + 56, oy + 66), (ox + 96, oy + 50), (ox + 132, oy + 60)]
    for i in range(min(max(repos, 1), len(spots))):
        nx, ny = spots[i]
        sway = int(round(math.sin(phase + i * 1.1) * 1.5))
        # Trunk
        d.rectangle([nx - 2, ny - 16, nx + 2, ny], fill=(95, 65, 110))
        # Pixel canopy clusters
        canopy = NEON_PINK if i == 1 else NEON_CYAN
        d.rectangle([nx - 8 + sway, ny - 26, nx + 8 + sway, ny - 14], fill=canopy)
        d.rectangle([nx - 5 + sway, ny - 30, nx + 5 + sway, ny - 24], fill=(175, 255, 248) if i != 1 else (255, 155, 210))

    # Drifting neon motes
    for k in range(min(14, max(6, commits // 8))):
        fx = (k * 41 + t * 7) % W
        fy = 36 + ((k * 23 + int(math.sin(phase + k) * 10)) % 108)
        col = NEON_CYAN if k % 2 == 0 else NEON_PINK
        d.rectangle([fx, fy, fx + 2, fy + 2], fill=col)

    # Clean dark HUD pill
    d.rectangle([10, 10, 218, 28], fill=HUD_BG, outline=NEON_PINK, width=1)
    d.text((18, 15), f"CYBER  LV.{level}  STG.{stage}  {commits}C", fill=HUD_TEXT)

    frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=64, dither=Image.Dither.NONE))

frames[0].save(
    OUT_GIF,
    save_all=True,
    append_images=frames[1:],
    duration=110,
    loop=0,
    optimize=True,
)
print(f"Updated {OUT_GIF} ({os.path.getsize(OUT_GIF)} bytes)")

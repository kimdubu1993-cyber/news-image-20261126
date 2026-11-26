import os
import struct
import zlib

W = 1024
H = 1024

# Colors (R, G, B)
NAVY = (10, 26, 54)
NAVY2 = (16, 42, 82)
PAPER = (246, 243, 234)
INK = (18, 22, 34)
WHITE = (255, 255, 255)
RED = (206, 32, 41)
GOLD = (245, 178, 27)
TEAL = (0, 150, 150)
ORANGE = (238, 110, 30)
PURPLE = (110, 70, 180)
GREEN = (34, 150, 80)
SKY = (70, 160, 230)
GREY = (120, 130, 145)
DARKGREY = (60, 66, 80)
CREAM = (255, 250, 235)
LIGHT = (232, 236, 242)

px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = c[0]
        px[i + 1] = c[1]
        px[i + 2] = c[2]


def rect(x0, y0, x1, y1, c):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    for y in range(y0, y1):
        base = y * W * 3
        for x in range(x0, x1):
            i = base + x * 3
            px[i] = c[0]
            px[i + 1] = c[1]
            px[i + 2] = c[2]


def frame(x0, y0, x1, y1, c, t):
    rect(x0, y0, x1, y0 + t, c)
    rect(x0, y1 - t, x1, y1, c)
    rect(x0, y0, x0 + t, y1, c)
    rect(x1 - t, y0, x1, y1, c)


def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx = x - cx
            dy = y - cy
            if dx * dx + dy * dy <= r * r:
                set_px(x, y, c)


def tri(x0, y0, x1, y1, x2, y2, c):
    minx = min(x0, x1, x2)
    maxx = max(x0, x1, x2)
    miny = min(y0, y1, y2)
    maxy = max(y0, y1, y2)
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if den == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / den
            b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / den
            g = 1.0 - a - b
            if a >= 0 and b >= 0 and g >= 0:
                set_px(x, y, c)


# 5x7 bitmap font. Each glyph: 7 rows of 5 bits (MSB = leftmost).
FONT = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1E, 0x09, 0x09, 0x09, 0x09, 0x09, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "X": [0x11, 0x0A, 0x04, 0x04, 0x04, 0x0A, 0x11],
    "Y": [0x11, 0x0A, 0x04, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ",": [0, 0, 0, 0, 0x0C, 0x04, 0x08],
    "!": [0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04],
    "?": [0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04],
    "-": [0, 0, 0, 0x1F, 0, 0, 0],
    "+": [0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0],
    "%": [0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    "/": [0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
}


def text_w(s, scale):
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (0x10 >> col):
                    rect(cx + col * scale, y + row * scale,
                         cx + (col + 1) * scale, y + (row + 1) * scale, c)
        cx += 6 * scale
    return cx


def draw_text_center(cx, y, s, scale, c):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def draw_text_bold(x, y, s, scale, c):
    draw_text(x, y, s, scale, c)
    draw_text(x + max(1, scale // 2), y, s, scale, c)


def wrap(s, max_chars):
    words = s.split()
    lines = []
    cur = ""
    for w in words:
        cand = w if not cur else cur + " " + w
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(x, y, lines, scale, c, gap=6):
    yy = y
    for ln in lines:
        draw_text_bold(x, yy, ln, scale, c)
        yy += 7 * scale + gap
    return yy


# ---------- icons (simple bold shapes) ----------

def icon_bars(x, y, c1, c2, c3):
    rect(x, y + 60, x + 26, y + 110, c1)
    rect(x + 36, y + 35, x + 62, y + 110, c2)
    rect(x + 72, y + 5, x + 98, y + 110, c3)
    rect(x - 6, y + 110, x + 104, y + 118, INK)
    tri(x + 60, y - 18, x + 105, y - 18, x + 82, y + 2, RED)


def icon_jet(x, y):
    tri(x + 10, y + 55, x + 110, y + 30, x + 110, y + 60, DARKGREY)
    rect(x + 95, y + 30, x + 112, y + 62, DARKGREY)
    tri(x + 45, y + 52, x + 75, y + 52, x + 60, y + 85, GREY)
    tri(x + 100, y + 32, x + 118, y + 12, x + 118, y + 34, RED)
    circle(x + 30, y + 48, 6, SKY)
    rect(x + 5, y + 95, x + 115, y + 103, GOLD)


def icon_fire(x, y):
    tri(x + 55, y, x + 15, y + 95, x + 95, y + 95, ORANGE)
    tri(x + 55, y + 30, x + 30, y + 95, x + 80, y + 95, GOLD)
    tri(x + 55, y + 58, x + 42, y + 95, x + 68, y + 95, RED)
    rect(x + 5, y + 100, x + 105, y + 112, DARKGREY)
    rect(x + 15, y + 88, x + 35, y + 102, INK)
    rect(x + 70, y + 88, x + 92, y + 102, INK)


def icon_scales(x, y):
    rect(x + 52, y + 10, x + 62, y + 95, DARKGREY)
    rect(x + 5, y + 18, x + 110, y + 26, DARKGREY)
    rect(x + 35, y + 95, x + 80, y + 105, DARKGREY)
    tri(x + 12, y + 26, x + 2, y + 55, x + 22, y + 55, GOLD)
    rect(x, y + 55, x + 24, y + 62, GOLD)
    tri(x + 102, y + 26, x + 92, y + 55, x + 112, y + 55, GOLD)
    rect(x + 90, y + 55, x + 114, y + 62, GOLD)
    circle(x + 57, y + 12, 8, RED)


def icon_rocket(x, y):
    tri(x + 55, y, x + 35, y + 35, x + 75, y + 35, RED)
    rect(x + 35, y + 35, x + 75, y + 85, WHITE)
    frame(x + 35, y + 35, x + 75, y + 85, DARKGREY, 4)
    circle(x + 55, y + 55, 9, SKY)
    tri(x + 35, y + 70, x + 15, y + 95, x + 35, y + 95, RED)
    tri(x + 75, y + 70, x + 95, y + 95, x + 75, y + 95, RED)
    tri(x + 55, y + 118, x + 42, y + 88, x + 68, y + 88, ORANGE)


def icon_blast(x, y):
    circle(x + 55, y + 35, 24, GREY)
    circle(x + 35, y + 50, 16, GREY)
    circle(x + 75, y + 50, 16, GREY)
    rect(x + 48, y + 55, x + 62, y + 95, GREY)
    circle(x + 55, y + 100, 18, ORANGE)
    rect(x + 5, y + 108, x + 105, y + 116, INK)


def icon_storm(x, y):
    circle(x + 40, y + 35, 22, SKY)
    circle(x + 70, y + 35, 22, SKY)
    rect(x + 18, y + 35, x + 92, y + 55, SKY)
    for i in range(4):
        xx = x + 22 + i * 20
        rect(xx, y + 68, xx + 6, y + 92, NAVY2)
    tri(x + 58, y + 62, x + 44, y + 88, x + 58, y + 88, GOLD)
    tri(x + 52, y + 84, x + 40, y + 110, x + 60, y + 110, GOLD)


# ---------- layout ----------

def icon_book(x, y):
    rect(x + 12, y + 12, x + 98, y + 100, WHITE)
    frame(x + 12, y + 12, x + 98, y + 100, INK, 5)
    rect(x + 50, y + 12, x + 58, y + 100, RED)
    rect(x + 22, y + 28, x + 44, y + 34, NAVY2)
    rect(x + 22, y + 44, x + 44, y + 50, NAVY2)
    rect(x + 22, y + 60, x + 44, y + 66, NAVY2)
    rect(x + 66, y + 28, x + 88, y + 34, NAVY2)
    rect(x + 66, y + 44, x + 88, y + 50, NAVY2)
    rect(x + 66, y + 60, x + 88, y + 66, NAVY2)
    circle(x + 55, y + 84, 7, GOLD)


def panel(x, y, w, h, cat, catc, headline, sub, icon_fn):
    rect(x, y, x + w, y + h, WHITE)
    frame(x, y, x + w, y + h, INK, 4)
    rect(x, y, x + w, y + 40, catc)
    draw_text_bold(x + 14, y + 6, cat, 4, WHITE)
    icon_fn(x + w - 128, y + 54)
    lines = wrap(headline, 13)
    yy = draw_lines(x + 16, y + 50, lines[:2], 4, INK, gap=5)
    for ln in wrap(sub, 17)[:2]:
        draw_text(x + 16, yy + 6, ln, 3, DARKGREY)
        yy += 7 * 3 + 4


def main():
    rect(0, 0, W, H, NAVY)
    # Masthead
    rect(0, 0, W, 150, NAVY2)
    rect(0, 150, W, 158, GOLD)
    draw_text_center(512, 18, "WORLD NEWS", 11, WHITE)
    draw_text_center(512, 102, "THURSDAY 26 NOVEMBER 2026", 4, GOLD)
    # Date badge, top-right corner
    rect(908, 14, 1006, 92, RED)
    frame(908, 14, 1006, 92, WHITE, 4)
    draw_text_center(957, 24, "26", 6, WHITE)
    draw_text_center(957, 70, "NOV", 2, WHITE)

    # Lead story
    lx, ly, lw, lh = 24, 176, 976, 214
    rect(lx, ly, lx + lw, ly + lh, CREAM)
    frame(lx, ly, lx + lw, ly + lh, INK, 5)
    rect(lx, ly, lx + lw, ly + 44, RED)
    draw_text_bold(lx + 16, ly + 8, "LEAD STORY - WORLD ECONOMY", 4, WHITE)
    draw_text_bold(lx + lw - 150, ly + 8, "TRADE", 4, GOLD)
    icon_bars(lx + lw - 190, ly + 72, TEAL, GOLD, RED)
    draw_lines(lx + 20, ly + 54, ["US PROPOSES NEW", "TARIFFS ON 14", "PARTNERS"], 5, INK, gap=6)
    draw_text(lx + 20, ly + 182, "CHINA HIT HARDEST IN FACTORY PLAN", 3, DARKGREY)

    # Grid: 2 columns x 3 rows
    gx = [24, 516]
    gy = [402, 600, 798]
    gw, gh = 484, 194
    panel(gx[0], gy[0], gw, gh, "WAR - UKRAINE", DARKGREY,
          "UKRAINE HITS 5 WARPLANES",
          "SAVASLEYKA AIR BASE HIT", icon_jet)
    panel(gx[1], gy[0], gw, gh, "DISASTER - EGYPT", ORANGE,
          "CAIRO TANKER FIRE KILLS 31",
          "RING ROAD, 21 INJURED", icon_fire)
    panel(gx[0], gy[1], gw, gh, "US COURTS", PURPLE,
          "BIRTHRIGHT ORDER BLOCKED",
          "SECOND JUDGE RULES NO", icon_scales)
    panel(gx[1], gy[1], gw, gh, "INDIA", TEAL,
          "CONSTITUTION DAY IN INDIA",
          "PREAMBLE READ NATIONWIDE", icon_book)
    panel(gx[0], gy[2], gw, gh, "US - IOWA", GREEN,
          "IOWA BLAST ALL-CLEAR",
          "ZERO AIRBORNE LEAD", icon_blast)
    panel(gx[1], gy[2], gw, gh, "WEATHER - USA", SKY,
          "STORM DELAYS MACY'S PARADE",
          "PARADE MOVED TO SATURDAY", icon_storm)

    # Footer
    rect(0, 1000, W, 1024, GOLD)
    draw_text_center(512, 1005, "26 NOVEMBER 2026 - ONE DAY, ONE IMAGE", 2, INK)

    # Encode PNG (RGB, filter 0 per row)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b"")

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()

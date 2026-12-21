import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 576
PALETTE = {
    "darkblue": (43, 74, 122), "blue": (40, 90, 160),
    "cream": (245, 232, 213), "red": (220, 40, 40),
    "orange": (230, 140, 50), "tan": (210, 180, 140),
    "white": (245, 245, 245),
}
OL = (0, 0, 0)

def wrap(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.getlength(test) <= max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--bg", default="orange")
    ap.add_argument("--accent", default="red")
    ap.add_argument("--out", default="frames/diagram_001.png")
    a = ap.parse_args()
    bg = PALETTE.get(a.bg.lower(), PALETTE["orange"])
    accent = PALETTE.get(a.accent.lower(), PALETTE["red"])
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    fnt = None
    for fp in ["arialbd.ttf", r"C:\Windows\Fonts\arialbd.ttf"]:
        try:
            fnt = ImageFont.truetype(fp, 56); break
        except Exception:
            pass
    if fnt is None: fnt = ImageFont.load_default()
    light_bg = a.bg.lower() in ("white", "cream")
    fill = OL if light_bg else accent
    lines = wrap(a.text, fnt, W - 120)
    lh = fnt.size + 16
    y = (H - lh * len(lines)) // 2
    for ln in lines:
        w = fnt.getlength(ln)
        x = (W - w) // 2
        for dx, dy in [(0,0),(2,0),(0,2),(2,2)]:
            d.text((x+dx, y+dy), ln, font=fnt, fill=OL)
        d.text((x+1, y+1), ln, font=fnt, fill=fill)
        y += lh
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    img.save(a.out)
    print("SAVED", a.out, img.size)

if __name__ == "__main__":
    main()

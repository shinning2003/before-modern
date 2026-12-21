#!/usr/bin/env python3
"""
Before Modern — YouTube Shorts Creator v5
Creates 5 Shorts from Video 5: "How Did Ancient Humans Keep Babies Alive?"
Output: 1080x1920 vertical mp4 with dark background + bold text overlay.
Same pipeline as v4 (proven for videos 1-4): extract segment, scale+pad, drawtext.
Source: D:\\Before Modern\\videos\\05 - Babies\\How Did Ancient Humans Keep Babies Alive.mp4 (591.27s)
Cut points chosen on REAL silence gaps (ffmpeg silencedetect, -30dB/0.30s) so each
short opens and closes on a complete spoken sentence (v1-v4 used round numbers and
could cut mid-sentence).
"""

import subprocess
import os
import shutil

VIDEOS_DIR = os.path.abspath(r"D:\Before Modern\videos")
OUT_DIR = os.path.abspath(r"D:\Before Modern\shorts")
FONT = "impact.ttf"  # Relative path — copied to OUT_DIR, no colon issues
BG_COLOR = "0x1A1A1A"
ACCENT_COLOR = "0xF27B2B"

os.makedirs(OUT_DIR, exist_ok=True)

# Ensure font exists locally
font_src = r"C:\Windows\Fonts\impact.ttf"
font_dst = os.path.join(OUT_DIR, FONT)
if not os.path.exists(font_dst):
    shutil.copy2(font_src, font_dst)
    print(f"Copied font to {font_dst}")

def run(cmd, desc="", timeout=300):
    print(f"\n  -> {desc}")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=OUT_DIR)
    if r.returncode != 0:
        err = r.stderr[-400:] if r.stderr else "unknown"
        print(f"    ERROR: {err}")
        return False
    print(f"    OK")
    return True

def esc(t):
    """Escape text for drawtext — strip apostrophes, escape special filter chars."""
    return t.replace("'", "").replace(":", "\\:").replace("[", "\\[").replace("]", "\\]")

def make_short(inp, start, dur, name, l1, l2=None):
    """Extract segment, convert to vertical 1080x1920 with text overlay."""
    tmp = f"_{name}.mp4"
    out = f"{name}.mp4"

    # Step 1: Extract segment from source
    c1 = ["ffmpeg", "-y",
          "-ss", str(start), "-i", inp,
          "-t", str(dur),
          "-c:v", "libx264", "-preset", "fast", "-crf", "22",
          "-c:a", "aac", "-b:a", "96k",
          "-avoid_negative_ts", "1",
          tmp]
    if not run(c1, f"Extract {name} ({start}s +{dur}s)"):
        return False

    # Step 2: Scale, pad, add text overlays
    vf = f"scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}"
    vf += f",drawtext=text='{esc(l1)}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-260:box=1:boxcolor=black@0.7:boxborderw=15"
    if l2:
        vf += f",drawtext=text='{esc(l2)}':fontfile={FONT}:fontsize=40:fontcolor={ACCENT_COLOR}:x=(w-text_w)/2:y=h-180:box=1:boxcolor=black@0.6:boxborderw=10"

    c2 = ["ffmpeg", "-y", "-i", tmp, "-vf", vf,
          "-c:v", "libx264", "-preset", "fast", "-crf", "23",
          "-c:a", "aac", "-b:a", "96k", "-pix_fmt", "yuv420p",
          out]
    if not run(c2, f"Shorts: {name}"):
        return False

    if os.path.exists(os.path.join(OUT_DIR, tmp)):
        os.remove(os.path.join(OUT_DIR, tmp))
    sz = os.path.getsize(os.path.join(OUT_DIR, out)) / 1024 / 1024
    print(f"    Saved: {name}.mp4 ({sz:.1f} MB)")
    return True


ok, fail = 0, 0

# == VIDEO 5: How Did Ancient Humans Keep Babies Alive ==
print("\n" + "=" * 50 + "\nVIDEO 5: Babies\n" + "=" * 50)
v5 = os.path.join(VIDEOS_DIR, "05 - Babies", "How Did Ancient Humans Keep Babies Alive.mp4")
# (start, dur) tuned to silencedetect gaps on the final render (591.27s):
#   1: 82.0 -> 148.8   "let's start with the honest math..." ... "infant mortality is under one percent."
#      = 26.8% IMR, 1 in 4 die in year one, 48.8% before puberty, disease = 70-80% of deaths. Shock lever.
#   2: 179.7 -> 249.9  "a hunter-gatherer mother doesn't put the baby down. she wears it." ...
#      "...if a predator comes, you're already running."  Sling, skin-to-skin, on-demand feeding. Payoff lever.
#   3: 264.9 -> 332.7  "when !Kung babies cried, 90% got an immediate response..." ... "it takes a village
#      isn't a slogan, it's literally how our species survived."  Cooperative breeding. Myth-bust lever.
#   4: 387.0 -> 458.3  "but there's a problem: breastmilk runs out of steam..." ... "chewed food was
#      baby's first vaccine."  Premastication. Visceral lever.
#   5: 463.9 -> 527.1  "you might be thinking: this is all about surviving. where's the love?" ...
#      "...that's humanity, thirty-one thousand years old."  Krems-Wachtberg twin burial. Emotional lever.
items_v5 = [
    (82.0, 66.8, "v5_01_half_died", "1 IN 4 BABIES DIED", "Before their first birthday"),
    (179.7, 70.2, "v5_02_babywearing", "A CARRIED BABY IS A SAFE BABY", "No crib. No formula. No heating."),
    (264.9, 67.8, "v5_03_takes_a_village", "IT TAKES A VILLAGE", "Not a slogan. Literal biology."),
    (387.0, 71.3, "v5_04_chewed_food", "CHEWED FOOD. MOUTH TO MOUTH.", "Your first vaccine"),
    (463.9, 63.2, "v5_05_twin_burial", "TWIN BABIES, BURIED WITH LOVE", "31,000 years ago"),
]
for item in items_v5:
    if make_short(v5, *item):
        ok += 1
    else:
        fail += 1

print(f"\n{'='*50}\nRESULT: {ok} OK, {fail} FAILED\n{'='*50}")

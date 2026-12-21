#!/usr/bin/env python3
"""
Before Modern — YouTube Shorts Creator v3
Creates 20 Shorts (5 per video) from 4 long-form videos.
Output: 1080x1920 vertical mp4 with dark background + bold text overlay.
"""

import subprocess
import os

VIDEOS_DIR = r"D:\Before Modern\videos"
OUT_DIR = r"D:\Before Modern\shorts"
FONT = os.path.join(OUT_DIR, "impact.ttf").replace("\\", "/").replace(":", "\\:")
BG_COLOR = "0x1A1A1A"
ACCENT_COLOR = "0xF27B2B"

os.makedirs(OUT_DIR, exist_ok=True)

def run(cmd, desc="", timeout=300):
    print(f"\n  -> {desc}")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        err = r.stderr[-400:] if r.stderr else "unknown"
        print(f"    ERROR: {err}")
        return False
    print(f"    OK")
    return True

def esc(t):
    """Escape text for drawtext — handle single quotes and special chars."""
    return t.replace("'", "").replace(":", "\\:").replace("[", "\\[").replace("]", "\\]")

def make_short(inp, start, dur, name, l1, l2=None):
    tmp = os.path.join(OUT_DIR, f"_{name}.mp4")
    out = os.path.join(OUT_DIR, f"{name}.mp4")
    
    # Extract
    c1 = ["ffmpeg","-y","-ss",str(start),"-i",inp,"-t",str(dur),
          "-c:v","libx264","-preset","fast","-crf","22",
          "-c:a","aac","-b:a","96k","-avoid_negative_ts","1",tmp]
    if not run(c1, f"Extract {name} ({start}s)"):
        return False
    
    # Vertical format: scale1080 then pad to 1080x1920 on dark bg
    vf = f"scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}"
    
    # Text: main line in white, second line in accent
    vf += f",drawtext=text='{esc(l1)}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-260:box=1:boxcolor=black@0.7:boxborderw=15"
    
    if l2:
        vf += f",drawtext=text='{esc(l2)}':fontfile={FONT}:fontsize=40:fontcolor={ACCENT_COLOR}:x=(w-text_w)/2:y=h-180:box=1:boxcolor=black@0.6:boxborderw=10"
    
    c2 = ["ffmpeg","-y","-i",tmp,"-vf",vf,
          "-c:v","libx264","-preset","fast","-crf","23",
          "-c:a","aac","-b:a","96k","-pix_fmt","yuv420p",out]
    if not run(c2, f"Shorts convert: {name}"):
        return False
    
    if os.path.exists(tmp):
        os.remove(tmp)
    print(f"    OK Saved: {name}.mp4 ({os.path.getsize(out)/1024/1024:.1f} MB)")
    return True


def make_image_short(name, frames_list, dur, l1, l2=None):
    """Image-based short for Tooth Abscess (no video file)."""
    out = os.path.join(OUT_DIR, f"{name}.mp4")
    fd = os.path.join(VIDEOS_DIR, "02 - Tooth Abscess", "frames")
    
    # Build inputs: each frame as loop
    inputs = []
    n = len(frames_list)
    per = max(3, int(dur) // n)
    for f in frames_list:
        fp = os.path.join(fd, f).replace("\\", "/")
        inputs.extend(["-loop", "1", "-i", fp, "-t", str(per)])
    
    # Concat images: [0:v][1:v]...concat=n={n}:v=1:a=0
    ci = "".join(f"[{i}:v]" for i in range(n))
    
    vf = f"{ci}concat=n={n}:v=1:a=0[vid]"
    vf += f";[vid]scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}[bg]"
    vf += f";[bg]drawtext=text='{esc(l1)}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-260:box=1:boxcolor=black@0.7:boxborderw=15[t1]"
    
    if l2:
        vf += f";[t1]drawtext=text='{esc(l2)}':fontfile={FONT}:fontsize=40:fontcolor={ACCENT_COLOR}:x=(w-text_w)/2:y=h-180:box=1:boxcolor=black@0.6:boxborderw=10[t2]"
    
    cmd = ["ffmpeg","-y"] + inputs + ["-filter_complex", vf,
           "-map", "[t2]" if l2 else "[t1]",
           "-t", str(dur),
           "-c:v","libx264","-preset","fast","-crf","23",
           "-pix_fmt","yuv420p", out]
    
    if not run(cmd, f"Image short: {name}", timeout=120):
        return False
    print(f"    OK Saved: {name}.mp4 ({os.path.getsize(out)/1024/1024:.1f} MB)")
    return True


# Clean old temp files
for f in os.listdir(OUT_DIR):
    if f.startswith("_") or f.startswith("test_short"):
        os.remove(os.path.join(OUT_DIR, f))

s, f_ = 0, 0

# == VIDEO 1: Childbirth ==
print("\n" + "="*50 + "\nVIDEO 1: Childbirth\n" + "="*50)
v1 = os.path.join(VIDEOS_DIR, "01 - Childbirth", "Ancient Humans.mp4")
items_v1 = [
    (117, 38, "v1_01_the_1cm_gap", "THE 1 CM GAP", "Between life and death"),
    (181, 30, "v1_02_one_in_ten", "1 IN 10 WOMEN DIED", "In childbirth"),
    (343, 38, "v1_03_gravity_ally", "HOSPITALS DO BIRTH WRONG", "Gravity was their ally"),
    (456, 40, "v1_04_ergot_fungus", "THE FUNGUS THAT SAVED", "And killed"),
    (589, 42, "v1_05_grandmothers", "GRANDMOTHERS SAVED US", "Why menopause evolved"),
]
for item in items_v1:
    if make_short(v1, *item):
        s += 1
    else:
        f_ += 1

# == VIDEO 2: Tooth Abscess (frames) ==
print("\n" + "="*50 + "\nVIDEO 2: Tooth Abscess\n" + "="*50)
items_v2 = [
    ("v2_01_tooth_kills", ["frame_001.png","diagram_001.png"], 15, "A TOOTH KILLED YOU", "The worst way to die"),
    ("v2_02_abscess_forms", ["frame_005.png","frame_002.png","frame_003.png"], 18, "YOUR PUS CRUSHES", "Your own nerve"),
    ("v2_03_neck_closing", ["frame_004.png","frame_006.png","frame_007.png"], 18, "YOUR NECK FILLS WITH PUS", "Ludwig Angina"),
    ("v2_04_ancient_dentistry", ["frame_008.png","frame_009.png","frame_010.png"], 18, "13,000 YEAR OLD DENTISTRY", "Tar, hair & plant fiber"),
    ("v2_05_irony_better_teeth", ["frame_011.png","frame_012.png","frame_013.png","frame_014.png"], 20, "ANCIENT TEETH WERE BETTER", "Sugar changed everything"),
]
for item in items_v2:
    if make_image_short(*item):
        s += 1
    else:
        f_ += 1

# == VIDEO 3: Broken Leg ==
print("\n" + "="*50 + "\nVIDEO 3: Broken Leg\n" + "="*50)
v3 = os.path.join(VIDEOS_DIR, "03 - Broken Leg", "broken leg.mp4")
items_v3 = [
    (0, 42, "v3_01_bone_through_skin", "BONE THROUGH SKIN", "The sound of death"),
    (154, 63, "v3_02_shanidar", "THE NEANDERTHAL THEY CARED FOR", "Blind. Crippled. Kept alive."),
    (378, 52, "v3_03_civil_war", "40% DIED AFTER AMPUTATION", "With surgeons & anesthesia"),
    (455, 45, "v3_04_gas_gangrene", "GAS GANGRENE", "100% fatal untreated"),
    (355, 35, "v3_05_closed_vs_open", "CLOSED VS OPEN FRACTURE", "Life or death"),
]
for item in items_v3:
    if make_short(v3, *item):
        s += 1
    else:
        f_ += 1

# == VIDEO 4: 30,000 Years Ago ==
print("\n" + "="*50 + "\nVIDEO 4: 30,000 Years Ago\n" + "="*50)
v4 = os.path.join(VIDEOS_DIR, "04 - Woke Up 30000 Years Ago", "30000 Years Ago.mp4")
items_v4 = [
    (0, 50, "v4_01_wake_up", "YOU WAKE UP 30,000 YEARS AGO", "Not a dream"),
    (330, 60, "v4_02_died_at_30_myth", "CAVEMEN DIED AT 30?", "That's a lie"),
    (390, 30, "v4_03_fire_safety", "FIRE = 30 FEET OF SAFETY", "The only wall you had"),
    (240, 60, "v4_04_not_apex", "YOU ARE NOT THE APEX", "Mid-pack. Easy prey alone."),
    (465, 60, "v4_05_bone_flute", "THEY PLAYED MUSIC", "30,000 years ago"),
]
for item in items_v4:
    if make_short(v4, *item):
        s += 1
    else:
        f_ += 1

print(f"\n{'='*50}\nRESULT: {s} OK, {f_} FAILED\n{'='*50}")

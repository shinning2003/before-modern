#!/usr/bin/env python3
"""
Before Modern — YouTube Shorts Creator v2
Creates 20 Shorts (5 per video) from 4 long-form videos.
Output: 1080x1920 vertical mp4 with dark background + bold text overlay.
"""

import subprocess
import os
import sys
import shutil

VIDEOS_DIR = r"D:\Before Modern\videos"
OUTPUT_DIR = r"D:\Before Modern\shorts"
FONT = r"C\:/Windows/Fonts/impact.ttf"  # \: escapes the colon for ffmpeg filter
BG_COLOR = "#1A1A1A"
ACCENT_COLOR = "#F27B2B"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def run(cmd, desc="", timeout=300):
    print(f"\n  → {desc}")
    summary = " ".join(str(c) for c in cmd[:8])
    print(f"    {summary}...")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        err = r.stderr[-300:] if r.stderr else "unknown error"
        print(f"    ERROR: {err}")
        return False
    print(f"    ✓ Done")
    return True

def escape_text(t):
    """Escape text for ffmpeg drawtext filter."""
    return t.replace("'", "'\\''").replace(":", "\\:").replace("]", "\\]").replace("[", "\\[")

def make_short(input_path, start, duration, output_name, line1, line2=None):
    """Extract segment, convert to vertical 1080x1920 with text overlay."""
    temp_clip = os.path.join(OUTPUT_DIR, f"_temp_{output_name}.mp4")
    output_path = os.path.join(OUTPUT_DIR, f"{output_name}.mp4")
    
    # Step 1: Extract segment
    cmd1 = [
        "ffmpeg", "-y",
        "-ss", str(start), "-i", input_path,
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "96k",
        "-avoid_negative_ts", "1",
        temp_clip
    ]
    if not run(cmd1, f"Extracting {output_name} ({start}s → {start+duration}s)"):
        return False
    
    # Step 2: Scale to fit Shorts canvas (1080x1920) and add text
    l1 = escape_text(line1)
    
    # Base filter: scale + pad on dark background
    vf = f"scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}"
    
    # Add first text line
    vf += f",drawtext=text='{l1}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-260:box=1:boxcolor=black@0.7:boxborderw=15"
    
    # Add second text line in accent color if provided
    if line2:
        l2 = escape_text(line2)
        vf += f",drawtext=text='{l2}':fontfile={FONT}:fontsize=40:fontcolor={ACCENT_COLOR}:x=(w-text_w)/2:y=h-180:box=1:boxcolor=black@0.6:boxborderw=10"
    
    cmd2 = [
        "ffmpeg", "-y", "-i", temp_clip,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "96k",
        "-pix_fmt", "yuv420p",
        output_path
    ]
    if not run(cmd2, f"Converting to Shorts format: {output_name}"):
        return False
    
    # Cleanup temp
    if os.path.exists(temp_clip):
        os.remove(temp_clip)
    
    size_mb = os.path.getsize(output_path) / (1024*1024)
    print(f"    ✓ Saved: {output_name}.mp4 ({size_mb:.1f} MB)")
    return True


def make_image_short(frames_audio_list, output_name, line1, line2=None, duration=15):
    """Create a short from static images + optional audio segment."""
    output_path = os.path.join(OUTPUT_DIR, f"{output_name}.mp4")
    
    frames_dir = os.path.join(VIDEOS_DIR, "02 - Tooth Abscess", "frames")
    
    # Build input list: each frame as a separate input
    frame_paths = [os.path.join(frames_dir, f).replace("\\", "/") for f in frames_audio_list]
    
    inputs = []
    for fp in frame_paths:
        inputs.extend(["-loop", "1", "-i", fp, "-t", str(max(3, duration // len(frame_paths)))])
    
    # Build concat filter for images
    concat_in = "".join(f"[{i}:v]" for i in range(len(frame_paths)))
    vf = f"{concat_in}concat=n={len(frame_paths)}:v=1:a=0[vid]"
    
    # Scale + pad
    bg_clr = BG_COLOR.replace("#", "0x")
    vf += f";[vid]scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}[bg]"
    
    # Add text
    l1 = escape_text(line1)
    vf += f";[bg]drawtext=text='{l1}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-260:box=1:boxcolor=black@0.7:boxborderw=15[bg2]"
    
    if line2:
        l2 = escape_text(line2)
        vf += f";[bg2]drawtext=text='{l2}':fontfile={FONT}:fontsize=40:fontcolor={ACCENT_COLOR}:x=(w-text_w)/2:y=h-180:box=1:boxcolor=black@0.6:boxborderw=10[out]"
    else:
        vf += "; [bg2]nullsink[out]"
    
    # If we have audio, add it
    audio_inputs = []
    audio_filter = ""
    
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", vf,
        "-map", "[out]" if line2 else "[bg2]",
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-pix_fmt", "yuv420p",
        output_path
    ]
    
    if not run(cmd, f"Creating image short: {output_name}", timeout=120):
        return False
    
    size_mb = os.path.getsize(output_path) / (1024*1024)
    print(f"    ✓ Saved: {output_name}.mp4 ({size_mb:.1f} MB)")
    return True


# Clean previous render attempts
for f in os.listdir(OUTPUT_DIR):
    if f.startswith("_temp_") or f.startswith("test_short"):
        os.remove(os.path.join(OUTPUT_DIR, f))

cleanup_list = []

# ============================================================
# SHORTS PLAN — 5 per video, 20 total
# ============================================================

success = 0
fail = 0

# --- VIDEO 1: Childbirth ---
print("=" * 60)
print("VIDEO 1: Childbirth (Ancient Humans.mp4)")
print("=" * 60)

v1 = os.path.join(VIDEOS_DIR, "01 - Childbirth", "Ancient Humans.mp4")

shorts_v1 = [
    ("v1_01_the_1cm_gap", 117, 38, "THE 1 CM GAP", "Between life and death"),
    ("v1_02_one_in_ten", 181, 30, "1 IN 10 WOMEN DIED", "In childbirth"),
    ("v1_03_gravity_ally", 343, 38, "HOSPITALS DO BIRTH WRONG", "Gravity was their ally"),
    ("v1_04_ergot_fungus", 456, 40, "THE FUNGUS THAT SAVED", "And killed"),
    ("v1_05_grandmothers", 589, 42, "GRANDMOTHERS SAVED US", "Why menopause evolved"),
]

for name, start, dur, l1, l2 in shorts_v1:
    if make_short(v1, start, dur, name, l1, l2):
        success += 1
    else:
        fail += 1

# --- VIDEO 2: Tooth Abscess (frames only, no MP4) ---
print("\n" + "=" * 60)
print("VIDEO 2: Tooth Abscess (frames → slideshow)")
print("=" * 60)

shorts_v2 = [
    ("v2_01_tooth_kills", ["frame_001.png", "diagram_001.png"], 15, "A TOOTH KILLED YOU", "The worst way to die"),
    ("v2_02_abscess_forms", ["frame_005.png", "frame_002.png", "frame_003.png"], 18, "YOUR PUS CRUSHES", "Your own nerve"),
    ("v2_03_neck_closing", ["frame_004.png", "frame_006.png", "frame_007.png"], 18, "YOUR NECK FILLS WITH PUS", "Ludwig's Angina"),
    ("v2_04_ancient_dentistry", ["frame_008.png", "frame_009.png", "frame_010.png"], 18, "13,000 YEAR OLD DENTISTRY", "Tar, hair & plant fiber"),
    ("v2_05_irony_better_teeth", ["frame_011.png", "frame_012.png", "frame_013.png", "frame_014.png"], 20, "ANCIENT TEETH WERE BETTER", "Sugar changed everything"),
]

for name, frames, dur, l1, l2 in shorts_v2:
    if make_image_short(frames, name, l1, l2, duration=dur):
        success += 1
    else:
        fail += 1

# --- VIDEO 3: Broken Leg ---
print("\n" + "=" * 60)
print("VIDEO 3: Broken Leg (broken leg.mp4)")
print("=" * 60)

v3 = os.path.join(VIDEOS_DIR, "03 - Broken Leg", "broken leg.mp4")

shorts_v3 = [
    ("v3_01_bone_through_skin", 0, 42, "BONE THROUGH SKIN", "The sound of a death sentence"),
    ("v3_02_shanidar", 154, 63, "THE NEANDERTHAL THEY CARED FOR", "Blind. Crippled. Kept alive."),
    ("v3_03_civil_war", 378, 52, "40% DIED AFTER AMPUTATION", "With surgeons & anesthesia"),
    ("v3_04_gas_gangrene", 455, 45, "GAS GANGRENE", "100% fatal without treatment"),
    ("v3_05_closed_vs_open", 355, 35, "CLOSED VS OPEN FRACTURE", "Life or death"),
]

for name, start, dur, l1, l2 in shorts_v3:
    if make_short(v3, start, dur, name, l1, l2):
        success += 1
    else:
        fail += 1

# --- VIDEO 4: 30,000 Years Ago ---
print("\n" + "=" * 60)
print("VIDEO 4: 30,000 Years Ago (30000 Years Ago.mp4)")
print("=" * 60)

v4 = os.path.join(VIDEOS_DIR, "04 - Woke Up 30000 Years Ago", "30000 Years Ago.mp4")

shorts_v4 = [
    ("v4_01_wake_up", 0, 50, "YOU WAKE UP 30,000 YEARS AGO", "Not a dream"),
    ("v4_02_died_at_30_myth", 330, 60, "CAVEMEN DIED AT 30?", "That's a lie"),
    ("v4_03_fire_safety", 390, 30, "FIRE = 30 FEET OF SAFETY", "The only wall you had"),
    ("v4_04_not_apex", 240, 60, "YOU ARE NOT THE APEX", "Mid-pack. Easy prey alone."),
    ("v4_05_bone_flute", 465, 60, "THEY PLAYED MUSIC", "30,000 years ago"),
]

for name, start, dur, l1, l2 in shorts_v4:
    if make_short(v4, start, dur, name, l1, l2):
        success += 1
    else:
        fail += 1

print("\n" + "=" * 60)
print(f"✅ COMPLETE: {success} shorts created, {fail} failed")
print("=" * 60)

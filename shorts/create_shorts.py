#!/usr/bin/env python3
"""
Before Modern — YouTube Shorts Creator
Creates 20 Shorts (5 per video) from 4 long-form videos.
Output: 1080×1920 vertical mp4 with dark background + bold text overlay.
"""

import subprocess
import os
import sys

VIDEOS_DIR = r"D:\Before Modern\videos"
OUTPUT_DIR = r"D:\Before Modern\shorts"
FONT = r"C:\Windows\Fonts\impact.ttf"
BG_COLOR = "0x1A1A1A"  # Charcoal channel aesthetic

os.makedirs(OUTPUT_DIR, exist_ok=True)

def run(cmd, desc=""):
    print(f"\n  → {desc}")
    print(f"    {' '.join(cmd[:8])}...")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print(f"    ERROR: {r.stderr[:300]}")
        return False
    print(f"    ✓ Done")
    return True

def make_short(input_path, start, duration, output_name, text_lines, font_size=48):
    """Extract segment, convert to vertical 1080x1920 with text overlay."""
    temp_clip = os.path.join(OUTPUT_DIR, f"_temp_{output_name}.mp4")
    output_path = os.path.join(OUTPUT_DIR, f"{output_name}.mp4")
    
    # Step 1: Extract segment
    cmd1 = [
        "ffmpeg", "-y", "-ss", str(start), "-i", input_path,
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "96k",
        temp_clip
    ]
    if not run(cmd1, f"Extracting {output_name} ({start}s → {start+duration}s)"):
        return False
    
    # Step 2: Build drawtext filter for each line
    # Text at bottom area of the 1080x1920 canvas
    # Video will be scaled to width=1080, then centered vertically
    # Text sits below the video
    
    # The video is 1934x1080 → scaled to 1080 wide → height = 1080*1080/1934 ≈ 603
    # So video occupies 1080x603 centered → top offset = (1920-603)/2 ≈ 658
    # Text goes below: y starts at ~ top+603+40 = 1301
    
    # Scale video to fit width=1080, pad top/bottom with BG_COLOR
    filter_parts = []
    
    # Scale video: width=1080, height=-2 preserves aspect
    filter_parts.append(f"[0:v]scale=1080:-2[vid]")
    
    # Create background canvas and overlay video centered
    vid_h = 603  # approximate height after scaling
    pad_top = (1920 - vid_h) // 2  # ≈ 658
    filter_parts.append(f"[vid]pad=1080:1920:0:{pad_top}:color={BG_COLOR}[bg]")
    
    # Add text overlay — draw text below the video
    text_y = pad_top + vid_h + 60  # 60px below video
    text_filter = ""
    
    if len(text_lines) == 1:
        text_filter = f"drawtext=text='{text_lines[0]}':fontfile={FONT}:fontsize={font_size}:fontcolor=white:x=(w-text_w)/2:y={text_y}:box=1:boxcolor=black@0.6:boxborderw=12"
    else:
        # Multiple lines
        line_filters = []
        for i, line in enumerate(text_lines):
            ly = text_y + i * (font_size + 10)
            line_filters.append(
                f"drawtext=text='{line}':fontfile={FONT}:fontsize={font_size-i*4}:fontcolor=white:x=(w-text_w)/2:y={ly}:box=1:boxcolor=black@0.6:boxborderw=10"
            )
        text_filter = ",".join(line_filters)
    
    full_filter = f"{'[bg]' + text_filter if text_filter else '[bg]'}"
    
    # Actually let me simplify - just use a single drawtext approach
    full_filter = f"scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}"
    
    if text_lines:
        first_line = text_lines[0].replace("'", "'\\''").replace(":", "\\:").replace("'", "'")
        full_filter += f",drawtext=text='{first_line}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-200:box=1:boxcolor=black@0.7:boxborderw=15"
        if len(text_lines) > 1:
            second = text_lines[1].replace("'", "'\\''").replace(":", "\\:").replace("'", "'")
            full_filter += f",drawtext=text='{second}':fontfile={FONT}:fontsize=40:fontcolor=#F27B2B:x=(w-text_w)/2:y=h-130:box=1:boxcolor=black@0.6:boxborderw=10"
    
    cmd2 = [
        "ffmpeg", "-y", "-i", temp_clip,
        "-vf", full_filter,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "96k",
        "-pix_fmt", "yuv420p",
        output_path
    ]
    if not run(cmd2, f"Converting to Shorts format: {output_name}"):
        return False
    
    # Cleanup
    if os.path.exists(temp_clip):
        os.remove(temp_clip)
    
    size_mb = os.path.getsize(output_path) / (1024*1024)
    print(f"    ✓ Saved: {output_name}.mp4 ({size_mb:.1f} MB)")
    return True


# ============================================================
# SHORTS PLAN — 5 per video, 20 total
# ============================================================

# --- Video 1: Childbirth ---
print("=" * 60)
print("VIDEO 1: Childbirth (Ancient Humans.mp4)")
print("=" * 60)

v1 = os.path.join(VIDEOS_DIR, "01 - Childbirth", "Ancient Humans.mp4")

shorts_v1 = [
    ("v1_01_the_1cm_gap", 117, 38, ["THE 1 CM GAP", "Between life and death"]),
    ("v1_02_one_in_ten", 181, 30, ["1 IN 10 WOMEN DIED", "In childbirth"]),
    ("v1_03_gravity_ally", 343, 38, ["HOSPITALS DO BIRTH WRONG", "Gravity was their ally"]),
    ("v1_04_ergot_fungus", 456, 40, ["THE FUNGUS THAT SAVED", "And killed"]),
    ("v1_05_grandmothers", 589, 42, ["GRANDMOTHERS SAVED US", "Why menopause evolved"]),
]

for name, start, dur, text in shorts_v1:
    make_short(v1, start, dur, name, text)

# --- Video 2: Tooth Abscess (frames only, no MP4) ---
# We'll create from frames + audio
print("\n" + "=" * 60)
print("VIDEO 2: Tooth Abscess (frames → slideshow)")
print("=" * 60)

v2_frames_dir = os.path.join(VIDEOS_DIR, "02 - Tooth Abscess", "frames")
v2_audio = os.path.join(VIDEOS_DIR, "02 - Tooth Abscess", "tooth_abscess_full.mp3")

# For Tooth Abscess, we create slideshow videos from frames
# The frames correspond to different scenes. We'll create short slideshows
# with the relevant frames and text overlay, using text-to-speech style text
# Since we don't have the audio segmented, we'll create visual-only shorts 
# with the key text displayed as subtitles

# Frame index mapping (approximate based on script sections):
# frame_001.png = friendly tooth character (intro)
# frame_005.png = shocked human figure
# Remaining frames likely show the progression

v2_frames = sorted([f for f in os.listdir(v2_frames_dir) if f.endswith('.png')])

# For Tooth Abscess - create image-based shorts with overlay text
# Since there's no video, we create 5 shorts from frames + static composition

# Short 1: "A tooth killed you" — use the tooth character frame
def make_image_short(frame_files, output_name, text_lines, audio_src=None, audio_start=0, duration=15):
    """Create a short from static images with text overlay."""
    output_path = os.path.join(OUTPUT_DIR, f"{output_name}.mp4")
    
    # Create a concat list of images with durations
    # Each frame shown for equal time
    per_frame = max(2, duration // len(frame_files))
    
    # Use ffmpeg image input
    # Build input string for concat
    filter_parts = []
    inputs = []
    
    for i, f in enumerate(frame_files):
        fpath = os.path.join(v2_frames_dir, f).replace("\\", "/")
        inputs.extend(["-loop", "1", "-i", fpath, "-t", str(per_frame)])
    
    # Concat all image streams
    concat_input = "".join([f"[{i}:v]" for i in range(len(frame_files))])
    filter_str = f"{concat_input}concat=n={len(frame_files)}:v=1:a=0[vid]"
    
    # Add scaling and padding
    filter_str += f";[vid]scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color={BG_COLOR}[bg]"
    
    # Add text
    first_line = text_lines[0].replace("'", "'\\''").replace(":", "\\:").replace("'", "'")
    filter_str += f";[bg]drawtext=text='{first_line}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-200:box=1:boxcolor=black@0.7:boxborderw=15[out]"
    
    if len(text_lines) > 1:
        second = text_lines[1].replace("'", "'\\''").replace(":", "\\:").replace("'", "'")
        filter_str = filter_str.replace("[out]", f"[bg];[bg]drawtext=text='{first_line}':fontfile={FONT}:fontsize=52:fontcolor=white:x=(w-text_w)/2:y=h-260:box=1:boxcolor=black@0.7:boxborderw=15[tmp];[tmp]drawtext=text='{second}':fontfile={FONT}:fontsize=40:fontcolor=#F27B2B:x=(w-text_w)/2:y=h-180:box=1:boxcolor=black@0.6:boxborderw=10[out]")
    
    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_str,
        "-map", "[out]",
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-pix_fmt", "yuv420p",
        output_path
    ]
    
    if run(cmd, f"Creating image short: {output_name}"):
        size_mb = os.path.getsize(output_path) / (1024*1024)
        print(f"    ✓ Saved: {output_name}.mp4 ({size_mb:.1f} MB)")
        return True
    return False

# Tooth abscess — 5 shorts using frames
make_image_short(["frame_001.png", "diagram_001.png"],
                 "v2_01_tooth_kills", 
                 ["A TOOTH KILLED YOU", "The worst way to die"],
                 duration=15)

make_image_short(["frame_005.png", "frame_002.png", "frame_003.png"],
                 "v2_02_abscess_forms",
                 ["YOUR PUS CRUSHES", "Your own nerve"],
                 duration=18)

make_image_short(["frame_004.png", "frame_006.png", "frame_007.png"],
                 "v2_03_neck_closing",
                 ["YOUR NECK FILLS WITH PUS", "Ludwig's Angina"],
                 duration=18)

make_image_short(["frame_008.png", "frame_009.png", "frame_010.png"],
                 "v2_04_ancient_dentistry",
                 ["13,000 YEAR OLD DENTISTRY", "Tar, hair & plant fiber"],
                 duration=18)

make_image_short(["frame_011.png", "frame_012.png", "frame_013.png", "frame_014.png"],
                 "v2_05_irony_better_teeth",
                 ["ANCIENT TEETH WERE BETTER", "Sugar changed everything"],
                 duration=20)

# --- Video 3: Broken Leg ---
print("\n" + "=" * 60)
print("VIDEO 3: Broken Leg (broken leg.mp4)")
print("=" * 60)

v3 = os.path.join(VIDEOS_DIR, "03 - Broken Leg", "broken leg.mp4")

shorts_v3 = [
    ("v3_01_bone_through_skin", 0, 42, ["BONE THROUGH SKIN", "The sound of a death sentence"]),
    ("v3_02_shanidar", 154, 63, ["THE NEANDERTHAL THEY CARED FOR", "Blind. Crippled. Kept alive."]),
    ("v3_03_civil_war", 378, 52, ["40% DIED AFTER AMPUTATION", "With surgeons & anesthesia"]),
    ("v3_04_gas_gangrene", 455, 45, ["GAS GANGRENE", "100% fatal without treatment"]),
    ("v3_05_closed_vs_open", 355, 35, ["CLOSED VS OPEN BONE", "The difference was death"]),
]

for name, start, dur, text in shorts_v3:
    make_short(v3, start, dur, name, text)

# --- Video 4: 30,000 Years Ago ---
print("\n" + "=" * 60)
print("VIDEO 4: 30,000 Years Ago (30000 Years Ago.mp4)")
print("=" * 60)

v4 = os.path.join(VIDEOS_DIR, "04 - Woke Up 30000 Years Ago", "30000 Years Ago.mp4")

shorts_v4 = [
    ("v4_01_wake_up", 0, 50, ["YOU WAKE UP 30,000 YEARS AGO", "Not a dream"]),
    ("v4_02_died_at_30_myth", 330, 60, ["CAVEMEN DIED AT 30?", "That's a lie"]),
    ("v4_03_fire_safety", 390, 30, ["FIRE = 30 FEET OF SAFETY", "The only wall you had"]),
    ("v4_04_not_apex", 240, 60, ["YOU ARE NOT THE APEX", "Mid-pack. Easy prey alone."]),
    ("v4_05_bone_flute", 465, 60, ["THEY PLAYED MUSIC", "30,000 years ago"]),
]

for name, start, dur, text in shorts_v4:
    make_short(v4, start, dur, name, text)

print("\n" + "=" * 60)
print("✅ ALL SHORTS CREATED")
print("=" * 60)

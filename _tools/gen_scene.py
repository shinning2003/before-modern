import argparse, re, time, urllib.parse, urllib.request
from pathlib import Path

# Shared tool. Run from inside the video folder you're working on.
# Override with --prompts / frames go to ./frames by default.
ROOT = Path.cwd()
FRAMES = ROOT / "frames"
PROMPTS = ROOT / "scene_prompts.txt"

def parse_prompts(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r'^\[([^\]]*)\]\s*(.*)$', line.strip())
        if m:
            out.append((m.group(1), m.group(2)))
    return out

def download(prompt, out_path, seed, retries=4):
    enc = urllib.parse.quote(prompt)
    url = (f"https://image.pollinations.ai/prompt/{enc}"
           f"?width=1024&height=576&nologo=true&model=flux&seed={seed}")
    delays = [5, 15, 30, 45]
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=120).read()
            if len(data) < 8000:
                raise ValueError(f"too small {len(data)}B (rate-limited/blank)")
            out_path.write_bytes(data)
            return True
        except Exception as e:
            wait = delays[min(attempt, len(delays) - 1)]
            print(f"  retry {attempt+1} in {wait}s: {e}")
            time.sleep(wait)
    return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", default=str(PROMPTS))
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--count", type=int, default=0)
    a = ap.parse_args()
    FRAMES.mkdir(exist_ok=True)
    prompts = parse_prompts(a.prompts)
    sel = prompts[a.start - 1:]
    if a.count: sel = sel[:a.count]
    for i, (ts, prompt) in enumerate(sel, start=a.start):
        out = FRAMES / f"frame_{i:03d}.png"
        if out.exists():
            print(f"skip {out.name}"); continue
        print(f"[{i}] {ts} -> {out.name}")
        ok = download(prompt, out, seed=i)
        if not ok:
            print(f"  FAILED {out.name}")
        time.sleep(2)
    print("=== done ===")

if __name__ == "__main__":
    main()

# Before Modern — Channel Workspace

> Ancient human survival + body horror + taboo. Zenn/Axen stick-figure explainer format.
> **2 videos LIVE · Video #3 in production.**

---

## 📁 Folder Structure

```
D:\Before Modern\
├── _docs\           ← all tracking + reference docs
│   ├── WORKFLOW.md            (the 7-step video creation process — READ FIRST)
│   ├── README.md              (this file)
│   ├── CONTENT_PIPELINE.md    (idea → published tracker + 10-topic master list)
│   ├── TASKS.md               (task board: in-progress / done / backlog)
│   ├── DECISIONS.md           (permanent strategic calls — voice, niche, formats)
│   ├── SESSIONS.md            (session-by-session work log)
│   ├── ANALYTICS.md           (per-video metrics, updated at 48–72h)
│   ├── 30-Day-Upload-Planner.md
│   └── channel_config.json    (machine-readable channel settings)
├── _tools\          ← shared generators
│   ├── gen_scene.py           (FLUX/Pollinations scene art, resume-safe)
│   └── gen_diagram.py         (Pillow diagram/text frames, deterministic)
├── references\      ← competitors.md (competitor channel analysis)
├── videos\          ← one folder per video
│   ├── 01 - Childbirth\       (LIVE · youtu.be/5sN1Y-4VXT8)
│   ├── 02 - Tooth Abscess\    (LIVE · youtu.be/kQz4GRjJ3AY)
│   └── 03 - Broken Leg\       (in production)
└── _archive\        ← retired scratch files
```

---

## 🎙️ Channel Settings (quick reference)

- **Voice:** Kokoro `em_alex` @ 0.8x speed (documentary cadence). *`af_bella` = Human Echo, not this channel.*
- **Target length:** ~7 min (tighter after Video 2's 19.9% AVD)
- **Image prompts:** batches of 20, in code blocks
- **Scene palette:** darkblue #2b4a7a · cream #f5e8d5 · red #dc2828 · orange #e68c32 · tan #d2b48c
- **Thumbnail brand palette:** charcoal #1A1A1A · ember #F27B2B · cream #F5EBE0 (flat vector, no gradients)

---

## 🖼️ Image Pipeline

Two free, no-key generators in `_tools/`. Both output 1024x576 (16:9).

**Scenes (FLUX via Pollinations):**
`python _tools/gen_scene.py [--start N] [--count K] [--prompts <file>]`
Reads timestamped prompts, generates each via free FLUX. Resume-safe, retry/backoff.

**Diagrams (Pillow):**
`python _tools/gen_diagram.py --text "YOUR TEXT" --bg orange --out frames/diagram_001.png`
Deterministic, instant. bg: darkblue | blue | cream | red | orange | tan | white

**Chat commands:**
- `!img scene <description>` → FLUX scene generator
- `!img diagram <text> [bg]` → Pillow diagram generator

> Free Pollinations FLUX is stochastic + rate-limited (~30 req/min). For 100% consistent
> character art, supply a FAL_KEY for the native Flux-Klein backend.

---

## 🚦 Where to start each session

1. Read `_docs/WORKFLOW.md` (the process) and `_docs/TASKS.md` (what's next).
2. Never cross a 🛑 stop point in the workflow without user input.
3. After every task: ask for feedback and log it to `_docs/SESSIONS.md`.

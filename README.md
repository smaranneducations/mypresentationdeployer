# Smaraan — LinkedIn Video Post Automation Pipeline

**Automated pipeline that converts text content into animated LinkedIn video posts and publishes them on schedule.**

Text files → Slide JSON → Animated HTML → Video (MP4) → LinkedIn Post

---

## Architecture

```
inbox/*.txt                    ← Raw content files (categorized)
    │
    ▼
content_generator.py           → Parses text, builds slide JSON per theme
    │
    ▼
html_generator.py              → Self-contained HTML with CSS animations,
    │                             noise textures, accent bars, watermark (Smaraan)
    ▼
video_producer.py              → Playwright records HTML → WebM
    │                             audio_generator.py creates unique ambient audio
    │                             FFmpeg merges video + audio → MP4
    ▼
linkedin_publisher.py          → Uploads video to LinkedIn API
    │                             Generates engaging post text with hooks, CTAs, hashtags
    ▼
auto_post.py                   → Category rotation, daily limits, state management
    │                             Logs every post to posted_log.json (duplicate prevention)
    ▼
server.py                      → Flask HTTP wrapper for Cloud Run
                                  Cloud Scheduler triggers POST /run on schedule
```

---

## Content Categories

9 categories across two tiers, each mapped to a unique visual theme:

| Category | Tier | Theme | Visual Style |
|----------|------|-------|--------------|
| **wisdom** | 0 (Sacred) | philosophy | Purple/gold, contemplative, choir audio |
| **manipulation** | 1 | politics | Power red, intense, flicker effects |
| **fallacy** | 1 | philosophy | Purple, contemplative, drift animations |
| **unwritten** | 1 | business | Corporate blue, authoritative, bold |
| **razor** | 1 | technology | Neon cyan, sharp, rotate animations |
| **paradox** | 1 | philosophy | Purple, mind-bending, breathe effects |
| **jargon** | 1 | career | Energetic blue/orange, bounce effects |
| **psych** | 1 | science | Teal, analytical, precise animations |
| **framework** | 1 | education | Friendly blue, engaging, mixed shapes |

### Posting Rotation

Wisdom posts are interleaved at 3x frequency (Tier 0):

```
wisdom → manipulation → fallacy → wisdom → unwritten → razor →
wisdom → paradox → jargon → psych → framework → (repeat)
```

---

## Visual Design System

Each video includes:

- **Theme-specific gradients** — 4 gradient backgrounds per theme, rotated across slides
- **Animated geometric shapes** — Circles, squares, triangles with float/rotate/drift/bounce/breathe
- **Text entry animations** — slideFromLeft, slideFromRight, slideFromTop, slideFromBottom
- **Noise texture overlay** — Subtle SVG film grain on every slide
- **Title accent bar** — Colored bar on the opening slide
- **Smaraan watermark** — Logo + brand name, bottom-left, subtle opacity
- **Progress bar** — Accent-colored bar at the top

### Typography (after 40% scale-up)

| Element | Size |
|---------|------|
| h1 (title) | 7rem |
| h2 (headings) | 5rem |
| Body text | 2.8rem |
| Quotes | 3.5rem |
| Big text (punchlines) | 8.5rem |
| Emphasis | 4.2rem |
| List items | 2.8rem |

Content container max-width: **1600px**

---

## Audio System (v2)

Each video gets a **unique** ambient audio track generated with numpy/scipy:

- **5 audio layers**: Evolving pad → Choir (wisdom only) → Sweeping noise → Melodic motifs → Shimmer
- **Chord progressions**: 2-4 chords that crossfade over the video duration
- **Randomized per render**: Root pitch (±2-7 semitones), phase offsets, detuning, overtone levels
- **Category overrides**: Wisdom gets choir harmonics, extra warmth, pentatonic shifts, higher reverb
- **Multi-layer modulation**: Primary + secondary breathing at randomized speeds

---

## LinkedIn Post Format

Each post includes:

1. **Bold Unicode hook** — Category-specific attention grabber
2. **Body** — Key facts extracted from source text
3. **Takeaway** — Actionable insight
4. **CTA** — Randomized call-to-action
5. **Hashtags** — Category-specific, 5 max
6. **AI Disclaimer** (wisdom only) — Transparency about AI-generated verse references

---

## GCP Deployment

### Infrastructure

| Component | Details |
|-----------|---------|
| **Project ID** | `mypresentationdeployer` |
| **Region** | `us-central1` |
| **Cloud Run Service** | `auto-poster` |
| **Service URL** | `https://auto-poster-551503231352.us-central1.run.app` |
| **Artifact Registry** | `us-central1-docker.pkg.dev/mypresentationdeployer/deployer-repo/auto-poster` |
| **Scheduler (morning)** | `morning-post` — 8:00 AM IST daily |
| **Scheduler (midday)** | `midday-post` — 12:30 PM IST daily |
| **Service Account** | `scheduler-invoker@mypresentationdeployer.iam.gserviceaccount.com` |

### Cloud Run Config

- **Memory**: 2 GB
- **CPU**: 2 vCPUs
- **Timeout**: 600 seconds (10 minutes)
- **Min instances**: 0 (scales to zero)
- **Max instances**: 1
- **Auth**: No public access — OIDC token auth via scheduler service account

### Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Health check |
| POST | `/run` | Trigger posting pipeline (called by Cloud Scheduler) |
| GET | `/status` | View rotation state and available files |

### Cost

Estimated **$0/month** within GCP free tier (2 runs/day × ~3 min each = well within 360,000 free vCPU-seconds).

---

## Local Development

### Prerequisites

- Python 3.12+
- Playwright (`playwright install chromium`)
- FFmpeg (in PATH)

### Setup

```bash
# Clone
git clone https://github.com/smaranneducations/mypresentationdeployer.git
cd mypresentationdeployer

# Install dependencies
pip install -r requirements.txt
playwright install chromium

# Create .env with your LinkedIn credentials
# LINKEDIN_ACCESS_TOKEN=your_token
# LINKEDIN_PERSON_URN=urn:li:person:your_id
```

### Commands

```bash
# Generate content JSONs from all inbox text files
python content_generator.py

# Publish the next file in rotation
python auto_post.py

# Publish a specific file
python publish_one.py inbox/wisdom_02_proverbs_27_17.txt

# Dry run (preview what would be posted)
python auto_post.py --dry-run

# Check current rotation status
python auto_post.py --status

# Run the HTTP server locally
python server.py
```

---

## Deploying Updates

After making code changes:

```bash
# 1. Build new Docker image (runs in cloud, no local Docker needed)
gcloud builds submit --tag us-central1-docker.pkg.dev/mypresentationdeployer/deployer-repo/auto-poster:latest

# 2. Deploy to Cloud Run
gcloud run deploy auto-poster \
  --image us-central1-docker.pkg.dev/mypresentationdeployer/deployer-repo/auto-poster:latest \
  --region us-central1

# 3. Force a test post
gcloud scheduler jobs run morning-post --location=us-central1
```

### Useful GCP Commands

```bash
# View recent logs
gcloud run services logs read auto-poster --region=us-central1

# List scheduler jobs
gcloud scheduler jobs list --location=us-central1

# Pause scheduling
gcloud scheduler jobs pause morning-post --location=us-central1
gcloud scheduler jobs pause midday-post --location=us-central1

# Resume scheduling
gcloud scheduler jobs resume morning-post --location=us-central1
gcloud scheduler jobs resume midday-post --location=us-central1
```

---

## Content Tracking (Duplicate Prevention)

`posted_log.json` records every posted file with:
- Filename, category, theme
- Content SHA-256 hash (first 16 chars)
- First line of text, word count
- LinkedIn post ID, timestamp

When regenerating content, use `is_duplicate_content(text)` from `auto_post.py` to check if content has already been posted.

---

## Project Structure

```
mypresntaiondeployer/
├── server.py                 # Flask HTTP server (Cloud Run entry point)
├── auto_post.py              # Scheduler logic, rotation, state management
├── publish_one.py            # Single-file publish pipeline
├── content_generator.py      # Text → slide JSON generator
├── html_generator.py         # Slide JSON → animated HTML
├── video_producer.py         # HTML → video recording + merge
├── audio_generator.py        # Unique ambient audio per video (v2)
├── linkedin_publisher.py     # LinkedIn API: upload + post
├── theme_design_config.py    # 15 themes with full design configs
├── create_post_now.py        # Utility: post for already-uploaded video
├── delete_post.py            # Utility: delete a LinkedIn post
├── logo.png                  # Smaraan brand logo (embedded in HTML)
├── Dockerfile                # Container: Python + Playwright + FFmpeg
├── requirements.txt          # Python dependencies
├── .dockerignore             # Files excluded from Docker build
├── .gitignore                # Files excluded from git
├── .env                      # LinkedIn API credentials (NOT in git)
├── post_schedule.json        # Rotation state (category index, daily count)
├── posted_log.json           # All posted content log (duplicate prevention)
├── run_auto_post.bat         # Windows Task Scheduler launcher
├── inbox/                    # Source text files (by category)
│   ├── wisdom_*.txt          # Sacred scripture quotes (19 files)
│   ├── fallacy_*.txt         # Logical fallacies (20 files)
│   ├── framework_*.txt       # Mental frameworks (20 files)
│   ├── jargon_*.txt          # Corporate jargon decoded (20 files)
│   ├── manipulation_*.txt    # Persuasion tactics (20 files)
│   ├── paradox_*.txt         # Counterintuitive truths (20 files)
│   ├── psych_*.txt           # Psychological effects (20 files)
│   ├── razor_*.txt           # Mental razors/shortcuts (20 files)
│   └── unwritten_*.txt       # Unwritten office rules (20 files)
├── content/                  # Generated slide JSONs
├── output/                   # Generated videos (not in git)
└── processed/                # Posted files moved here (not in git)
```

---

## Brand

**Smaraan** (स्मरण) — Hindi for "to remember"

Logo and brand name are embedded as a watermark in every video.

---

## License

Private project. All rights reserved.

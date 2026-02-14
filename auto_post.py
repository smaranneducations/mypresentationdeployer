"""
AUTO POST SCHEDULER
====================

Automatically picks the next file to post, rotating across categories
for maximum variety, then runs the full pipeline (content -> video -> LinkedIn).

Category rotation order (optimized for LinkedIn engagement variety):
  1. ceo         (leadership)     - always strong engagement
  2. fairytale   (storytelling)   - pattern interrupt, memorable
  3. book        (education)      - value-driven, shareable
  4. fallacy     (philosophy)     - thought-provoking
  5. athlete     (personal growth)- motivational
  6. discovery   (science)        - curiosity-driven
  7. sp500       (business)       - cautionary/strategic
  8. movie       (creativity)     - cultural, relatable
  9. framework   (education)      - practical, save-worthy
  10. jargon     (career)         - humorous, relatable
  11. scientist  (science)        - inspirational
  12. critthink  (philosophy)     - intellectual
  13. ratio      (science)        - mind-blowing

Posts 2x/day at optimal LinkedIn times:
  - Morning:  8:00 AM  (professionals checking feed before work)
  - Midday:  12:30 PM  (lunch break scrolling)

Usage:
    python auto_post.py              # Post the next one in rotation
    python auto_post.py --dry-run    # Preview what would be posted (no publish)
    python auto_post.py --status     # Show current rotation state
"""

import sys
import json
import shutil
import logging
from pathlib import Path
from datetime import datetime

import hashlib

from content_generator import generate_slides_from_text
from video_producer import produce_video
from linkedin_publisher import generate_post_text, publish_to_linkedin

# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).parent
INBOX_DIR = BASE_DIR / "inbox"
CONTENT_DIR = BASE_DIR / "content"
PROCESSED_DIR = BASE_DIR / "processed"
OUTPUT_DIR = BASE_DIR / "output"
STATE_FILE = BASE_DIR / "post_schedule.json"
POSTED_LOG = BASE_DIR / "posted_log.json"
LOG_FILE = BASE_DIR / "auto_post.log"

# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("auto_post")

# ============================================================
# CATEGORY ROTATION ORDER
# ============================================================
# Designed to alternate between different "vibes" so the feed
# never feels repetitive. Mixes serious/light, business/personal.

CATEGORY_ROTATION = [
    "wisdom",        # sacred scripture - Tier 0, deep loyalty
    "manipulation",  # dark psychology - highest viral potential
    "fallacy",       # logical traps - proven engagement
    "wisdom",        # sacred scripture - alternated for balance
    "unwritten",     # office politics - unique on LinkedIn
    "razor",         # mental shortcuts - sharp, quotable
    "wisdom",        # sacred scripture - mixed across religions
    "paradox",       # counterintuitive - brain-breaking hooks
    "jargon",        # corporate decode - humor + relatability
    "psych",         # behavioral science - self-recognition
    "framework",     # thinking tools - save-worthy
]

# Target duration (30% slower than 2x = ~70s per video)
TARGET_DURATION = 70  # seconds


# ============================================================
# STATE MANAGEMENT
# ============================================================

def _load_state() -> dict:
    """Load the rotation state from disk."""
    if STATE_FILE.exists():
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "category_index": 0,
        "posts_today": 0,
        "last_post_date": None,
        "last_post_time": None,
        "total_posts": 0,
        "history": [],
    }


def _save_state(state: dict):
    """Save the rotation state to disk."""
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


# ============================================================
# POSTED CONTENT LOG  (duplicate prevention)
# ============================================================

def _load_posted_log() -> dict:
    """Load the posted content log."""
    if POSTED_LOG.exists():
        with open(POSTED_LOG, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"version": 1, "description": "Tracks all posted content to prevent duplicates during regeneration", "posts": [], "content_hashes": {}}


def _save_posted_log(log_data: dict):
    """Save the posted content log."""
    with open(POSTED_LOG, "w", encoding="utf-8") as f:
        json.dump(log_data, f, indent=2, ensure_ascii=False)


def _content_hash(text: str) -> str:
    """Create a hash of text content for duplicate detection."""
    # Normalize: lowercase, strip whitespace, remove extra spaces
    normalized = " ".join(text.lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def log_posted_content(file_path: Path, category: str, post_id: str = "", theme: str = ""):
    """Record a posted file in the log for duplicate prevention."""
    log_data = _load_posted_log()
    text = file_path.read_text(encoding="utf-8").strip()
    content_hash = _content_hash(text)

    entry = {
        "filename": file_path.name,
        "category": category,
        "theme": theme,
        "post_id": post_id,
        "content_hash": content_hash,
        "first_line": text.split("\n")[0][:200],
        "posted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "word_count": len(text.split()),
    }

    log_data["posts"].append(entry)
    log_data["content_hashes"][content_hash] = file_path.name

    _save_posted_log(log_data)
    log.info(f"Logged to posted_log.json: {file_path.name} (hash: {content_hash})")


def is_duplicate_content(text: str) -> bool:
    """Check if content has already been posted (by hash)."""
    log_data = _load_posted_log()
    content_hash = _content_hash(text)
    return content_hash in log_data.get("content_hashes", {})


# ============================================================
# FILE PICKER
# ============================================================

def pick_next_file(state: dict) -> tuple[Path, str] | None:
    """
    Pick the next file to post, rotating through categories.

    Returns (file_path, category) or None if nothing available.
    """
    num_categories = len(CATEGORY_ROTATION)
    start_index = state["category_index"]

    # Try each category in rotation order, starting from current index
    for offset in range(num_categories):
        cat_index = (start_index + offset) % num_categories
        category = CATEGORY_ROTATION[cat_index]

        # Find available files for this category
        pattern = f"{category}_*.txt"
        available = sorted(INBOX_DIR.glob(pattern))

        if available:
            # Pick the first (lowest number) file
            chosen = available[0]
            # Advance rotation to NEXT category for next time
            state["category_index"] = (cat_index + 1) % num_categories
            log.info(f"Picked: {chosen.name} (category: {category}, "
                     f"next rotation: {CATEGORY_ROTATION[state['category_index']]})")
            return chosen, category

        log.info(f"No files for category '{category}', trying next...")

    log.warning("No files available in any category!")
    return None


# ============================================================
# FULL PIPELINE
# ============================================================

def run_pipeline(file_path: Path, category: str, dry_run: bool = False) -> dict | None:
    """Run the complete pipeline: content -> video -> LinkedIn post."""

    log.info(f"{'[DRY RUN] ' if dry_run else ''}Starting pipeline for: {file_path.name}")

    # ── 1. Read original text ──
    text_content = file_path.read_text(encoding="utf-8").strip()
    log.info(f"Read {len(text_content.split())} words")

    # ── 2. Generate content with 2x speed ──
    result = generate_slides_from_text(text_content, category, TARGET_DURATION)
    theme = result["theme"]
    duration = result["duration_seconds"]
    slide_count = result["slide_count"]
    title = result["presentation"]["presentation_title"]
    log.info(f"Content: theme={theme}, slides={slide_count}, duration={duration}s")
    log.info(f"Title: {title}")

    # Save content JSON
    CONTENT_DIR.mkdir(exist_ok=True)
    stem = file_path.stem
    content_json = CONTENT_DIR / f"{stem}.json"
    with open(content_json, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    # ── 3. Generate post text ──
    post_text = generate_post_text(result, file_path.name, text_content)
    log.info(f"Post text: {len(post_text)} chars")

    if dry_run:
        log.info("[DRY RUN] Would post:")
        try:
            sys.stdout.buffer.write(post_text.encode("utf-8"))
            sys.stdout.buffer.write(b"\n")
            sys.stdout.buffer.flush()
        except Exception:
            print(post_text.encode("ascii", errors="replace").decode())
        return {"file": file_path.name, "theme": theme, "dry_run": True}

    # ── 4. Copy content to output with timestamp ──
    OUTPUT_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = OUTPUT_DIR / f"{stem}_{timestamp}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    # ── 5. Produce video ──
    log.info("Producing video...")
    video_path = produce_video(str(json_path))
    log.info(f"Video done: {video_path}")

    # ── 6. Publish to LinkedIn ──
    log.info("Publishing to LinkedIn...")
    video_title = title
    linkedin_result = publish_to_linkedin(video_path, post_text, video_title=video_title)
    log.info(f"Published! Post ID: {linkedin_result.get('post_id', 'unknown')}")

    # ── 7. Log posted content (for duplicate prevention) ──
    log_posted_content(
        file_path, category,
        post_id=linkedin_result.get("post_id", ""),
        theme=theme,
    )

    # ── 8. Move file to processed ──
    PROCESSED_DIR.mkdir(exist_ok=True)
    dest = PROCESSED_DIR / f"{timestamp}_{file_path.name}"
    shutil.move(str(file_path), str(dest))
    log.info(f"Moved {file_path.name} -> processed/{dest.name}")

    return {
        "file": file_path.name,
        "theme": theme,
        "video": video_path,
        "post_id": linkedin_result.get("post_id"),
        "timestamp": timestamp,
    }


# ============================================================
# MAIN
# ============================================================

def main():
    args = sys.argv[1:]

    state = _load_state()
    today = datetime.now().strftime("%Y-%m-%d")

    # Reset daily counter if new day
    if state.get("last_post_date") != today:
        state["posts_today"] = 0

    # ── --status: show current state ──
    if "--status" in args:
        print(f"\n{'='*50}")
        print(f"AUTO POST STATUS")
        print(f"{'='*50}")
        print(f"Next category:  {CATEGORY_ROTATION[state['category_index']]}")
        print(f"Posts today:    {state['posts_today']}/2")
        print(f"Total posts:    {state['total_posts']}")
        print(f"Last post:      {state.get('last_post_time', 'Never')}")

        # Count available files per category
        print(f"\nAvailable files per category:")
        total_available = 0
        for cat in CATEGORY_ROTATION:
            count = len(list(INBOX_DIR.glob(f"{cat}_*.txt")))
            total_available += count
            marker = " <-- NEXT" if cat == CATEGORY_ROTATION[state["category_index"]] else ""
            print(f"  {cat:14s}: {count:3d} files{marker}")
        print(f"  {'TOTAL':14s}: {total_available:3d} files")

        if state.get("history"):
            print(f"\nRecent posts:")
            for entry in state["history"][-5:]:
                print(f"  {entry.get('timestamp', '?'):20s} | {entry.get('file', '?')}")
        print()
        return

    # ── --dry-run: preview only ──
    dry_run = "--dry-run" in args

    # ── Check daily limit ──
    if state["posts_today"] >= 2 and not dry_run:
        log.info(f"Already posted {state['posts_today']} times today. Skipping.")
        log.info("Daily limit is 2 posts. Will resume tomorrow.")
        return

    # ── Pick next file ──
    result = pick_next_file(state)
    if result is None:
        log.warning("No files to post. Refill the inbox/ directory!")
        return

    file_path, category = result

    # ── Run pipeline ──
    try:
        pipeline_result = run_pipeline(file_path, category, dry_run=dry_run)

        if not dry_run and pipeline_result:
            # Update state
            state["posts_today"] += 1
            state["total_posts"] += 1
            state["last_post_date"] = today
            state["last_post_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            state["history"].append({
                "file": pipeline_result["file"],
                "theme": pipeline_result.get("theme"),
                "post_id": pipeline_result.get("post_id"),
                "timestamp": pipeline_result.get("timestamp"),
            })
            # Keep only last 100 entries in history
            state["history"] = state["history"][-100:]
            _save_state(state)

            log.info(f"SUCCESS! Posts today: {state['posts_today']}/2, "
                     f"Total: {state['total_posts']}")
        elif dry_run:
            log.info("[DRY RUN] State not updated.")
            _save_state(state)

    except Exception as e:
        log.error(f"Pipeline failed: {e}", exc_info=True)
        # Save state even on failure (rotation index was already advanced)
        _save_state(state)
        sys.exit(1)


if __name__ == "__main__":
    main()

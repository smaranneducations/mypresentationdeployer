"""
PUBLISH ONE VIDEO
==================

Picks a specific file (or the next in round-robin),
uses pre-generated content from content/ directory,
generates video, and publishes to LinkedIn.

Usage:
    python publish_one.py                                  # Next file in round-robin
    python publish_one.py inbox/ceo_02_jack_welch.txt      # Specific file
"""

import sys
import json
import shutil
from pathlib import Path
from datetime import datetime

from video_producer import produce_video
from linkedin_publisher import generate_post_text, publish_to_linkedin
from auto_post import log_posted_content

BASE_DIR = Path(__file__).parent
INBOX_DIR = BASE_DIR / "inbox"
CONTENT_DIR = BASE_DIR / "content"
PROCESSED_DIR = BASE_DIR / "processed"
OUTPUT_DIR = BASE_DIR / "output"


def process_and_publish(file_path: Path) -> dict:
    """Full pipeline: text file -> pre-generated content -> video -> LinkedIn post."""

    print(f"\n{'='*60}")
    print(f"FULL PIPELINE: {file_path.name}")
    print(f"{'='*60}\n")

    # ── 1. Read original text ──
    text_content = file_path.read_text(encoding="utf-8").strip()
    print(f"[READ] {len(text_content.split())} words from {file_path.name}")

    # ── 2. Load pre-generated content ──
    stem = file_path.stem
    content_json = CONTENT_DIR / f"{stem}.json"
    if not content_json.exists():
        print(f"[ERROR] No pre-generated content found: {content_json}")
        print(f"        Run: python content_generator.py")
        sys.exit(1)

    with open(content_json, "r", encoding="utf-8") as f:
        pipeline_result = json.load(f)

    theme = pipeline_result["theme"]
    duration = pipeline_result["duration_seconds"]
    slide_count = pipeline_result["slide_count"]
    title = pipeline_result["presentation"]["presentation_title"]
    print(f"[CONTENT] Theme: {theme} | {slide_count} slides | {duration}s")
    print(f"[TITLE] {title}")

    # ── 3. Copy content JSON to output with timestamp ──
    OUTPUT_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = OUTPUT_DIR / f"{stem}_{timestamp}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(pipeline_result, f, indent=2, ensure_ascii=False)

    # ── 4. Generate video ──
    print(f"\n[VIDEO] Producing video...")
    video_path = produce_video(str(json_path))
    print(f"[VIDEO] Done: {video_path}")

    # ── 5. Generate LinkedIn post text ──
    post_text = generate_post_text(pipeline_result, file_path.name, text_content)
    print(f"\n[POST TEXT]")
    print("-"*40)
    try:
        sys.stdout.buffer.write(post_text.encode("utf-8"))
        sys.stdout.buffer.write(b"\n")
        sys.stdout.buffer.flush()
    except Exception:
        print(post_text.encode("ascii", errors="replace").decode())
    print("-"*40)

    # ── 6. Publish to LinkedIn ──
    # Use the presentation title (plain ASCII) as the video title
    video_title = title
    result = publish_to_linkedin(video_path, post_text, video_title=video_title)

    # ── 7. Log posted content ──
    category = file_path.stem.split("_")[0]
    log_posted_content(
        file_path, category,
        post_id=result.get("post_id", ""),
        theme=theme,
    )

    # ── 8. Move file to processed ──
    PROCESSED_DIR.mkdir(exist_ok=True)
    dest = PROCESSED_DIR / f"{timestamp}_{file_path.name}"
    shutil.move(str(file_path), str(dest))
    print(f"[MOVED] {file_path.name} -> processed/{dest.name}")

    print(f"\n{'='*60}")
    print(f"PUBLISHED TO LINKEDIN!")
    print(f"Video: {video_path}")
    print(f"{'='*60}\n")

    return {
        "file": file_path.name,
        "theme": theme,
        "video": video_path,
        "post_text": post_text,
        "linkedin_result": result,
    }


if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
        if not target.is_absolute():
            target = BASE_DIR / target
    else:
        # Pick first file alphabetically from inbox
        files = sorted(INBOX_DIR.glob("*.txt"))
        if not files:
            print("No files in inbox/")
            sys.exit(1)
        target = files[0]

    if not target.exists():
        print(f"File not found: {target}")
        sys.exit(1)

    process_and_publish(target)

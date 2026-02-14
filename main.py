"""
MAIN FILE PROCESSOR
====================

Watches the 'inbox' folder for .txt files.
Picks one file at a time, processes it through the Gemini pipeline,
then moves it to the 'processed' folder.

Processing flow:
  1. Scan inbox for .txt files
  2. Pick the oldest file (FIFO order)
  3. Read its content
  4. Generate random duration (4-7 minutes)
  5. Run Gemini pipeline:
       Step 1: text → emotion
       Step 2: text + emotion + duration → slide content JSON
  6. (Later: generate HTML, record, upload)
  7. Move file to processed folder
  8. Repeat until inbox is empty
"""

import os
import sys
import time
import shutil
import random
import json
from pathlib import Path
from datetime import datetime

from gemini_pipeline import run_pipeline

# ── Folder paths ──
BASE_DIR = Path(__file__).parent
INBOX_DIR = BASE_DIR / "inbox"
PROCESSED_DIR = BASE_DIR / "processed"
OUTPUT_DIR = BASE_DIR / "output"  # for generated presentations


def ensure_folders():
    """Create required folders if they don't exist."""
    INBOX_DIR.mkdir(exist_ok=True)
    PROCESSED_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)


def get_inbox_files() -> list[Path]:
    """Get all .txt files in inbox, sorted by modification time (oldest first)."""
    files = sorted(
        INBOX_DIR.glob("*.txt"),
        key=lambda f: f.stat().st_mtime
    )
    return files


def move_to_processed(file_path: Path):
    """Move a processed file from inbox to processed folder with timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_name = f"{timestamp}_{file_path.name}"
    dest = PROCESSED_DIR / new_name
    shutil.move(str(file_path), str(dest))
    print(f"[MOVED] {file_path.name} -> processed/{new_name}")
    return dest


def process_file(file_path: Path, use_mock: bool = True) -> dict:
    """
    Process a single text file through the full pipeline.
    
    Returns the pipeline result dict.
    """
    print(f"\n{'='*60}")
    print(f"[PROCESSING] {file_path.name}")
    print(f"{'='*60}")

    # ── 1. Read content ──
    text_content = file_path.read_text(encoding="utf-8").strip()
    word_count = len(text_content.split())
    line_count = len(text_content.splitlines())
    print(f"[READ] {word_count} words, {line_count} lines")

    if not text_content:
        print(f"[SKIP] Empty file: {file_path.name}")
        move_to_processed(file_path)
        return None

    # ── 2. Generate random duration (4-7 minutes) ──
    duration_seconds = random.randint(90, 120)
    minutes = duration_seconds // 60
    seconds = duration_seconds % 60
    print(f"[DURATION] Random: {duration_seconds}s ({minutes}m {seconds}s)")

    # ── 3. Run Gemini pipeline ──
    result = run_pipeline(text_content, duration_seconds, use_mock=use_mock)

    # ── 4. Save pipeline output as JSON ──
    output_name = f"{file_path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    output_path = OUTPUT_DIR / output_name
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"[SAVED] Pipeline output -> output/{output_name}")

    # ── 5. Move file to processed ──
    move_to_processed(file_path)

    # ── Summary ──
    print(f"\n[DONE] {file_path.name}")
    print(f"  Theme:    {result['theme']}")
    print(f"  Duration: {result['duration_seconds']}s")
    print(f"  Slides:   {result['slide_count']}")
    print(f"  Design:   {result['design']['overall_intensity']} / {result['design']['color_accent_1']}")

    return result


def run_once(use_mock: bool = True):
    """Process all files currently in inbox, then stop."""
    ensure_folders()
    files = get_inbox_files()

    if not files:
        print("[INBOX] No .txt files found in inbox/")
        return

    print(f"[INBOX] Found {len(files)} file(s) to process")

    for file_path in files:
        process_file(file_path, use_mock=use_mock)
        print()


def run_watcher(use_mock: bool = True, poll_interval: int = 5):
    """
    Continuously watch inbox folder and process files as they appear.
    Poll every `poll_interval` seconds.
    """
    ensure_folders()
    print(f"[WATCHER] Watching inbox/ for .txt files (poll every {poll_interval}s)")
    print(f"[WATCHER] Press Ctrl+C to stop\n")

    try:
        while True:
            files = get_inbox_files()
            if files:
                # Process one file at a time
                process_file(files[0], use_mock=use_mock)
            time.sleep(poll_interval)
    except KeyboardInterrupt:
        print("\n[WATCHER] Stopped.")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "once"

    if mode == "watch":
        run_watcher(use_mock=True)
    elif mode == "once":
        run_once(use_mock=True)
    else:
        print(f"Usage: python main.py [once|watch]")
        print(f"  once  - Process all inbox files and exit (default)")
        print(f"  watch - Continuously watch inbox for new files")

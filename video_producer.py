"""
VIDEO PRODUCER
===============

Combines all pieces to produce the final video:
  1. Generate HTML presentation from pipeline output
  2. Record HTML playback as video using Playwright
  3. Generate ambient audio programmatically
  4. Merge video + audio with FFmpeg

All fully programmatic. No LLM calls. No external media files.
"""

import json
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

from html_generator import generate_html
from audio_generator import generate_audio


# Video settings
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
VIDEO_FPS = 30


def record_presentation(html_path: str, video_path: str, duration_seconds: int) -> str:
    """
    Open the HTML presentation in a headless browser and record it as video.

    Uses Playwright's built-in video recording.
    """
    print(f"[VIDEO] Recording presentation: {html_path}")
    print(f"[VIDEO] Target duration: {duration_seconds}s, Resolution: {VIDEO_WIDTH}x{VIDEO_HEIGHT}")

    html_uri = Path(html_path).resolve().as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": VIDEO_WIDTH, "height": VIDEO_HEIGHT},
            record_video_dir=str(Path(video_path).parent),
            record_video_size={"width": VIDEO_WIDTH, "height": VIDEO_HEIGHT},
        )

        page = context.new_page()
        page.goto(html_uri)
        print(f"[VIDEO] Browser opened, recording started...")

        # Wait for the presentation to complete
        # The HTML sets document.title = 'PRESENTATION_DONE' when finished
        elapsed = 0
        poll_interval = 2
        while elapsed < duration_seconds + 10:  # +10s buffer
            time.sleep(poll_interval)
            elapsed += poll_interval

            try:
                title = page.title()
                if title == "PRESENTATION_DONE":
                    print(f"[VIDEO] Presentation finished at {elapsed}s")
                    # Wait a moment for final frame
                    time.sleep(2)
                    break
            except Exception:
                pass

            if elapsed % 30 == 0:
                print(f"[VIDEO] Recording... {elapsed}s / {duration_seconds}s")

        # Close and save video
        page.close()
        context.close()
        browser.close()

    # Playwright saves video with auto-generated name, find and rename it
    video_dir = Path(video_path).parent
    webm_files = sorted(video_dir.glob("*.webm"), key=lambda f: f.stat().st_mtime, reverse=True)
    if webm_files:
        recorded_file = webm_files[0]
        # Convert to target path (may already be .webm)
        if str(video_path).endswith(".webm"):
            recorded_file.rename(video_path)
        else:
            # It's a .webm, we'll handle conversion in merge step
            target_webm = Path(video_path).with_suffix(".webm")
            recorded_file.rename(target_webm)
            print(f"[VIDEO] Recorded: {target_webm}")
            return str(target_webm)

    print(f"[VIDEO] Recorded: {video_path}")
    return video_path


def merge_video_audio(video_path: str, audio_path: str, output_path: str) -> str:
    """
    Merge video and audio into final MP4 using FFmpeg.
    Handles .webm input from Playwright.
    """
    print(f"[MERGE] Combining video + audio...")
    print(f"[MERGE] Video: {video_path}")
    print(f"[MERGE] Audio: {audio_path}")
    print(f"[MERGE] Output: {output_path}")

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        output_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[MERGE] FFmpeg error:\n{result.stderr[-500:]}")
        raise RuntimeError("FFmpeg merge failed")

    size_mb = Path(output_path).stat().st_size / (1024 * 1024)
    print(f"[MERGE] Done! Final video: {output_path} ({size_mb:.1f} MB)")
    return output_path


def produce_video(pipeline_json_path: str, output_dir: str = None) -> str:
    """
    Full end-to-end video production from pipeline JSON.

    Args:
        pipeline_json_path: Path to the pipeline output JSON
        output_dir: Directory for all output files

    Returns:
        Path to final .mp4 video
    """
    # Load pipeline result
    with open(pipeline_json_path, "r", encoding="utf-8") as f:
        result = json.load(f)

    theme = result["theme"]
    duration = result["duration_seconds"]
    stem = Path(pipeline_json_path).stem

    if output_dir is None:
        output_dir = str(Path(pipeline_json_path).parent)

    output_base = Path(output_dir)
    output_base.mkdir(exist_ok=True)

    html_path = str(output_base / f"{stem}.html")
    audio_path = str(output_base / f"{stem}_audio.wav")
    video_raw_path = str(output_base / f"{stem}_raw.webm")
    final_path = str(output_base / f"{stem}_final.mp4")

    print(f"\n{'='*60}")
    print(f"VIDEO PRODUCTION: {stem}")
    print(f"Theme: {theme} | Duration: {duration}s ({duration//60}m {duration%60}s)")
    print(f"{'='*60}\n")

    # Step 1: Generate HTML
    print("[STEP 1/4] Generating HTML presentation...")
    generate_html(result, html_path)

    # Step 2: Generate audio
    # Extract category from filename (e.g., "wisdom_01_gita..." -> "wisdom")
    category = stem.split("_")[0] if "_" in stem else ""
    print(f"\n[STEP 2/4] Generating ambient audio (category: {category})...")
    generate_audio(theme, duration, audio_path, category=category)

    # Step 3: Record video
    print("\n[STEP 3/4] Recording presentation as video...")
    actual_video = record_presentation(html_path, video_raw_path, duration)

    # Step 4: Merge
    print("\n[STEP 4/4] Merging video + audio...")
    merge_video_audio(actual_video, audio_path, final_path)

    print(f"\n{'='*60}")
    print(f"COMPLETE! Final video: {final_path}")
    print(f"{'='*60}\n")

    return final_path


# ============================================================
# CLI
# ============================================================

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        # Find first JSON in output/
        output_dir = Path(__file__).parent / "output"
        jsons = sorted(output_dir.glob("*.json"))
        if not jsons:
            print("Usage: python video_producer.py <pipeline_output.json>")
            print("No JSON files found in output/")
            sys.exit(1)
        json_path = str(jsons[0])
        print(f"Auto-selected: {json_path}")
    else:
        json_path = sys.argv[1]

    produce_video(json_path)

"""
Create the LinkedIn post for an already-uploaded video.

Usage:
    python create_post_now.py <content_json> <video_urn> [video_title]

Example:
    python create_post_now.py ceo_01_steve_jobs urn:li:video:D4E10AQE8k6TBdCFetQ
"""
import sys
import json
from pathlib import Path
from linkedin_publisher import generate_post_text, create_post

BASE_DIR = Path(__file__).parent

# ── Determine which content to use ──
stem = sys.argv[1] if len(sys.argv) > 1 else "ceo_01_steve_jobs"
video_urn = sys.argv[2] if len(sys.argv) > 2 else "urn:li:video:D4E10AQE8k6TBdCFetQ"
video_title_override = sys.argv[3] if len(sys.argv) > 3 else None

# Load pipeline result
content_path = BASE_DIR / "content" / f"{stem}.json"
if not content_path.exists():
    print(f"[ERROR] Content file not found: {content_path}")
    sys.exit(1)

r = json.load(open(content_path, "r", encoding="utf-8"))

# Load original text (check inbox first, then processed)
filename = f"{stem}.txt"
inbox_path = BASE_DIR / "inbox" / filename
orig = None

if inbox_path.exists():
    orig = inbox_path.read_text(encoding="utf-8")
else:
    # Search in processed/ directory (file may have timestamp prefix)
    processed_dir = BASE_DIR / "processed"
    if processed_dir.exists():
        matches = sorted(processed_dir.glob(f"*{filename}"), reverse=True)
        if matches:
            orig = matches[0].read_text(encoding="utf-8")
            print(f"[INFO] Loaded original text from: {matches[0].name}")

if orig is None:
    print(f"[ERROR] Original text not found in inbox/ or processed/ for: {filename}")
    sys.exit(1)

# Generate post text
post_text = generate_post_text(r, filename, orig)
print(f"\n{'='*50}")
print("GENERATED POST TEXT:")
print(f"{'='*50}")
try:
    sys.stdout.buffer.write(post_text.encode("utf-8"))
    sys.stdout.buffer.write(b"\n")
    sys.stdout.buffer.flush()
except Exception:
    print(post_text.encode("ascii", errors="replace").decode())
print(f"{'='*50}")
print(f"Length: {len(post_text)} chars\n")

# Use presentation title as video title if not overridden
video_title = video_title_override or r["presentation"]["presentation_title"]

result = create_post(post_text, video_urn, video_title=video_title)
print(f"\nResult: {result}")

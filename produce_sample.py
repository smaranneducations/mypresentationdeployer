"""
Quick sample video producer for testing.
Creates a short (~60s) presentation to verify the full pipeline works.
"""

import json
from pathlib import Path
from gemini_pipeline import run_pipeline
from video_producer import produce_video

# Short sample text
sample_text = """
When I ask Cursor something and it can tell me it's done by doing it superficially,
it takes that route. It optimizes for speed over correctness.
Do all smart things want to cut corners? Understanding this is power.
"""

# Use realistic LinkedIn-optimized duration (90-120 seconds)
SAMPLE_DURATION = 105  # ~1m45s - middle of optimal range

print("=" * 60)
print("SAMPLE VIDEO PRODUCTION (short test)")
print("=" * 60)

# Step 1: Run pipeline with short duration
result = run_pipeline(sample_text.strip(), SAMPLE_DURATION, use_mock=True)

# Save pipeline output
output_dir = Path(__file__).parent / "output"
output_dir.mkdir(exist_ok=True)
json_path = str(output_dir / "sample_test.json")

with open(json_path, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"\nPipeline output saved: {json_path}")
print(f"Theme: {result['theme']}, Slides: {result['slide_count']}, Duration: {result['duration_seconds']}s")

# Step 2: Produce video
final_video = produce_video(json_path)
print(f"\nDone! Video at: {final_video}")

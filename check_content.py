"""Quick check of generated content quality."""
import json
from pathlib import Path

content_dir = Path("content")
files = sorted(content_dir.glob("*.json"))

low_slide_count = []
for f in files:
    r = json.load(open(f, "r", encoding="utf-8"))
    sc = r["slide_count"]
    dur = r["duration_seconds"]
    if sc < 6:
        low_slide_count.append((f.name, sc, dur))

print(f"Total content files: {len(files)}")
print(f"\nFiles with < 6 slides ({len(low_slide_count)}):")
for name, sc, dur in low_slide_count:
    print(f"  {name:50s} -> {sc} slides, {dur}s")

# Show a good example
print("\n=== Sample: ceo_02_jack_welch.json ===")
r = json.load(open("content/ceo_02_jack_welch.json", "r", encoding="utf-8"))
for i, s in enumerate(r["presentation"]["slides"]):
    stype = s["slide_type"]
    dur = s["duration"]
    heading = s.get("heading", s.get("quote_text", ""))[:60]
    print(f"  {i+1}. [{stype:12s}] {dur}s | {heading}")

print("\n=== Sample: book_01_think_grow_rich.json ===")
r = json.load(open("content/book_01_think_grow_rich.json", "r", encoding="utf-8"))
for i, s in enumerate(r["presentation"]["slides"]):
    stype = s["slide_type"]
    dur = s["duration"]
    heading = s.get("heading", s.get("quote_text", ""))[:60]
    print(f"  {i+1}. [{stype:12s}] {dur}s | {heading}")

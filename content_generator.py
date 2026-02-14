"""
CONTENT GENERATOR
==================

Reads each .txt file from inbox and generates the full pipeline JSON
(theme + design + slides) using the ACTUAL content from the file.

This replaces the need for the Gemini pipeline by pre-generating
all slide content from the source text.

Each text file gets a corresponding .json file in the content/ directory.
"""

import json
import random
import re
import textwrap
from pathlib import Path
from theme_design_config import (
    THEMES, THEME_DESIGN_MAP,
    SLIDE_DURATION, AVERAGE_SLIDE_DURATION, calculate_slide_count,
)

BASE_DIR = Path(__file__).parent
INBOX_DIR = BASE_DIR / "inbox"
CONTENT_DIR = BASE_DIR / "content"

# ============================================================
# CATEGORY -> THEME MAPPING
# ============================================================

CATEGORY_THEME = {
    # ── Tier 0 category (sacred wisdom) ──
    "wisdom":        "philosophy",       # Contemplative, golden/purple — scriptures & timeless truth
    # ── Tier 1 categories ──
    "fallacy":       "philosophy",       # Contemplative, deep purple
    "jargon":        "career",           # Energetic, professional
    "framework":     "education",        # Engaging, structured
    "manipulation":  "politics",         # Intense, power red
    "unwritten":     "business",         # Authoritative, corporate blue
    "paradox":       "philosophy",       # Contemplative, mind-bending
    "psych":         "science",          # Analytical, precise teal
    "razor":         "technology",       # Sharp, electric cyan
}


# ============================================================
# TEXT PARSING UTILITIES
# ============================================================

def _clean(text: str) -> str:
    """Clean up text: strip whitespace, collapse double spaces."""
    return re.sub(r'\s+', ' ', text.strip())


def _split_into_segments(text: str) -> list[str]:
    """Split text into meaningful segments (paragraphs/lines/sentences)."""
    # Split on double newlines first (paragraphs)
    paragraphs = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]

    # If only one paragraph, split on single newlines
    if len(paragraphs) == 1:
        paragraphs = [l.strip() for l in text.split('\n') if l.strip()]

    # If still only 1-2 segments, break them into sentences
    # This handles dense single-paragraph content (e.g., books)
    if len(paragraphs) <= 2:
        expanded = []
        for p in paragraphs:
            sents = _split_into_sentences(p)
            if len(sents) > 2:
                expanded.extend(sents)
            else:
                expanded.append(p)
        if len(expanded) > len(paragraphs):
            paragraphs = expanded

    return paragraphs


def _split_into_sentences(text: str) -> list[str]:
    """Split text into sentences."""
    # Split on period followed by space or end, but not on abbreviations
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z"\u201C])', text)
    return [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]


def _extract_name_and_dates(text: str) -> tuple[str, str]:
    """Extract the subject name and date range from the first line."""
    first_line = text.split('\n')[0].strip()

    # Pattern: "Name (1955-2011)" or "Name (1955–2011)"
    m = re.match(r'^(.+?)\s*\(\d{4}\s*[\u2013\u2014\-]\s*(?:\d{4}|present)\)', first_line)
    if m:
        return m.group(1).strip().strip('"').strip(), first_line

    # Pattern: "TITLE — Author/Details"  (ALL-CAPS title with em-dash)
    m = re.match(r'^([A-Z][A-Z\s\':]+?)\s*[\u2014\u2013]\s*(.+)', first_line)
    if m:
        return m.group(1).strip(), first_line

    # Pattern: "Title — Author (year)" for books
    m = re.match(r'^(.+?)\s*[\u2014\u2013]\s*(.+)', first_line)
    if m:
        title_part = m.group(1).strip().strip('"').strip()
        # For books: "Think and Grow Rich — Napoleon Hill (1937)"
        return title_part, first_line

    # Pattern: "Quoted term" — description (jargon)
    m = re.match(r'^["\u201C](.+?)["\u201D]', first_line)
    if m:
        return m.group(1).strip(), first_line

    # Just use the first segment before a period
    name = first_line.split('.')[0].split('(')[0].strip()
    return name, first_line


def _extract_quote(text: str) -> str | None:
    """Find a quoted phrase in text."""
    # Look for quoted text
    m = re.search(r'["\u201C]([^"\u201D]{10,120})["\u201D]', text)
    if m:
        return m.group(1)
    return None


def _extract_takeaway(segments: list[str]) -> str | None:
    """Find a takeaway/lesson line."""
    for seg in reversed(segments):
        seg_lower = seg.lower()
        if any(kw in seg_lower for kw in ['takeaway', 'lesson', 'learn', 'bottom line', 'moral']):
            # Clean the prefix
            cleaned = re.sub(r'^(takeaway|lesson|the lesson|bottom line|moral)[:\s\u2014-]+',
                           '', seg, flags=re.IGNORECASE).strip()
            return cleaned if cleaned else seg
    return None


def _make_punchy_title(name: str, category: str) -> str:
    """Create a short punchy title for the title slide."""
    # Keep it under 8 words
    name_clean = name.strip().rstrip('.')
    if len(name_clean.split()) <= 6:
        return name_clean
    return ' '.join(name_clean.split()[:6])


def _make_subtitle(first_line: str, name: str, segments: list[str]) -> str:
    """Create a subtitle from the first line or second segment."""
    # Try to get the rest of the first line after the name
    subtitle = first_line
    if name in subtitle:
        subtitle = subtitle.replace(name, '', 1).strip()
    # Clean leading punctuation and dates
    subtitle = re.sub(r'^[\s\(\)\d\u2013\u2014\-.,;:]+', '', subtitle).strip()

    # If too short, try the second segment
    if len(subtitle) < 15 and len(segments) > 1:
        subtitle = segments[1].strip()

    # If still too short, use the first line
    if len(subtitle) < 10:
        subtitle = first_line

    # Truncate to reasonable length
    if len(subtitle) > 100:
        # Cut at a word boundary
        subtitle = subtitle[:97]
        last_space = subtitle.rfind(' ')
        if last_space > 50:
            subtitle = subtitle[:last_space] + '...'
        else:
            subtitle = subtitle + '...'

    return subtitle


def _make_heading(text: str, max_words: int = 8) -> str:
    """Truncate text to make a heading."""
    words = text.split()
    if len(words) <= max_words:
        return text.rstrip('.')
    return ' '.join(words[:max_words])


# ============================================================
# SLIDE BUILDERS
# ============================================================

def _build_title_slide(name: str, first_line: str, category: str, segments: list[str] = None) -> dict:
    """Build the opening title slide."""
    heading = _make_punchy_title(name, category)
    subtitle = _make_subtitle(first_line, name, segments or [])
    return {
        "slide_type": "title",
        "heading": heading,
        "subtitle": subtitle,
        "duration": SLIDE_DURATION["title"],
    }


def _build_quote_slide(quote: str, context: str, heading: str = "") -> dict:
    """Build a quote slide."""
    return {
        "slide_type": "quote",
        "heading": heading if heading else "",
        "quote_text": quote,
        "body_text": _clean(context)[:150],
        "duration": SLIDE_DURATION["quote"],
    }


def _build_question_slide(heading: str, big_text: str, body: str) -> dict:
    """Build a question slide."""
    return {
        "slide_type": "question",
        "heading": _make_heading(heading),
        "big_text": _truncate_at_word(big_text, 30),
        "body_text": _truncate_at_word(_clean(body), 150),
        "duration": SLIDE_DURATION["question"],
    }


def _truncate_at_word(text: str, max_chars: int) -> str:
    """Truncate text at word boundary, never mid-word."""
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    last_space = truncated.rfind(' ')
    if last_space > max_chars // 2:
        return truncated[:last_space]
    return truncated


def _build_statement_slide(heading: str, emphasis: str, big_text: str) -> dict:
    """Build a statement slide."""
    return {
        "slide_type": "statement",
        "heading": _make_heading(heading),
        "emphasis_text": _truncate_at_word(emphasis, 40),
        "big_text": _truncate_at_word(big_text, 40),
        "duration": SLIDE_DURATION["statement"],
    }


def _build_list_slide(heading: str, items: list[str]) -> dict:
    """Build a list slide."""
    # Ensure 3-5 items, each max 10 words
    clean_items = []
    for item in items[:5]:
        words = item.strip().split()
        if len(words) > 12:
            clean_items.append(' '.join(words[:12]))
        else:
            clean_items.append(item.strip())
    return {
        "slide_type": "list",
        "heading": _make_heading(heading),
        "list_items": clean_items,
        "duration": SLIDE_DURATION["list"],
    }


def _build_big_reveal_slide(heading: str, emphasis: str, body: str) -> dict:
    """Build a big reveal slide."""
    return {
        "slide_type": "big_reveal",
        "heading": _make_heading(heading),
        "emphasis_text": _truncate_at_word(emphasis, 40),
        "body_text": _truncate_at_word(_clean(body), 150),
        "duration": SLIDE_DURATION["big_reveal"],
    }


def _build_insight_slide(heading: str, quote: str, body: str) -> dict:
    """Build an insight slide."""
    return {
        "slide_type": "insight",
        "heading": _make_heading(heading),
        "quote_text": _clean(quote)[:150],
        "body_text": _clean(body)[:150],
        "duration": SLIDE_DURATION["insight"],
    }


def _build_principle_slide(heading: str, quote: str, body: str) -> dict:
    """Build a principle slide."""
    return {
        "slide_type": "principle",
        "heading": _make_heading(heading),
        "quote_text": _clean(quote)[:150],
        "body_text": _clean(body)[:150],
        "duration": SLIDE_DURATION["principle"],
    }


def _build_closing_slide(emphasis: str, takeaways: list[str]) -> dict:
    """Build the closing slide."""
    clean_takeaways = [_truncate_at_word(t.strip(), 120) for t in takeaways[:4] if t.strip()]
    if len(clean_takeaways) < 2:
        clean_takeaways.append("Think about it.")
    return {
        "slide_type": "closing",
        "heading": "The Takeaway",
        "emphasis_text": _truncate_at_word(emphasis, 40),
        "follow_up_texts": clean_takeaways,
        "duration": SLIDE_DURATION["closing"],
    }


# ============================================================
# MAIN CONTENT GENERATOR
# ============================================================

def generate_slides_from_text(text: str, category: str, duration_seconds: int) -> dict:
    """
    Parse a text file and generate proper slide content.

    Returns the full pipeline result dict.
    """
    segments = _split_into_segments(text)
    all_sentences = _split_into_sentences(text)
    name, first_line = _extract_name_and_dates(text)
    quote = _extract_quote(text)
    takeaway = _extract_takeaway(segments)
    num_slides = calculate_slide_count(duration_seconds)

    theme = CATEGORY_THEME.get(category, "philosophy")
    design = THEME_DESIGN_MAP[theme]

    slides = []

    # ── 1. TITLE SLIDE ──
    slides.append(_build_title_slide(name, first_line, category, segments))

    # ── 2. MIDDLE SLIDES ──
    # We need (num_slides - 2) middle slides
    needed = num_slides - 2
    middle_slides = []

    # Collect material for slides
    # Skip the first segment (used in title) and last (used in closing)
    body_segments = segments[1:]
    if takeaway and len(body_segments) > 1:
        body_segments = body_segments[:-1]

    # Get all sentences from body segments
    body_sentences = []
    for seg in body_segments:
        body_sentences.extend(_split_into_sentences(seg))

    # Strategy: create diverse slide types from available content
    used_sentences = set()

    # --- Quote slide (if we found a quote) ---
    if quote and len(middle_slides) < needed:
        # Find context around the quote
        context = ""
        for sent in all_sentences:
            if quote in sent:
                idx = all_sentences.index(sent)
                if idx + 1 < len(all_sentences):
                    context = all_sentences[idx + 1]
                elif idx > 0:
                    context = all_sentences[idx - 1]
                break
        if not context and body_sentences:
            context = body_sentences[0]
        middle_slides.append(_build_quote_slide(quote, context, "In Their Words"))

    # --- Statement slide from first key fact ---
    if body_sentences and len(middle_slides) < needed:
        sent = body_sentences[0]
        used_sentences.add(0)
        # Split sentence at natural break points (comma, dash, colon, semicolon)
        # to get meaningful phrases instead of arbitrary word slices
        chunks = re.split(r'[,;:\u2014\u2013\-]+', sent)
        chunks = [c.strip() for c in chunks if c.strip() and len(c.strip()) > 3]
        if len(chunks) >= 2:
            # First chunk -> emphasis, second chunk -> big text
            emphasis_words = chunks[0].split()
            emphasis = ' '.join(emphasis_words[:5]).upper().rstrip('.,;:')
            big_words = chunks[1].split()
            big = ' '.join(big_words[:5]).rstrip('.,;:')
        elif chunks:
            words = chunks[0].split()
            emphasis = ' '.join(words[:4]).upper().rstrip('.,;:')
            big = ' '.join(words[-3:]).rstrip('.,;:') if len(words) > 4 else "Think about it."
        else:
            words = sent.split()
            emphasis = ' '.join(words[:4]).upper().rstrip('.,;:')
            big = "Think about it."
        middle_slides.append(_build_statement_slide("The Key Fact", emphasis, big))

    # --- List slide (extract bullet-able content) ---
    if len(middle_slides) < needed:
        list_items = []
        for i, sent in enumerate(body_sentences):
            if i in used_sentences:
                continue
            # Short sentences work as list items
            if len(sent.split()) <= 15 and len(list_items) < 5:
                list_items.append(sent.rstrip('.'))
                used_sentences.add(i)
            elif len(list_items) < 5:
                # Truncate longer sentences
                list_items.append(' '.join(sent.split()[:12]).rstrip('.'))
                used_sentences.add(i)

        if len(list_items) >= 3:
            middle_slides.append(_build_list_slide("Key Facts", list_items))
        elif len(list_items) >= 2:
            # Not enough for a list, make individual slides
            for item in list_items[:2]:
                if len(middle_slides) < needed:
                    words = item.split()
                    emphasis = ' '.join(words[:4]).upper()
                    body = item
                    middle_slides.append(
                        _build_big_reveal_slide("Look Closer", emphasis, body)
                    )

    # --- Question slide ---
    if len(middle_slides) < needed:
        # Generate a question based on the content
        question_templates = {
            "wisdom":        ("Why Does This Still Matter?", "TIMELESS.", "Written thousands of years ago. Still true today."),
            "fallacy":       ("Do You Fall For This?", "THINK.", "This logical trap is everywhere — and you don't see it."),
            "jargon":        ("What Does It Really Mean?", "DECODE.", "The words people use reveal what they really mean."),
            "framework":     ("Do You Use This Framework?", "HOW?", "The best thinkers use structured approaches."),
            "manipulation":  ("Are You Being Played?", "WATCH.", "This tactic is used on you more than you realize."),
            "unwritten":     ("Did Anyone Tell You This?", "NO.", "Nobody tells you the real rules. Until now."),
            "paradox":       ("Does This Break Your Brain?", "THINK.", "The truth is the opposite of what you'd expect."),
            "psych":         ("Why Do You Do This?", "WHY?", "Your brain has a pattern you've never noticed."),
            "razor":         ("Can You Cut Through The Noise?", "SHARP.", "One mental tool. Infinite clarity."),
        }
        h, b, body = question_templates.get(category,
            ("The Big Question", "WHY?", "Why does this matter more than you think?"))
        middle_slides.append(_build_question_slide(h, b, body))

    # --- Insight slide from remaining content ---
    if len(middle_slides) < needed:
        unused = [body_sentences[i] for i in range(len(body_sentences)) if i not in used_sentences]
        if unused:
            middle_slides.append(_build_insight_slide(
                "The Deeper Insight",
                unused[0],
                unused[1] if len(unused) > 1 else "This changes how you see everything."
            ))

    # --- Big reveal slide ---
    if len(middle_slides) < needed:
        unused = [body_sentences[i] for i in range(len(body_sentences)) if i not in used_sentences]
        if unused:
            sent = unused[-1] if unused else body_sentences[-1]
            words = sent.split()
            emphasis = ' '.join(words[:4]).upper()
            middle_slides.append(_build_big_reveal_slide(
                "The Real Impact", emphasis, sent
            ))

    # --- Principle slide ---
    if len(middle_slides) < needed:
        unused = [body_sentences[i] for i in range(len(body_sentences)) if i not in used_sentences]
        if unused:
            middle_slides.append(_build_principle_slide(
                "The Lesson",
                unused[0],
                unused[1] if len(unused) > 1 else "Remember this."
            ))

    # --- Fill remaining with statement/insight from any available content ---
    fill_types = ["statement", "insight", "big_reveal", "principle"]
    fill_idx = 0
    while len(middle_slides) < needed:
        ftype = fill_types[fill_idx % len(fill_types)]
        fill_idx += 1

        # Use recycled content with different framing
        if body_sentences:
            sent = body_sentences[fill_idx % len(body_sentences)]
            words = sent.split()
            if ftype == "statement":
                # Split at natural punctuation for meaningful phrases
                chunks = re.split(r'[,;:\u2014\u2013\-]+', sent)
                chunks = [c.strip() for c in chunks if c.strip() and len(c.strip()) > 3]
                if len(chunks) >= 2:
                    emph = ' '.join(chunks[0].split()[:5]).upper().rstrip('.,;:')
                    big = ' '.join(chunks[1].split()[:5]).rstrip('.,;:')
                else:
                    emph = ' '.join(words[:4]).upper().rstrip('.,;:')
                    big = ' '.join(words[-3:]).rstrip('.,;:') if len(words) > 4 else "Think about it."
                middle_slides.append(_build_statement_slide(
                    "Consider This", emph, big
                ))
            elif ftype == "insight":
                middle_slides.append(_build_insight_slide(
                    "A Closer Look", sent,
                    "Let that sink in."
                ))
            elif ftype == "big_reveal":
                middle_slides.append(_build_big_reveal_slide(
                    "Here Is The Point",
                    ' '.join(words[:4]).upper(),
                    sent
                ))
            elif ftype == "principle":
                middle_slides.append(_build_principle_slide(
                    "The Principle", sent,
                    "Think about it."
                ))
        else:
            break

        if fill_idx > 10:  # Safety valve
            break

    # Trim to needed count
    middle_slides = middle_slides[:needed]
    slides.extend(middle_slides)

    # ── 3. CLOSING SLIDE ──
    # Clean emphasis: use short name or key phrase, max ~25 chars
    clean_name = name.split('(')[0].split('\u2014')[0].split('\u2013')[0].strip()
    closing_emphasis = clean_name.upper() if len(clean_name) <= 25 else clean_name.split()[0].upper()
    closing_takeaways = []

    if takeaway:
        closing_takeaways.append(takeaway)

    # Add a couple more closing thoughts from the content
    last_sentences = all_sentences[-3:] if len(all_sentences) > 3 else all_sentences[-2:]
    for sent in last_sentences:
        if sent not in closing_takeaways and len(closing_takeaways) < 3:
            if len(sent) < 130:
                closing_takeaways.append(sent)

    if len(closing_takeaways) < 2:
        closing_takeaways.append(f"Remember {name}.")

    slides.append(_build_closing_slide(closing_emphasis, closing_takeaways))

    # ── 4. ADJUST DURATIONS TO MATCH EXACTLY ──
    total_so_far = sum(s["duration"] for s in slides)
    diff = duration_seconds - total_so_far

    if diff > 0:
        # Spread extra time across middle slides
        for i in range(1, len(slides) - 1):
            if diff <= 0:
                break
            add = min(3, diff)
            slides[i]["duration"] += add
            diff -= add
        if diff > 0:
            slides[-1]["duration"] += diff
    elif diff < 0:
        # Reduce time from middle slides
        for i in range(1, len(slides) - 1):
            if diff >= 0:
                break
            reduce = min(3, -diff)
            if slides[i]["duration"] - reduce >= 6:
                slides[i]["duration"] -= reduce
                diff += reduce
        if diff < 0:
            slides[-1]["duration"] += diff

    actual_total = sum(s["duration"] for s in slides)

    # Build presentation title from the subject name
    pres_title = name

    return {
        "theme": theme,
        "design": design,
        "duration_seconds": actual_total,
        "slide_count": len(slides),
        "presentation": {
            "presentation_title": pres_title,
            "total_duration_seconds": actual_total,
            "slides": slides,
        },
    }


# ============================================================
# BATCH GENERATOR
# ============================================================

def generate_all_content():
    """Generate content JSON for every .txt file in inbox."""
    CONTENT_DIR.mkdir(exist_ok=True)

    files = sorted(INBOX_DIR.glob("*.txt"))
    print(f"Found {len(files)} files in inbox/")
    print(f"Output directory: {CONTENT_DIR}")
    print()

    success = 0
    errors = []

    for i, file_path in enumerate(files, 1):
        filename = file_path.name
        stem = file_path.stem
        category = filename.split("_")[0]

        # Random duration 90-120s
        duration = random.randint(90, 120)

        try:
            text = file_path.read_text(encoding="utf-8").strip()
            result = generate_slides_from_text(text, category, duration)

            # Save JSON
            json_path = CONTENT_DIR / f"{stem}.json"
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)

            num_slides = result["slide_count"]
            theme = result["theme"]
            actual_dur = result["duration_seconds"]
            print(f"  [{i:3d}/{len(files)}] {filename:45s} -> {theme:16s} | "
                  f"{num_slides} slides | {actual_dur}s")
            success += 1

        except Exception as e:
            print(f"  [{i:3d}/{len(files)}] {filename:45s} -> ERROR: {e}")
            errors.append((filename, str(e)))

    print(f"\nDone! {success}/{len(files)} generated successfully.")
    if errors:
        print(f"\nErrors ({len(errors)}):")
        for fn, err in errors:
            print(f"  {fn}: {err}")

    return success, errors


if __name__ == "__main__":
    generate_all_content()

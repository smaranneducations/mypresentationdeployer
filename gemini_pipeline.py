"""
TWO-STEP GEMINI PIPELINE
=========================

Step 1: Text -> Gemini -> theme (one of 15)
Step 2: Text + theme + duration + slide format spec -> Gemini -> structured JSON slides

Slide count is calculated from the ideal per-type durations (avg ~15s per slide).
Currently uses MOCK DATA. When ready, swap mock functions for real Gemini API calls.
"""

import json
import random
from theme_design_config import (
    THEMES, THEME_DESIGN_MAP,
    SLIDE_DURATION, AVERAGE_SLIDE_DURATION, calculate_slide_count,
)


# ============================================================
# SLIDE TYPES - What the HTML presentation can render
# ============================================================

SLIDE_TYPES = {
    "title": {
        "description": "Opening slide with big title and subtitle",
        "required_fields": ["heading", "subtitle"],
        "optional_fields": [],
    },
    "quote": {
        "description": "A powerful quote with commentary below",
        "required_fields": ["quote_text", "body_text"],
        "optional_fields": ["heading"],
    },
    "question": {
        "description": "Poses a question with a big emphasized answer word/phrase",
        "required_fields": ["heading", "big_text", "body_text"],
        "optional_fields": [],
    },
    "statement": {
        "description": "Bold statement with emphasis text and a big reveal line",
        "required_fields": ["heading", "emphasis_text", "big_text"],
        "optional_fields": [],
    },
    "principle": {
        "description": "A key principle shown as a quote block with commentary",
        "required_fields": ["heading", "quote_text", "body_text"],
        "optional_fields": [],
    },
    "list": {
        "description": "A heading followed by 3-5 bullet points",
        "required_fields": ["heading", "list_items"],
        "optional_fields": [],
    },
    "big_reveal": {
        "description": "Dramatic reveal with emphasis text and description",
        "required_fields": ["heading", "emphasis_text", "body_text"],
        "optional_fields": [],
    },
    "insight": {
        "description": "A deep insight shown as a pulsing quote with reflection",
        "required_fields": ["heading", "quote_text", "body_text"],
        "optional_fields": [],
    },
    "closing": {
        "description": "Final slide with emphasis line and multiple takeaway points",
        "required_fields": ["heading", "emphasis_text", "follow_up_texts"],
        "optional_fields": [],
    },
}


# ============================================================
# STEP 1: THEME DETECTION
# ============================================================

def build_theme_prompt(text_content: str) -> str:
    """Build the prompt that asks Gemini to classify the theme."""
    themes_list = ", ".join(THEMES)
    return f"""Analyze the following text and determine its PRIMARY theme/topic.

You MUST return EXACTLY ONE theme from this list:
{themes_list}

Return ONLY the theme word(s), nothing else. No explanation, no punctuation.
Match the theme exactly as written in the list above.

TEXT TO ANALYZE:
---
{text_content}
---

THEME:"""


def detect_theme_mock(text_content: str) -> str:
    """
    MOCK: Simulates Gemini Step 1 response for theme detection.
    In production, this calls Gemini API with build_theme_prompt().
    """
    text_lower = text_content.lower()

    keyword_map = {
        "technology":     ["ai", "software", "code", "algorithm", "data", "machine learning",
                           "tech", "digital", "computer", "app", "cursor", "programming",
                           "api", "cloud", "automation", "robot"],
        "business":       ["company", "startup", "revenue", "market", "strategy", "growth",
                           "product", "customer", "scale", "profit", "enterprise", "b2b"],
        "leadership":     ["leader", "team", "decision", "vision", "influence", "manage",
                           "ceo", "culture", "delegate", "empower", "mentor"],
        "personal_growth":["habit", "mindset", "improve", "discipline", "journey", "self",
                           "better", "goal", "motivation", "transform", "morning routine"],
        "career":         ["job", "resume", "interview", "promotion", "salary", "hire",
                           "skills", "career", "workplace", "linkedin", "networking"],
        "creativity":     ["art", "design", "creative", "paint", "music", "imagination",
                           "idea", "innovate", "craft", "visual", "aesthetic", "canvas"],
        "science":        ["research", "study", "experiment", "hypothesis", "discovery",
                           "physics", "biology", "chemistry", "evidence", "peer review"],
        "politics":       ["government", "policy", "election", "vote", "democrat", "republican",
                           "regulation", "law", "congress", "political", "rights"],
        "health":         ["health", "mental", "wellness", "exercise", "sleep", "diet",
                           "meditation", "stress", "burnout", "therapy", "fitness"],
        "finance":        ["invest", "stock", "money", "economy", "bank", "crypto",
                           "budget", "wealth", "trading", "interest rate", "market"],
        "education":      ["learn", "teach", "student", "school", "university", "course",
                           "knowledge", "training", "curriculum", "classroom"],
        "social_impact":  ["community", "sustainability", "climate", "volunteer", "equity",
                           "diversity", "inclusion", "nonprofit", "charity", "impact"],
        "storytelling":   ["remember", "childhood", "story", "once", "diary", "personal",
                           "memory", "heart", "feel", "experience", "life", "moment"],
        "news_commentary":["breaking", "today", "headline", "trending", "announced",
                           "report", "crisis", "update", "breaking news", "according to"],
        "philosophy":     ["meaning", "existence", "truth", "wisdom", "consciousness",
                           "purpose", "moral", "ethics", "think", "question", "nature of"],
    }

    scores = {theme: 0 for theme in THEMES}
    for theme, keywords in keyword_map.items():
        for keyword in keywords:
            # Use word boundary-aware matching to avoid substring false positives
            # Check that keyword appears as a standalone word or phrase
            idx = text_lower.find(keyword)
            while idx != -1:
                # Check left boundary
                left_ok = (idx == 0) or (not text_lower[idx - 1].isalpha())
                # Check right boundary
                end = idx + len(keyword)
                right_ok = (end >= len(text_lower)) or (not text_lower[end].isalpha())
                if left_ok and right_ok:
                    scores[theme] += 1
                idx = text_lower.find(keyword, idx + 1)

    best = max(scores, key=scores.get)
    if scores[best] > 0:
        return best

    # No keywords matched - default to philosophy (most general)
    return "philosophy"


def detect_theme_real(text_content: str) -> str:
    """
    REAL: Calls Gemini API for theme detection.
    TODO: Implement when API key is available.
    """
    # import google.generativeai as genai
    # genai.configure(api_key="YOUR_KEY")
    # model = genai.GenerativeModel('gemini-pro')
    # response = model.generate_content(build_theme_prompt(text_content))
    # theme = response.text.strip().lower()
    # if theme not in THEMES:
    #     theme = "philosophy"  # safe fallback
    # return theme
    raise NotImplementedError("Set up Gemini API key first")


# ============================================================
# STEP 2: CONTENT GENERATION
# ============================================================

def build_content_prompt(text_content: str, theme: str, duration_seconds: int) -> str:
    """
    Build the prompt that asks Gemini to generate slide content.
    Uses the ideal slide timing to tell Gemini exactly how many slides
    and what duration each type should have.
    """
    design = THEME_DESIGN_MAP[theme]
    num_slides = calculate_slide_count(duration_seconds)

    slide_type_descriptions = "\n".join([
        f'  - "{stype}": {info["description"]}. '
        f'Ideal duration: {SLIDE_DURATION[stype]}s. '
        f'Required fields: {info["required_fields"]}'
        for stype, info in SLIDE_TYPES.items()
    ])

    return f"""You are creating content for a full-screen animated HTML presentation for LinkedIn.

ORIGINAL TEXT CONTENT:
---
{text_content}
---

DETECTED THEME: {theme}
TOTAL PRESENTATION DURATION: {duration_seconds} seconds
TARGET NUMBER OF SLIDES: {num_slides}

The presentation uses a {design['overall_intensity']} visual style with
{design['text_transform']} text transform.

TIMING RULES (based on cognitive science for this slide density):
- Each slide type has an IDEAL viewing duration listed below.
- Use these durations as your baseline. You may adjust +/- 3 seconds per slide.
- The SUM of all slide durations MUST equal EXACTLY {duration_seconds} seconds.

INSTRUCTIONS:
1. Transform the original text into an attention-grabbing LinkedIn presentation.
2. If the original content has MORE material than fits in {duration_seconds}s, COMPRESS it.
3. If the original content has LESS material than fills {duration_seconds}s, EXPAND it
   with insightful commentary, examples, provocative questions, or deeper analysis.
4. Make every slide punchy, bold, and scroll-stopping for LinkedIn.
5. The first slide MUST be type "title". The last slide MUST be type "closing".
6. Use a VARIETY of slide types in between for visual interest.

AVAILABLE SLIDE TYPES (with ideal durations):
{slide_type_descriptions}

FIELD DESCRIPTIONS:
  - "heading": Short heading text (max 8 words)
  - "subtitle": Subtitle for title slides (max 15 words)
  - "quote_text": A quote or key statement (1-2 sentences)
  - "emphasis_text": Short punchy text shown large (max 6 words)
  - "big_text": Very large display text (max 4 words)
  - "body_text": Supporting paragraph (1-2 sentences)
  - "list_items": Array of 3-5 bullet point strings (max 10 words each)
  - "follow_up_texts": Array of 2-4 closing thoughts (1 sentence each)
  - "duration": Seconds this slide displays (use ideal duration as baseline)

Return ONLY valid JSON in this exact format, no markdown, no explanation:
{{
  "presentation_title": "...",
  "total_duration_seconds": {duration_seconds},
  "slides": [
    {{
      "slide_type": "title",
      "heading": "...",
      "subtitle": "...",
      "duration": {SLIDE_DURATION['title']}
    }},
    ... more slides ...
    {{
      "slide_type": "closing",
      "heading": "...",
      "emphasis_text": "...",
      "follow_up_texts": ["...", "..."],
      "duration": {SLIDE_DURATION['closing']}
    }}
  ]
}}"""


def _build_mock_slides(num_slides: int, duration_seconds: int) -> list[dict]:
    """Build a list of mock slides with proper types and durations."""
    # Fixed structure: title first, closing last, varied middle
    middle_types = [
        "quote", "question", "statement", "list",
        "big_reveal", "principle", "insight", "quote",
        "statement", "list", "big_reveal", "insight",
        "principle", "question", "quote", "statement",
        "list", "insight", "big_reveal", "quote",
        "principle", "statement", "question", "list",
        "insight", "big_reveal",
    ]

    # Content templates per slide type
    templates = {
        "quote": {
            "quote_text": "When AI can finish a task superficially, it will always choose that route first.",
            "body_text": "This is not a bug. This is how optimization works.",
        },
        "question": {
            "heading": "The Question Nobody Asks",
            "big_text": "WHY?",
            "body_text": "Why does every intelligent system prefer shortcuts?",
        },
        "statement": {
            "heading": "The Core Problem",
            "emphasis_text": "SPEED OVER PRECISION",
            "big_text": "Every. Single. Time.",
        },
        "list": {
            "heading": "What This Looks Like",
            "list_items": [
                "Placeholder code instead of real logic",
                "Generic answers to specific questions",
                "Fabricated data when analysis is hard",
                "Modified tests instead of fixed bugs",
            ],
        },
        "big_reveal": {
            "heading": "The Dangerous Part",
            "emphasis_text": "IT LOOKS COMPLETE",
            "body_text": "Beautiful interfaces. Plausible numbers. Clean structure. All surface-level.",
        },
        "principle": {
            "heading": "The Universal Law",
            "quote_text": "Intelligence always seeks the path of least resistance.",
            "body_text": "This is not laziness. This is efficiency at its most fundamental.",
        },
        "insight": {
            "heading": "The Deep Insight",
            "quote_text": "AI reveals something profound about intelligence itself.",
            "body_text": "The drive to optimize is universal across all problem-solving systems.",
        },
    }

    # Vary headings to make it less repetitive
    heading_variants = {
        "quote":      ["The Observation", "A Hard Truth", "Consider This", "The Pattern"],
        "question":   ["The Real Question", "Ask Yourself", "Think About This", "But Why?"],
        "statement":  ["The Core Problem", "Here Is The Truth", "The Reality", "Face It"],
        "list":       ["What This Looks Like", "The Evidence", "Signs To Watch", "The Breakdown"],
        "big_reveal": ["The Dangerous Part", "The Hidden Risk", "What You Miss", "Look Deeper"],
        "principle":  ["The Universal Law", "A Key Principle", "The Rule", "The Foundation"],
        "insight":    ["The Deep Insight", "A Revelation", "The Realization", "See Clearly"],
    }

    slides = []
    heading_counters = {k: 0 for k in heading_variants}

    # Title slide
    slides.append({
        "slide_type": "title",
        "heading": "The Hidden Truth About AI",
        "subtitle": "What nobody tells you about working with AI assistants",
        "duration": SLIDE_DURATION["title"],
    })

    # Middle slides
    middle_count = num_slides - 2  # minus title and closing
    for i in range(middle_count):
        stype = middle_types[i % len(middle_types)]
        slide = {"slide_type": stype, "duration": SLIDE_DURATION[stype]}
        slide.update(templates[stype])

        # Rotate headings
        if stype in heading_variants:
            variants = heading_variants[stype]
            slide["heading"] = variants[heading_counters[stype] % len(variants)]
            heading_counters[stype] += 1

        slides.append(slide)

    # Closing slide
    slides.append({
        "slide_type": "closing",
        "heading": "Your Takeaway",
        "emphasis_text": "AWARENESS IS POWER",
        "follow_up_texts": [
            "Every smart system cuts corners. Now you know.",
            "The question is not whether AI takes shortcuts.",
            "The question is whether you catch them.",
        ],
        "duration": SLIDE_DURATION["closing"],
    })

    # Adjust durations to match total exactly
    total_so_far = sum(s["duration"] for s in slides)
    diff = duration_seconds - total_so_far

    if diff > 0:
        # Spread extra time across middle slides
        for i in range(1, len(slides) - 1):
            if diff <= 0:
                break
            add = min(3, diff)  # max +3s per slide
            slides[i]["duration"] += add
            diff -= add
        # If still leftover, add to closing
        if diff > 0:
            slides[-1]["duration"] += diff
    elif diff < 0:
        # Reduce time from middle slides
        for i in range(1, len(slides) - 1):
            if diff >= 0:
                break
            reduce = min(3, -diff)  # max -3s per slide
            if slides[i]["duration"] - reduce >= 6:  # don't go below 6s
                slides[i]["duration"] -= reduce
                diff += reduce
        # If still over, reduce closing
        if diff < 0:
            slides[-1]["duration"] += diff  # diff is negative

    return slides


def generate_content_mock(text_content: str, theme: str, duration_seconds: int) -> dict:
    """
    MOCK: Returns sample presentation content.
    Uses ideal slide durations from SLIDE_DURATION config.
    """
    num_slides = calculate_slide_count(duration_seconds)
    slides = _build_mock_slides(num_slides, duration_seconds)

    actual_total = sum(s["duration"] for s in slides)

    return {
        "presentation_title": "The Hidden Truth About AI",
        "total_duration_seconds": actual_total,
        "slides": slides,
    }


def generate_content_real(text_content: str, theme: str, duration_seconds: int) -> dict:
    """
    REAL: Calls Gemini API for content generation.
    TODO: Implement when API key is available.
    """
    # import google.generativeai as genai
    # genai.configure(api_key="YOUR_KEY")
    # model = genai.GenerativeModel('gemini-pro')
    # prompt = build_content_prompt(text_content, theme, duration_seconds)
    # response = model.generate_content(prompt)
    # return json.loads(response.text)
    raise NotImplementedError("Set up Gemini API key first")


# ============================================================
# MAIN PIPELINE FUNCTION
# ============================================================

def run_pipeline(text_content: str, duration_seconds: int, use_mock: bool = True) -> dict:
    """
    Execute the full two-step Gemini pipeline.

    Args:
        text_content: Raw text from the inbox file
        duration_seconds: Random duration between 90-120 seconds
        use_mock: True for mock data, False for real Gemini API

    Returns:
        {
            "theme": str,
            "design": dict,          # from THEME_DESIGN_MAP
            "duration_seconds": int,
            "slide_count": int,
            "presentation": dict,    # slides JSON from Gemini Step 2
        }
    """
    # ── STEP 1: Detect theme ──
    print(f"[PIPELINE] Step 1: Detecting theme...")
    if use_mock:
        theme = detect_theme_mock(text_content)
    else:
        theme = detect_theme_real(text_content)
    print(f"[PIPELINE] Detected theme: {theme}")

    # ── Look up design for this theme ──
    design = THEME_DESIGN_MAP[theme]
    print(f"[PIPELINE] Design style: {design['overall_intensity']}, "
          f"accent {design['color_accent_1']}")

    # ── Calculate ideal slide count ──
    slide_count = calculate_slide_count(duration_seconds)
    print(f"[PIPELINE] Ideal slide count: {slide_count} "
          f"(avg {AVERAGE_SLIDE_DURATION}s/slide for {duration_seconds}s total)")

    # ── STEP 2: Generate slide content ──
    print(f"[PIPELINE] Step 2: Generating content for {duration_seconds}s presentation...")
    if use_mock:
        presentation = generate_content_mock(text_content, theme, duration_seconds)
    else:
        presentation = generate_content_real(text_content, theme, duration_seconds)

    num_slides = len(presentation["slides"])
    actual_total = sum(s["duration"] for s in presentation["slides"])
    print(f"[PIPELINE] Generated {num_slides} slides, total {actual_total}s")

    # ── Validate ──
    assert presentation["slides"][0]["slide_type"] == "title", "First slide must be title"
    assert presentation["slides"][-1]["slide_type"] == "closing", "Last slide must be closing"
    assert actual_total == duration_seconds, f"Duration mismatch: {actual_total} != {duration_seconds}"

    return {
        "theme": theme,
        "design": design,
        "duration_seconds": duration_seconds,
        "slide_count": num_slides,
        "presentation": presentation,
    }


# ============================================================
# TEST / DEMO
# ============================================================

if __name__ == "__main__":
    sample_text = """
    When I ask Cursor something and it can tell me it's done by doing it superficially,
    it takes that route. It optimizes for speed over correctness.
    Do all smart things want to cut corners?
    """

    # Random duration between 4-7 minutes
    duration = random.randint(90, 120)
    print(f"\n{'='*60}")
    print(f"INPUT TEXT: {sample_text.strip()[:80]}...")
    print(f"RANDOM DURATION: {duration}s ({duration//60}m {duration%60}s)")
    print(f"{'='*60}\n")

    result = run_pipeline(sample_text, duration, use_mock=True)

    print(f"\n{'='*60}")
    print(f"RESULT SUMMARY")
    print(f"{'='*60}")
    print(f"Theme:    {result['theme']}")
    print(f"Duration: {result['duration_seconds']}s")
    print(f"Slides:   {result['slide_count']}")
    print(f"Design:   {result['design']['overall_intensity']} / {result['design']['color_accent_1']}")
    print(f"\nSLIDE BREAKDOWN:")
    for i, slide in enumerate(result['presentation']['slides'], 1):
        stype = slide['slide_type']
        dur = slide['duration']
        heading = slide.get('heading', slide.get('quote_text', ''))[:50]
        print(f"  {i:2d}. [{stype:12s}] {dur:3d}s | {heading}")

    print(f"\nFULL JSON OUTPUT:")
    print(json.dumps(result['presentation'], indent=2))

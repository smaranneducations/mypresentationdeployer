"""
THEME -> DESIGN ELEMENT MAPPING
=================================

This file defines:
1. The 15 content themes that Gemini can classify
2. Optimal slide durations per slide type (based on cognitive load research)
3. The complete mapping table from theme -> design style

SLIDE TIMING SCIENCE
====================
For full-screen animated slides with large text + 1-2 body elements:

  - Human reading speed for large display text: ~200 wpm
  - Animation entry time: ~1-1.5 seconds
  - Cognitive absorption buffer: 3-5 seconds
  - LinkedIn video viewer attention: engaged but impatient

Per-type ideal durations (seconds):
  title:      8-10   (hook, orientation)
  quote:      15-18  (read + absorb meaning)
  question:   12-15  (provocation + pause)
  statement:  12-15  (punch + breathing room)
  principle:  15-18  (two blocks to process)
  list:       20-25  (most text, items animate sequentially)
  big_reveal: 12-15  (dramatic pause + read)
  insight:    15-18  (contemplation time)
  closing:    18-22  (final impression, multiple points)

Weighted average: ~15 seconds per slide
  90s  -> ~6 slides
  120s -> ~8 slides
"""

# ============================================================
# SLIDE TIMING - Ideal duration per slide type (in seconds)
# ============================================================

SLIDE_DURATION = {
    "title":      7,     # 6-7s   - hook + orient
    "quote":      10,    # 9-11s  - read + absorb
    "question":   9,     # 8-10s  - provoke + pause
    "statement":  9,     # 8-10s  - punch + breathe
    "principle":  10,    # 9-11s  - two text blocks
    "list":       14,    # 13-15s - most text-dense
    "big_reveal": 9,     # 8-10s  - dramatic pause
    "insight":    10,    # 9-11s  - contemplate
    "closing":    13,    # 12-14s - final impression
}

AVERAGE_SLIDE_DURATION = 10  # seconds - used to calculate slide count


def calculate_slide_count(total_duration_seconds: int) -> int:
    """Calculate ideal number of slides for a given total duration."""
    return max(8, round(total_duration_seconds / AVERAGE_SLIDE_DURATION))


# ============================================================
# THE 15 THEMES
# ============================================================
# These are the ONLY themes Gemini is allowed to return.
# They cover the full spectrum of LinkedIn content topics.

THEMES = [
    "technology",       # AI, software, hardware, digital transformation
    "business",         # Strategy, management, startups, entrepreneurship
    "leadership",       # Team building, decision making, influence
    "personal_growth",  # Self-improvement, habits, mindset, motivation
    "career",           # Job search, skills, workplace, promotions
    "creativity",       # Arts, design, innovation, creative thinking
    "science",          # Research, discoveries, data, analysis
    "politics",         # Policy, governance, regulation, social issues
    "health",           # Wellness, mental health, fitness, work-life balance
    "finance",          # Investing, economics, money, markets
    "education",        # Learning, teaching, skills development, academia
    "social_impact",    # Sustainability, community, DEI, philanthropy
    "storytelling",     # Personal narrative, diary, memoir, reflection
    "news_commentary",  # Current events, trends, hot takes, analysis
    "philosophy",       # Deep thoughts, existential questions, wisdom
]


# ============================================================
# THEME -> DESIGN MAPPING TABLE
# ============================================================

THEME_DESIGN_MAP = {

    # ── 1. TECHNOLOGY (used by: razor) ────────────────────────
    # Electric, futuristic, precise. Think sharp cuts and neon terminals.
    "technology": {
        "color_bg_primary":      "#050510",
        "color_accent_1":        "#00EEFF",   # Neon cyan
        "color_accent_2":        "#00FF88",   # Matrix green
        "color_accent_3":        "#4488FF",   # Electric blue
        "color_accent_4":        "#AA55FF",   # Digital purple
        "gradients": [
            "linear-gradient(135deg, #050515 0%, #0a1025 100%)",
            "linear-gradient(135deg, #000a10 0%, #0a2030 50%, #051520 100%)",
            "linear-gradient(135deg, #050510 0%, #0a0a20 100%)",
            "linear-gradient(135deg, #000510 0%, #0a1530 100%)",
        ],
        "shape_types":           ["square", "triangle", "square"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.25,
        "shape_border_width":    3,
        "shape_size_range":      [60, 100],
        "shape_animations":      ["rotate", "drift", "rotate"],
        "shape_anim_speed":      [3.0, 4.5, 2.5],
        "text_entry_animations": ["slideFromLeft", "slideFromRight", "slideFromBottom", "slideFromTop"],
        "text_special_effects":  ["flicker"],
        "text_anim_speed":       0.6,
        "font_weight_title":     900,
        "font_weight_body":      600,
        "letter_spacing":        "0.08em",
        "text_transform":        "none",
        "quote_border_width":    6,
        "transition_speed":      0.4,
        "progress_bar_color":    "#00EEFF",
        "overall_intensity":     "sharp",
    },

    # ── 2. BUSINESS ─────────────────────────────────────────
    # Professional, authoritative, polished. Think boardrooms and strategy decks.
    "business": {
        "color_bg_primary":      "#08080E",
        "color_accent_1":        "#4488FF",   # Corporate blue
        "color_accent_2":        "#FFD700",   # Gold accent
        "color_accent_3":        "#FFFFFF",   # Clean white
        "color_accent_4":        "#88AACC",   # Steel blue
        "gradients": [
            "linear-gradient(135deg, #0a1020 0%, #152035 100%)",
            "linear-gradient(135deg, #080e1a 0%, #152540 50%, #101c30 100%)",
            "linear-gradient(135deg, #0a0f18 0%, #151e2e 100%)",
            "linear-gradient(135deg, #0c1525 0%, #1a2a48 100%)",
        ],
        "shape_types":           ["square", "square", "square"],
        "shape_count_per_slide": 2,
        "shape_opacity":         0.2,
        "shape_border_width":    4,
        "shape_size_range":      [70, 100],
        "shape_animations":      ["rotate", "float"],
        "shape_anim_speed":      [5.0, 6.0],
        "text_entry_animations": ["slideFromLeft", "slideFromLeft", "slideFromBottom"],
        "text_special_effects":  ["pulse"],
        "text_anim_speed":       0.7,
        "font_weight_title":     900,
        "font_weight_body":      600,
        "letter_spacing":        "0.08em",
        "text_transform":        "uppercase",
        "quote_border_width":    8,
        "transition_speed":      0.5,
        "progress_bar_color":    "#4488FF",
        "overall_intensity":     "bold",
    },

    # ── 3. LEADERSHIP ───────────────────────────────────────
    # Commanding, deep, steady. Think podiums and standing ovations.
    "leadership": {
        "color_bg_primary":      "#05080a",
        "color_accent_1":        "#C0C0C0",   # Silver
        "color_accent_2":        "#FFD700",   # Gold
        "color_accent_3":        "#4488FF",   # Strong blue
        "color_accent_4":        "#FFFFFF",   # White
        "gradients": [
            "linear-gradient(135deg, #0a0e15 0%, #151e2e 100%)",
            "linear-gradient(135deg, #080a12 0%, #121a2a 50%, #0e1520 100%)",
            "linear-gradient(135deg, #0a0c14 0%, #141c2c 100%)",
            "linear-gradient(135deg, #0c1018 0%, #182030 100%)",
        ],
        "shape_types":           ["triangle", "square", "triangle"],
        "shape_count_per_slide": 2,
        "shape_opacity":         0.25,
        "shape_border_width":    5,
        "shape_size_range":      [80, 120],
        "shape_animations":      ["float", "rotate"],
        "shape_anim_speed":      [5.0, 6.0],
        "text_entry_animations": ["slideFromTop", "slideFromLeft", "slideFromBottom"],
        "text_special_effects":  ["pulse"],
        "text_anim_speed":       0.8,
        "font_weight_title":     900,
        "font_weight_body":      700,
        "letter_spacing":        "0.1em",
        "text_transform":        "uppercase",
        "quote_border_width":    10,
        "transition_speed":      0.6,
        "progress_bar_color":    "#C0C0C0",
        "overall_intensity":     "commanding",
    },

    # ── 4. PERSONAL GROWTH ──────────────────────────────────
    # Uplifting, organic, warm. Think sunrise journaling and mountain hikes.
    "personal_growth": {
        "color_bg_primary":      "#080a08",
        "color_accent_1":        "#00CC88",   # Growth green
        "color_accent_2":        "#FFB347",   # Warm amber
        "color_accent_3":        "#66DDAA",   # Fresh mint
        "color_accent_4":        "#FF8866",   # Soft coral
        "gradients": [
            "linear-gradient(135deg, #0a120e 0%, #152018 100%)",
            "linear-gradient(135deg, #080e0a 0%, #15221a 50%, #0e1a12 100%)",
            "linear-gradient(135deg, #0a100c 0%, #151e18 100%)",
            "linear-gradient(135deg, #0c1510 0%, #1a2820 100%)",
        ],
        "shape_types":           ["circle", "circle", "triangle"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.3,
        "shape_border_width":    3,
        "shape_size_range":      [80, 130],
        "shape_animations":      ["float", "float", "bounce"],
        "shape_anim_speed":      [4.0, 5.0, 3.0],
        "text_entry_animations": ["slideFromBottom", "slideFromLeft", "slideFromBottom", "slideFromRight"],
        "text_special_effects":  ["pulse"],
        "text_anim_speed":       0.8,
        "font_weight_title":     800,
        "font_weight_body":      500,
        "letter_spacing":        "0.05em",
        "text_transform":        "none",
        "quote_border_width":    6,
        "transition_speed":      0.6,
        "progress_bar_color":    "#00CC88",
        "overall_intensity":     "uplifting",
    },

    # ── 5. CAREER ───────────────────────────────────────────
    # Energetic, professional, forward. Think resumes and promotions.
    "career": {
        "color_bg_primary":      "#0a080c",
        "color_accent_1":        "#5599FF",   # Confident blue
        "color_accent_2":        "#FF8844",   # Energetic orange
        "color_accent_3":        "#DDDDDD",   # Light grey
        "color_accent_4":        "#44BBAA",   # Teal accent
        "gradients": [
            "linear-gradient(135deg, #0a0e18 0%, #151e30 100%)",
            "linear-gradient(135deg, #080a14 0%, #122030 50%, #0e1825 100%)",
            "linear-gradient(135deg, #0a0c16 0%, #151c2e 100%)",
            "linear-gradient(135deg, #0c1020 0%, #1a2540 100%)",
        ],
        "shape_types":           ["square", "triangle", "square"],
        "shape_count_per_slide": 2,
        "shape_opacity":         0.25,
        "shape_border_width":    4,
        "shape_size_range":      [60, 100],
        "shape_animations":      ["rotate", "bounce"],
        "shape_anim_speed":      [4.0, 3.0],
        "text_entry_animations": ["slideFromLeft", "slideFromRight", "slideFromLeft", "slideFromBottom"],
        "text_special_effects":  ["pulse"],
        "text_anim_speed":       0.6,
        "font_weight_title":     900,
        "font_weight_body":      600,
        "letter_spacing":        "0.06em",
        "text_transform":        "none",
        "quote_border_width":    6,
        "transition_speed":      0.4,
        "progress_bar_color":    "#5599FF",
        "overall_intensity":     "energetic",
    },

    # ── 6. CREATIVITY ───────────────────────────────────────
    # Vivid, playful, unexpected. Think paint splashes and brainstorm walls.
    "creativity": {
        "color_bg_primary":      "#0a0510",
        "color_accent_1":        "#FF00AA",   # Magenta
        "color_accent_2":        "#FFDD00",   # Bright yellow
        "color_accent_3":        "#00FFCC",   # Turquoise
        "color_accent_4":        "#AA66FF",   # Violet
        "gradients": [
            "linear-gradient(135deg, #100520 0%, #1a0a30 100%)",
            "linear-gradient(135deg, #0a000f 0%, #200025 50%, #15001a 100%)",
            "linear-gradient(135deg, #0c0515 0%, #180a28 100%)",
            "linear-gradient(135deg, #080010 0%, #150520 100%)",
        ],
        "shape_types":           ["circle", "triangle", "square", "circle"],
        "shape_count_per_slide": 4,
        "shape_opacity":         0.4,
        "shape_border_width":    5,
        "shape_size_range":      [50, 130],
        "shape_animations":      ["bounce", "rotate", "bounce", "float"],
        "shape_anim_speed":      [2.0, 1.5, 2.5, 3.0],
        "text_entry_animations": ["slideFromLeft", "slideFromRight", "slideFromTop", "slideFromBottom"],
        "text_special_effects":  ["pulse", "flicker"],
        "text_anim_speed":       0.5,
        "font_weight_title":     900,
        "font_weight_body":      700,
        "letter_spacing":        "0.05em",
        "text_transform":        "none",
        "quote_border_width":    8,
        "transition_speed":      0.3,
        "progress_bar_color":    "#FF00AA",
        "overall_intensity":     "explosive",
    },

    # ── 7. SCIENCE (used by: psych) ───────────────────────────
    # Clean, precise, analytical. Think behavioral patterns and brain science.
    "science": {
        "color_bg_primary":      "#060810",
        "color_accent_1":        "#00DDCC",   # Teal
        "color_accent_2":        "#FFFFFF",   # Clean white
        "color_accent_3":        "#88BBDD",   # Ice blue
        "color_accent_4":        "#44DD88",   # Experiment green
        "gradients": [
            "linear-gradient(135deg, #060a12 0%, #0e1520 100%)",
            "linear-gradient(135deg, #040810 0%, #0c1520 50%, #081018 100%)",
            "linear-gradient(135deg, #06080e 0%, #0e121c 100%)",
            "linear-gradient(135deg, #080c15 0%, #101a28 100%)",
        ],
        "shape_types":           ["circle", "triangle", "circle"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.2,
        "shape_border_width":    3,
        "shape_size_range":      [60, 100],
        "shape_animations":      ["breathe", "rotate", "float"],
        "shape_anim_speed":      [4.0, 5.0, 6.0],
        "text_entry_animations": ["slideFromTop", "slideFromLeft", "slideFromBottom"],
        "text_special_effects":  [],
        "text_anim_speed":       0.7,
        "font_weight_title":     800,
        "font_weight_body":      500,
        "letter_spacing":        "0.06em",
        "text_transform":        "none",
        "quote_border_width":    4,
        "transition_speed":      0.5,
        "progress_bar_color":    "#00DDCC",
        "overall_intensity":     "precise",
    },

    # ── 8. POLITICS (used by: manipulation) ──────────────────
    # Intense, authoritative, charged. Think power plays and hidden tactics.
    "politics": {
        "color_bg_primary":      "#0a0505",
        "color_accent_1":        "#FF2244",   # Power red
        "color_accent_2":        "#FFFFFF",   # Stark white
        "color_accent_3":        "#223388",   # Navy
        "color_accent_4":        "#DDCC00",   # Alert gold
        "gradients": [
            "linear-gradient(135deg, #120508 0%, #1e0a10 100%)",
            "linear-gradient(135deg, #0a0005 0%, #1a0510 50%, #12040a 100%)",
            "linear-gradient(135deg, #0e0408 0%, #1a0a12 100%)",
            "linear-gradient(135deg, #100610 0%, #200c18 100%)",
        ],
        "shape_types":           ["triangle", "square", "triangle"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.3,
        "shape_border_width":    5,
        "shape_size_range":      [70, 110],
        "shape_animations":      ["rotate", "drift", "bounce"],
        "shape_anim_speed":      [2.5, 3.0, 2.0],
        "text_entry_animations": ["slideFromLeft", "slideFromRight", "slideFromTop"],
        "text_special_effects":  ["flicker"],
        "text_anim_speed":       0.5,
        "font_weight_title":     900,
        "font_weight_body":      700,
        "letter_spacing":        "0.12em",
        "text_transform":        "uppercase",
        "quote_border_width":    10,
        "transition_speed":      0.3,
        "progress_bar_color":    "#FF2244",
        "overall_intensity":     "intense",
    },

    # ── 9. HEALTH ───────────────────────────────────────────
    # Calm, nurturing, balanced. Think yoga mats and green smoothies.
    "health": {
        "color_bg_primary":      "#080E10",
        "color_accent_1":        "#66DDAA",   # Healing green
        "color_accent_2":        "#88CCEE",   # Sky blue
        "color_accent_3":        "#AADDBB",   # Soft sage
        "color_accent_4":        "#EEBB88",   # Warm peach
        "gradients": [
            "linear-gradient(135deg, #081210 0%, #10201a 100%)",
            "linear-gradient(135deg, #060e0c 0%, #102018 50%, #0c1815 100%)",
            "linear-gradient(135deg, #081010 0%, #121e1a 100%)",
            "linear-gradient(135deg, #0a1412 0%, #182520 100%)",
        ],
        "shape_types":           ["circle", "circle"],
        "shape_count_per_slide": 2,
        "shape_opacity":         0.15,
        "shape_border_width":    2,
        "shape_size_range":      [80, 130],
        "shape_animations":      ["float", "float"],
        "shape_anim_speed":      [7.0, 9.0],
        "text_entry_animations": ["slideFromBottom", "slideFromBottom", "slideFromLeft"],
        "text_special_effects":  [],
        "text_anim_speed":       1.2,
        "font_weight_title":     700,
        "font_weight_body":      400,
        "letter_spacing":        "0.03em",
        "text_transform":        "none",
        "quote_border_width":    4,
        "transition_speed":      0.8,
        "progress_bar_color":    "#66DDAA",
        "overall_intensity":     "calm",
    },

    # ── 10. FINANCE ─────────────────────────────────────────
    # Serious, prosperous, grounded. Think trading floors and gold bars.
    "finance": {
        "color_bg_primary":      "#0a0a05",
        "color_accent_1":        "#22CC66",   # Money green
        "color_accent_2":        "#FFD700",   # Gold
        "color_accent_3":        "#CCCCCC",   # Silver
        "color_accent_4":        "#44AA55",   # Deep green
        "gradients": [
            "linear-gradient(135deg, #0a0e08 0%, #151e10 100%)",
            "linear-gradient(135deg, #080a06 0%, #121a0e 50%, #0e150a 100%)",
            "linear-gradient(135deg, #0a0c08 0%, #15180e 100%)",
            "linear-gradient(135deg, #0c1008 0%, #1a2010 100%)",
        ],
        "shape_types":           ["square", "square"],
        "shape_count_per_slide": 2,
        "shape_opacity":         0.2,
        "shape_border_width":    4,
        "shape_size_range":      [60, 90],
        "shape_animations":      ["rotate", "float"],
        "shape_anim_speed":      [5.0, 7.0],
        "text_entry_animations": ["slideFromLeft", "slideFromBottom", "slideFromLeft"],
        "text_special_effects":  [],
        "text_anim_speed":       0.8,
        "font_weight_title":     900,
        "font_weight_body":      600,
        "letter_spacing":        "0.08em",
        "text_transform":        "uppercase",
        "quote_border_width":    8,
        "transition_speed":      0.5,
        "progress_bar_color":    "#22CC66",
        "overall_intensity":     "grounded",
    },

    # ── 11. EDUCATION ───────────────────────────────────────
    # Friendly, engaging, structured. Think whiteboards and aha moments.
    "education": {
        "color_bg_primary":      "#0a0a10",
        "color_accent_1":        "#5588FF",   # Friendly blue
        "color_accent_2":        "#FF8844",   # Warm orange
        "color_accent_3":        "#FFFFFF",   # Whiteboard white
        "color_accent_4":        "#44CC88",   # Green check
        "gradients": [
            "linear-gradient(135deg, #0a0e18 0%, #15202e 100%)",
            "linear-gradient(135deg, #080a14 0%, #121c2a 50%, #0e1822 100%)",
            "linear-gradient(135deg, #0a0c16 0%, #151e28 100%)",
            "linear-gradient(135deg, #0c1020 0%, #1a2538 100%)",
        ],
        "shape_types":           ["circle", "square", "triangle"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.3,
        "shape_border_width":    4,
        "shape_size_range":      [70, 110],
        "shape_animations":      ["float", "bounce", "rotate"],
        "shape_anim_speed":      [3.5, 2.5, 4.0],
        "text_entry_animations": ["slideFromLeft", "slideFromBottom", "slideFromRight", "slideFromTop"],
        "text_special_effects":  ["pulse"],
        "text_anim_speed":       0.7,
        "font_weight_title":     800,
        "font_weight_body":      600,
        "letter_spacing":        "0.05em",
        "text_transform":        "none",
        "quote_border_width":    6,
        "transition_speed":      0.5,
        "progress_bar_color":    "#5588FF",
        "overall_intensity":     "engaging",
    },

    # ── 12. SOCIAL IMPACT ───────────────────────────────────
    # Warm, purposeful, earthy. Think community gardens and hand shakes.
    "social_impact": {
        "color_bg_primary":      "#0a0808",
        "color_accent_1":        "#DD8833",   # Warm earth
        "color_accent_2":        "#44AA66",   # Nature green
        "color_accent_3":        "#DDBB88",   # Sand
        "color_accent_4":        "#CC6644",   # Terracotta
        "gradients": [
            "linear-gradient(135deg, #120e08 0%, #1e1810 100%)",
            "linear-gradient(135deg, #0e0a06 0%, #1a1510 50%, #14100a 100%)",
            "linear-gradient(135deg, #100c08 0%, #1a160e 100%)",
            "linear-gradient(135deg, #121008 0%, #201a10 100%)",
        ],
        "shape_types":           ["circle", "triangle", "circle"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.25,
        "shape_border_width":    3,
        "shape_size_range":      [70, 120],
        "shape_animations":      ["float", "float", "bounce"],
        "shape_anim_speed":      [4.0, 5.0, 3.5],
        "text_entry_animations": ["slideFromBottom", "slideFromLeft", "slideFromBottom"],
        "text_special_effects":  ["pulse"],
        "text_anim_speed":       0.8,
        "font_weight_title":     800,
        "font_weight_body":      500,
        "letter_spacing":        "0.05em",
        "text_transform":        "none",
        "quote_border_width":    6,
        "transition_speed":      0.6,
        "progress_bar_color":    "#DD8833",
        "overall_intensity":     "warm",
    },

    # ── 13. STORYTELLING ────────────────────────────────────
    # Intimate, warm, personal. Think campfire tales and handwritten journals.
    "storytelling": {
        "color_bg_primary":      "#0a0905",
        "color_accent_1":        "#D4A574",   # Warm tan
        "color_accent_2":        "#C49066",   # Soft copper
        "color_accent_3":        "#E8C99A",   # Parchment
        "color_accent_4":        "#A08060",   # Dusty brown
        "gradients": [
            "linear-gradient(135deg, #1a1510 0%, #2a2015 100%)",
            "linear-gradient(135deg, #150f08 0%, #2d2015 50%, #201810 100%)",
            "linear-gradient(135deg, #120e08 0%, #221a10 100%)",
            "linear-gradient(135deg, #1a1408 0%, #2a2010 100%)",
        ],
        "shape_types":           ["circle", "circle"],
        "shape_count_per_slide": 2,
        "shape_opacity":         0.15,
        "shape_border_width":    2,
        "shape_size_range":      [80, 120],
        "shape_animations":      ["float", "float"],
        "shape_anim_speed":      [6.0, 8.0],
        "text_entry_animations": ["slideFromBottom", "slideFromLeft", "slideFromBottom"],
        "text_special_effects":  [],
        "text_anim_speed":       1.2,
        "font_weight_title":     800,
        "font_weight_body":      400,
        "letter_spacing":        "0.03em",
        "text_transform":        "none",
        "quote_border_width":    6,
        "transition_speed":      0.8,
        "progress_bar_color":    "#D4A574",
        "overall_intensity":     "intimate",
    },

    # ── 14. NEWS COMMENTARY ─────────────────────────────────
    # Urgent, sharp, high-contrast. Think breaking news banners and hot takes.
    "news_commentary": {
        "color_bg_primary":      "#0a0505",
        "color_accent_1":        "#FF3333",   # Alert red
        "color_accent_2":        "#FFFFFF",   # Stark white
        "color_accent_3":        "#FFCC00",   # Warning yellow
        "color_accent_4":        "#3366FF",   # News blue
        "gradients": [
            "linear-gradient(135deg, #0e0508 0%, #1a0a10 100%)",
            "linear-gradient(135deg, #0a0305 0%, #15080e 50%, #100608 100%)",
            "linear-gradient(135deg, #0c0408 0%, #180a12 100%)",
            "linear-gradient(135deg, #100610 0%, #1e0c18 100%)",
        ],
        "shape_types":           ["triangle", "square", "triangle"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.35,
        "shape_border_width":    5,
        "shape_size_range":      [60, 100],
        "shape_animations":      ["rotate", "bounce", "rotate"],
        "shape_anim_speed":      [1.5, 2.0, 1.8],
        "text_entry_animations": ["slideFromLeft", "slideFromRight", "slideFromTop"],
        "text_special_effects":  ["flicker", "flicker"],
        "text_anim_speed":       0.4,
        "font_weight_title":     900,
        "font_weight_body":      700,
        "letter_spacing":        "0.1em",
        "text_transform":        "uppercase",
        "quote_border_width":    10,
        "transition_speed":      0.3,
        "progress_bar_color":    "#FF3333",
        "overall_intensity":     "urgent",
    },

    # ── 15. PHILOSOPHY ──────────────────────────────────────
    # Contemplative, grand, deep. Think starry skies and ancient libraries.
    "philosophy": {
        "color_bg_primary":      "#080508",
        "color_accent_1":        "#BB88FF",   # Ethereal purple
        "color_accent_2":        "#FFD700",   # Wisdom gold
        "color_accent_3":        "#DDDDFF",   # Pale lavender
        "color_accent_4":        "#8866CC",   # Deep violet
        "gradients": [
            "linear-gradient(135deg, #0a0510 0%, #15101e 100%)",
            "linear-gradient(135deg, #080410 0%, #14101e 50%, #0e0a18 100%)",
            "linear-gradient(135deg, #0a060e 0%, #15101c 100%)",
            "linear-gradient(135deg, #0c0812 0%, #1a1225 100%)",
        ],
        "shape_types":           ["circle", "triangle", "circle"],
        "shape_count_per_slide": 3,
        "shape_opacity":         0.2,
        "shape_border_width":    3,
        "shape_size_range":      [80, 130],
        "shape_animations":      ["drift", "float", "breathe"],
        "shape_anim_speed":      [5.0, 6.0, 7.0],
        "text_entry_animations": ["slideFromTop", "slideFromBottom", "slideFromTop"],
        "text_special_effects":  ["pulse"],
        "text_anim_speed":       1.0,
        "font_weight_title":     800,
        "font_weight_body":      500,
        "letter_spacing":        "0.06em",
        "text_transform":        "none",
        "quote_border_width":    6,
        "transition_speed":      0.7,
        "progress_bar_color":    "#BB88FF",
        "overall_intensity":     "contemplative",
    },
}


# ============================================================
# QUICK REFERENCE TABLE
# ============================================================
#
# THEME             | ACCENT COLOR    | SHAPES       | ANIMATION     | INTENSITY
# ──────────────────|─────────────────|──────────────|───────────────|──────────────
# technology        | Cyan #00EEFF    | Sq/Tri       | Rotate/Float  | Sharp
# business          | Blue #4488FF    | Squares      | Rotate/Float  | Bold
# leadership        | Silver #C0C0C0  | Tri/Sq       | Float/Rotate  | Commanding
# personal_growth   | Green #00CC88   | Circles/Tri  | Float/Bounce  | Uplifting
# career            | Blue #5599FF    | Sq/Tri       | Rotate/Bounce | Energetic
# creativity        | Magenta #FF00AA | All mixed    | Bounce/Rotate | Explosive
# science           | Teal #00DDCC    | Tri/Sq       | Rotate/Float  | Precise
# politics          | Red #FF2244     | Tri/Sq       | Rotate/Bounce | Intense
# health            | Green #66DDAA   | Circles      | Float (slow)  | Calm
# finance           | Green #22CC66   | Squares      | Rotate/Float  | Grounded
# education         | Blue #5588FF    | Mixed        | Float/Bounce  | Engaging
# social_impact     | Earth #DD8833   | Circle/Tri   | Float/Bounce  | Warm
# storytelling      | Tan #D4A574     | Circles      | Float (slow)  | Intimate
# news_commentary   | Red #FF3333     | Tri/Sq       | Rotate/Bounce | Urgent
# philosophy        | Purple #BB88FF  | Circle/Tri   | Float (slow)  | Contemplative
#
# DESIGN LOGIC:
#
# Shape language:
#   Circles    -> personal, soft topics (health, storytelling, personal_growth)
#   Squares    -> structured, professional (business, finance, career)
#   Triangles  -> sharp, directional (politics, leadership, science)
#   Mixed      -> dynamic, varied (creativity, education, social_impact)
#
# Speed mapping:
#   Slow animations (5-9s)  -> contemplative (philosophy, storytelling, health)
#   Medium (3-5s)           -> balanced (business, science, education, leadership)
#   Fast (1.5-2.5s)         -> urgent/energetic (politics, news, creativity, excitement)
#
# Typography:
#   UPPERCASE + wide spacing -> authority (business, leadership, politics, news, finance)
#   Normal case              -> everything else (approachable, personal)

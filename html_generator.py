"""
HTML PRESENTATION GENERATOR
============================

Takes pipeline output (theme + design + slides JSON) and generates
a self-contained HTML file that auto-plays the full presentation.

The HTML adjusts all visual elements based on the theme's design config:
  - Colors, gradients, shapes, animations, typography, timing
"""

import json
import random
import base64
from pathlib import Path

# ── Load logo as base64 for embedding in HTML ──
_LOGO_PATH = Path(__file__).parent / "logo.png"
_LOGO_B64 = ""
if _LOGO_PATH.exists():
    _LOGO_B64 = base64.b64encode(_LOGO_PATH.read_bytes()).decode("ascii")


def _generate_shapes_html(design: dict, slide_index: int) -> str:
    """Generate decorative shape elements for a slide."""
    shapes_html = []
    count = design["shape_count_per_slide"]
    types = design["shape_types"]
    anims = design["shape_animations"]
    speeds = design["shape_anim_speed"]
    opacity = design["shape_opacity"]
    border_w = design["shape_border_width"]
    size_min, size_max = design["shape_size_range"]

    # Use slide_index as seed for consistent but varied positions
    rng = random.Random(slide_index * 7 + 42)

    for i in range(count):
        shape_type = types[i % len(types)]
        anim = anims[i % len(anims)]
        speed = speeds[i % len(speeds)]
        size = rng.randint(size_min, size_max)

        # Random position in corners/edges
        positions = [
            f"top: {rng.randint(8, 25)}%; right: {rng.randint(8, 25)}%;",
            f"bottom: {rng.randint(10, 25)}%; left: {rng.randint(10, 25)}%;",
            f"top: {rng.randint(10, 30)}%; left: {rng.randint(8, 20)}%;",
            f"bottom: {rng.randint(8, 20)}%; right: {rng.randint(10, 25)}%;",
        ]
        pos = positions[i % len(positions)]

        # Map animation name to CSS
        anim_css = {
            "float": f"float {speed}s ease-in-out infinite",
            "rotate": f"rotate {speed}s linear infinite",
            "bounce": f"bounce {speed}s ease-in-out infinite",
            "pulse_shape": f"breathe {speed}s ease-in-out infinite",
            "drift": f"drift {speed * 1.5}s ease-in-out infinite",
            "breathe": f"breathe {speed}s ease-in-out infinite",
        }
        animation = anim_css.get(anim, f"float {speed}s ease-in-out infinite")

        # Accent color for shape border
        accent_keys = ["color_accent_1", "color_accent_2", "color_accent_3", "color_accent_4"]
        color = design[accent_keys[i % len(accent_keys)]]

        if shape_type == "circle":
            shapes_html.append(
                f'<div class="shape circle" style="{pos} '
                f'width: {size}px; height: {size}px; '
                f'border: {border_w}px solid {color}; '
                f'opacity: {opacity}; '
                f'animation: {animation};"></div>'
            )
        elif shape_type == "square":
            shapes_html.append(
                f'<div class="shape square" style="{pos} '
                f'width: {size}px; height: {size}px; '
                f'border: {border_w}px solid {color}; '
                f'opacity: {opacity}; '
                f'animation: {animation};"></div>'
            )
        elif shape_type == "triangle":
            half = size // 2
            height = int(size * 0.866)
            shapes_html.append(
                f'<div class="shape" style="{pos} '
                f'width: 0; height: 0; '
                f'border-left: {half}px solid transparent; '
                f'border-right: {half}px solid transparent; '
                f'border-bottom: {height}px solid {color}; '
                f'opacity: {opacity}; '
                f'animation: {animation};"></div>'
            )

    return "\n        ".join(shapes_html)


def _get_text_anim(design: dict, index: int) -> str:
    """Get a text entry animation class for the given element index."""
    anims = design["text_entry_animations"]
    return anims[index % len(anims)]


def _get_special_effect(design: dict, index: int) -> str:
    """Get a special text effect class if available."""
    effects = design.get("text_special_effects", [])
    if not effects:
        return ""
    return effects[index % len(effects)]


def _generate_slide_html(slide: dict, design: dict, slide_index: int, total_slides: int) -> str:
    """Generate HTML for a single slide."""
    stype = slide["slide_type"]
    gradient_idx = slide_index % 4
    gradients = design["gradients"]
    gradient = gradients[gradient_idx % len(gradients)]
    shapes = _generate_shapes_html(design, slide_index)
    anim_speed = design["text_anim_speed"]
    accent1 = design["color_accent_1"]
    accent2 = design["color_accent_2"]
    accent3 = design["color_accent_3"]
    accent4 = design["color_accent_4"]
    active = " active" if slide_index == 0 else ""

    content_html = ""

    if stype == "title":
        heading = slide.get("heading", "")
        subtitle = slide.get("subtitle", "")
        effect = _get_special_effect(design, 0)
        content_html = f"""
            <div class="title-accent-bar" style="background: {accent1};"></div>
            <h1 class="{_get_text_anim(design, 0)} {effect}"
                style="color: {accent1}; animation-delay: 0s;">{heading}</h1>
            <p class="{_get_text_anim(design, 1)}"
               style="color: {accent3}; animation-delay: {anim_speed}s; font-size: 3.1rem;">{subtitle}</p>
        """

    elif stype == "quote":
        heading = slide.get("heading", "")
        quote = slide.get("quote_text", "")
        body = slide.get("body_text", "")
        effect = _get_special_effect(design, 0)
        heading_html = f'<h2 class="{_get_text_anim(design, 0)}" style="color: {accent2}; animation-delay: 0s;">{heading}</h2>' if heading else ""
        content_html = f"""
            {heading_html}
            <div class="quote {effect}" style="border-left-color: {accent1}; color: {accent1};">
                {quote}
            </div>
            <p class="{_get_text_anim(design, 2)}"
               style="animation-delay: {anim_speed * 2}s;">{body}</p>
        """

    elif stype == "question":
        heading = slide.get("heading", "")
        big = slide.get("big_text", "")
        body = slide.get("body_text", "")
        effect = _get_special_effect(design, 1)
        content_html = f"""
            <h2 class="{_get_text_anim(design, 0)}" style="color: {accent2}; animation-delay: 0s;">{heading}</h2>
            <p class="big-text {effect}" style="color: {accent1}; animation-delay: {anim_speed}s;">{big}</p>
            <p class="{_get_text_anim(design, 2)}" style="animation-delay: {anim_speed * 2}s;">{body}</p>
        """

    elif stype == "statement":
        heading = slide.get("heading", "")
        emphasis = slide.get("emphasis_text", "")
        big = slide.get("big_text", "")
        effect = _get_special_effect(design, 0)
        content_html = f"""
            <h2 class="{_get_text_anim(design, 0)}" style="color: {accent3}; animation-delay: 0s;">{heading}</h2>
            <p class="emphasis {effect}" style="color: {accent1}; animation-delay: {anim_speed}s;">{emphasis}</p>
            <p class="big-text {_get_text_anim(design, 2)}" style="color: {accent4}; animation-delay: {anim_speed * 2}s;">{big}</p>
        """

    elif stype == "principle":
        heading = slide.get("heading", "")
        quote = slide.get("quote_text", "")
        body = slide.get("body_text", "")
        content_html = f"""
            <h2 class="{_get_text_anim(design, 0)}" style="color: {accent1}; animation-delay: 0s;">{heading}</h2>
            <div class="quote" style="border-left-color: {accent3}; color: {accent3};">
                {quote}
            </div>
            <p class="{_get_text_anim(design, 2)}" style="animation-delay: {anim_speed * 2}s;">{body}</p>
        """

    elif stype == "list":
        heading = slide.get("heading", "")
        items = slide.get("list_items", [])
        items_html = ""
        for j, item in enumerate(items):
            delay = anim_speed * (j + 1)
            items_html += f'<li class="{_get_text_anim(design, j + 1)}" style="animation-delay: {delay}s;">{item}</li>\n'
        content_html = f"""
            <h2 class="{_get_text_anim(design, 0)}" style="color: {accent4}; animation-delay: 0s;">{heading}</h2>
            <ul>
                {items_html}
            </ul>
        """

    elif stype == "big_reveal":
        heading = slide.get("heading", "")
        emphasis = slide.get("emphasis_text", "")
        body = slide.get("body_text", "")
        effect = _get_special_effect(design, 0)
        content_html = f"""
            <h2 class="{_get_text_anim(design, 0)}" style="color: {accent1}; animation-delay: 0s;">{heading}</h2>
            <p class="emphasis {effect}" style="color: {accent2}; animation-delay: {anim_speed}s;">{emphasis}</p>
            <p class="{_get_text_anim(design, 2)}" style="animation-delay: {anim_speed * 2}s; font-size: 3.1rem;">{body}</p>
        """

    elif stype == "insight":
        heading = slide.get("heading", "")
        quote = slide.get("quote_text", "")
        body = slide.get("body_text", "")
        effect = _get_special_effect(design, 1)
        content_html = f"""
            <h2 class="{_get_text_anim(design, 0)}" style="color: {accent3}; animation-delay: 0s;">{heading}</h2>
            <div class="quote {effect}" style="border-left-color: {accent1}; color: {accent1};">
                {quote}
            </div>
            <p class="{_get_text_anim(design, 2)}" style="animation-delay: {anim_speed * 2}s;">{body}</p>
        """

    elif stype == "closing":
        heading = slide.get("heading", "")
        emphasis = slide.get("emphasis_text", "")
        follow_ups = slide.get("follow_up_texts", [])
        effect = _get_special_effect(design, 0)
        follow_html = ""
        for j, text in enumerate(follow_ups):
            delay = anim_speed * (j + 2)
            color = accent3 if j == len(follow_ups) - 1 else ""
            style = f"color: {accent3}; font-weight: 700; font-size: 3.5rem;" if j == len(follow_ups) - 1 else f"font-size: 2.8rem;"
            follow_html += f'<p class="{_get_text_anim(design, j + 2)}" style="animation-delay: {delay}s; {style}">{text}</p>\n'
        content_html = f"""
            <h2 class="{_get_text_anim(design, 0)}" style="color: {accent2}; animation-delay: 0s;">{heading}</h2>
            <p class="emphasis {effect}" style="color: {accent1}; animation-delay: {anim_speed}s;">{emphasis}</p>
            {follow_html}
        """

    return f"""
    <div class="slide{active}" id="slide{slide_index}" style="background: {gradient};">
        <div class="noise-overlay"></div>
        <div class="content">
            {content_html}
        </div>
        {shapes}
    </div>"""


def generate_html(pipeline_result: dict, output_path: str) -> str:
    """
    Generate a complete self-contained HTML presentation file.

    Args:
        pipeline_result: Full output from run_pipeline()
        output_path: Where to save the HTML file

    Returns:
        Path to the generated HTML file
    """
    design = pipeline_result["design"]
    presentation = pipeline_result["presentation"]
    slides = presentation["slides"]
    total_duration = pipeline_result["duration_seconds"]

    # Generate all slide HTML
    slides_html = ""
    for i, slide in enumerate(slides):
        slides_html += _generate_slide_html(slide, design, i, len(slides))

    # Build slide durations JS array
    durations_js = json.dumps([s["duration"] for s in slides])

    # Design-driven CSS values
    bg_primary = design["color_bg_primary"]
    accent1 = design["color_accent_1"]
    accent2 = design["color_accent_2"]
    accent3 = design["color_accent_3"]
    accent4 = design["color_accent_4"]
    font_wt_title = design["font_weight_title"]
    font_wt_body = design["font_weight_body"]
    letter_sp = design["letter_spacing"]
    text_tf = design["text_transform"]
    quote_bw = design["quote_border_width"]
    trans_speed = design["transition_speed"]
    progress_color = design["progress_bar_color"]
    anim_speed = design["text_anim_speed"]

    # Build watermark HTML
    logo_b64 = _LOGO_B64
    if logo_b64:
        watermark_html = f'''
    <div class="watermark">
        <img src="data:image/png;base64,{logo_b64}" alt="Smaraan">
        <span>Smaraan</span>
    </div>'''
    else:
        watermark_html = '''
    <div class="watermark">
        <span>Smaraan</span>
    </div>'''

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{presentation['presentation_title']}</title>
    <style>
        :root {{
            --color-bg-primary: {bg_primary};
            --color-accent-1: {accent1};
            --color-accent-2: {accent2};
            --color-accent-3: {accent3};
            --color-accent-4: {accent4};
        }}

        * {{ margin: 0; padding: 0; box-sizing: border-box; }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: var(--color-bg-primary);
            color: #ffffff;
            overflow: hidden;
            height: 100vh;
            width: 100vw;
        }}

        .slide {{
            position: fixed;
            top: 0; left: 0;
            width: 100%; height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            opacity: 0;
            transition: opacity {trans_speed}s ease;
            padding: 4rem;
            pointer-events: none;
        }}

        .slide.active {{
            opacity: 1;
            z-index: 10;
            pointer-events: auto;
        }}

        h1 {{
            font-size: 7rem;
            font-weight: {font_wt_title};
            margin-bottom: 2rem;
            line-height: 1.1;
            text-transform: {text_tf};
            letter-spacing: {letter_sp};
        }}

        h2 {{
            font-size: 5rem;
            font-weight: {font_wt_title};
            margin-bottom: 1.5rem;
            line-height: 1.15;
            text-transform: {text_tf};
            letter-spacing: {letter_sp};
        }}

        p {{
            font-size: 2.8rem;
            font-weight: {font_wt_body};
            line-height: 1.5;
            margin-bottom: 1.5rem;
        }}

        .quote {{
            font-size: 3.5rem;
            font-style: italic;
            border-left: {quote_bw}px solid var(--color-accent-1);
            padding-left: 2.5rem;
            margin: 2rem 0;
        }}

        .big-text {{
            font-size: 8.5rem;
            font-weight: {font_wt_title};
            text-align: center;
        }}

        .emphasis {{
            font-size: 4.2rem;
            font-weight: {font_wt_title};
            text-transform: uppercase;
            letter-spacing: {letter_sp};
        }}

        ul {{ list-style: none; padding: 0; }}

        li {{
            font-size: 2.8rem;
            font-weight: {font_wt_body};
            margin: 1.5rem 0;
            padding-left: 3.5rem;
            position: relative;
        }}

        li:before {{
            content: "\\2192";
            position: absolute;
            left: 0;
            color: var(--color-accent-1);
            font-weight: 900;
            font-size: 3.5rem;
        }}

        /* ── Noise/grain texture overlay ── */
        .noise-overlay {{
            position: absolute;
            top: 0; left: 0;
            width: 100%; height: 100%;
            opacity: 0.035;
            pointer-events: none;
            z-index: 1;
            background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
            background-repeat: repeat;
            background-size: 256px 256px;
        }}

        .content {{
            max-width: 1600px;
            width: 100%;
            position: relative;
            z-index: 2;
        }}

        /* ── Title slide accent bar ── */
        .title-accent-bar {{
            width: 112px;
            height: 8px;
            margin-bottom: 2rem;
            border-radius: 3px;
            animation: accentGrow 0.8s ease-out forwards;
        }}

        @keyframes accentGrow {{
            from {{ width: 0; opacity: 0; }}
            to {{ width: 112px; opacity: 1; }}
        }}

        /* ── Smaraan watermark ── */
        .watermark {{
            position: fixed;
            bottom: 1.8rem;
            left: 2.5rem;
            display: flex;
            align-items: center;
            gap: 0.8rem;
            z-index: 100;
            opacity: 0.4;
        }}

        .watermark img {{
            width: 56px;
            height: 56px;
            border-radius: 50%;
            object-fit: cover;
        }}

        .watermark span {{
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: 0.15em;
            text-transform: uppercase;
            color: rgba(255, 255, 255, 0.9);
        }}

        .shape {{
            position: absolute;
            z-index: 1;
        }}

        .circle {{
            border-radius: 50%;
        }}

        /* ── Text entry animations ── */
        .slideFromLeft {{ animation: slideFromLeft {anim_speed}s ease-out forwards; }}
        .slideFromRight {{ animation: slideFromRight {anim_speed}s ease-out forwards; }}
        .slideFromTop {{ animation: slideFromTop {anim_speed}s ease-out forwards; }}
        .slideFromBottom {{ animation: slideFromBottom {anim_speed}s ease-out forwards; }}
        .flicker {{ animation: flicker 0.3s ease-in-out 3; }}
        .pulse {{ animation: pulse 2s ease-in-out infinite; }}

        @keyframes slideFromLeft {{
            from {{ transform: translateX(-100%); opacity: 0; }}
            to {{ transform: translateX(0); opacity: 1; }}
        }}
        @keyframes slideFromRight {{
            from {{ transform: translateX(100%); opacity: 0; }}
            to {{ transform: translateX(0); opacity: 1; }}
        }}
        @keyframes slideFromTop {{
            from {{ transform: translateY(-100%); opacity: 0; }}
            to {{ transform: translateY(0); opacity: 1; }}
        }}
        @keyframes slideFromBottom {{
            from {{ transform: translateY(100%); opacity: 0; }}
            to {{ transform: translateY(0); opacity: 1; }}
        }}
        @keyframes flicker {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.3; }}
        }}
        @keyframes pulse {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.05); }}
        }}
        @keyframes float {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-20px); }}
        }}
        @keyframes rotate {{
            from {{ transform: rotate(0deg); }}
            to {{ transform: rotate(360deg); }}
        }}
        @keyframes bounce {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-30px); }}
        }}
        @keyframes drift {{
            0%, 100% {{ transform: translate(0, 0) rotate(0deg); }}
            25% {{ transform: translate(10px, -10px) rotate(5deg); }}
            50% {{ transform: translate(-5px, -20px) rotate(-3deg); }}
            75% {{ transform: translate(-10px, -5px) rotate(2deg); }}
        }}
        @keyframes breathe {{
            0%, 100% {{ transform: scale(1); opacity: inherit; }}
            50% {{ transform: scale(1.15); opacity: calc(inherit * 0.7); }}
        }}

        .progress-bar {{
            position: fixed;
            top: 0; left: 0;
            height: 4px;
            background: {progress_color};
            transition: width 0.3s ease;
            z-index: 100;
            box-shadow: 0 0 10px {progress_color}40;
        }}

        .timer {{
            position: fixed;
            bottom: 2rem;
            right: 2rem;
            font-size: 1.8rem;
            font-weight: 600;
            background: rgba(255, 255, 255, 0.08);
            padding: 0.8rem 1.5rem;
            border-radius: 50px;
            z-index: 100;
            backdrop-filter: blur(4px);
        }}
    </style>
</head>
<body>
    <div class="progress-bar" id="progressBar"></div>
    <div class="timer" id="timer">0:00</div>
    {watermark_html}

    {slides_html}

    <script>
        const totalDuration = {total_duration};
        const slides = document.querySelectorAll('.slide');
        const totalSlides = slides.length;
        const slideDurations = {durations_js};

        let currentSlide = 0;
        let startTime = Date.now();

        function updateTimer() {{
            const elapsed = Math.floor((Date.now() - startTime) / 1000);
            const minutes = Math.floor(elapsed / 60);
            const seconds = elapsed % 60;
            document.getElementById('timer').textContent =
                minutes + ':' + seconds.toString().padStart(2, '0');
            const progress = (elapsed / totalDuration) * 100;
            document.getElementById('progressBar').style.width = Math.min(progress, 100) + '%';
        }}

        function showSlide(index) {{
            slides.forEach((slide, i) => {{
                if (i === index) {{
                    slide.classList.add('active');
                }} else {{
                    slide.classList.remove('active');
                }}
            }});
        }}

        function nextSlide() {{
            currentSlide++;
            if (currentSlide >= totalSlides) {{
                // Presentation complete - signal done
                document.title = 'PRESENTATION_DONE';
                return;
            }}
            showSlide(currentSlide);
            scheduleNextSlide();
        }}

        function scheduleNextSlide() {{
            if (currentSlide < totalSlides) {{
                setTimeout(nextSlide, slideDurations[currentSlide] * 1000);
            }}
        }}

        setInterval(updateTimer, 100);
        scheduleNextSlide();
    </script>
</body>
</html>"""

    Path(output_path).write_text(html, encoding="utf-8")
    print(f"[HTML] Generated: {output_path} ({len(slides)} slides, {total_duration}s)")
    return output_path


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    # Load a sample pipeline output and generate HTML
    import sys
    if len(sys.argv) > 1:
        json_path = sys.argv[1]
    else:
        # Find first JSON in output/
        output_dir = Path(__file__).parent / "output"
        jsons = sorted(output_dir.glob("*.json"))
        if not jsons:
            print("No pipeline output found in output/")
            sys.exit(1)
        json_path = jsons[0]

    with open(json_path, "r", encoding="utf-8") as f:
        result = json.load(f)

    out_html = str(Path(json_path).with_suffix(".html"))
    generate_html(result, out_html)
    print(f"Open in browser: {out_html}")

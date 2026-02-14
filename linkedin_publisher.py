"""
LINKEDIN VIDEO PUBLISHER
=========================

Handles:
  1. Generating LinkedIn post text (Unicode bold header + description + CTA + hashtags)
  2. Uploading video to LinkedIn via API
  3. Creating the post with the video

Uses LinkedIn API v2 (REST) for video upload flow:
  Step 1: Initialize upload -> get upload URL
  Step 2: Upload video binary to that URL
  Step 3: Create post with video URN
"""

import os
import json
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")
LINKEDIN_PERSON_URN = os.getenv("LINKEDIN_PERSON_URN")

API_BASE = "https://api.linkedin.com"


# ============================================================
# UNICODE BOLD TEXT CONVERTER
# ============================================================
# LinkedIn strips markdown/HTML. Unicode Mathematical Bold
# characters survive and render as bold on all platforms.

_BOLD_MAP = {}
for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"):
    if c.isupper():
        _BOLD_MAP[c] = chr(0x1D5D4 + i)           # Mathematical Sans-Serif Bold
    elif c.islower():
        _BOLD_MAP[c] = chr(0x1D5D4 + i)
    elif c.isdigit():
        _BOLD_MAP[c] = chr(0x1D7EC + int(c))       # Mathematical Sans-Serif Bold Digits


def to_unicode_bold(text: str) -> str:
    """Convert ASCII text to Unicode Bold Sans-Serif characters."""
    return "".join(_BOLD_MAP.get(c, c) for c in text)


# ============================================================
# THEME -> HASHTAGS MAPPING
# ============================================================

THEME_HASHTAGS = {
    "technology":      "#Technology #AI #Innovation #Digital #TechLeadership #FutureOfWork",
    "business":        "#Business #Strategy #Entrepreneurship #StartupLife #Leadership #Growth",
    "leadership":      "#Leadership #Management #CEO #ExecutiveLeadership #TeamBuilding",
    "personal_growth": "#PersonalGrowth #Mindset #SelfImprovement #Motivation #GrowthMindset",
    "career":          "#Career #JobSearch #Networking #ProfessionalDevelopment #LinkedIn",
    "creativity":      "#Creativity #Innovation #Design #Art #CreativeThinking #Ideas",
    "science":         "#Science #Discovery #Research #Innovation #STEM #Knowledge",
    "politics":        "#Politics #Policy #Society #Government #Leadership #Change",
    "health":          "#Health #Wellness #MentalHealth #WorkLifeBalance #Wellbeing",
    "finance":         "#Finance #Investing #Economy #Money #WealthBuilding #Markets",
    "education":       "#Education #Learning #Knowledge #Teaching #SkillsDevelopment",
    "social_impact":   "#SocialImpact #Sustainability #Community #DEI #Purpose #Change",
    "storytelling":    "#Storytelling #PersonalBrand #Narrative #Inspiration #LifeLessons",
    "news_commentary": "#News #Trending #Analysis #CurrentEvents #Insights #HotTake",
    "philosophy":      "#Philosophy #CriticalThinking #Wisdom #DeepThoughts #Mindset",
}

# Category-specific hashtag overrides for our content types
CATEGORY_HASHTAGS = {
    "wisdom":        "#Wisdom #AncientWisdom #Spirituality #Philosophy #AI #TimelessTruths",
    "fallacy":       "#CriticalThinking #LogicalFallacies #DecisionMaking #Reasoning #AI",
    "jargon":        "#CorporateJargon #WorkplaceCulture #Career #OfficePolitics #Communication",
    "framework":     "#MentalModels #Strategy #DecisionMaking #ThinkingFrameworks #Productivity",
    "manipulation":  "#Persuasion #Psychology #Influence #DarkPatterns #AI #Awareness",
    "unwritten":     "#CareerAdvice #OfficePolitics #Leadership #WorkplaceCulture #UnwrittenRules",
    "paradox":       "#Paradox #CriticalThinking #Psychology #Mindset #AI #DeepThoughts",
    "psych":         "#Psychology #BehavioralScience #Mindset #HumanBehavior #AI #Awareness",
    "razor":         "#MentalModels #CriticalThinking #DecisionMaking #Logic #AI #Wisdom",
}


# ============================================================
# CATEGORY -> HOOK TEMPLATES
# ============================================================
# Each category has multiple hook styles to keep posts varied.
# {name} = subject name, {fact} = a key fact from the text

CATEGORY_HOOKS = {
    "wisdom": [
        "This was written thousands of years ago.\n\nIt's still the best career advice you'll hear today:",
        "Ancient scripture. Modern relevance.\n\nThis verse will stop you in your tracks:",
        "One verse. Thousands of years old.\n\nAnd it describes your Monday morning perfectly:",
        "The world's oldest books hold the world's best advice.\n\nHere's proof:",
    ],
    "fallacy": [
        "You fall for this every single day.\n\nAnd you don't even know it:",
        "This logical trap is everywhere.\n\nIn meetings. In debates. In your own head:",
        "Can you spot the flaw in this argument?\n\nMost people can't:",
        "The thinking error that costs people careers, relationships, and money:",
    ],
    "jargon": [
        "You hear this phrase every day at work.\n\nBut what does it actually mean?",
        "Corporate speak decoded.\n\nThis one is everywhere:",
        "Next time someone says this in a meeting...\n\nyou'll know what they really mean:",
        "The phrase that drives everyone crazy at work.\n\nLet's break it down:",
    ],
    "framework": [
        "The framework behind every great decision.\n\nLearn it in 60 seconds:",
        "Top performers think differently.\n\nHere's the framework they use:",
        "One mental tool. Infinite applications.\n\nHere's how it works:",
        "This framework will change how you approach every problem:",
    ],
    "manipulation": [
        "You're being manipulated by this right now.\n\nAnd you have no idea:",
        "This tactic is used on you every single day.\n\nAt work. In ads. In conversations:",
        "Someone is using this on you.\n\nHere's how to spot it:",
        "The persuasion trick hiding in plain sight.\n\nOnce you see it, you can't unsee it:",
    ],
    "unwritten": [
        "Nobody will tell you this at work.\n\nSo I will:",
        "This unwritten rule runs every office.\n\nYet no one talks about it:",
        "Your career depends on knowing this.\n\nBut it's nowhere in the employee handbook:",
        "The rule your manager won't say out loud.\n\nBut follows every day:",
    ],
    "paradox": [
        "This will break your brain.\n\nThe truth is the opposite of what you'd expect:",
        "More of this makes things worse, not better.\n\nHere's the paradox:",
        "Everything you believe about this is backwards.\n\nLet me explain:",
        "The counterintuitive truth that changes everything.\n\nReady?",
    ],
    "psych": [
        "Your brain does this without asking permission.\n\nAnd it's costing you:",
        "This psychological effect controls your decisions.\n\nYou've never heard of it:",
        "Why do you do this?\n\nScience has the answer. And it's uncomfortable:",
        "The invisible force shaping every decision you make.\n\nHere's what it is:",
    ],
    "razor": [
        "One rule. Cuts through any BS.\n\nLearn this mental razor:",
        "The sharpest thinkers all use this rule.\n\nMost people don't know it exists:",
        "Stop overthinking.\n\nThis mental razor gives you instant clarity:",
        "The decision-making shortcut that top minds rely on.\n\nHere it is:",
    ],
}

# Default hooks for unknown categories
DEFAULT_HOOKS = [
    "This will change how you see the world.\n\nWatch till the end:",
    "Most people don't know this.\n\nBut they should:",
    "60 seconds that will make you think differently.\n\nHere it is:",
    "The truth nobody talks about.\n\nBut everyone should know:",
]


# ============================================================
# TEXT EXTRACTION HELPERS
# ============================================================

def _extract_key_fact(text: str) -> str:
    """Pull the most compelling single fact/sentence from the text."""
    import re
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]

    # Prefer sentences with numbers (they're attention-grabbing)
    for sent in sentences[1:]:  # skip the first (usually the name/dates line)
        if any(c.isdigit() for c in sent) and 20 < len(sent) < 150:
            return sent

    # Fall back to the second sentence (usually the hook)
    if len(sentences) > 1 and len(sentences[1]) < 150:
        return sentences[1]

    return sentences[0] if sentences else ""


def _extract_key_takeaway(text: str) -> str:
    """Find the most quotable/actionable takeaway from the text."""
    import re
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]

    # Prefer the last 1-2 sentences (authors often put the punch at the end)
    for sent in reversed(sentences):
        if 20 < len(sent) < 160 and not sent[0].isdigit():
            return sent

    return sentences[-1] if sentences else ""


def _extract_subject_name(text: str) -> str:
    """Extract the clean subject name from the text."""
    import re
    first_line = text.split('\n')[0].strip()

    # Pattern: "Name (dates)"
    m = re.match(r'^(.+?)\s*\(\d', first_line)
    if m:
        return m.group(1).strip().strip('"')

    # Pattern: "TITLE — Author"
    m = re.match(r'^(.+?)\s*[\u2014\u2013]\s*', first_line)
    if m:
        return m.group(1).strip().strip('"')

    # Pattern: "Quoted term"
    m = re.match(r'^["\u201C](.+?)["\u201D]', first_line)
    if m:
        return m.group(1).strip()

    return first_line.split('.')[0].split('(')[0].strip()


def _build_description_body(text: str, name: str, skip_sentence: str = "") -> str:
    """
    Build a structured description body from the original text.

    LinkedIn rewards short lines with white space. We format as:
      - Key fact 1
      - Key fact 2
      - Punchline / surprising detail

    skip_sentence: a sentence already used in the hook (avoid duplication)
    """
    import re
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]

    # Skip the first sentence (name/dates) — it's in the hook
    body_sentences = sentences[1:]

    # Pick 3-5 best sentences, prefer variety
    selected = []
    char_count = 0
    for sent in body_sentences:
        if char_count + len(sent) > 400:
            break
        # Skip sentence already used in the hook
        clean = sent.strip()
        if skip_sentence and clean == skip_sentence.strip():
            continue
        if len(clean) > 10:
            selected.append(clean)
            char_count += len(clean)
        if len(selected) >= 5:
            break

    if not selected:
        return text[:300]

    # Format with line breaks between each point (LinkedIn style)
    return "\n\n".join(selected)


# ============================================================
# POST TEXT GENERATOR
# ============================================================

def generate_post_text(
    pipeline_result: dict,
    source_filename: str,
    original_text: str,
) -> str:
    """
    Generate an engaging LinkedIn post text optimized for reach.

    LinkedIn algorithm rewards:
      - Strong hook in first 2 lines (before "...see more")
      - Short paragraphs with white space
      - Engagement triggers (questions, CTAs)
      - Hashtags at the bottom (3-6 tags)

    Structure:
      1. Bold hook header (attention-grabbing first line)
      2. Body with key facts (short lines, white space)
      3. Takeaway / insight
      4. CTA (call to action)
      5. Hashtags
    """
    import random

    presentation = pipeline_result["presentation"]
    theme = pipeline_result["theme"]

    # Extract category from filename (e.g., "ceo" from "ceo_01_steve_jobs.txt")
    category = source_filename.split("_")[0] if "_" in source_filename else ""

    # Extract key content pieces
    name = _extract_subject_name(original_text)
    key_fact = _extract_key_fact(original_text)
    takeaway = _extract_key_takeaway(original_text)

    # ── 1. HOOK (first 2 lines - must grab attention) ──
    hooks = CATEGORY_HOOKS.get(category, DEFAULT_HOOKS)
    hook_template = random.choice(hooks)
    hook = hook_template.format(name=name, fact=key_fact)
    # Bold the first line of the hook
    hook_lines = hook.split("\n")
    hook_lines[0] = to_unicode_bold(hook_lines[0])
    hook = "\n".join(hook_lines)

    # ── 2. BODY (key facts, short lines) ──
    body = _build_description_body(original_text, name, skip_sentence=key_fact)

    # ── 3. TAKEAWAY ──
    takeaway_prefixes = [
        "The lesson?",
        "The takeaway?",
        "What can we learn?",
        "Think about this:",
        "Remember this:",
    ]
    takeaway_prefix = to_unicode_bold(random.choice(takeaway_prefixes))
    takeaway_section = f"{takeaway_prefix}\n{takeaway}"

    # ── 4. CTA ──
    cta_options = [
        "Follow for daily insights that challenge how you think.\nSave this for later.",
        "Found this valuable? Repost to share with your network.\nFollow for more.",
        "Save this. Share it with someone who needs to see it.\nFollow for daily content.",
        "What's your take? Comment below.\nFollow for more content like this.",
        "Agree or disagree? Let me know in the comments.\nFollow for daily insights.",
    ]
    cta = random.choice(cta_options)

    # ── 5. HASHTAGS (6 max, category-specific) ──
    all_tags = CATEGORY_HASHTAGS.get(category, THEME_HASHTAGS.get(theme, "#Inspiration #Knowledge"))
    # Take only the first 5 hashtags to keep it clean
    tags = " ".join(all_tags.split()[:5])

    # ── 6. AI DISCLAIMER (for wisdom category) ──
    disclaimer = ""
    if category == "wisdom":
        disclaimer = (
            "\n\n---\n"
            "This content is AI-generated. Verse references are sourced from "
            "publicly available translations. If you spot an error, please comment "
            "— it helps us improve. We celebrate all traditions equally."
        )

    # ── ASSEMBLE ──
    post = f"""{hook}

{body}

{takeaway_section}

{cta}{disclaimer}

{tags}"""

    return post


# ============================================================
# LINKEDIN VIDEO UPLOAD
# ============================================================

def _get_headers():
    return {
        "Authorization": f"Bearer {LINKEDIN_ACCESS_TOKEN}",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": "202502",
    }


def initialize_video_upload(video_path: str) -> dict:
    """
    Step 1: Tell LinkedIn we want to upload a video.
    Returns upload URL and video URN.
    """
    file_size = Path(video_path).stat().st_size

    payload = {
        "initializeUploadRequest": {
            "owner": LINKEDIN_PERSON_URN,
            "fileSizeBytes": file_size,
            "uploadCaptions": False,
            "uploadThumbnail": False,
        }
    }

    resp = requests.post(
        f"{API_BASE}/rest/videos?action=initializeUpload",
        headers={**_get_headers(), "Content-Type": "application/json"},
        json=payload,
    )

    print(f"[LINKEDIN] Initialize upload: {resp.status_code}")
    if resp.status_code != 200:
        print(f"[LINKEDIN] Error: {resp.text[:500]}")
        raise RuntimeError(f"Failed to initialize upload: {resp.status_code}")

    data = resp.json()["value"]
    upload_instructions = data["uploadInstructions"]
    print(f"[LINKEDIN] Upload parts: {len(upload_instructions)}")
    return {
        "upload_url": upload_instructions[0]["uploadUrl"],
        "upload_instructions": upload_instructions,
        "video_urn": data["video"],
    }


def upload_video_binary(upload_instructions: list, video_path: str):
    """
    Step 2: Upload the video file in chunks per LinkedIn's upload instructions.
    Each instruction has an uploadUrl and byte range.
    """
    file_size = Path(video_path).stat().st_size
    print(f"[LINKEDIN] Uploading video ({file_size / 1024 / 1024:.1f} MB) "
          f"in {len(upload_instructions)} part(s)...")

    video_data = open(video_path, "rb").read()
    etags = []

    for i, instruction in enumerate(upload_instructions):
        url = instruction["uploadUrl"]

        # Calculate byte range for this part
        # LinkedIn divides evenly; each part gets ~filesize/num_parts bytes
        num_parts = len(upload_instructions)
        chunk_size = len(video_data) // num_parts
        start = i * chunk_size
        end = len(video_data) if i == num_parts - 1 else (i + 1) * chunk_size
        chunk = video_data[start:end]

        print(f"[LINKEDIN] Part {i+1}/{num_parts}: bytes {start}-{end} ({len(chunk)} bytes)")

        headers = {
            "Content-Type": "application/octet-stream",
            "Authorization": f"Bearer {LINKEDIN_ACCESS_TOKEN}",
        }

        resp = requests.put(url, headers=headers, data=chunk)
        print(f"[LINKEDIN] Part {i+1} response: {resp.status_code}")

        if resp.status_code not in (200, 201):
            print(f"[LINKEDIN] Upload error: {resp.text[:300]}")
            raise RuntimeError(f"Video upload part {i+1} failed: {resp.status_code}")

        # Capture ETag for finalize step
        etag = resp.headers.get("ETag", resp.headers.get("etag", ""))
        if etag:
            etags.append(etag)
            print(f"[LINKEDIN] Part {i+1} ETag: {etag}")

    print(f"[LINKEDIN] All parts uploaded successfully")
    return etags


def wait_for_video_ready(video_urn: str, max_wait: int = 300) -> bool:
    """Wait for LinkedIn to finish processing the video."""
    print(f"[LINKEDIN] Waiting for video processing...")
    start = time.time()

    while time.time() - start < max_wait:
        resp = requests.get(
            f"{API_BASE}/rest/videos/{requests.utils.quote(video_urn, safe='')}",
            headers=_get_headers(),
        )

        if resp.status_code == 200:
            status = resp.json().get("status", "")
            print(f"[LINKEDIN] Video status: {status}")
            if status == "AVAILABLE":
                return True
            if status in ("FAILED", "DELETED"):
                print(f"[LINKEDIN] Video processing failed: {status}")
                return False

        time.sleep(10)

    print(f"[LINKEDIN] Timeout waiting for video processing")
    return False


def create_post(post_text: str, video_urn: str, video_title: str = "Watch this") -> dict:
    """
    Step 3: Create the LinkedIn post with the video attached.

    The 'commentary' is the main post text that shows above the video.
    The 'media.title' is the video label (keep simple ASCII).
    """
    payload = {
        "author": LINKEDIN_PERSON_URN,
        "commentary": post_text,
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": [],
        },
        "content": {
            "media": {
                "title": video_title[:100],
                "id": video_urn,
            }
        },
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }

    # Debug: show what we're sending (ASCII-safe for Windows console)
    print(f"[LINKEDIN] Commentary length: {len(post_text)} chars")
    safe_preview = post_text[:200].encode("ascii", errors="replace").decode()
    print(f"[LINKEDIN] Commentary preview: {safe_preview}...")
    print(f"[LINKEDIN] Media title: {video_title[:100]}")

    resp = requests.post(
        f"{API_BASE}/rest/posts",
        headers={**_get_headers(), "Content-Type": "application/json"},
        json=payload,
    )

    print(f"[LINKEDIN] Create post: {resp.status_code}")
    if resp.status_code not in (200, 201):
        print(f"[LINKEDIN] Post error: {resp.text[:500]}")
        raise RuntimeError(f"Failed to create post: {resp.status_code}")

    post_id = resp.headers.get("x-restli-id", resp.headers.get("X-RestLi-Id", "unknown"))
    print(f"[LINKEDIN] Post created! ID: {post_id}")
    return {"post_id": post_id, "status": resp.status_code}


def publish_to_linkedin(video_path: str, post_text: str, video_title: str = "Watch this") -> dict:
    """
    Full LinkedIn publishing flow: upload video + create post.
    """
    print(f"\n{'='*60}")
    print(f"PUBLISHING TO LINKEDIN")
    print(f"{'='*60}")
    print(f"Video: {video_path}")
    print(f"Post length: {len(post_text)} chars")
    print()

    # Step 1: Initialize
    upload_info = initialize_video_upload(video_path)
    video_urn = upload_info["video_urn"]
    print(f"[LINKEDIN] Video URN: {video_urn}")

    # Step 2: Upload binary (chunked)
    etags = upload_video_binary(upload_info["upload_instructions"], video_path)

    # Step 3: Finalize upload
    finalize_payload = {
        "finalizeUploadRequest": {
            "video": video_urn,
            "uploadToken": "",
            "uploadedPartIds": etags if etags else [],
        }
    }
    resp = requests.post(
        f"{API_BASE}/rest/videos?action=finalizeUpload",
        headers={**_get_headers(), "Content-Type": "application/json"},
        json=finalize_payload,
    )
    print(f"[LINKEDIN] Finalize upload: {resp.status_code}")
    if resp.status_code not in (200, 204):
        print(f"[LINKEDIN] Finalize warning: {resp.text[:300]}")

    # Step 4: Wait for processing
    ready = wait_for_video_ready(video_urn)
    if not ready:
        raise RuntimeError("Video processing failed or timed out")

    # Step 5: Create post
    result = create_post(post_text, video_urn, video_title=video_title)

    print(f"\n[LINKEDIN] PUBLISHED SUCCESSFULLY!")
    return result


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    # Test the post text generator with a sample
    sample_result = {
        "theme": "leadership",
        "presentation": {
            "presentation_title": "The Hidden Truth About AI",
            "slides": [
                {"slide_type": "title", "heading": "Test", "subtitle": "Test sub"},
                {"slide_type": "quote", "quote_text": "Great leaders build great teams.", "body_text": "Always."},
                {"slide_type": "closing", "heading": "End", "emphasis_text": "LEAD", "follow_up_texts": ["The best leaders never stop learning."]},
            ]
        }
    }

    text = generate_post_text(sample_result, "ceo_01_steve_jobs.txt", "Steve Jobs built Apple.")
    print(text)
    print(f"\n--- Length: {len(text)} chars ---")

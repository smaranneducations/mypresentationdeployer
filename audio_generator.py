"""
PROGRAMMATIC AMBIENT AUDIO GENERATOR  v2
==========================================

Generates background ambient audio purely with math (numpy).
No external files, no API calls, no samples needed.

Each render is UNIQUE — randomized within the theme's sonic palette.

Creates layered ambient textures:
  - Evolving pad with chord progressions (not a static drone)
  - Randomized harmonic overtones and detuning
  - Filtered noise bed with sweeping cutoffs
  - Subtle melodic motifs (random pentatonic fragments)
  - Multi-layered modulation (breathing + drift + shimmer)

Theme controls the musical character:
  - Key/root frequency (with random transposition up to ±2 semitones)
  - Chord progression (2-4 chords that evolve over time)
  - Noise texture amount & character
  - Modulation speed & depth
"""

import random
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter


SAMPLE_RATE = 44100  # CD quality


# ============================================================
# THEME -> AUDIO CHARACTER MAPPING (v2 — richer parameters)
# ============================================================

THEME_AUDIO_MAP = {
    #                      root_hz  chord_types           noise  mod_speed  brightness  warmth  motion
    "technology":         (110.0,   ["sus", "min", "sus"],   0.15,  0.08,     0.7,       0.3,    0.8),
    "business":           (130.81,  ["maj", "sus", "maj"],   0.08,  0.06,     0.5,       0.5,    0.5),
    "leadership":         (146.83,  ["maj", "sus", "maj"],   0.06,  0.05,     0.5,       0.5,    0.4),
    "personal_growth":    (164.81,  ["maj", "maj7", "sus"],  0.10,  0.07,     0.6,       0.7,    0.6),
    "career":             (130.81,  ["sus", "maj", "sus"],   0.08,  0.07,     0.5,       0.4,    0.6),
    "creativity":         (174.61,  ["maj", "min", "maj7"],  0.12,  0.09,     0.8,       0.5,    0.9),
    "science":            (123.47,  ["sus", "min", "sus"],   0.10,  0.05,     0.4,       0.4,    0.5),
    "politics":           (98.00,   ["min", "sus", "min"],   0.15,  0.10,     0.6,       0.3,    0.7),
    "health":             (196.00,  ["maj", "maj7", "maj"],  0.05,  0.04,     0.4,       0.8,    0.3),
    "finance":            (110.0,   ["min", "sus", "min"],   0.06,  0.05,     0.3,       0.4,    0.4),
    "education":          (146.83,  ["maj", "sus", "maj7"],  0.08,  0.06,     0.6,       0.6,    0.6),
    "social_impact":      (130.81,  ["maj", "sus", "maj"],   0.10,  0.06,     0.5,       0.7,    0.5),
    "storytelling":       (130.81,  ["min", "min7", "sus"],  0.08,  0.04,     0.4,       0.7,    0.3),
    "news_commentary":    (98.00,   ["min", "dim", "min"],   0.18,  0.10,     0.7,       0.2,    0.8),
    "philosophy":         (110.0,   ["sus", "min", "maj7"],  0.10,  0.03,     0.3,       0.6,    0.4),
}

# Category-specific audio overrides — these get BLENDED with the theme
CATEGORY_AUDIO_OVERRIDES = {
    "wisdom": {
        "root_shift_semitones": [0, 2, 5, 7],   # pentatonic feel
        "extra_warmth": 0.2,
        "choir_layer": True,                      # adds soft vocal-like harmonics
        "reverb_amount": 0.6,
        "preferred_progressions": [
            ["sus", "maj7", "sus"],
            ["min", "sus", "maj"],
            ["sus", "maj", "min7"],
        ],
    },
    "manipulation": {
        "root_shift_semitones": [0, 1, 3],       # chromatic tension
        "extra_warmth": -0.1,
        "choir_layer": False,
        "reverb_amount": 0.3,
    },
    "paradox": {
        "root_shift_semitones": [0, 6],           # tritone tension
        "extra_warmth": 0.0,
        "choir_layer": False,
        "reverb_amount": 0.4,
    },
}

# Chord intervals (semitones above root) — expanded set
CHORD_INTERVALS = {
    "maj":    [0, 4, 7, 12],          # major
    "min":    [0, 3, 7, 12],          # minor
    "sus":    [0, 5, 7, 12],          # suspended 4th
    "maj7":   [0, 4, 7, 11],          # major 7th (dreamy)
    "min7":   [0, 3, 7, 10],          # minor 7th (jazzy/warm)
    "dim":    [0, 3, 6, 12],          # diminished (tense)
    "aug":    [0, 4, 8, 12],          # augmented (unsettled)
}

# Pentatonic scale intervals for melodic motifs
PENTATONIC = [0, 2, 4, 7, 9, 12, 14, 16]


def _semitone_to_freq(root_hz: float, semitones: float) -> float:
    """Convert semitone interval to frequency."""
    return root_hz * (2.0 ** (semitones / 12.0))


def _generate_sine(freq: float, duration: float, phase: float = 0.0) -> np.ndarray:
    """Generate a sine wave."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    return np.sin(2 * np.pi * freq * t + phase)


# ============================================================
# LAYER 1: EVOLVING PAD WITH CHORD PROGRESSION
# ============================================================

def _generate_evolving_pad(
    root_hz: float,
    chord_progression: list[str],
    duration: float,
    brightness: float,
    warmth: float,
) -> np.ndarray:
    """
    Generate a pad that smoothly crossfades between chords over time.
    Each render has randomized detuning, phases, and overtone levels.
    """
    n_samples = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    pad = np.zeros(n_samples, dtype=np.float64)

    num_chords = len(chord_progression)
    chord_duration = duration / num_chords

    for chord_idx, chord_type in enumerate(chord_progression):
        intervals = CHORD_INTERVALS.get(chord_type, CHORD_INTERVALS["sus"])

        # Time window for this chord
        start_time = chord_idx * chord_duration
        end_time = (chord_idx + 1) * chord_duration

        # Crossfade envelope: fade in over 2s, fade out over 2s
        fade_sec = min(2.0, chord_duration * 0.3)
        envelope = np.ones(n_samples, dtype=np.float64)

        start_sample = int(start_time * SAMPLE_RATE)
        end_sample = min(int(end_time * SAMPLE_RATE), n_samples)
        fade_samples = int(fade_sec * SAMPLE_RATE)

        # Zero out everything outside this chord's window (with fade margins)
        margin_start = max(0, start_sample - fade_samples)
        margin_end = min(n_samples, end_sample + fade_samples)
        envelope[:margin_start] = 0
        envelope[margin_end:] = 0

        # Fade in
        fi_start = max(0, start_sample - fade_samples // 2)
        fi_end = min(n_samples, start_sample + fade_samples // 2)
        if fi_end > fi_start:
            envelope[fi_start:fi_end] = np.linspace(0, 1, fi_end - fi_start)

        # Fade out
        fo_start = max(0, end_sample - fade_samples // 2)
        fo_end = min(n_samples, end_sample + fade_samples // 2)
        if fo_end > fo_start:
            envelope[fo_start:fo_end] = np.linspace(1, 0, fo_end - fo_start)

        # Stable middle
        stable_start = min(fi_end, n_samples)
        stable_end = max(fo_start, 0)
        if stable_end > stable_start:
            envelope[stable_start:stable_end] = 1.0

        # Generate chord tones with RANDOMIZED parameters
        chord_signal = np.zeros(n_samples, dtype=np.float64)

        for semitone in intervals:
            freq = _semitone_to_freq(root_hz, semitone)

            # Random phase offset (different each render)
            phase = random.uniform(0, 2 * np.pi)

            # Random detuning amount (1-4 cents variation)
            detune_cents = random.uniform(1.0, 4.0)
            detune_ratio = 2.0 ** (detune_cents / 1200.0)

            # Fundamental
            chord_signal += _generate_sine(freq, duration, phase) * 0.3

            # Detuned copies (randomized)
            chord_signal += _generate_sine(freq * detune_ratio, duration,
                                           phase + random.uniform(0, np.pi)) * 0.15
            chord_signal += _generate_sine(freq / detune_ratio, duration,
                                           phase + random.uniform(0, np.pi)) * 0.15

            # Random overtone levels
            if brightness > 0.3:
                overtone_gain = random.uniform(0.02, 0.08) * brightness
                chord_signal += _generate_sine(freq * 2, duration,
                                               random.uniform(0, 2 * np.pi)) * overtone_gain
            if brightness > 0.5:
                overtone_gain = random.uniform(0.01, 0.04) * brightness
                chord_signal += _generate_sine(freq * 3, duration,
                                               random.uniform(0, 2 * np.pi)) * overtone_gain

            # Warmth: add sub-harmonic (one octave below)
            if warmth > 0.4:
                sub_gain = random.uniform(0.05, 0.12) * warmth
                chord_signal += _generate_sine(freq / 2, duration,
                                               random.uniform(0, 2 * np.pi)) * sub_gain

        pad += chord_signal * envelope

    # Normalize
    pad = pad / (np.max(np.abs(pad)) + 1e-10)
    return pad


# ============================================================
# LAYER 2: CHOIR / VOCAL PAD (for spiritual themes)
# ============================================================

def _generate_choir_layer(root_hz: float, duration: float) -> np.ndarray:
    """
    Generate a soft choir-like layer using closely spaced harmonics
    with formant-like filtering. Gives a 'ahhh' quality.
    """
    n_samples = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    choir = np.zeros(n_samples, dtype=np.float64)

    # Vocal formant frequencies (approximation of 'ah' vowel)
    formants = [800, 1200, 2500]

    # Generate 3-4 "voices" at slightly different pitches
    num_voices = random.randint(3, 5)
    for v in range(num_voices):
        # Each voice detuned slightly from root
        voice_freq = root_hz * random.uniform(0.995, 1.005)
        phase = random.uniform(0, 2 * np.pi)

        # Generate harmonics up to ~3kHz
        voice = np.zeros(n_samples, dtype=np.float64)
        for harmonic in range(1, 20):
            h_freq = voice_freq * harmonic
            if h_freq > 4000:
                break

            # Formant resonance: boost harmonics near formant frequencies
            gain = 0.1 / harmonic  # natural rolloff
            for f in formants:
                distance = abs(h_freq - f) / f
                if distance < 0.3:
                    gain *= 1.0 + (1.0 - distance / 0.3) * 2.0

            voice += _generate_sine(h_freq, duration,
                                    phase + random.uniform(0, np.pi)) * gain

        # Slow random vibrato per voice
        vibrato_speed = random.uniform(4.0, 6.0)
        vibrato_depth = random.uniform(0.001, 0.003)
        vibrato = 1.0 + vibrato_depth * np.sin(2 * np.pi * vibrato_speed * t +
                                                 random.uniform(0, 2 * np.pi))
        # Apply vibrato by stretching the signal slightly (simplified)
        choir += voice * (1.0 / num_voices)

    # Normalize
    choir = choir / (np.max(np.abs(choir)) + 1e-10)
    return choir * 0.3  # Keep it subtle


# ============================================================
# LAYER 3: NOISE BED WITH SWEEPING FILTER
# ============================================================

def _generate_noise_bed(duration: float, amount: float, brightness: float) -> np.ndarray:
    """
    Generate filtered noise with a SWEEPING cutoff for movement.
    Each render sweeps differently.
    """
    n_samples = int(SAMPLE_RATE * duration)
    noise = np.random.randn(n_samples)

    # Break into chunks and filter each with a different cutoff (sweep effect)
    chunk_duration = random.uniform(8.0, 15.0)  # seconds per chunk
    chunk_samples = int(SAMPLE_RATE * chunk_duration)
    num_chunks = max(1, n_samples // chunk_samples + 1)

    # Generate random cutoff trajectory
    base_cutoff = 200 + brightness * 600
    cutoff_points = [base_cutoff + random.uniform(-150, 200) for _ in range(num_chunks + 1)]
    # Ensure cutoffs stay in valid range
    cutoff_points = [max(80, min(c, 1500)) for c in cutoff_points]

    filtered = np.zeros(n_samples, dtype=np.float64)

    for i in range(num_chunks):
        start = i * chunk_samples
        end = min((i + 1) * chunk_samples, n_samples)
        if start >= n_samples:
            break

        chunk = noise[start:end]
        chunk_len = end - start

        # Interpolate cutoff across this chunk
        t_frac = np.linspace(0, 1, chunk_len)
        cutoff_start = cutoff_points[i]
        cutoff_end = cutoff_points[min(i + 1, len(cutoff_points) - 1)]

        # Use the midpoint cutoff for filtering (can't do per-sample easily)
        mid_cutoff = (cutoff_start + cutoff_end) / 2
        nyquist = SAMPLE_RATE / 2
        norm_cutoff = max(0.001, min(mid_cutoff / nyquist, 0.99))

        b, a = butter(4, norm_cutoff, btype='low')
        filtered_chunk = lfilter(b, a, chunk)

        # Crossfade with previous chunk
        if i > 0 and start > 0:
            xfade = min(int(0.5 * SAMPLE_RATE), chunk_len, start)
            fade_in = np.linspace(0, 1, xfade)
            fade_out = np.linspace(1, 0, xfade)
            filtered[start:start + xfade] *= fade_out
            filtered_chunk[:xfade] *= fade_in

        filtered[start:end] += filtered_chunk

    # Normalize and scale
    filtered = filtered / (np.max(np.abs(filtered)) + 1e-10)
    return filtered * amount


# ============================================================
# LAYER 4: MELODIC MOTIFS (subtle pentatonic fragments)
# ============================================================

def _generate_melodic_motif(root_hz: float, duration: float, motion: float) -> np.ndarray:
    """
    Generate subtle pentatonic note fragments that drift in and out.
    Higher 'motion' = more frequent notes.
    """
    n_samples = int(SAMPLE_RATE * duration)
    motif = np.zeros(n_samples, dtype=np.float64)

    # How many notes to place
    num_notes = int(duration * motion * 0.3)  # ~1 note every 3-10 seconds depending on motion
    num_notes = max(2, min(num_notes, 20))

    for _ in range(num_notes):
        # Random time position
        note_start = random.uniform(3.0, duration - 5.0)
        note_duration = random.uniform(2.0, 5.0)

        # Random pentatonic note
        interval = random.choice(PENTATONIC)
        octave_shift = random.choice([0, 12])  # sometimes go up an octave
        freq = _semitone_to_freq(root_hz, interval + octave_shift)

        # Generate the note
        note_samples = int(note_duration * SAMPLE_RATE)
        note_t = np.linspace(0, note_duration, note_samples, endpoint=False)
        note = np.sin(2 * np.pi * freq * note_t + random.uniform(0, 2 * np.pi))

        # Soft envelope (attack 0.5s, release 1.5s)
        attack = int(0.5 * SAMPLE_RATE)
        release = int(1.5 * SAMPLE_RATE)
        env = np.ones(note_samples)
        if attack < note_samples:
            env[:attack] = np.linspace(0, 1, attack)
        if release < note_samples:
            env[-release:] = np.linspace(1, 0, release)
        note *= env

        # Place in the output buffer
        start_sample = int(note_start * SAMPLE_RATE)
        end_sample = min(start_sample + note_samples, n_samples)
        actual_len = end_sample - start_sample
        if actual_len > 0:
            motif[start_sample:end_sample] += note[:actual_len] * random.uniform(0.03, 0.08)

    return motif


# ============================================================
# LAYER 5: SHIMMER (high-frequency sparkle)
# ============================================================

def _generate_shimmer(root_hz: float, duration: float, brightness: float) -> np.ndarray:
    """
    Generate occasional high-harmonic 'shimmer' moments.
    Like distant bells or wind chimes.
    """
    if brightness < 0.3:
        return np.zeros(int(SAMPLE_RATE * duration), dtype=np.float64)

    n_samples = int(SAMPLE_RATE * duration)
    shimmer = np.zeros(n_samples, dtype=np.float64)

    num_shimmers = random.randint(3, 8)
    for _ in range(num_shimmers):
        # High harmonic
        harmonic = random.choice([5, 7, 8, 9, 12])
        freq = _semitone_to_freq(root_hz, random.choice(PENTATONIC)) * (harmonic / 4)
        freq = min(freq, 4000)  # cap at 4kHz

        t_start = random.uniform(2.0, duration - 4.0)
        t_dur = random.uniform(1.5, 4.0)
        n = int(t_dur * SAMPLE_RATE)

        t_arr = np.linspace(0, t_dur, n, endpoint=False)
        bell = np.sin(2 * np.pi * freq * t_arr + random.uniform(0, 2 * np.pi))

        # Exponential decay
        decay = np.exp(-t_arr / random.uniform(0.8, 2.0))
        bell *= decay * random.uniform(0.02, 0.05) * brightness

        start_sample = int(t_start * SAMPLE_RATE)
        end_sample = min(start_sample + n, n_samples)
        actual = end_sample - start_sample
        if actual > 0:
            shimmer[start_sample:end_sample] += bell[:actual]

    return shimmer


# ============================================================
# MODULATION: MULTI-LAYER BREATHING
# ============================================================

def _apply_breathing(signal: np.ndarray, mod_speed: float) -> np.ndarray:
    """
    Apply multi-layered volume modulation with randomized parameters.
    Primary swell + secondary drift + subtle tremolo.
    """
    n = len(signal)
    t = np.linspace(0, n / SAMPLE_RATE, n, endpoint=False)

    # Primary breathing (slow, dominant)
    primary_speed = mod_speed * random.uniform(0.8, 1.2)
    primary_phase = random.uniform(0, 2 * np.pi)
    primary = 0.5 + 0.5 * np.sin(2 * np.pi * primary_speed * t + primary_phase)

    # Secondary drift (slower, subtle)
    secondary_speed = mod_speed * random.uniform(0.3, 0.6)
    secondary_phase = random.uniform(0, 2 * np.pi)
    secondary = 0.5 + 0.5 * np.sin(2 * np.pi * secondary_speed * t + secondary_phase)

    # Combine: base 0.35, plus primary and secondary
    envelope = 0.35 + 0.45 * primary + 0.2 * secondary

    return signal * envelope


# ============================================================
# SIMPLE REVERB (convolution with exponential decay)
# ============================================================

def _apply_reverb(signal: np.ndarray, amount: float = 0.3) -> np.ndarray:
    """Apply a simple reverb-like effect using a decaying impulse response."""
    if amount < 0.05:
        return signal

    # Create a short impulse response (~0.5s)
    ir_length = int(0.5 * SAMPLE_RATE)
    t_ir = np.linspace(0, 0.5, ir_length)
    ir = np.random.randn(ir_length) * np.exp(-t_ir / random.uniform(0.08, 0.15))
    ir = ir / (np.max(np.abs(ir)) + 1e-10)

    # Low-pass the impulse response for warmth
    b, a = butter(2, 2000 / (SAMPLE_RATE / 2), btype='low')
    ir = lfilter(b, a, ir)

    # Convolve (only take the original length)
    reverbed = np.convolve(signal, ir * amount)[:len(signal)]

    return signal * (1 - amount * 0.5) + reverbed


def _apply_fade(signal: np.ndarray, fade_in_sec: float = 3.0, fade_out_sec: float = 4.0) -> np.ndarray:
    """Apply fade-in and fade-out."""
    fade_in_samples = int(SAMPLE_RATE * fade_in_sec)
    fade_out_samples = int(SAMPLE_RATE * fade_out_sec)

    if fade_in_samples > 0 and fade_in_samples < len(signal):
        fade_in = np.linspace(0, 1, fade_in_samples)
        signal[:fade_in_samples] *= fade_in

    if fade_out_samples > 0 and fade_out_samples < len(signal):
        fade_out = np.linspace(1, 0, fade_out_samples)
        signal[-fade_out_samples:] *= fade_out

    return signal


# ============================================================
# MAIN GENERATOR (v2)
# ============================================================

def generate_audio(theme: str, duration_seconds: int, output_path: str,
                   category: str = "") -> str:
    """
    Generate ambient background audio for a given theme and duration.
    Each call produces a UNIQUE audio track.

    Args:
        theme: One of the 15 themes
        duration_seconds: Total audio length
        output_path: Where to save the .wav file
        category: Optional content category for audio overrides

    Returns:
        Path to the generated .wav file
    """
    # Look up audio character for this theme
    if theme in THEME_AUDIO_MAP:
        root_hz, chord_types, noise_amount, mod_speed, brightness, warmth, motion = THEME_AUDIO_MAP[theme]
    else:
        root_hz, chord_types, noise_amount, mod_speed, brightness, warmth, motion = (
            110.0, ["sus", "min", "sus"], 0.1, 0.05, 0.5, 0.5, 0.5
        )

    duration = float(duration_seconds)

    # ── Apply category-specific overrides ──
    overrides = CATEGORY_AUDIO_OVERRIDES.get(category, {})
    choir_enabled = overrides.get("choir_layer", False)
    reverb_amount = overrides.get("reverb_amount", 0.2)
    warmth += overrides.get("extra_warmth", 0.0)
    warmth = max(0.0, min(1.0, warmth))

    # Use category's preferred chord progressions if available
    if "preferred_progressions" in overrides:
        chord_progression = random.choice(overrides["preferred_progressions"])
    else:
        chord_progression = list(chord_types)

    # ── Randomize root pitch (±2 semitones) ──
    if "root_shift_semitones" in overrides:
        shift = random.choice(overrides["root_shift_semitones"])
    else:
        shift = random.choice([-2, -1, 0, 0, 0, 1, 2])  # weighted toward no shift
    actual_root = _semitone_to_freq(root_hz, shift)

    print(f"[AUDIO] Generating {duration}s ambient audio for theme '{theme}'"
          f"{f' (category: {category})' if category else ''}")
    print(f"[AUDIO] Root: {actual_root:.1f}Hz (shift: {shift:+d}st), "
          f"Chords: {' -> '.join(chord_progression)}, "
          f"Brightness: {brightness:.1f}, Warmth: {warmth:.1f}")

    # ── Layer 1: Evolving pad ──
    print(f"[AUDIO] Layer 1/5: Evolving harmonic pad ({len(chord_progression)} chords)...")
    pad = _generate_evolving_pad(actual_root, chord_progression, duration, brightness, warmth)

    # ── Layer 2: Choir (if enabled) ──
    if choir_enabled:
        print(f"[AUDIO] Layer 2/5: Choir/vocal pad...")
        choir = _generate_choir_layer(actual_root, duration)
    else:
        print(f"[AUDIO] Layer 2/5: (choir skipped)")
        choir = np.zeros(int(SAMPLE_RATE * duration), dtype=np.float64)

    # ── Layer 3: Noise bed with sweep ──
    print(f"[AUDIO] Layer 3/5: Sweeping noise texture...")
    noise = _generate_noise_bed(duration, noise_amount, brightness)

    # ── Layer 4: Melodic motifs ──
    print(f"[AUDIO] Layer 4/5: Melodic motifs...")
    motif = _generate_melodic_motif(actual_root, duration, motion)

    # ── Layer 5: Shimmer ──
    print(f"[AUDIO] Layer 5/5: Shimmer layer...")
    shimmer = _generate_shimmer(actual_root, duration, brightness)

    # ── Mix all layers ──
    print(f"[AUDIO] Mixing and processing...")
    mixed = (
        pad * 0.50 +      # dominant layer
        choir * 0.15 +     # subtle vocal quality
        noise * 0.15 +     # atmospheric texture
        motif * 0.12 +     # melodic interest
        shimmer * 0.08     # sparkle
    )

    # Apply multi-layer breathing
    mixed = _apply_breathing(mixed, mod_speed)

    # Apply reverb
    if reverb_amount > 0.05:
        mixed = _apply_reverb(mixed, reverb_amount)

    # Apply fade in/out
    mixed = _apply_fade(mixed, fade_in_sec=3.0, fade_out_sec=4.0)

    # Final normalization and convert to 16-bit
    mixed = mixed / (np.max(np.abs(mixed)) + 1e-10)
    mixed = mixed * 0.8  # Leave headroom
    audio_16bit = (mixed * 32767).astype(np.int16)

    # Write WAV
    wavfile.write(output_path, SAMPLE_RATE, audio_16bit)
    file_size_mb = len(audio_16bit) * 2 / (1024 * 1024)
    print(f"[AUDIO] Saved: {output_path} ({file_size_mb:.1f} MB)")

    return output_path


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    import sys
    theme = sys.argv[1] if len(sys.argv) > 1 else "philosophy"
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    category = sys.argv[3] if len(sys.argv) > 3 else ""
    out = f"output/test_audio_{theme}_{category or 'default'}.wav"
    generate_audio(theme, duration, out, category=category)
    print(f"Done! Play: {out}")

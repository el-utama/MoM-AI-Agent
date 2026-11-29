"""Content-aware timing for the current seven-beat text compiler."""
import math

MIN_BEAT = 3
MAX_BEAT = 15
MAX_RUNTIME = 60
PREFERRED_RUNTIME = (25, 45)
AUTO_WORDS_PER_SECOND = 2.5
MAX_WORDS_PER_SECOND = 3


def reading_requirements(beat):
    words = 0
    ready = 0.0
    for line in beat['lines']:
        words += sum(len(run['text'].split()) for run in line['runs'])
        reveal = line.get('reveal', 0)
        if type(reveal) not in (int, float) or not math.isfinite(reveal) or reveal < 0:
            raise ValueError('Reveal must be a finite nonnegative number')
        effect = line.get('effect', 'fade' if reveal else 'none')
        if effect not in ('none', 'fade', 'word'):
            raise ValueError('Unsupported effect')
        ready = max(ready, reveal + (.35 if effect != 'none' else 0))
        if line.get('underline', False):
            ready = max(ready, reveal + (.35 if effect != 'none' else 0) + .4)
    return words, ready


def beat_seconds(beat):
    words, ready = reading_requirements(beat)
    seconds = beat.get('seconds', 'auto')
    if seconds == 'auto':
        seconds = max(MIN_BEAT, math.ceil((ready + words / AUTO_WORDS_PER_SECOND) * 4) / 4)
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or not MIN_BEAT <= seconds <= MAX_BEAT:
        raise ValueError(f'Beat duration {seconds!r} outside {MIN_BEAT}–{MAX_BEAT}s; revise copy or split the beat')
    if seconds < ready + words / MAX_WORDS_PER_SECOND - 1e-9:
        raise ValueError('Too little stable reading time; extend the beat or revise copy')
    return seconds


def runtime_status(seconds):
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or not 7 * MIN_BEAT <= seconds <= MAX_RUNTIME:
        raise ValueError(f'Planned runtime {seconds!r} outside current seven-beat range {7 * MIN_BEAT}–{MAX_RUNTIME}s; revise the plan without rushing text')
    if seconds < PREFERRED_RUNTIME[0]:
        return 'shorter_than_preferred'
    if seconds > PREFERRED_RUNTIME[1]:
        return 'extended'
    return 'preferred'

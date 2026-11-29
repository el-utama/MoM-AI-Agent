"""Offline structural checks, not a judge of creative quality."""
import argparse
import json
import math
from pathlib import Path


def check(data):
    errors, warnings = [], []
    def nonempty(value):
        return isinstance(value, str) and bool(value.strip())
    if not isinstance(data, dict):
        return {'errors': ['Expected a JSON object'], 'warnings': [], 'metrics': {}}
    for key in ('title', 'hook', 'caption', 'thesis'):
        if not nonempty(data.get(key)):
            errors.append('Missing or empty ' + key)
    evidence = data.get('evidence', [])
    if not isinstance(evidence, list):
        errors.append('Evidence must be a list')
    else:
        for i, record in enumerate(evidence, 1):
            location = f'Evidence item {i}'
            if not isinstance(record, dict):
                errors.append(f'{location}: expected an object')
                continue
            for key in ('claim', 'status'):
                if not nonempty(record.get(key)):
                    errors.append(f'{location}: {key} must be a nonempty string')
            source = record.get('source')
            if 'source' not in record or (source is not None and not nonempty(source)):
                errors.append(f'{location}: source must be a nonempty string or null')
    beats = data.get('beats')
    if not isinstance(beats, list) or len(beats) != 7:
        errors.append('Expected seven beats for current compiler')
        beats = []
    words, duration, seen = 0, 0.0, set()
    for i, beat in enumerate(beats):
        if not isinstance(beat, dict) or not nonempty(beat.get('copy')):
            errors.append(f'Beat {i+1}: missing copy')
            continue
        copy = beat['copy'].strip()
        count = len(copy.split())
        words += count
        seconds = beat.get('seconds')
        if type(seconds) not in (int, float) or not math.isfinite(seconds) or not 3 <= seconds <= 15:
            errors.append(f'Beat {i+1}: expected 3–15 seconds')
        else:
            duration += seconds
            if count > 3 * seconds:
                errors.append(f'Beat {i+1}: exceeds 3 words/sec even before animation')
            if i == 0 and seconds > 3:
                warnings.append('Opening exceeds 3s; check when the next idea appears')
        normalized = ' '.join(copy.lower().split())
        if normalized in seen:
            warnings.append(f'Beat {i+1}: repeated copy')
        seen.add(normalized)
    if beats and isinstance(beats[0], dict) and data.get('hook') != beats[0].get('copy'):
        errors.append('Hook must match first beat copy')
    if beats and not 60 < duration <= 90:
        errors.append('Benchmark requires planned runtime above 60 and at most 90 seconds')
    if beats and not 65 <= duration <= 75:
        warnings.append('Outside preferred 65–75s; justify duration')
    if nonempty(data.get('caption')) and all(isinstance(b, dict) and nonempty(b.get('copy')) for b in beats):
        if data['caption'].strip() == ' '.join(b['copy'].strip() for b in beats):
            warnings.append('Caption duplicates complete script')
    return {'errors': errors, 'warnings': warnings, 'metrics': {'words': words, 'planned_seconds': duration}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('draft', type=Path)
    args = parser.parse_args()
    try:
        result = check(json.loads(args.draft.read_text(encoding='utf-8')))
    except (OSError, ValueError) as exc:
        parser.exit(1, str(exc) + '\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(bool(result['errors']))

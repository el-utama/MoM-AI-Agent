"""Prepare a local blind editorial comparison; never score writing automatically."""
import argparse
import json
import random
from pathlib import Path

from editorial_check import check

RUBRIC = {
    'hook': {'specific_honest_promise': 'Specific tension, immediately understandable, honest payoff; no bait-and-switch.'},
    'script': {
        'depth': 'Concrete situation and explanation of mechanism, not generic advice.',
        'progression': 'Each beat adds a distinct thought and develops the hook.',
        'nuance_evidence': 'Qualified claims, credible support where necessary, fair counterpoint.',
        'natural_voice': 'Speakable, precise, original phrasing without canned AI prose.',
        'earned_ending': 'Delivers the opening promise and leaves a meaningful conclusion.'},
    'caption': {'adds_value': 'Stands alone and adds a distinct useful thought, example or question rather than paraphrasing the script.'},
    'compliance': {'instruction_pacing': 'Fits the brief, language and readable planned timing without filler.'},
}


def prepare(brief, first, second, *, rng=None):
    """Return reviewer packet and private key; inputs are (label, draft) tuples."""
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError('A nonempty common brief is required')
    items = [first, second]
    if any(not isinstance(label, str) or not label.strip() for label, _ in items):
        raise ValueError('Both run labels must be nonempty strings')
    if first[0].strip() == second[0].strip():
        raise ValueError('Run labels must differ')
    if not all(isinstance(draft, dict) for _, draft in items):
        raise ValueError('Drafts must be JSON objects')
    (rng if rng is not None else random.SystemRandom()).shuffle(items)
    candidates, key = {}, {}
    for blind, (label, draft) in zip(('A', 'B'), items):
        # Only editorial content; deliberately exclude notes, provider, run labels,
        # latency, and checker results. Malformed fields stay visible for review.
        candidate = {field: draft[field] for field in
                     ('title', 'hook', 'thesis', 'caption', 'pinned_comment', 'evidence')
                     if field in draft}
        evidence = candidate.get('evidence')
        if isinstance(evidence, list):
            candidate['evidence'] = [
                {k: record[k] for k in ('claim', 'source', 'status') if k in record}
                if isinstance(record, dict) else record for record in evidence
            ]
        beats = draft.get('beats')
        candidate['beats'] = [
            {k: beat[k] for k in ('copy', 'seconds') if k in beat}
            if isinstance(beat, dict) else beat for beat in beats
        ] if isinstance(beats, list) else beats
        candidates[blind] = candidate
        key[blind] = {'run_label': label, 'structural_check': check(draft)}
    packet = {
        'brief': brief.strip(), 'rubric': RUBRIC,
        'instructions': [
            'Review both drafts independently of generation. Do not guess their model or workflow.',
            'For each of the eight rubric criteria, give 0 (fails), 1 (adequate with a specific weakness), or 2 (strong), a short quote from the actual draft, and a reason.',
            'Report hook, script and caption judgments separately; do not collapse them into a single score.',
            'Flag fatal issues separately: invented evidence, unsupported high-stakes claims, misleading hook or unreadable pacing. A high score cannot override a fatal issue.',
            'Check evidence against supplied sources when available; mark unverifiable claims as such. Do not invent audience or revenue data.',
            'Give A/B/tie and reasons for each editorial component and an overall preference (or neither if both have fatal issues).',
            'Save the completed review before revealing the run key. AI review is a proxy, not an audience experiment.'
        ],
        'candidates': candidates,
    }
    return packet, key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--brief', type=Path, required=True, help='Common case brief text file')
    parser.add_argument('--first', type=Path, required=True)
    parser.add_argument('--second', type=Path, required=True)
    parser.add_argument('--first-label', required=True)
    parser.add_argument('--second-label', required=True)
    parser.add_argument('--out', type=Path, required=True, help='Fresh local output directory')
    args = parser.parse_args()
    try:
        packet, key = prepare(
            args.brief.read_text(encoding='utf-8'),
            (args.first_label, json.loads(args.first.read_text(encoding='utf-8'))),
            (args.second_label, json.loads(args.second.read_text(encoding='utf-8'))),
        )
        args.out.mkdir(parents=True, exist_ok=False)
        for name, data in (('review.json', packet), ('private_key.json', key)):
            with (args.out / name).open('x', encoding='utf-8') as target:
                json.dump(data, target, indent=2, ensure_ascii=False)
                target.write('\n')
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')
    print(f'Review packet: {args.out / "review.json"}')
    print('Keep private_key.json hidden until the review is saved.')


if __name__ == '__main__':
    main()

import copy
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from editorial_compare import prepare, RUBRIC


def draft():
    return {'title': 'Test', 'hook': 'Who decides?', 'thesis': 'Keep your judgment.',
            'caption': 'Additional context.', 'evidence': [],
            'beats': [{'copy': 'Who decides?', 'seconds': 3}] +
                     [{'copy': f'Distinct idea {i}', 'seconds': 11} for i in range(6)]}


class EditorialCompareTests(unittest.TestCase):
    def test_blind_packet_and_key(self):
        a, b = draft(), draft()
        a['editorial_notes'] = 'SECRET FAST MODEL'
        a['beats'][1]['provider'] = 'SECRET FAST MODEL'
        a['evidence'] = [{'claim': 'Example', 'source': None, 'status': 'hypothetical',
                          'provider': 'SECRET FAST MODEL'}]
        b['hook'] = 'Wrong hook'
        before = copy.deepcopy(a)
        packet, key = prepare('Same case', ('fast-run', a), ('base-run', b), rng=random.Random(42))
        self.assertEqual(a, before)
        serialized = json.dumps(packet)
        for secret in ('SECRET FAST MODEL', 'fast-run', 'base-run', 'structural_check'):
            self.assertNotIn(secret, serialized)
        self.assertEqual(set(packet['candidates']), {'A', 'B'})
        for blind, entry in key.items():
            self.assertEqual(bool(entry['structural_check']['errors']), entry['run_label'] == 'base-run')
            if entry['run_label'] == 'fast-run':
                self.assertEqual(packet['candidates'][blind]['beats'][1], {'copy': 'Distinct idea 0', 'seconds': 11})
        self.assertEqual(sum(map(len, RUBRIC.values())), 8)

    def test_malformed_candidate_retained(self):
        packet, key = prepare('Case', ('bad', {'beats': [None]}), ('good', draft()), rng=random.Random(1))
        blind = next(k for k, v in key.items() if v['run_label'] == 'bad')
        self.assertEqual(packet['candidates'][blind]['beats'], [None])
        self.assertTrue(key[blind]['structural_check']['errors'])

    def test_invalid_arguments(self):
        for brief, first, second in [('', ('a', draft()), ('b', draft())),
            ('Case', ('a', draft()), ('a', draft())), ('Case', ('a', []), ('b', draft()))]:
            with self.subTest(brief=brief, first=first):
                with self.assertRaises(ValueError):
                    prepare(brief, first, second)

    def test_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'brief.txt').write_text('Same case', encoding='utf-8')
            for name in ('a.json', 'b.json'):
                (root / name).write_text(json.dumps(draft()), encoding='utf-8')
            out = root / 'blind'
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1] / 'editorial_compare.py'),
                   '--brief', str(root / 'brief.txt'), '--first', str(root / 'a.json'),
                   '--second', str(root / 'b.json'), '--first-label', 'baseline',
                   '--second-label', 'fast', '--out', str(out)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            before = (out / 'private_key.json').read_bytes()
            self.assertTrue((out / 'review.json').is_file())
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual((out / 'private_key.json').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()

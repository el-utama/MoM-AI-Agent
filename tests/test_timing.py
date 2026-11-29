import unittest
from timing import beat_seconds, reading_requirements, runtime_status


def beat(text, **options):
    return {'lines': [{'runs': [{'text': text}]}], **options}


class TimingTests(unittest.TestCase):
    def test_auto_varies_by_content(self):
        self.assertEqual(beat_seconds(beat('A short hook')), 3)
        self.assertEqual(beat_seconds(beat(' '.join(['word'] * 20))), 8)

    def test_reveal_and_underline_allowance(self):
        b = beat('one two three four five six seven eight nine ten')
        b['lines'][0].update(reveal=1, effect='word', underline=True)
        words, ready = reading_requirements(b)
        self.assertEqual(words, 10)
        self.assertAlmostEqual(ready, 1.75)
        self.assertEqual(beat_seconds(b), 5.75)

    def test_explicit_duration_preserved(self):
        self.assertEqual(beat_seconds(beat('A short hook', seconds=4.5)), 4.5)
        self.assertEqual(beat_seconds(beat('A short hook', seconds=12)), 12)

    def test_reject_insufficient_or_excessive(self):
        for b in (beat(' '.join(['word'] * 30), seconds=5), beat('A short hook', seconds=16), beat(' '.join(['word'] * 40)), beat('one', seconds=float('nan'))):
            with self.subTest(beat=b), self.assertRaises(ValueError):
                beat_seconds(b)

    def test_runtime_policy(self):
        self.assertEqual(runtime_status(21), 'shorter_than_preferred')
        self.assertEqual(runtime_status(40), 'shorter_than_preferred')
        self.assertEqual(runtime_status(60), 'shorter_than_preferred')
        self.assertEqual(runtime_status(65), 'preferred')
        self.assertEqual(runtime_status(75), 'preferred')
        self.assertEqual(runtime_status(90), 'extended')
        for seconds in (20, 90.01, float('nan')):
            with self.assertRaises(ValueError):
                runtime_status(seconds)


class CompilerTimingTests(unittest.TestCase):
    def test_auto_plan_and_extended_runtime(self):
        import copy
        from pathlib import Path
        import tempfile
        import director as d
        if not d.ENGINE.exists():
            self.skipTest('Install pinned official bundle for integration test')
        plan = d.load_json(d.ROOT / 'examples/editorial_timing.json')
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'auto.mvm'
            result = d.build(plan, output)
            self.assertEqual(result['runtime_status'], 'shorter_than_preferred')
            self.assertGreater(len({b['seconds'] for b in result['beats']}), 1)
            self.assertTrue(output.exists())
            extended = copy.deepcopy(plan)
            for b in extended['beats']:
                b['seconds'] = 8
            result = d.build(extended, Path(tmp) / 'extended.mvm')
            self.assertEqual(result['planned_seconds'], 56)
            self.assertEqual(result['runtime_status'], 'shorter_than_preferred')
            for b in extended['beats']:
                b['seconds'] = 10
            result = d.build(extended, Path(tmp) / 'long.mvm')
            self.assertEqual(result['planned_seconds'], 70)
            self.assertEqual(result['runtime_status'], 'preferred')
            for b in extended['beats']:
                b['seconds'] = 13
            with self.assertRaises(ValueError):
                d.build(extended, Path(tmp) / 'too-long.mvm')

import copy
import unittest
from editorial_check import check


class EditorialCheckTests(unittest.TestCase):
    def setUp(self):
        self.draft = {'title': 'Test', 'hook': 'Who decides?', 'caption': 'Additional context.', 'thesis': 'Keep your judgment.', 'beats': [{'copy': 'Who decides?', 'seconds': 3}] + [{'copy': f'Distinct idea {i}', 'seconds': 11} for i in range(6)]}

    def test_valid(self):
        result = check(self.draft)
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['metrics']['planned_seconds'], 69)

    def test_valid_evidence(self):
        for evidence in (
            [],
            [
                {'claim': 'A documented observation', 'source': 'Supplied report', 'status': 'verified'},
                {'claim': 'An illustrative scenario', 'source': None, 'status': 'hypothetical'},
            ],
        ):
            with self.subTest(evidence=evidence):
                self.draft['evidence'] = evidence
                self.assertEqual(check(self.draft)['errors'], [])

    def test_malformed_evidence(self):
        for evidence, message in (
            ('citation', 'Evidence must be a list'),
            (None, 'Evidence must be a list'),
            (['citation'], 'Evidence item 1: expected an object'),
            ([{'claim': ' ', 'source': None, 'status': 'hypothetical'}],
             'Evidence item 1: claim must be a nonempty string'),
            ([{'claim': 'Observation', 'status': 'unverified'}],
             'Evidence item 1: source must be a nonempty string or null'),
            ([{'claim': 'Observation', 'source': {}, 'status': 'unverified'}],
             'Evidence item 1: source must be a nonempty string or null'),
            ([{'claim': 'Observation', 'source': None, 'status': ''}],
             'Evidence item 1: status must be a nonempty string'),
        ):
            with self.subTest(evidence=evidence):
                self.draft['evidence'] = evidence
                self.assertEqual(check(self.draft)['errors'], [message])

    def test_bad_hook_and_reading(self):
        self.draft['hook'] = 'Different'
        self.draft['beats'][0]['copy'] = 'word ' * 12
        self.assertEqual(len(check(self.draft)['errors']), 2)

    def test_duration_and_duplicate(self):
        self.draft['beats'][1] = copy.deepcopy(self.draft['beats'][0])
        self.draft['beats'][2]['seconds'] = 10
        self.assertTrue(check(self.draft)['errors'])
        self.assertTrue(check(self.draft)['warnings'])

    def test_malformed(self):
        for value in (None, [], {}, {'beats': [None] * 7}):
            self.assertTrue(check(value)['errors'])


if __name__ == '__main__':
    unittest.main()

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

"""Reproduce the published example without sending network requests."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import replay

class TestPartnerReplay(unittest.TestCase):
    def test_published_ranks(self):
        observed = replay.summary()
        expected = json.loads((ROOT / 'cases/comparison.json').read_text(encoding='utf8'))
        self.assertEqual(observed, expected)
        self.assertEqual(observed['candidates'], 897)
        self.assertEqual([(r['baseline'], r['focused']) for r in observed['results']],
                         [(290,1), (291,2), (292,3), (293,4)])

    def test_same_candidate_set(self):
        case = replay.load()
        before = replay.ordered(case, '')
        after = replay.ordered(case, 'partner')
        self.assertEqual(len(set(before)), 897)
        self.assertCountEqual(before, after)
        self.assertEqual(sum('partner' in path.lower() for path in before), 7)
        self.assertEqual(after[:4], case['visited'])

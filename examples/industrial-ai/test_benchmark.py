import json
import unittest
from benchmark import cases, prompts, score, check, unique

class TestPilot(unittest.TestCase):
    def test_paired(self):
        check()
        self.assertEqual([x['id'] for x in prompts('es')],[x['id'] for x in prompts('en')])
        self.assertTrue(all(set(r)=={'id','prompt'} for r in prompts('en')))
        for family in {r['family'] for r in cases()}:
            subset = [r for r in cases() if r['family']==family]
            self.assertEqual(len(subset),10)
            self.assertEqual(sum(r['answer']=='UNKNOWN' for r in subset),3)
            self.assertEqual(len(set(r['answer'] for r in subset)),3)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            score({'fake':'YES'})
        with self.assertRaises(ValueError):
            json.loads('{"a":"YES","a":"NO"}',object_pairs_hook=unique)
        self.assertEqual(score({'IAB-001':'I would say YES'})['invalid_or_missing'],100)
    def test_limits(self):
        for r in cases():
            if 'Reading: 70 °C. Allowed' in r['en']:
                self.assertEqual(r['answer'],'YES')
            if 'First defect at 10:21.' in r['en'] and 'Changeover at 10:21.' in r['en']:
                self.assertEqual(r['answer'],'NO')

if __name__ == '__main__':
    unittest.main()

import copy
from pathlib import Path
import tempfile
import unittest
import choreography as c
import director as d


@unittest.skipUnless(d.ENGINE.exists(), 'Install pinned official bundle')
class ChoreographyTests(unittest.TestCase):
    def setUp(self):
        self.engine = d.upstream()
        self.plan = d.load_json(d.ROOT/'examples/semantic_exchange.json')

    def test_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'study.mvm'
            r = c.build(self.plan, p)
            self.assertEqual(r['keyframes'], 24)
            self.assertEqual(r['duration'], 12)
            self.assertTrue(p.exists())
            with self.assertRaises(ValueError): c.build(self.plan, p)

    def test_collision(self):
        scene = c.build_scene(self.engine, self.plan)
        a, b = scene['layers'][0]['children'][:2]
        b['transform'] = a['transform'].copy()
        b['keyframes'] = copy.deepcopy(a['keyframes'])
        with self.assertRaisesRegex(ValueError, 'Swept collision'): c.audit(scene, self.engine)

    def test_snap_rejected(self):
        scene = c.build_scene(self.engine, self.plan)
        scene['layers'][0]['children'][0]['keyframes'][0]['easing'] = {'hold': {}}
        with self.assertRaisesRegex(ValueError, 'Unsafe keyframe'): c.audit(scene, self.engine)

    def test_overwide(self):
        self.plan['subject'] = 'TOO MUCH TEXT FOR THIS STUDY'
        with self.assertRaisesRegex(ValueError, 'Unsafe swept bounds'): c.audit(c.build_scene(self.engine, self.plan), self.engine)

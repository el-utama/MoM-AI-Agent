import tempfile
from pathlib import Path
import unittest
import director as d
import spatial as s


@unittest.skipUnless(d.ENGINE.exists(), 'Install pinned official bundle')
class SpatialTests(unittest.TestCase):
    def test_build_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'study.mvm'
            r = s.build(output)
            self.assertEqual(r['keyframes'], 120)
            self.assertEqual(r['native_projection_depth_order_easing'], 'unverified')
            self.assertTrue(output.exists())
            with self.assertRaises(ValueError): s.build(output)

    def test_reject_missing_3d(self):
        engine = d.upstream(); scene = s.scene(engine)
        scene['layers'][0]['groupIs3D'] = False
        with self.assertRaises(ValueError): s.audit(scene, engine)

    def test_reject_changed_depth(self):
        engine = d.upstream(); scene = s.scene(engine)
        keys = scene['layers'][0]['children'][0]['keyframes']
        next(k for k in keys if k['property']=='z')['value']['number']['_0'] = 900
        with self.assertRaises(ValueError): s.audit(scene, engine)

    def test_reject_unplanned_text_motion(self):
        engine = d.upstream(); scene = s.scene(engine)
        scene['layers'][1]['children'][0]['keyframes'] = scene['layers'][0]['children'][0]['keyframes']
        with self.assertRaisesRegex(ValueError, 'Typography must be stationary'): s.audit(scene, engine)

import copy
import tempfile
import unittest
from pathlib import Path
import avatar as a
import director as d

@unittest.skipUnless(d.ENGINE.exists(), 'Install pinned official bundle')
class AvatarTests(unittest.TestCase):
    def setUp(self):
        self.engine=d.upstream()
    def test_five_scene_build(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'avatar.mvm';r=a.write(a.scenes(self.engine),p)
            self.assertEqual(r['scenes'],5)
            self.assertEqual(r['rig_layers'],58)
            self.assertEqual(r['external_media'],0)
            self.assertTrue(p.exists())
            with self.assertRaises(ValueError): a.write(a.scenes(self.engine),p)
    def test_reuse_identity(self):
        r=a.rig('one');s=a.rig('one');other=a.rig('two')
        self.assertEqual(r,s)
        self.assertFalse({l['id'] for l in a.flatten(r)} & {l['id'] for l in a.flatten(other)})
        s['children'][0]['transform']['x']=12
        self.assertNotEqual(r,s)
    def test_reject_boundary(self):
        scenes=a.scenes(self.engine)
        # Change static initial transform and its first animated value together.
        r=scenes[1]['layers'][0]
        r['transform']['x']+=1
        next(k for k in r['keyframes'] if k['property']=='x' and k['time']==0)['value']['number']['_0']+=1
        with self.assertRaisesRegex(ValueError,'Pose discontinuity'): a.audit(scenes,self.engine)
    def test_reject_identity(self):
        scenes=a.scenes(self.engine)
        scenes[1]['layers'][0]['children'][0]['size'][0]+=1
        with self.assertRaisesRegex(ValueError,'Identity geometry'): a.audit(scenes,self.engine)
    def test_reject_media(self):
        scenes=a.scenes(self.engine)
        scenes[0]['layers'][0]['children'][0]['kind']='image'
        with self.assertRaisesRegex(ValueError,'Non-native shape'): a.audit(scenes,self.engine)
    def test_reject_outside(self):
        scenes=a.scenes(self.engine)
        r=scenes[0]['layers'][0];r['transform']['x']=-1000
        with self.assertRaisesRegex(ValueError,'outside art region'): a.audit(scenes,self.engine)

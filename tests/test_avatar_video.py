import json
import tempfile
import unittest
from pathlib import Path
import director as d
import avatar_video as v


@unittest.skipUnless(d.ENGINE.exists(),'Install pinned engine')
class AvatarVideoTests(unittest.TestCase):
    def plan(self):
        p=d.load_json(d.ROOT/'examples/editorial_timing.json')
        p['avatar']={'character':'mika','cues':[[{'time':0,'mood':m}] for m in ['surprised','skeptical','neutral','sad','determined','happy','neutral']]}
        return p
    def test_full_video(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'video.mvm';r=d.build(self.plan(),out)
            self.assertEqual(len(r['text_qa']),7);self.assertTrue(out.exists())
            scenes = json.loads(d.call('read', out, '--all'))['scenes']
            self.assertTrue(all(scene['layers'][0]['name'] == 'MIKA / avatar rig' for scene in scenes))
    def test_invalid_reveal_cue(self):
        p=self.plan();p['avatar']['cues'][0].append({'time':1.234,'mood':'happy'})
        with self.assertRaisesRegex(ValueError,'line reveal times'):v.compose(p,d.upstream())

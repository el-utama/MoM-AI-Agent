import unittest
import tempfile
from pathlib import Path
import cast as c
import avatar as a
import director as d


class CastTests(unittest.TestCase):
    def test_ten_distinct_identities(self):
        names=['orbit',*c.CAST];self.assertEqual(len(names),10)
        ids=set()
        for name in names:
            r=c.rig(name);self.assertEqual(r,c.rig(name));self.assertGreater(c.audit(r),30)
            new={l['id'] for l in a.flatten(r)};self.assertFalse(ids & new);ids.update(new)
    def test_cues(self):
        for name in ['orbit',*c.CAST]:
            r=c.apply(c.rig(name),[(0,'neutral'),(2,'surprised'),(4,'happy')],6)
            tracks=[k for l in a.flatten(r) for k in l.get('keyframes',[])]
            self.assertTrue(tracks);self.assertIn(2,[k['time'] for k in tracks]);self.assertIn(4,[k['time'] for k in tracks])
            self.assertTrue(all(k['easing']=={'easeInOut':{}} for k in tracks))
    def test_invalid_cues(self):
        for cues in [[(1,'neutral')],[(0,'unknown')],[(0,'neutral'),(6,'happy')]]:
            with self.assertRaises(ValueError): c.apply(c.rig('mika'),cues,6)
    @unittest.skipUnless(d.ENGINE.exists(),'Install pinned engine')
    def test_native_showcase(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'cast.mvm';r=c.write(c.showcase(d.upstream()),p)
            self.assertEqual(r['scenes'],10);self.assertTrue(p.exists())
            with self.assertRaises(ValueError): c.write([],p)

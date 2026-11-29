import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
import director as d

class DesignTests(unittest.TestCase):
    def test_build_routes_avatar_plan(self):
        plan = d.load_json(d.ROOT / 'examples/avatar_video.json')
        output = Path('avatar.mvm')
        with patch('avatar_video.build', return_value={'character': 'mika'}) as build_avatar:
            self.assertEqual(d.build(plan, output), {'character': 'mika'})
        build_avatar.assert_called_once_with(plan, output)

    def test_build_rejects_null_avatar(self):
        plan = {'avatar': None}
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, 'upstream'):
            output = Path(tmp) / 'invalid.mvm'
            with self.assertRaisesRegex(ValueError, 'Avatar must be an object'):
                d.build(plan, output)
            self.assertFalse(output.exists())

    def test_build_rejects_unknown_plan_fields(self):
        cases = (
            ((), 'backgroundGradient', 'plan.backgroundGradient'),
            (('palette',), 'shadow', 'plan.palette.shadow'),
            (('beats', 0), 'motion', 'plan.beats[0].motion'),
            (('beats', 0, 'lines', 0), 'pulse', 'plan.beats[0].lines[0].pulse'),
            (('beats', 0, 'lines', 0, 'runs', 0), 'weight', 'plan.beats[0].lines[0].runs[0].weight'),
        )
        original = d.load_json(d.ROOT / 'examples/editorial_timing.json')
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, 'upstream', return_value=MagicMock()):
            output = Path(tmp) / 'unsupported.mvm'
            for path, field, location in cases:
                with self.subTest(field=location):
                    plan = copy.deepcopy(original)
                    target = plan
                    for part in path:
                        target = target[part]
                    target[field] = True
                    with self.assertRaises(ValueError) as error:
                        d.build(plan, output)
                    self.assertEqual(str(error.exception), f'Unsupported plan fields: {location}')
                    self.assertFalse(output.exists())

    def test_contrast(self):
        self.assertAlmostEqual(d.contrast(d.color('#000000'), d.color('#FFFFFF')), 21)
    def test_profiles(self):
        self.assertEqual(d.profile({'platform':'tiktok_vertical'})['margins_px'], [90,270,200,480])
        with self.assertRaises(ValueError): d.profile({'platform':'youtube_landscape'})
    @unittest.skipUnless(d.ENGINE.exists(), 'Install official bundle for integration tests')
    def test_compile_and_reject_bad_layout(self):
        engine=d.upstream()
        plan=d.load_json(d.ROOT/'examples/relationship.json')
        scenes=d.compile_plan(plan,engine)
        p=d.profile(plan)
        self.assertEqual(len(d.audit({'scenes':scenes},p,engine)),7)
        for mode in ('collision','bounds','timing','contrast'):
            bad=copy.deepcopy(scenes)
            a,b=bad[0]['layers'][0]['children'][:2]
            if mode=='collision': b['transform']=a['transform'].copy()
            if mode=='bounds': a['transform']['x']=-500
            if mode=='timing': a['spans']=[{'start':0,'end':9,'effects':[]}]
            if mode=='contrast': a['textColor']=bad[0]['background']
            with self.subTest(mode=mode), self.assertRaises(ValueError): d.audit({'scenes':bad},p,engine)
    @unittest.skipUnless(d.ENGINE.exists(), 'Install official bundle for integration tests')
    def test_build_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'result.mvm'
            plan=d.load_json(d.ROOT/'examples/relationship.json')
            result=d.build(plan,out)
            self.assertEqual(len(result['beats']),7)
            before=out.read_bytes()
            with self.assertRaises(ValueError): d.build(plan,out)
            self.assertEqual(before,out.read_bytes())

if __name__=='__main__': unittest.main()

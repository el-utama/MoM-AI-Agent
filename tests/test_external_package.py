import copy
import json
import tempfile
import unittest
from pathlib import Path
import director as d
import production_v2 as v
import produce


class PackageTests(unittest.TestCase):
    def fixture(self):
        return d.load_json(d.ROOT/'examples/external_package.json')

    def test_direct_package_roundtrip(self):
        package=self.fixture()
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            src=root/'package.json'
            src.write_text(json.dumps(package),encoding='utf-8')
            output=root/'job'
            report=produce.produce(src,output)
            self.assertEqual(report['script_integrity'],'approved script matched')
            self.assertEqual(report['beats'][1]['artwork']['moving_shapes'],1)
            self.assertEqual(set(x.name for x in output.iterdir()),
                             {'package.json','approved.json','plan.json','script.md','publishing.md','qa.json','video.mvm'})
            self.assertEqual((output/'package.json').read_bytes(),src.read_bytes())
            self.assertEqual(d.load_json(output/'approved.json')['beats'],v.plan_copy(package['plan']))
            with self.assertRaises(ValueError):
                produce.produce(src,output)

    def test_rejected_art_and_copy_leave_no_job(self):
        for kind in ('bounds','pose','copy'):
            package=self.fixture()
            beat=package['plan']['beats'][1]
            if kind=='bounds':
                beat['art']['shapes'][0]['poses'][0]['x']=.99
            elif kind=='pose':
                beat['art']['shapes'][0]['poses'][0]['at']=999
            else:
                beat['phrases'][0]['text']='Changed text'
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as td:
                root=Path(td)
                src=root/'package.json'
                src.write_text(json.dumps(package),encoding='utf-8')
                out=root/'job'
                with self.assertRaises(ValueError):
                    produce.produce(src,out)
                self.assertFalse(out.exists())

    def test_art_readback_rejects_changed_keyframes(self):
        package=self.fixture()
        plan=package['plan']
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        altered=copy.deepcopy(scenes)
        shape=altered[1]['layers'][1]['children'][1]
        shape['keyframes'][0]['value']['number']['_0']+=1000
        with self.assertRaises(ValueError):
            v.audit({'scenes':altered},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d)

    def test_required_publishing(self):
        package=self.fixture()
        package['publishing']['caption']=''
        with self.assertRaises(ValueError):
            produce.check_package(package)

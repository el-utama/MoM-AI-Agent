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
            self.assertEqual(report['matched_art_boundaries'],[[1,2],[2,3]])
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

    def test_kinetic_composition_and_synchronized_art(self):
        package=self.fixture()
        plan=package['plan']
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        scene=scenes[1]
        text,art=scene['layers']
        keys=[key for row in text['children'] for key in row.get('keyframes',[])]
        self.assertTrue({'x','scaleX','scaleY'}<={k['property'] for k in keys})
        shape=art['children'][1]
        tracks={}
        for key in shape['keyframes']:
            tracks.setdefault(key['property'],[]).append(key['time'])
        self.assertTrue({'x','scaleX','scaleY','opacity'}<=tracks.keys())
        self.assertTrue(all(clock==tracks['x'] for clock in tracks.values()))
        self.assertEqual(shape['transform']['anchorX'],0)
        self.assertEqual(shape['transform']['anchorY'],0)
        p=d.profile(plan)
        expected_height=(p['height']-p['margins_px'][1]-p['margins_px'][3])*.36
        self.assertAlmostEqual(art['size'][1],expected_height)
        for mutation in ('anchor','clock','opacity','scale','text-key'):
            bad=copy.deepcopy(scenes)
            layer=bad[1]['layers'][1]['children'][1]
            if mutation=='anchor': layer['transform']['anchorX']=.5
            elif mutation=='clock': layer['keyframes'][1]['time']+=.01
            elif mutation=='opacity': layer['opacity']=0
            elif mutation=='scale': layer['transform']['scaleX']=8
            else:
                moving=next(a for a in bad[1]['layers'][0]['children'] if a.get('keyframes'))
                moving['keyframes'][0]['value']['number']['_0']+=999
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                v.audit({'scenes':bad},scenes,manifest,v.plan_copy(plan),p,engine,d)

    def test_invalid_kinetic_constraints(self):
        for mutation in ('stack','scale_bounds','height','hidden'):
            plan=self.fixture()['plan']
            beat=plan['beats'][1]
            if mutation=='stack': beat['layout']='stack'
            elif mutation=='scale_bounds': beat['art']['shapes'][1]['poses'][1]['scale']=[2,2]
            elif mutation=='height': beat['art']['height']=.8
            else:
                for pose in beat['art']['shapes'][1]['poses']: pose['opacity']=0
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                v.compile_plan(plan,d.upstream(),d)

    def test_match_cut_rejects_pose_mismatch(self):
        plan=self.fixture()['plan']
        plan['beats'][2]['art']['shapes'][1]['poses'][0]['x']+=.02
        with self.assertRaisesRegex(ValueError,'match_next'):
            v.compile_plan(plan,d.upstream(),d)

    def test_match_cut_rejects_fade_and_missing_art(self):
        for mode in ('fade','missing','final'):
            plan=self.fixture()['plan']
            if mode=='fade': plan['beats'][1]['handoff']='fade'
            elif mode=='missing': del plan['beats'][2]['art']
            else:
                plan['beats'][-1]['art']=copy.deepcopy(plan['beats'][0]['art'])
            with self.subTest(mode=mode),self.assertRaisesRegex(ValueError,'match_next'):
                v.compile_plan(plan,d.upstream(),d)

    def test_invalid_json_leaves_no_output(self):
        for text in ('{"plan":{},"plan":{}}','{"plan":NaN}'):
            with tempfile.TemporaryDirectory() as td:
                root=Path(td)
                source=root/'package.json'
                source.write_text(text,encoding='utf-8')
                with self.assertRaises(ValueError):
                    produce.produce(source,root/'job')
                self.assertFalse((root/'job').exists())

    def test_utf8_official_cli_readback(self):
        from unittest.mock import patch
        import os
        with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{'PYTHONIOENCODING':'ascii'}):
            src=Path(td)/'pack.json'
            package=self.fixture()
            package['publishing']['caption']='Café — déjà vu.'
            src.write_text(json.dumps(package,ensure_ascii=False),encoding='utf-8')
            output=Path(td)/'job'
            produce.produce(src,output)
            self.assertIn('Café — déjà vu.',(output/'publishing.md').read_text(encoding='utf-8'))

    def test_visual_design_native_roundtrip(self):
        source=d.ROOT/'examples/visual_design_package.json'
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'design'
            report=produce.produce(source,out)
            self.assertEqual(report['script_integrity'],'approved script matched')
            self.assertEqual(report['matched_art_boundaries'],[[2,3]])
            self.assertTrue(all(b['visual_design']['background']=='gradient' for b in report['beats']))
            self.assertGreater(sum(b['visual_design']['marker_layers'] for b in report['beats']),3)
            self.assertGreater(sum(b['visual_design']['gradient_text_layers'] for b in report['beats']),1)
            self.assertTrue(all(b['visual_design']['minimum_contrast']>=4.5 for b in report['beats']))
            doc=json.loads(d.call('read',out/'video.mvm','--all'))
            first=doc['scenes'][0]['layers'][0]['children']
            a=next(x for x in first if x['text']=='a small')
            mark=next(x for x in first if x['text']=='repair')
            self.assertEqual(a['fontSize'],mark['fontSize'])
            self.assertEqual(a['fontName'],mark['fontName'])
            self.assertAlmostEqual(a['transform']['y'],mark['transform']['y']+mark['textPadY'])
            self.assertLess(a['transform']['x']+a['size'][0],mark['transform']['x'])
            self.assertEqual(mark['fill']['a'],1)
            self.assertGreater(mark['textPadX'],0)

    def test_visual_design_rejects_contrast_and_corruption(self):
        plan=d.load_json(d.ROOT/'examples/visual_design_package.json')['plan']
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        for change in ('gradient','marker','padding','glyph','copy'):
            bad=copy.deepcopy(scenes)
            scene=bad[0]
            children=scene['layers'][0]['children']
            mark=next(a for a in children if a['text']=='repair')
            if change=='gradient': scene['backgroundGradient']['end']=d.color('#FFFFFF')
            elif change=='marker': mark['fill']['a']=0
            elif change=='padding': mark['textPadX']=0
            elif change=='glyph':
                layer=next(a for a in children if a.get('textColorGradient'))
                layer['textColorGradient']['end']=d.color('#000000')
            else: mark['text']='repairs'
            with self.subTest(change=change),self.assertRaises(ValueError):
                v.audit({'scenes':bad},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d)
        plan['gradient']['end']='#FFFFFF'
        with self.assertRaisesRegex(ValueError,'contrast'):
            v.compile_plan(plan,engine,d)

    def test_inline_runs_preserve_copy(self):
        plan=d.load_json(d.ROOT/'examples/visual_design_package.json')['plan']
        plan['beats'][0]['phrases'][0]['lines'][1]['runs'][1]['text']='replacement'
        with self.assertRaisesRegex(ValueError,'integrity'):
            v.compile_plan(plan,d.upstream(),d)

    def test_motion_study_roundtrip(self):
        source=d.ROOT/'examples/motion_study_package.json'
        plan=d.load_json(source)['plan']
        original=d.load_json(d.ROOT/'examples/visual_design_package.json')['plan']
        self.assertEqual(v.plan_copy(plan),v.plan_copy(original))
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'motion'
            report=produce.produce(source,out)
            self.assertEqual(report['planned_seconds'],68)
            self.assertEqual(report['script_integrity'],'approved script matched')
            self.assertEqual(report['matched_art_boundaries'],[[2,3]])
            self.assertTrue(all(b['visual_design']['background']=='animated_gradient' for b in report['beats']))
            doc=json.loads(d.call('read',out/'video.mvm','--all'))
            first=doc['scenes'][0]
            self.assertEqual(first['layers'][0]['name'],'Atmosphere')
            self.assertEqual(first['layers'][0]['keyframes'][-1]['time'],3)
            self.assertGreater(max(a['fontSize'] for a in first['layers'][1]['children']),144)
            self.assertTrue(all(a.get('keyframes') for a in first['layers'][1]['children']))
            self.assertTrue(any(e['kind']=='drawOn' for scene in doc['scenes'] for a in v.foreground(scene)[0]['children'] for span in a['spans'] for e in span['effects']))

    def test_motion_study_rejects_corruption(self):
        plan=d.load_json(d.ROOT/'examples/motion_study_package.json')['plan']
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        for change in ('angle','hidden','drift'):
            bad=copy.deepcopy(scenes)
            if change=='angle':
                bad[0]['layers'][0]['keyframes'][1]['value']['gradient']['_0']['end']=d.color('#FFFFFF')
            elif change=='hidden':
                bad[0]['layers'][0]['isHidden']=True
            else:
                bad[0]['layers'][1]['children'][0]['keyframes'][0]['value']['number']['_0']+=1000
            with self.subTest(change=change),self.assertRaises(ValueError):
                v.audit({'scenes':bad},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d)
        plan['beats'][0]['gradient']=None
        with self.assertRaisesRegex(ValueError,'Living background'):
            v.compile_plan(plan,engine,d)

    def test_every_word_independent_roundtrip(self):
        source=d.ROOT/'examples/word_choreography_package.json'
        plan=d.load_json(source)['plan']
        previous=d.load_json(d.ROOT/'examples/motion_study_package.json')['plan']
        self.assertEqual(v.plan_copy(plan),v.plan_copy(previous))
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'word'
            report=produce.produce(source,out)
            self.assertEqual(report['planned_seconds'],68)
            self.assertEqual(report['script_integrity'],'approved script matched')
            self.assertEqual(report['matched_art_boundaries'],[[2,3]])
            doc=json.loads(d.call('read',out/'video.mvm','--all'))
            for scene,copy,beat in zip(doc['scenes'],v.plan_copy(plan),report['beats']):
                layers=v.foreground(scene)[0]['children']
                self.assertEqual([a['text'] for a in layers],copy.split())
                self.assertEqual(len({a['id'] for a in layers}),len(layers))
                self.assertEqual(len({a['name'] for a in layers}),len(layers))
                self.assertEqual(beat['independent_word_layers'],len(copy.split()))
                self.assertTrue(all(len(a['spans'])==1 for a in layers))
            first=v.foreground(doc['scenes'][0])[0]['children']
            self.assertEqual(first[4]['text'],'repair')
            self.assertTrue(first[4]['keyframes'])
            self.assertFalse(first[0].get('keyframes'))
            self.assertNotEqual(first[4]['spans'][0]['start'],first[0]['spans'][0]['start'])
            self.assertTrue(first[6]['keyframes'])

    def test_word_override_rejects_bad_indices_and_time(self):
        for change in ('duplicate','range','delay','disabled','budget'):
            plan=d.load_json(d.ROOT/'examples/word_choreography_package.json')['plan']
            ph=plan['beats'][0]['phrases'][0]
            if change=='duplicate': ph['words'].append({'at':4,'motion':'fade'})
            elif change=='range': ph['words'][0]['at']=999
            elif change=='delay': ph['words'][0]['delay']=2
            elif change=='disabled': plan['word_layers']=False
            else: ph['words'][0].update(motion='draw',delay=.6)
            with self.subTest(change=change),self.assertRaises(ValueError):
                v.compile_plan(plan,d.upstream(),d)

    def test_word_readback_rejects_changed_motion_and_copy(self):
        plan=d.load_json(d.ROOT/'examples/word_choreography_package.json')['plan']
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        for change in ('position','scale','copy','delay'):
            bad=copy.deepcopy(scenes)
            word=v.foreground(bad[0])[0]['children'][4]
            if change=='position': word['transform']['x']+=999
            elif change=='scale': word['keyframes'][1]['value']['number']['_0']=2
            elif change=='copy': word['text']='repair repair'
            else: word['spans'][0]['start']+=.1
            with self.subTest(change=change),self.assertRaises(ValueError):
                v.audit({'scenes':bad},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d)

    def test_all_words_including_unstyled_and_repeated(self):
        plan=d.load_json(d.ROOT/'examples/word_choreography_package.json')['plan']
        beat=plan['beats'][0]
        beat['copy']='Go go go.'
        beat['phrases']=[{'text':'Go go go.','word_motion':'cut'}]
        scenes,_=v.compile_plan(plan,d.upstream(),d)
        layers=v.foreground(scenes[0])[0]['children']
        self.assertEqual([a['text'] for a in layers],['Go','go','go.'])
        self.assertEqual(len({a['name'] for a in layers}),3)

    def test_editorial_word_study_native_roundtrip(self):
        import typography_study
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'study'
            report=typography_study.build(out)
            self.assertEqual(report['planned_seconds'],14)
            self.assertEqual(report['source_beats'],[1,6])
            self.assertEqual(sum(b['independent_word_layers'] for b in report['beats']),29)
            self.assertEqual(sum(b['animated_underlines'] for b in report['beats']),2)
            self.assertTrue(all(b['ordered_word_reveal'] for b in report['beats']))
            self.assertEqual(report['visual_acceptance'],'pending')
            doc=json.loads(d.call('read',out/'video.mvm','--all'))
            self.assertEqual(len(doc['scenes']),2)
            first=v.foreground(doc['scenes'][0])[0]['children']
            self.assertEqual([a['text'] for a in first],"Why does a small repair feel impossible?".split())
            self.assertGreaterEqual(first[5]['spans'][0]['start'],first[4]['spans'][0]['start']+.42-1e-6)
            with self.assertRaises(ValueError):
                typography_study.build(out)

    def test_editorial_full_package_and_read_order(self):
        plan=d.load_json(d.ROOT/'examples/editorial_word_package.json')['plan']
        old=d.load_json(d.ROOT/'examples/word_choreography_package.json')['plan']
        self.assertEqual(v.plan_copy(plan),v.plan_copy(old))
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'full.mvm'
            report=d.build(plan,path,{'beats':v.plan_copy(plan)})
            self.assertEqual(report['planned_seconds'],68)
            self.assertTrue(all(b['ordered_word_reveal'] for b in report['beats']))
            self.assertEqual(sum(b['independent_word_layers'] for b in report['beats']),142)
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        for change in ('early_word','underline','hidden'):
            bad=copy.deepcopy(scenes)
            fg=v.foreground(bad[0])
            if change=='early_word':
                fg[0]['children'][5]['spans'][0]['start']=0
            elif change=='underline':
                fg[-1]['children'][0]['transform']['y']-=500
            else:
                fg[-1]['children'][0]['isHidden']=True
            with self.subTest(change=change),self.assertRaises(ValueError):
                v.audit({'scenes':bad},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d,editorial=True)

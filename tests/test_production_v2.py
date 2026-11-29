import copy
import tempfile
import unittest
from pathlib import Path
import director as d
import production_v2 as v


class TimingAndCopyTests(unittest.TestCase):
    def test_schedule_progressive_and_fade_allowance(self):
        phrases=[{'text':'one two three four five six'}]*3
        duration, windows=v.schedule(phrases, 9, 'fade')
        self.assertEqual(duration,9)
        self.assertEqual(windows[0][0],0)
        self.assertGreater(windows[-1][0],5)
        self.assertEqual(windows[-1][1],9)
        for start,end,fade in windows:
            self.assertGreaterEqual(end-start-fade+1e-8,2)
        with self.assertRaisesRegex(ValueError,'reading time'):
            v.schedule(phrases,6,'fade')

    def test_auto_and_bounds(self):
        self.assertEqual(v.schedule([{'text':'A short hook'}])[0],3)
        for seconds in (True,2,16,float('nan')):
            with self.assertRaises(ValueError):
                v.schedule([{'text':'one'}],seconds)

    def test_phrase_partition_preserves_copy(self):
        text='A quick question? Then another, and another. The afternoon disappears.'
        self.assertEqual(' '.join(v.split_phrases(text)),text)
        with self.assertRaisesRegex(ValueError,'integrity'):
            v.phrases_for({'copy':text,'phrases':[{'text':'A quick question?'}]},d)

    def test_approved_copy(self):
        expected=['First beat.']*7
        self.assertEqual(v.approved_beats({'beats':[{'copy':x} for x in expected]}),expected)
        v.check_copy(['First   beat.']*7,expected)
        for actual in (expected[:-1],['First beat!']*7,['beat.']*7):
            with self.assertRaisesRegex(ValueError,'integrity'):
                v.check_copy(actual,expected)


def example():
    return d.load_json(d.ROOT/'examples/production_v2.json')


@unittest.skipUnless(d.ENGINE.exists(),'Install pinned official bundle')
class V2IntegrationTests(unittest.TestCase):
    def test_compile_progressive_and_layout(self):
        plan=example()
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        expected=v.plan_copy(plan)
        report=v.audit({'scenes':scenes},scenes,manifest,expected,d.profile(plan),engine,d)
        self.assertEqual(len(report),7)
        self.assertGreater(report[1]['last_reveal'],4)
        self.assertGreater(report[2]['last_reveal'],4)
        self.assertTrue(all(p['words_per_second']<=3 for b in report for p in b['phrases']))
        # Focus phrases occupy successive visibility windows, stack phrases persist.
        layers=scenes[1]['layers'][0]['children']
        self.assertLess(layers[0]['spans'][0]['end'],scenes[1]['duration'])
        self.assertTrue(all(a['spans'][0]['end']==scenes[2]['duration'] for a in scenes[2]['layers'][0]['children']))
        self.assertGreater(len(layers),len(manifest[1]))  # automatic wrapping
        for scene in scenes:
            for a in scene['layers'][0]['children']:
                self.assertGreaterEqual(a['fontSize'],42)

    def test_readback_detects_text_and_timing_corruption(self):
        plan=example()
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        for kind in ('text','timing','bounds'):
            actual=copy.deepcopy(scenes)
            a=actual[1]['layers'][0]['children'][0]
            if kind=='text':
                a['text']='Missing copy'
            elif kind=='timing':
                a['spans'][0]['end']-=.2
            else:
                a['transform']['x']=-1000
            with self.subTest(kind=kind),self.assertRaises(ValueError):
                v.audit({'scenes':actual},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d)

    def test_native_mvm_build_and_approved_script_gate(self):
        plan=example()
        approved={'beats':v.plan_copy(plan)}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'video.mvm'
            with self.assertRaisesRegex(ValueError,'requires --script'):
                d.build(plan,path)
            self.assertFalse(path.exists())
            wrong=copy.deepcopy(approved)
            wrong['beats'][1]='Different words.'
            with self.assertRaisesRegex(ValueError,'integrity'):
                d.build(plan,path,wrong)
            self.assertFalse(path.exists())
            report=d.build(plan,path,approved)
            self.assertEqual(report['plan_version'],2)
            self.assertEqual(report['script_integrity'],'approved script matched')
            self.assertEqual(report['official_lint'],'valid (no warnings)')
            self.assertTrue(65<=report['planned_seconds']<=75)
            original=path.read_bytes()
            with self.assertRaises(ValueError):
                d.build(plan,path,approved)
            self.assertEqual(path.read_bytes(),original)

    def test_bad_layout_and_unsupported_avatar(self):
        plan=example()
        engine=d.upstream()
        plan['beats'][0]['copy']='X'*100
        plan['beats'][0].pop('phrases',None)
        with self.assertRaisesRegex(ValueError,'does not fit'):
            v.compile_plan(plan,engine,d)
        plan=example()
        plan['avatar']={}
        with self.assertRaisesRegex(ValueError,'Unsupported plan fields'):
            v.compile_plan(plan,engine,d)

    def test_expressive_typography_and_native_motion(self):
        plan=example()
        plan['beats'][0]['phrases'][0]['lines']=[
            {'text':'Why does a small','role':'body'},
            {'text':'repair','role':'hero','color':'accent'},
            {'text':'feel impossible?','role':'display'}]
        plan['beats'][1]['motion']='rise'
        plan['beats'][2]['motion']='word'
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        rows=scenes[0]['layers'][0]['children']
        hero=next(a for a in rows if a['text']=='repair')
        self.assertGreater(hero['fontSize'],rows[0]['fontSize'])
        rise=[a for a in scenes[1]['layers'][0]['children'] if a.get('keyframes')]
        self.assertTrue(rise)
        self.assertTrue(all(a['keyframes'][0]['value']['number']['_0']-
                            a['keyframes'][1]['value']['number']['_0']==24 for a in rise))
        word=[a for a in scenes[2]['layers'][0]['children']
              if a['spans'][0]['effects']]
        self.assertTrue(word)
        self.assertTrue(all(a['spans'][0]['effects'][0]['granularity']=='word' for a in word))
        with tempfile.TemporaryDirectory() as tmp:
            report=d.build(plan,Path(tmp)/'expressive.mvm',{'beats':v.plan_copy(plan)})
            self.assertEqual(report['script_integrity'],'approved script matched')
            self.assertGreater(report['beats'][1]['animated_text_layers'],0)
            self.assertGreater(report['beats'][2]['animated_text_layers'],0)
        bad=copy.deepcopy(scenes)
        row=next(a for a in bad[1]['layers'][0]['children'] if a.get('keyframes'))
        row['keyframes'][0]['value']['number']['_0']+=1000
        with self.assertRaisesRegex(ValueError,'rise keyframe'):
            v.audit({'scenes':bad},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d)
        plan['beats'][0]['phrases'][0]['lines'][1]['text']='replace'
        with self.assertRaisesRegex(ValueError,'integrity'):
            v.compile_plan(plan,engine,d)

    def test_motion_budget_and_safe_layout(self):
        self.assertGreater(v.schedule([{'text':'one two three'}]*2,9,'word')[1][1][2],0)
        self.assertGreater(v.break_penalty(['This','is','the','point.'],3),0)
        plan=example()
        plan['beats'][2]['motion']='rise'
        with self.assertRaisesRegex(ValueError,'Rise requires focus'):
            v.compile_plan(plan,d.upstream(),d)

    def test_independent_focus_fit_and_ordered_word_reveal(self):
        plan=example()
        plan['beats'][1]['motion']='cut'
        plan['beats'][1]['phrases'][1]['motion']='word'
        plan['beats'][1]['phrases'][2]['motion']='rise'
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        rows=scenes[1]['layers'][0]['children']
        ph=manifest[1][1]
        group=rows[ph['first']:ph['first']+ph['count']]
        self.assertGreater(len(group),1)
        starts=[a['spans'][0]['start'] for a in group]
        self.assertEqual(starts,sorted(set(starts)))
        for a in group:
            self.assertAlmostEqual(a['spans'][0]['start']+a['spans'][0]['effects'][0]['duration'],ph['start']+.65)
        self.assertTrue(any(a.get('keyframes') for a in rows))
        fonts=d.load_json(d.ROOT/'knowledge/design/typography.json')[plan['style']]
        palette={k:d.color(x) for k,x in plan['palette'].items()}
        phrases=[{'text':'Fix.','role':'hero','color':'accent'},
                 {'text':'Maintenance','role':'display','color':'text'}]
        width=v.layer_for('Maintenance',fonts['display'],v.FLOORS['display'],palette['text'],engine)['size'][0]+1
        groups,_,_=v.fit(phrases,fonts,palette,width,400,'focus',engine)
        self.assertEqual(groups[0][0]['fontSize'],v.STARTS['hero'])
        self.assertLess(groups[1][0]['fontSize'],v.STARTS['display'])
        with tempfile.TemporaryDirectory() as tmp:
            result=d.build(plan,Path(tmp)/'ordered.mvm',{'beats':v.plan_copy(plan)})
            self.assertEqual(result['script_integrity'],'approved script matched')

    def test_reject_hidden_or_changed_scene(self):
        plan=example()
        engine=d.upstream()
        scenes,manifest=v.compile_plan(plan,engine,d)
        for kind in ('hidden','opacity','alpha','caps','group_span','group_hidden','group_motion','background','pause','fps','position','transition'):
            actual=copy.deepcopy(scenes)
            scene=actual[1]
            group=scene['layers'][0]
            a=group['children'][0]
            if kind=='hidden': a['isHidden']=True
            elif kind=='opacity': a['opacity']=0
            elif kind=='alpha': a['textColor']['a']=0
            elif kind=='caps': a['textAllCaps']=True
            elif kind=='group_span': group['spans']=[{'start':1,'end':2,'effects':[]}]
            elif kind=='group_hidden': group['isHidden']=True
            elif kind=='group_motion': group['keyframes']=[{'property':'opacity','time':0,'value':{'number':{'_0':0}}}]
            elif kind=='background': scene['background']=d.color('#000000')
            elif kind=='pause': scene['startPause']=5
            elif kind=='fps': scene['fps']=30
            elif kind=='position': a['transform']['x']+=1
            elif kind=='transition': scene['transition']={'kind':'fade','duration':.25,'overlap':False}
            with self.subTest(kind=kind),self.assertRaises(ValueError):
                v.audit({'scenes':actual},scenes,manifest,v.plan_copy(plan),d.profile(plan),engine,d)

    def test_approved_gate_before_engine(self):
        from unittest.mock import patch
        plan=example()
        with tempfile.TemporaryDirectory() as tmp,patch.object(d,'upstream') as engine:
            path=Path(tmp)/'rejected.mvm'
            with self.assertRaisesRegex(ValueError,'requires --script'):
                d.build(plan,path)
            with self.assertRaisesRegex(ValueError,'integrity'):
                d.build(plan,path,{'beats':['Incorrect text.']*7})
            engine.assert_not_called()
            self.assertFalse(path.exists())

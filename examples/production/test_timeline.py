"""Regression checks for timing validation and deterministic scene sampling."""
import copy
import json
from pathlib import Path
import unittest

from vertical_render import prepare
from vertical_scenes import draw

ROOT=Path(__file__).resolve().parent


class TimelineTests(unittest.TestCase):
    def project(self,name='educational-cartoon'):
        return json.loads((ROOT/name/'project.json').read_text())

    def test_shot_gap_is_rejected(self):
        p=self.project();p['shots'][1]['t0']+=.1
        with self.assertRaisesRegex(ValueError,'gap'):prepare(p)

    def test_overlong_take_window_is_rejected(self):
        p=self.project();p['lines'][-1]['end']=25
        with self.assertRaisesRegex(ValueError,'beyond'):prepare(p)

    def test_caption_groups_have_at_most_three_words(self):
        p,c,w=prepare(self.project())
        self.assertTrue(all(len(x['text'].split())<=3 for x in c))
        self.assertTrue(all(a['end']<=b['start'] for a,b in zip(c,c[1:])))

    def test_non_increasing_beats_are_rejected(self):
        p=self.project();p['beats'][1]['t']=0
        with self.assertRaisesRegex(ValueError,'increase'):prepare(p)

    def test_legacy_pairs_still_load(self):
        p=self.project('vertical-essay');p['beats']=[[b['narration'],b['headline']] for b in p['beats']]
        p,c,w=prepare(p);self.assertEqual([b['t'] for b in p['beats']],[0,5,10,15])

    def test_seek_is_order_independent(self):
        p,c,w=prepare(self.project())
        before=draw(p,4.6,draft=True).tobytes()
        draw(p,17.8,draft=True)
        self.assertEqual(before,draw(p,4.6,draft=True).tobytes())

    def test_clock_loop_matches_first_frame(self):
        p,c,w=prepare(self.project('what-if'))
        cap=c[0]['text']
        self.assertEqual(draw(p,0,cap,draft=True).tobytes(),draw(p,p['duration']-1/30,draft=True).tobytes())

    def test_aligned_words_are_retained(self):
        p=self.project();line=p['lines'][0];line['end']=2
        line['words']=[dict(text=w,start=.2+i*.3,end=.5+i*.3) for i,w in enumerate(line['text'].split())]
        loaded,c,w=prepare(p)
        self.assertEqual(loaded['lines'][0]['timing'],'supplied word alignment')


if __name__=='__main__':unittest.main()

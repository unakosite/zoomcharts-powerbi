import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str((Path(__file__).resolve().parents[2] / 'scripts')))
from bookmark_state import visual_state


class ResetStateTests(unittest.TestCase):
    def test_ranking_and_hierarchy_survive_without_erasing_structural_filters(self):
        country={'Column':{'Expression':{'SourceRef':{'Entity':'Centers'}},'Property':'Country'}}
        count={'Measure':{'Expression':{'SourceRef':{'Entity':'Requests'}},'Property':'Count'}}
        v={'visual':{'objects':{'toolbar':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}}}}]},
            'query':{'queryState':{'Category':{'projections':[{'field':country}]},'Values1':{'projections':[{'field':count}]}},
                     'sortDefinition':{'sort':[{'field':count,'direction':'Descending'}]}}}}
        filters={'byExpr':[{'name':'structural-filter','expression':{'Literal':{'Value':'true'}}}]}
        original=copy.deepcopy((v,filters));result=visual_state(v,filters)
        self.assertEqual(result['singleVisual']['orderBy'],[{'Expression':count,'Direction':2}])
        self.assertEqual(result['singleVisual']['activeProjections']['Category'],[country])
        self.assertEqual(result['singleVisual']['objects']['merge'],v['visual']['objects'])
        self.assertEqual(result['filters'],filters)
        result['filters']['byExpr'].clear()
        self.assertEqual((v,filters),original)
        self.assertNotIn('filters',visual_state(v))

    def test_incomplete_sort_or_projection_is_not_a_silent_baseline(self):
        with self.assertRaises(ValueError):visual_state({'query':{'sortDefinition':{'sort':[{'direction':'Descending'}]}}})
        with self.assertRaises(ValueError):visual_state({'query':{'queryState':{'Category':{'projections':[{}]}}}})


if __name__=='__main__':unittest.main()

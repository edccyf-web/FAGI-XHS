import json
import sys
import unittest
from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from budget import calculate

EXAMPLE = json.loads((ROOT / 'references/media.md').read_text(encoding='utf8').split('```json')[1].split('```')[0])


class BudgetTest(unittest.TestCase):
    def test_example(self):
        result = calculate(EXAMPLE)
        self.assertEqual([result[k] for k in ('基准单笔贡献','压力单笔贡献','每增量单广告上限','可承接增量单','合计上限','聚光周期上限','千帆周期上限')], [70,50,35,14,490,196,294])

    def test_stop(self):
        for key, value in [('stock_orders',18), ('service_orders',10), ('stress_refund_rate',1), ('kept_cost',210), ('cash_cap',0), ('incremental_orders',0), ('loss_cap',0), ('budget',100)]:
            self.assertEqual(calculate(dict(EXAMPLE, **{key:value}))['合计上限'], 0)

    def test_shared_caps(self):
        for share in [0,0.333,1]:
            for field in ['cash_cap','loss_cap','budget']:
                r = calculate(dict(EXAMPLE, juguang_share=share, **{field:123.47}))
                self.assertEqual(r['合计上限'], Decimal('23.47' if field == 'budget' else '123.47'))
                self.assertEqual(r['聚光周期上限']+r['千帆周期上限'], r['合计上限'])
                for channel in ['聚光','千帆']:
                    self.assertLessEqual(5*r[channel+'均分日限'], r[channel+'周期上限'])

    def test_invalid(self):
        for key,value in [('days',0),('stock_orders',2.5),('price',-1),('reserve',1001),('refund_rate',0.5),('juguang_share',1.2),('cash_cap',float('nan')),('budget',True)]:
            with self.assertRaises(ValueError):
                calculate(dict(EXAMPLE, **{key:value}))
        with self.assertRaises(ValueError):
            calculate({})

import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

main_dir = Path(__file__).resolve().parents[1]
expert = main_dir / 'fagi-xhs-visual-designer'
if not expert.is_dir():
    expert = main_dir.parent / 'fagi-xhs-visual-designer'
sys.path.insert(0, str(expert / 'scripts'))
import specs


class SpecTests(unittest.TestCase):
    def test_bounds(self):
        rule = dict(min_width=750, max_width=1242, max_height=1546, max_mb=2, formats=['JPEG'])
        for width in (750, 1242):
            self.assertFalse(specs.misses(rule, width, 1546, 2000000, 'JPEG', 1))
        self.assertEqual(specs.misses(rule, 900, 3600, 1000, 'JPEG', 1), ['max_height'])
        self.assertEqual(specs.misses(dict(min_ratio=[3, 4]), 720, 961, 1, 'JPEG', 1), ['min_ratio'])

    def test_sync(self):
        with patch.object(specs, 'fetch', side_effect=AssertionError):
            local = specs.load(True)
        new = copy.deepcopy(local[1])
        new['revision'] += 1
        new['entries']['detail_spu']['required'] = dict(max_height=1100)
        with patch.object(specs, 'fetch', return_value=new):
            source, current = specs.load()
            self.assertEqual(source, 'GitHub')
            self.assertEqual(specs.misses(current['entries']['detail_spu']['required'],
                                          900, 1200, 100, 'JPEG', 1), ['max_height'])
        for invalid in (None, {'revision': 0}, {'entries': {}}, {'revision': local[1]['revision']}):
            with patch.object(specs, 'fetch', return_value=dict(new, **invalid) if invalid else None):
                self.assertEqual(specs.load(), local)
        with patch.object(specs, 'fetch', side_effect=TimeoutError):
            self.assertEqual(specs.load(), local)

import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

expert = Path(__file__).resolve().parents[1] / 'fagi-xhs-visual-designer'
sys.path.insert(0, str(expert / 'scripts'))
import library


class VisualLibraryTests(unittest.TestCase):
    def setUp(self):
        with patch.object(library, 'fetch', side_effect=AssertionError):
            self.local = library.library(True)
        self.data = copy.deepcopy(self.local[1])
        methods = self.data[1]
        methods.append(dict(methods[-1], id=f'M{len(methods)+1:03d}'))

    def test_append(self):
        with patch.object(library, 'fetch', side_effect=self.data):
            self.assertEqual(library.library(False), ('GitHub', self.data))

    def test_fallback(self):
        with patch.object(library, 'fetch', side_effect=TimeoutError):
            self.assertEqual(library.library(False), self.local)
        for change in [dict(direction='unknown'), dict(method='https://example.com'),
                       dict(source='来源'), dict(id='M000')]:
            data = copy.deepcopy(self.data)
            data[1][-1].update(change)
            with patch.object(library, 'fetch', side_effect=data):
                self.assertEqual(library.library(False), self.local)

    def test_default_entry(self):
        for folder in [expert.parent, expert]:
            self.assertIn('帮我做张封面', (folder / 'SKILL.md').read_text(encoding='utf8'))
        self.assertTrue((expert / 'layout-atlas.png').read_bytes().startswith(b'\x89PNG'))

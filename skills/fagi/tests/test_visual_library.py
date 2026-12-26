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
        for folder in [main_dir, expert]:
            self.assertIn('帮我做张封面', (folder / 'SKILL.md').read_text(encoding='utf8'))
        self.assertTrue((expert / 'layout-atlas.png').read_bytes().startswith(b'\x89PNG'))

class DualLibraryTests(unittest.TestCase):
    def test_local_and_append(self):
        with patch.object(library, 'fetch', side_effect=AssertionError):
            source, cards = library.palettes(True)
        self.assertEqual(source, '随包')
        self.assertTrue(cards)
        extra = dict(cards[-1], id=f'C{len(cards)+1:03d}', mood='低饱和')
        with patch.object(library, 'fetch', return_value=cards+[extra]):
            self.assertEqual(library.palettes(False), ('GitHub', cards+[extra]))
        for change in [dict(base='red'), dict(pattern='https://example.com'),
                       dict(pin_id='123'), dict(id='C001')]:
            with patch.object(library, 'fetch', return_value=cards+[dict(extra, **change)]):
                self.assertEqual(library.palettes(False), (source, cards))
        with patch.object(library, 'fetch', side_effect=TimeoutError):
            self.assertEqual(library.palettes(False), (source, cards))

    def test_dual_default(self):
        import json
        import subprocess
        for folder in (main_dir, expert):
            self.assertIn('色彩纹样库', (folder/'SKILL.md').read_text(encoding='utf8'))
        result = json.loads(subprocess.check_output([
            sys.executable, '-B', str(expert/'scripts/library.py'), '--offline', 'M091']))
        self.assertEqual([x['id'] for x in result['methods']], ['M091'])
        self.assertGreaterEqual(len(result['palettes']), 2)

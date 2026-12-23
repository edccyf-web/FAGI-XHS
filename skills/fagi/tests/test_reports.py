"""离线核对共享资料、标题定位、页码查询和子技能接入。"""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'references/reports'


def query(*args):
    return json.loads(subprocess.check_output([sys.executable, ROOT/'scripts/reports.py', *args]))


class ReportsTest(unittest.TestCase):
    def test_catalog(self):
        docs = query('--list')
        self.assertEqual(len(docs), 146)
        self.assertEqual(len({d['sha256'] for d in docs}), 146)
        self.assertEqual(sum(d['pages'] for d in docs), 6575)
        index = json.loads(gzip.decompress((BASE/'keywords.json.gz').read_bytes()))
        for d in docs:
            self.assertEqual(len(index.get(d['id'], [])), d['pages'])

    def test_seed_reports(self):
        for key, term, page in [('R136','反漏斗',12), ('R141','选题',19), ('R146','形象款',11)]:
            result = query('--review', '--report', key, term)['research']['candidates']
            self.assertEqual(result[0]['page'], page)
            self.assertIn('待核', result[0]['record']['status'])
        audit=json.loads(gzip.decompress((BASE/'page-audit.json.gz').read_bytes()))
        self.assertEqual(sum('review' in r for k,v in audit.items() if k >= 'R134' for r in v), 540)
        rows = query('--list')[-13:]
        self.assertEqual(sum(d['ocr'] for d in rows), 117)
        self.assertEqual(sum(d['pages'] for d in rows), 540)

    def test_connections(self):
        agents = json.loads((ROOT/'package.json').read_text())['fagi']['agents']
        for name in ['fagi', *agents]:
            path = ROOT if name=='fagi' else ROOT/name
            self.assertIn('--skill '+name, (path/'SKILL.md').read_text(encoding='utf8'))

    def test_cards(self):
        for meta in query('--list'):
            text = (BASE/meta['card']).read_text(encoding='utf8')
            self.assertIn('# ' + meta['id'], text)
            self.assertIn('## FAGI 应用', text)
            self.assertIn('## 材料中的案例或观察', text)
            self.assertTrue(all(1 <= n <= meta['pages'] for n in meta['evidence_pages']))
        self.assertIn('泰山',query('--report','R084')['markdown'])
        self.assertIn('R030',query('--report','R030')['markdown'])

    def test_portable(self):
        result = query('--notes','泰山','夜爬','--all')['knowledge']
        self.assertEqual(result[0]['id'],'R084')
        self.assertIn('第 36 页',result[0]['markdown'])
        self.assertIn('案例',query('火锅','--limit','1')['knowledge'][0]['markdown'])
        self.assertFalse(query('--notes','zzzxxxyyunknown')['knowledge'])

    def test_page(self):
        hit = query('--report','R101','--page','6')
        self.assertEqual(hit['report']['id'],'R101')
        if (BASE/'private/pages.json.gz').exists():
            self.assertIn('母婴',hit['text'])
        self.assertIsNone(query('--report','R101','--page','6','--index-only')['text'])

    def test_search(self):
        data = query('火锅','--index-only','--skill','fagi-xhs-dual-account-strategist')
        self.assertTrue(any(r['id']=='R046' for r in data['results']))
        self.assertFalse(any('excerpt' in r for r in data['results']))
        self.assertFalse(query('zzzz无此项xxxyyy','--exact')['results'])
        self.assertTrue(query('穿戴甲','--exact')['R030_2025年1月历史指数'])


    def test_ledger(self):
        audit=json.loads(gzip.decompress((BASE/'page-audit.json.gz').read_bytes()))
        self.assertEqual(len(audit),145)
        for d in query('--list'):
            k=d['id']
            self.assertIn('逐页增补', (BASE/d['card']).read_text())
            if k=='R030':
                continue
            rows=audit[k]
            self.assertEqual(len(rows),d['pages'])
            md=(BASE/'pages'/f'{k}.md').read_text()
            for num,row in enumerate(rows,1):
                self.assertIn(f'id="p{num}"',md)
                if row['shared']:
                    other,page=row['shared'].split('.')
                    self.assertTrue(1<=int(page)<=len(audit[other]))
        self.assertEqual(audit['R046'][33]['shared'],'R035.28')

    def test_research(self):
        import os,tempfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ,{'FAGI_REPORT_ORIGINALS':temp}):
            result=query('--research','泰山','夜爬','--all')['research']
            top=result['candidates'][0]
            self.assertEqual((top['id'],top['page']),('R084',36))
            self.assertIn('原页待核',top['original']['state'])
            self.assertIn('第 36 页',top['citation'])
            (Path(temp)/'R084.pdf').write_bytes(b'bad')
            self.assertIn('校验失败',query('--report','R084','--page','36')['verification']['state'])
        for path in [ROOT/'SKILL.md',*ROOT.glob('*/SKILL.md')]:
            data=path.read_text()
            self.assertIn(result['steps'],data)
            self.assertIn('--research --skill '+path.parent.name,data)
            self.assertIn('必须分析差异',data)

    def test_second_read(self):
        audit=json.loads(gzip.decompress((BASE/'page-audit.json.gz').read_bytes()))
        rows=[r for k,v in audit.items() if k <= 'R133' for r in v if 'review' in r]
        self.assertEqual(len(rows),2290)
        self.assertTrue(all('OCR 待核' in r['v8_status'] for r in rows))
        for key,page in [('R027',19),('R123',15),('R126',33)]:
            self.assertEqual(audit[key][page-1]['review']['level'],'原表冲突，禁用结论')
        self.assertIn('1,714',audit['R053'][28]['detail'])
        self.assertIn('母婴',audit['R041'][14]['detail'])
        self.assertEqual(audit['R133'][27]['shared'],'R129.17')
        self.assertNotIn('萌宠页列',query('--report','R041')['markdown'])
        for k,page,term in [('R041',15,'107%'),('R041',24,'78%'),('R062',15,'千次换算'),('R126',33,'爆文率'),('R130',23,'0.96')]:
            result=query('--report',k,'--review',term)['research']['candidates']
            self.assertEqual(result[0]['page'],page,(k,term))
            if k=='R126':
                self.assertIn('不得',result[0]['restriction'])
        got=query('--review','--report','R114','社群')['research']
        self.assertIn('缺少独立',got['comparison'])
        self.assertTrue(got['candidates'])

if __name__=='__main__':
    unittest.main()

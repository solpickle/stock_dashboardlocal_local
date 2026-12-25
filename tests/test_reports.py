import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from report import IST, save_pair, render


class Reports(unittest.TestCase):
    def test_versioning(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            first = save_pair(p,'scan','original',{'n':1})
            second = save_pair(p,'scan','second',{'n':2})
            self.assertEqual(first[0].read_text(),'original')
            self.assertEqual(json.loads(first[1].read_text()),{'n':1})
            self.assertEqual([x.name for x in second],['scan_v2.html','scan_v2.json'])

    def test_research(self):
        d = dict(title='Test',day='2025-01-01',coverage='fixture',warnings='missing',
                 sources='test',parameters='test',methodology='test',
                 sections=[dict(heading='A',analysis='<unsafe>',columns=['x'],rows=[[None]])])
        html = render(d,datetime(2025,1,2,tzinfo=IST))
        self.assertIn('2025-01-02 IST',html)
        self.assertIn('&lt;unsafe&gt;',html)
        self.assertIn('<td>—</td>',html)
        self.assertNotIn('stylesheet',html)

    def test_acceptance_pair(self):
        file = ROOT/'reports/2026-12-26/sector_rs_scan.html'
        html = file.read_text(encoding='utf8')
        d = json.loads(file.with_suffix('.json').read_text(encoding='utf8'))
        embedded = html.split('id="dataset">')[1].split('</script>')[0]
        self.assertEqual(json.loads(embedded),d)
        self.assertEqual(len({s['id'] for s in d['stocks']}),162)
        self.assertEqual(d['report']['matches'],44)
        self.assertEqual(len(d['groups']),5)
        self.assertNotIn('<script src=',html)
        self.assertNotIn('<link rel="stylesheet"',html)

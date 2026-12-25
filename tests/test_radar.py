import unittest
import tempfile
import sys
import json
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from calculate_rs import momentum, relative, ranks, line
from calculate_stage import stage
from normalize_data import number
from validate_data import validate
from build_dashboard import build, read, publish
from normalize_data import screen_rows


class Indicators(unittest.TestCase):
    def test_quarters(self):
        p = [100]*253
        p[63],p[126],p[189],p[252] = 110,132,132,198
        self.assertAlmostEqual(momentum(p),26)

    def test_benchmark(self):
        self.assertAlmostEqual(relative(20,10),9.091)
        self.assertEqual(line({'a':1,'b':3},{'a':2,'b':4},1),[['a',100],['b',150]])

    def test_ranking(self):
        scores = dict(a=1,b=2,c=2,d=3)
        self.assertFalse(ranks(scores))
        self.assertEqual(ranks(scores,4),dict(a=1,b=50,c=50,d=99))

    def test_missing(self):
        self.assertIsNone(number('—'))
        self.assertIsNone(relative(None,0))
        self.assertEqual(number('0'),0)
        self.assertFalse(line({},dict(a=1,b=2),1))

    def test_short(self):
        self.assertIsNone(momentum([1]*252))
        self.assertIsNone(stage([],{}))

    def test_stage(self):
        bars=[dict(close=i,high=i+1,low=i-1) for i in range(1,40)]
        self.assertEqual(stage(bars,dict(stageSlope=2,band=5)),2)
        self.assertIsNone(stage([bars[-1]]*35,dict(stageSlope=2,band=5)))

    def test_validation(self):
        with self.assertRaises(ValueError):
            validate(dict(day='2026-12-24', stocks=[]))

    def test_duplicate(self):
        row = dict(id='1',symbol='TEST')
        with self.assertRaisesRegex(ValueError,'duplicate'):
            validate(dict(day='2026-12-24', stocks=[row,row]))

    def test_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp)/'batch'
            Path(str(prefix)+'-screen0.txt').write_text('**2 stocks match**\n| key | name | industry |\n| 1 | test | Bearings |')
            with self.assertRaisesRegex(ValueError,'Incomplete'):
                list(screen_rows(prefix,{'Bearings'}))

    def test_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b = Path(tmp)/'html',Path(tmp)/'latest'
            a.write_text('previous')
            b.write_text('previous')
            replace = Path.replace
            def fail_second(path,destination):
                if destination == b:
                    raise PermissionError('locked')
                return replace(path,destination)
            with patch.object(Path,'replace',fail_second), self.assertRaises(PermissionError):
                publish({a:'new',b:'new'})
            self.assertEqual([a.read_text(),b.read_text()],['previous','previous'])

    def test_build_and_dedup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for f in ('config/settings.json','config/sectors.json','templates/scan.html'):
                (root/f).parent.mkdir(exist_ok=True)
                (root/f).write_bytes((ROOT/f).read_bytes())
            sample=dict(day='2025-01-01',stocks=[dict(id='1',symbol='TEST',name='</script>',rs=80,
                        close=None,gap=None,cap=None)],groups=[],issues=[])
            with patch('build_dashboard.normalize',return_value=sample):
                build('fixture',root)
                build('fixture',root)
            self.assertEqual(len(list((root/'data/history').glob('*.json'))),1)
            self.assertIn(r'\u003c/script>',(root/'dashboard/index.html').read_text('utf8'))
            with patch('build_dashboard.normalize',return_value=dict(sample,stocks=[])):
                with self.assertRaises(ValueError):
                    build('fixture',root)
            self.assertEqual(read(root/'data/processed/latest.json')['stocks'][0]['rs'],80)

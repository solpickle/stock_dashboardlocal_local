import sys
import unittest
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from company_snapshot import prepare, ema, growth, save_pair, render


class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = prepare(ROOT/'data/raw/20261226T0148IST_LAURUSLABS','2026-12-26',3,'weekly',8)

    def test_sessions(self):
        bars = self.d['daily']
        self.assertEqual(len(bars),1071)
        self.assertEqual(bars[-1]['close'],self.d['metrics']['close'])
        self.assertEqual(bars[-1]['close'],2916)
        self.assertTrue(all(a['time']<b['time'] for a,b in zip(bars,bars[1:])))
        self.assertTrue(all(b['volume']>0 and b['benchmark'] for b in bars))
        self.assertEqual(sum(b['volume'] for b in bars),sum(b['volume'] for b in self.d['weekly']))

    def test_indicators(self):
        self.assertEqual(ema([1,2,3,4],3),[None,None,2,3])
        for group in ('daily','weekly'):
            bars=self.d[group]
            self.assertEqual(bars[-1]['vma'],mean(b['volume'] for b in bars[-20:]))
            for n in (9,21):
                last=bars[-2]['ema'+str(n)]
                self.assertAlmostEqual(bars[-1]['ema'+str(n)],(last*(n-1)+2*bars[-1]['close'])/(n+1))
            self.assertAlmostEqual(bars[-1]['sma30'],self.d['metrics']['ma30'],places=2)
        self.assertAlmostEqual(self.d['relative']['3M'],38.947,places=3)

    def test_base(self):
        for x in (None,0,-1,.1):
            self.assertIsNone(growth(3,x,.1))
        self.assertEqual(growth(100,80,1),25)

    def test_periods(self):
        q=self.d['quarters']
        self.assertEqual(list(q)[-8:],[f'Q{i%4+1} FY{i//4}' for i in range(102,110)])
        self.assertEqual([q['Q2 FY27'][k] for k in ('Revenue','Operating Profit','PAT','EPS (₹)','OPM %')],[2206,750,437,8.17,34])
        self.assertEqual(q['Q2 FY27']['YoY']['Revenue'],round((2206/1653-1)*100,2))
        self.assertEqual(q['Q2 FY27']['QoQ']['PAT'],round((437/362-1)*100,2))
        self.assertEqual(list(self.d['annual']),['FY22','FY23','FY24','FY25','FY26'])
        self.assertEqual(self.d['annual']['FY26']['ROCE'],17.3)
        self.assertFalse(self.d['warnings'])

    def test_offline_and_versions(self):
        html=render(self.d)
        self.assertNotIn('<script src=',html)
        self.assertNotIn('@@LIB@@',html)
        with TemporaryDirectory() as path:
            for suffix in ('','_v2'):
                files=save_pair(Path(path),'company_snapshot_TEST',html,{},data_suffix=True)
                self.assertEqual(files[1].name,'company_snapshot_TEST'+suffix+'_data.json')

import datetime as dt
import unittest
import xml.etree.ElementTree as ET
from gitropolis import render, Calendar
from gitropolis_layout import allocate

class CityTests(unittest.TestCase):
    def test_one_date_per_unique_plot_and_downtown(self):
        days=[((dt.date(2025,1,1)+dt.timedelta(days=i)).isoformat(),i%36) for i in range(368)]
        lots=allocate(days)
        self.assertEqual(len({(p.col,p.row) for p in lots}),368)
        self.assertEqual(sorted((p.date,p.count) for p in lots),days)
        tall=[abs(p.col-20.5) for p in lots if p.count>=30]
        houses=[abs(p.col-20.5) for p in lots if 1<=p.count<=3]
        self.assertLess(sum(tall)/len(tall),sum(houses)/len(houses))
    def test_distributions(self):
        for name,counts in [('sparse',[0]*360+[1]*5),('dense',[35]*365),('streak',[8]*300+[0]*65)]:
            days=[((dt.date(2025,1,1)+dt.timedelta(days=i)).isoformat(),n) for i,n in enumerate(counts)]
            result=render(days)
            self.assertEqual(result,render(days))
            root=ET.fromstring(result)
            titles=[e.text for e in root.iter() if e.tag.endswith('title')]
            self.assertEqual(sum('contributions' in t for t in titles),365)
            self.assertNotIn('<script',result)
            from pathlib import Path
            Path(f'/tmp/gitropolis-{name}.svg').write_text(result)
    def test_invalid(self):
        with self.assertRaises(ValueError): render([('2026-01-01',-1)])
        with self.assertRaises(ValueError): render([('2026-01-01',1),('2026-01-03',2)])

    def test_exact_counts_and_date_join(self):
        parser=Calendar()
        for i in range(365):
            date=dt.date(2025,1,1)+dt.timedelta(days=i)
            parser.feed(f'<td id="day-{i}" data-date="{date}"></td>')
        for i in reversed(range(365)):
            count='No' if i%2==0 else '1,234'
            parser.feed(f'<tool-tip for="day-{i}">{count} contributions on January 1st.</tool-tip>')
        days=parser.days()
        self.assertEqual(days[0],('2025-01-01',0))
        self.assertEqual(days[1],('2025-01-02',1234))
        self.assertEqual(sum(n for _,n in days),182*1234)
        parser.counts.pop('day-0')
        with self.assertRaises(ValueError): parser.days()

    def test_real_streak_telemetry(self):
        days=[((dt.date(2025,1,1)+dt.timedelta(days=i)).isoformat(),n) for i,n in enumerate([2,3,0,1,4,5])]
        root=ET.fromstring(render(days))
        texts=[e.text for e in root.iter() if e.tag.endswith('text')]
        self.assertEqual(texts[texts.index('CONTRIBUTIONS')+1],'15')
        self.assertEqual(texts[texts.index('LONGEST / DAYS')+1],'3')

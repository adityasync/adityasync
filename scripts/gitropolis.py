"""Deterministic contribution city; standard library only."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import urllib.request

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__(); self.dates={}; self.counts={}; self.target=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-date' in a: self.dates[a['id']]=a['data-date']
        if tag=='tool-tip': self.target=a.get('for')
    def handle_data(self,data):
        if self.target:
            m=re.search(r'(No|[\d,]+) contributions? on',data)
            if m: self.counts[self.target]=0 if m[1]=='No' else int(m[1].replace(',',''))
    def handle_endtag(self,tag):
        if tag=='tool-tip': self.target=None
    def days(self):
        if len(self.dates)<300 or self.dates.keys()-self.counts.keys(): raise ValueError('Incomplete daily contribution counts')
        return sorted((date,self.counts[key]) for key,date in self.dates.items())

from gitropolis_city import render

def main():
    p=argparse.ArgumentParser();p.add_argument('--owner',default='adityasync');p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,default=Path('assets/generated/gitropolis.svg'));p.add_argument('--seed',default='gitropolis');p.add_argument('--thresholds',default='1,4,7,10,15,20,30');a=p.parse_args()
    thresholds=tuple(map(int,a.thresholds.split(',')))
    if len(thresholds)!=7 or list(thresholds)!=sorted(set(thresholds)) or thresholds[0]<1: p.error('Provide seven increasing positive thresholds')
    if a.input: days=json.loads(a.input.read_text())
    else:
        if not re.fullmatch('[A-Za-z0-9-]+',a.owner): p.error('Invalid owner')
        with urllib.request.urlopen(f'https://github.com/users/{a.owner}/contributions',timeout=45) as r: source=r.read().decode()
        calendar=Calendar();calendar.feed(source);days=calendar.days()
    result=render(days,a.seed,thresholds);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(result)
    print(f'Generated {a.output}: {len(days)} days, {sum(n for d,n in days)} contributions, {len(result)} bytes')
if __name__=='__main__': main()

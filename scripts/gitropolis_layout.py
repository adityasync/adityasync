"""Deterministic land allocation and camera geometry for the panoramic city."""
from dataclasses import dataclass
import hashlib

COLS, ROWS = 42, 9
WIDTH, HEIGHT = 2400, 900

def gx(col): return col*1.18+(col//3)*.78
def gy(row): return row*1.32+(row//3)*1.02
LAND_W, LAND_D = gx(COLS-1)+1.5, gy(ROWS-1)+1.5

def project(x,y,z=0): return 420+x*29.6-y*22.5, 216+x*3.95+y*20-z
def depth(x,y): return x*.133+y*.889

@dataclass(frozen=True)
class Plot:
    date: str
    count: int
    col: int
    row: int
    @property
    def x(self): return gx(self.col)+.2
    @property
    def y(self): return gy(self.row)+.2
    @property
    def district(self): return self.col//3,self.row//3

def allocate(days):
    if len(days)>COLS*ROWS: raise ValueError('Calendar exceeds 378 plots')
    # A transparent remapping: highest-count dates occupy the central skyline.
    # Dates break ties, so layout never depends on Python hash randomization.
    lots={(c,r) for c in range(COLS) for r in range(ROWS)}
    activity=sorted(days,key=lambda day:(-day[1],day[0]))
    result=[]
    for date,count in activity:
        def score(cr):
            radius=((cr[0]-20.5)/21)**2+((cr[1]-3)/12)**2
            noise=int.from_bytes(hashlib.sha256(f'{date}:{cr}'.encode()).digest()[:2],'big')/65535
            target=0 if count>=7 else (.28 if count>=4 else .66)
            return abs(radius-target)+noise*(.02 if count>=7 else .28),cr
        c,r=min(lots,key=score)
        lots.remove((c,r));result.append(Plot(date,count,c,r))
    return result

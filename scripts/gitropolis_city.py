"""SVG architecture, infrastructure, native animation, and telemetry."""
import datetime as dt
import hashlib
import html
import random
import math
from gitropolis_layout import COLS, ROWS, LAND_W, LAND_D, gx, gy, project as p, depth, allocate

YELLOW='#FFC300'
def poly(vertices,fill,stroke='#3F3F46',width=.65):
    return '<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in vertices)+f'" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'
def line(a,b,color='#3F3F46',width=1,dash=None):
    return f'<path d="M{a[0]:.2f},{a[1]:.2f}L{b[0]:.2f},{b[1]:.2f}" fill="none" stroke="{color}" stroke-width="{width}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>'
def label(x,y,s,size=18,color='#71717A',anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{html.escape(str(s))}</text>'
def flat(x,y,w,d,z,fill,stroke='#3F3F46'):
    return poly([p(x,y,z),p(x+w,y,z),p(x+w,y+d,z),p(x,y+d,z)],fill,stroke)
def box(x,y,w,d,h,z=0,roof='#35353B'):
    return (poly([p(x,y+d,z),p(x+w,y+d,z),p(x+w,y+d,z+h),p(x,y+d,z+h)],'#27272A')+
            poly([p(x+w,y,z),p(x+w,y+d,z),p(x+w,y+d,z+h),p(x+w,y,z+h)],'#18181B')+
            flat(x,y,w,d,z+h,roof))
def symbol(name,x,y,z=0):
    a,b=p(x,y,z);return f'<use href="#{name}" x="{a:.2f}" y="{b:.2f}"/>'

def windows(x,y,w,d,h,r,glass=False):
    result=[]
    for floor in range(6,int(h)-3,8):
        for col in range(3):
            dx=.1+col*(w-.18)/3
            lit=r.random()<.66
            color=YELLOW if lit else '#43434A'
            shape=poly([p(x+dx,y+d+.002,floor),p(x+dx+.10,y+d+.002,floor),p(x+dx+.10,y+d+.002,floor+3),p(x+dx,y+d+.002,floor+3)],color,'none')
            if lit and r.random()<.23:
                shape=f'<g class="window" style="animation-duration:{17+r.randrange(21)}s;animation-delay:-{r.randrange(15)}s">{shape}</g>'
            result.append(shape)
        for col in range(2):
            dy=.1+col*(d-.15)/2
            result.append(poly([p(x+w+.002,y+dy,floor),p(x+w+.002,y+dy+.12,floor),p(x+w+.002,y+dy+.12,floor+3),p(x+w+.002,y+dy,floor+3)],'#D6A500' if r.random()<.6 else '#3F3F46','none'))
        if glass: result.append(line(p(x,y+d+.01,floor-2),p(x+w,y+d+.01,floor-2),'#52525B',.55))
    return ''.join(result)

def park(lot,r):
    x,y=lot.x,lot.y
    s=flat(x,y,1,1,1,'#1B1B1F','#303036')
    if r.random()<.3:
        s+=flat(x+.12,y+.12,.76,.76,2,'#27272A')
        s+=flat(x+.24,y+.24,.52,.52,2.4,'#121214')
        s+=line(p(x+.22,y+.4,3),p(x+.72,y+.4,3),'#71717A',1)
    else:
        s+=flat(x+.43,y,.13,1,2,'#3F3F46','none')
        for dx,dy in [(.18,.25),(.76,.76)]:
            if r.random()<.85: s+=symbol('tree',x+dx,y+dy,2)
    s+=box(x+.65,y+.83,.22,.1,2,2)
    return s

def architecture(lot,seed,thresholds):
    r=random.Random(hashlib.sha256(f'{seed}/{lot.date}'.encode()).digest())
    x,y,n=lot.x,lot.y,lot.count
    if n==0: return park(lot,r)
    tier=sum(n>=t for t in thresholds)
    h=[0,17,34,55,82,112,147,183][tier]+r.randrange(-2,4)
    if tier>=5:
        zoning=.65+.35*math.exp(-((lot.col-20.5)/12)**2)
        h=min(int(h*zoning),int(p(x,y)[1]-155))
    w,d=.79,.75
    s=flat(x-.04,y-.04,1.1,1.1,1,'#39393F','#52525B')
    # Distinct footprints: courtyard podiums, wings and stepped tower crowns.
    if tier>=4:
        s+=box(x,y,.98,.94,8)
        x+=.10;y+=.10;w=.66;d=.65
    if tier==1:
        s+=box(x+.05,y+.07,w,d,h)
        s+=poly([p(x+.02,y+.04,h),p(x+.45,y+.04,h+7),p(x+.89,y+.04,h),p(x+.89,y+.89,h),p(x+.45,y+.89,h+7),p(x+.02,y+.89,h)],'#3F3F46','#71717A')
        s+=box(x+.67,y+.2,.12,.13,6,h+3)
        s+=windows(x+.05,y+.07,w,d,h,r)
    else:
        s+=box(x,y,w,d,h)
        s+=windows(x,y,w,d,h,r,tier>=4)
        if tier==2 and lot.col>32:
            # Logistics sheds have loading doors and repeated roof ribs.
            for offset in [.12,.3,.48,.66]: s+=line(p(x+offset,y,h+1),p(x+offset,y+d,h+1),'#71717A',1)
            s+=poly([p(x+.15,y+d,0),p(x+.62,y+d,0),p(x+.62,y+d,12),p(x+.15,y+d,12)],'#09090B')
        if tier==3:
            for floor in range(12,h,12): s+=box(x-.04,y+d-.07,w+.08,.16,1.5,floor)
            s+=box(x+w-.12,y-.1,.28,.45,h*.55)
        if tier>=5:
            s+=box(x+.10,y+.10,w-.2,d-.2,14,h)
            s+=box(x+.18,y+.16,w-.36,d-.32,9,h+14)
        if tier==7:
            for i in range(4):
                s+=line(p(x+.1+i*.13,y+d,h+12),p(x+w/2,y+d/2,h+43),'#71717A',.8)
        s+=box(x+.08,y+.08,.2,.22,4,h)
        s+=box(x+.38,y+.12,.15,.15,3,h)
        if tier in [2,3]:
            s+=flat(x+.43,y+.42,.25,.22,h+1,'#42423A')
            s+=symbol('tree',x+.55,y+.54,h+1)
        if tier>=4:
            a,b=p(x+w/2,y+d/2,h+30)
            s+=line(p(x+w/2,y+d/2,h+22),(a,b),'#71717A',.8)
            s+=f'<circle cx="{a:.2f}" cy="{b:.2f}" r="1.8" fill="{YELLOW}" class="beacon" style="animation-duration:{3+r.random()*4:.2f}s"/>'
    s+=box(x+.22,y+d,.21,.11,5)
    # Site boundaries are the plot footprints, preserving readable sidewalks.
    return s

def moving_vehicle(x1,y1,x2,y2,duration,train=False,z=0):
    a,b=p(x1,y1,z),p(x2,y2,z)
    name='train' if train else ('car-right' if x2>x1 else 'car-left')
    return (f'<g class="moving" transform="translate({a[0]:.2f} {a[1]:.2f})">'
            f'<animateTransform attributeName="transform" type="translate" values="{a[0]:.2f} {a[1]:.2f};{b[0]:.2f} {b[1]:.2f}" dur="{duration}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.035;.965;1" dur="{duration}s" repeatCount="indefinite"/>'
            f'<use href="#{name}"/></g>')

def infrastructure():
    ground=box(-.45,-.45,LAND_W+.9,LAND_D+.9,17,-17,roof='#131315')
    lanes=[];objects=[]
    # Two major avenues and perimeter boulevards connect all fourteen blocks.
    roads=[-.3,gy(3)-.88,gy(6)-.88,LAND_D-.12]
    for y in roads:
        ground+=flat(-.1,y,LAND_W+.2,.72,.2,'#09090B','#52525B')
        ground+=line(p(0,y+.36,1),p(LAND_W,y+.36,1),'#71717A',.8,'7 8')
        for c in range(0,COLS,3):
            for t in range(5):
                ground+=line(p(gx(c)-.12,y+.08+t*.12,1),p(gx(c)+.10,y+.08+t*.12,1),'#A1A1AA',1)
            if c%6==0:
                sx,sy=p(gx(c)+.6,y+.75)
                objects.append((depth(gx(c)+.6,y+.75),line((sx,sy),(sx,sy-11),'#71717A',1)+f'<circle cx="{sx}" cy="{sy-11}" r="1.7" fill="{YELLOW}"/>'))
        for block in range(0,COLS,6):
            x=gx(block)+.25;end=min(gx(min(block+5,COLS-1))+1,LAND_W)
            objects.append((depth((x+end)/2,y+.2),moving_vehicle(x,y+.2,end,y+.2,12+block*.6+y)))
            objects.append((depth((x+end)/2,y+.56),moving_vehicle(end,y+.56,x,y+.56,17+block*.4+y)))
    for c in range(3,COLS,3):
        x=gx(c)-.68
        ground+=flat(x,0,.53,LAND_D,0,'#09090B','#52525B')
        ground+=line(p(x+.26,0,.5),p(x+.26,LAND_D,.5),'#52525B',.6,'4 9')
    return ground,objects

def metro():
    y=LAND_D+.5
    s=''
    for c in range(0,COLS,3): s+=box(gx(c),y,.16,.19,15)
    s+=flat(-.1,y-.05,LAND_W+.2,.4,15,'#27272A','#71717A')
    for dy in [.03,.26]: s+=line(p(0,y+dy,16),p(LAND_W,y+dy,16),'#A1A1AA',1.1)
    s+=moving_vehicle(0,y+.13,LAND_W-2.4,y+.13,39,True,19)
    return s

def telemetry(days,lots):
    current=longest=run=0
    for date,n in days:
        run=run+1 if n else 0;longest=max(longest,run)
    current=run
    if days[-1][1]==0 and days[-1][0]==dt.datetime.now(dt.timezone.utc).date().isoformat():
        for date,n in reversed(days[:-1]):
            if not n:break
            current+=1
    occupied=[lot for lot in lots if lot.count]
    s=''
    s+=label(2336,65,'● OPERATIONAL',18,YELLOW,'end')
    s+=line((64,808),(2336,808),'#27272A')
    items=[('CONTRIBUTIONS',sum(n for _,n in days)),('STRUCTURES / SIM',len(occupied)),('LONGEST / DAYS',longest)]
    for i,(name,value) in enumerate(items):
        s+=label(64+i*760,836,name,13)+label(64+i*760,868,f'{value:,}',26,YELLOW if i in [0,2] else '#D4D4D8')
    s+=label(64,892,'42 × 9 / ACTIVITY-ZONED PLOTS / '+days[0][0]+' — '+days[-1][0],11)
    return s

DEFS='''<style>text{font-family:JetBrains Mono,monospace}@keyframes lights{0%,73%,100%{opacity:1}78%,91%{opacity:.22}}.window{animation:lights 23s infinite}@keyframes pulse{50%{opacity:.15}}.beacon{animation:pulse 4s infinite}@media(prefers-reduced-motion:reduce){*{animation:none!important}.moving{display:none}}</style>
<defs>
<g id="tree"><path d="M0 0v-9" stroke="#71717A" stroke-width="1.5"/><path d="M-5 -8l-2 -7 4 -5 6 1 3 6 -3 6z" fill="#3B3B36" stroke="#52524B" stroke-width=".6"/></g>
<g id="car-right"><path d="M-7 -3l15 2v5l-15 -2z" fill="#71717A" stroke="#D4D4D8" stroke-width=".5"/><path d="M-3 -4l7 1 2 3 -10 -1z" fill="#27272A"/><path d="M8 -1v3" stroke="#FFC300" stroke-width="2"/><path d="M-7 -3v3" stroke="#9E7714" stroke-width="1.5"/></g>
<g id="car-left"><use href="#car-right" transform="rotate(180)"/></g>
<g id="train"><path d="M0 0l65 8v-9L0 -9z" fill="#71717A" stroke="#D4D4D8" stroke-width=".65"/><path d="M4 -5l56 7" stroke="#FFC300" stroke-width="3"/><path d="M21 -6v10M43 -3v10" stroke="#27272A" stroke-width="2"/><path d="M63 0v5" stroke="#FFC300" stroke-width="3"/></g>
</defs>'''

def render(days,seed='gitropolis',thresholds=(1,4,7,10,15,20,30)):
    days=sorted(days)
    if not days or len({d for d,n in days})!=len(days) or any(type(n)!=int or n<0 for d,n in days): raise ValueError('Invalid daily data')
    for i,(d,n) in enumerate(days):
        date=dt.date.fromisoformat(d)
        if i and date-dt.date.fromisoformat(days[i-1][0])!=dt.timedelta(days=1):raise ValueError('Dates must be consecutive')
    lots=allocate(days)
    ground,objects=infrastructure()
    for lot in lots:
        art=architecture(lot,seed,thresholds)
        objects.append((depth(lot.x+.5,lot.y+.5),f'<g data-date="{lot.date}" data-count="{lot.count}"><title>{lot.date}: {lot.count} contributions</title>{art}</g>'))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 900" role="img"><title>Gitropolis — metropolitan contribution city</title><desc>Each date maps to one plot. Highest activity is zoned toward downtown. Structures and district totals describe simulated city features. Streaks cover the displayed calendar.</desc>'+DEFS+'<rect width="2400" height="900" fill="#000000"/>'+ground+''.join(s for _,s in sorted(objects,key=lambda item:item[0]))+metro()+telemetry(days,lots)+'</svg>')

#!/usr/bin/env python3
"""Generate profile assets from public repository metadata and the public calendar.

No biography, contact information, commits, events, or private repositories are fetched.
Only names from the pinned-repository query are retained, intersected with public repos.
"""
import argparse
import datetime as dt
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import random
from collections import Counter
import subprocess
import textwrap
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/generated'
YELLOW = '#ffc300'


def safe(value):
    text = re.sub(r'[\x00-\x1f\x7f]', ' ', str('' if value is None else value))
    text = re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', '[contact omitted]', text)
    text = re.sub(r'(?<!\w)\+?\d[\d ()-]{7,}\d(?!\w)', '[number omitted]', text)
    return html.escape(text)


def svg(title, body, height=240):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {height}" role="img" aria-label="{safe(title)}">
<title>{safe(title)}</title>
<style>text{{font-family:monospace}} .muted{{fill:#a1a1aa}} @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect width="1100" height="{height}" rx="14" fill="#09090b"/>
<rect x="1" y="1" width="1098" height="{height-2}" rx="14" fill="none" stroke="#303036"/>
{body}</svg>'''


def text(x, y, value, size=20, color='#e4e4e7'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{safe(value)}</text>'


def developer_facts():
    facts = [
        'A byte contains eight bits: 256 possible values.',
        'Binary search halves its search space at each step.',
        'A stack is last in, first out. A queue is first in, first out.',
        'Hexadecimal packs four binary digits into one character.',
        'An empty Python list is false; a list containing zero is true.',
        'In JavaScript, an empty array is truthy.',
        'UTF-8 encodes a Unicode code point in one to four bytes.',
        'A hash collision occurs when different inputs share a hash.',
    ]
    selected = random.sample(facts, 3)
    body = '''<style>
@keyframes fact{0%,28%{opacity:1}33%,99%{opacity:0}100%{opacity:1}}
.fact{opacity:0;animation:fact 24s infinite}.first{opacity:1}
@media(prefers-reduced-motion:reduce){.fact{display:none}.first{display:block;opacity:1}}
</style>'''
    body += text(32, 38, 'DID YOU KNOW? / DEVELOPER FACTS', 16, YELLOW)
    for i, fact in enumerate(selected):
        body += f'<g class="fact {"first" if i == 0 else ""}" style="animation-delay:{i*8}s">'
        for j, line in enumerate(textwrap.wrap(fact, width=62)):
            body += text(32, 96+j*32, line, 25)
        body += '</g>'
    return svg('Random developer facts, rotating every eight seconds', body, 164)


def get(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'public-profile-generator', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(request, timeout=45) as response:
        return response.read().decode()


def public_repos(owner):
    repos = []
    for page in range(1, 101):
        batch = json.loads(get(f'https://api.github.com/users/{owner}/repos?type=owner&per_page=100&page={page}'))
        repos.extend(batch)
        if len(batch) < 100:
            return repos
    raise RuntimeError('Repository pagination exceeded limit')


def pinned_names(owner):
    query = 'query($owner:String!){user(login:$owner){pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{name}}}}}'
    try:
        result = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={query}', '-f', f'owner={owner}'], capture_output=True, text=True, check=True, timeout=45)
        return [r['name'] for r in json.loads(result.stdout)['data']['user']['pinnedItems']['nodes']]
    except (OSError, subprocess.SubprocessError, KeyError, ValueError):
        print('Pinned selection unavailable; using recent public repositories.')
        return []


def select(repos, pins, owner):
    public = {r['name']: r for r in repos if not r.get('private', True) and r.get('owner', {}).get('login', '').lower() == owner.lower() and r['name'].lower() != owner.lower()}
    pinned = [public[name] for name in pins if name in public]
    recent = sorted((r for r in public.values() if not r.get('fork') and not r.get('archived')), key=lambda r: r.get('pushed_at') or '', reverse=True)
    return (pinned or recent[:6]), bool(pinned), list(public.values())


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'data-date' in attrs and 'data-level' in attrs:
            date = dt.date.fromisoformat(attrs['data-date'])
            level = int(attrs['data-level'])
            if level not in range(5):
                raise ValueError('Unexpected contribution level')
            self.days[date] = level


def arcade(source):
    calendar = Calendar()
    calendar.feed(source)
    days = calendar.days
    if len(days) < 300:
        raise ValueError('Incomplete calendar; preserving existing assets')
    start = min(days)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    weeks = (max(days) - start).days // 7 + 1
    step = min(18, 984 / weeks)
    coords = [(c, r) for r in range(7) for c in (range(weeks) if r % 2 == 0 else reversed(range(weeks)))]
    positions = {coord: i for i, coord in enumerate(coords)}
    total = len(coords) - 1
    parts = ['<style>@media(prefers-reduced-motion:reduce){.runner{display:none}.pellet{opacity:1!important}}</style>', text(34, 43, 'CONTRIBUTION ARCADE', 24, YELLOW), text(34, 72, 'One year of public contribution levels. A little arcade energy.', 16)]
    colors = ['#202024', '#584817', '#967514', '#d6a600', YELLOW]
    for date, level in sorted(days.items()):
        offset = (date-start).days
        col, row = divmod(offset, 7)
        x, y = 67+col*step, 108+row*step
        index = positions[(col,row)]
        moment = max(.001, min(.985, index/total*.94))
        # Briefly dim visited cells, then restore for the next loop.
        parts.append(f'<rect x="{x-6:.1f}" y="{y-6:.1f}" width="12" height="12" rx="3" fill="{colors[level]}"><title>{date}: level {level}/4</title></rect>')
        if level:
            parts.append(f'<circle class="pellet" cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="#fff4b0"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{moment:.5f};{moment+.001:.5f};0.99;1" dur="48s" repeatCount="indefinite"/></circle>')
    path = ' '.join(f'{"M" if i == 0 else "L"}{c*step:.1f},{r*step:.1f}' for i,(c,r) in enumerate(coords))
    motion = f'<animateMotion path="{path}" dur="48s" repeatCount="indefinite" rotate="auto" keyPoints="0;1;1" keyTimes="0;0.94;1" calcMode="linear"/>'
    parts.append(f'<g class="runner" transform="translate(67 108)">{motion}<path fill="{YELLOW}" d="M0,0 L8,-7 A11,11 0 1,0 8,7 Z"><animate attributeName="d" values="M0,0 L8,-7 A11,11 0 1,0 8,7 Z;M0,0 L11,-1 A11,11 0 1,0 11,1 Z;M0,0 L8,-7 A11,11 0 1,0 8,7 Z" dur="0.35s" repeatCount="indefinite"/></path></g>')
    # Decorative ghosts chase along the same route without representing real events.
    for delay, color in [(1.4, '#e4e4e7'), (2.8, '#fb7185')]:
        ghost_motion = motion.replace('dur="48s"', f'begin="{delay}s" dur="48s"').replace('rotate="auto"', '')
        parts.append(f'<g class="runner" transform="translate(67 108)" opacity="0"><set attributeName="opacity" to="1" begin="{delay}s"/>{ghost_motion}<path d="M-8,8 V0 A8,8 0 0,1 8,0 V8 L4,5 L0,8 L-4,5 Z" fill="{color}"/><circle cx="-3" cy="0" r="2" fill="#09090b"/><circle cx="3" cy="0" r="2" fill="#09090b"/></g>')
    parts.append(text(34, 267, 'LESS', 13, '#a1a1aa'))
    for i,c in enumerate(colors):
        parts.append(f'<rect x="{85+i*21}" y="255" width="14" height="14" rx="3" fill="{c}"/>')
    parts.append(text(199, 267, 'MORE', 13, '#a1a1aa'))
    parts.append(text(660, 267, 'PUBLIC CALENDAR / DAILY REFRESH', 14, '#a1a1aa'))
    return svg('Pac-Man-style animation of the public contribution calendar', ''.join(parts), 292)


def generate(repos, pins, calendar, owner):
    selected, pinned, all_public = select(repos, pins, owner)
    # Validate the calendar before writing anything.
    parsed_calendar = Calendar()
    parsed_calendar.feed(calendar)
    if len(parsed_calendar.days) < 300:
        raise ValueError('Incomplete calendar; preserving existing assets')
    OUT.mkdir(exist_ok=True)
    (OUT/'facts.svg').write_text(developer_facts())
    card_url = f'https://github-stats-extended.vercel.app/api?username={owner}&show_icons=true&include_all_commits=true&hide_border=true&border_radius=10&title_color=FFC300&icon_color=FFC300&bg_color=000000&text_color=D4D4D8'
    try:
        card = get(card_url)
        if '<svg' not in card or 'Total Stars Earned' not in card:
            raise ValueError('Stats service did not return a stats card')
        (OUT/'github-stats.svg').write_text(card)
    except (OSError, ValueError):
        if not (OUT/'github-stats.svg').exists():
            raise
        print('Stats service unavailable; keeping the last successful card.')
    cards = []
    for i,r in enumerate(selected, 1):
        body = text(32, 37, f'BUILD / {i:02d}', 14, YELLOW)
        body += text(32, 83, r['name'][:48], 30)
        description = r.get('description') or 'Explore the source, documentation, and latest updates on GitHub.'
        for j,line in enumerate(textwrap.wrap(description, width=86, max_lines=2, placeholder='…')):
            body += text(32, 122+j*25, line, 18, '#a1a1aa')
        body += '<path d="M32 169 H1068" stroke="#303036"/>'
        body += text(32, 202, f'{r.get("language") or "Source"}   /   {r.get("stargazers_count",0)} stars   /   {r.get("forks_count",0)} forks', 17, YELLOW)
        body += text(870, 202, 'VIEW SOURCE →', 17)
        (OUT/f'project-{i}.svg').write_text(svg(r['name']+' public repository', body, 226))
        cards.append(f'[![{safe(r["name"])}](./assets/generated/project-{i}.svg)](https://github.com/{owner}/{r["name"]})')
    for stale in OUT.glob('project-*.svg'):
        if int(stale.stem.split('-')[1]) > len(selected):
            stale.unlink()
    languages = sorted({r['language'] for r in all_public if r.get('language')})
    stats = [(len(all_public), 'PUBLIC REPOSITORIES'), (sum(r.get('stargazers_count',0) for r in all_public), 'STARS EARNED'), (sum(r.get('forks_count',0) for r in all_public), 'REPOSITORY FORKS'), (len(languages), 'PRIMARY LANGUAGES')]
    body = text(32, 39, 'GITHUB STATISTICS', 18, YELLOW)
    for i,(value,label) in enumerate(stats):
        body += text(32+i*270, 110, value, 48)
        body += text(32+i*270, 151, label, 14, '#a1a1aa')
    counts = Counter(r['language'] for r in all_public if r.get('language'))
    palette = ['#ffc300', '#ffe083', '#c39618', '#8e721d', '#635529', '#e8e1c9']
    top = counts.most_common(5)
    remainder = sum(counts.values())-sum(n for _,n in top)
    if remainder: top.append(('Other', remainder))
    ring = text(32, 42, 'TOP LANGUAGES', 22, YELLOW)
    offset = 0
    for i,(language,n) in enumerate(top):
        share = n/sum(counts.values())
        circumference = 2 * 3.141592653589793 * 76
        ring += f'<circle cx="120" cy="168" r="76" fill="none" stroke="{palette[i]}" stroke-width="26" stroke-dasharray="{share*circumference} {(1-share)*circumference}" stroke-dashoffset="{-offset}" transform="rotate(-90 120 168)"/>'
        offset += share*circumference
        ring += f'<circle cx="240" cy="{92+i*33}" r="5" fill="{palette[i]}"/>'
        ring += text(255,98+i*33, f'{language} {share:.0%}',17)
    ring += text(92,176,len(counts),30,YELLOW)
    ring += text(32,292,'Share of repositories with a primary language',14,'#a1a1aa')
    (OUT/'languages.svg').write_text(svg('Language distribution by public repository count',ring,320).replace('1100','520').replace('1098','518'))
    parsed = Calendar()
    parsed.feed(calendar)
    end = max(parsed.days)
    start = end-dt.timedelta(days=83)
    weekly = [sum(parsed.days.get(start+dt.timedelta(days=w*7+d),0)>0 for d in range(7)) for w in range(12)]
    chart = text(32,40,'CODING ACTIVITY / LAST 12 WEEKS',22,YELLOW)
    for tick in [0,2,4,6,7]:
        y = 258-tick*24
        chart += f'<path d="M64 {y} H1050" stroke="#27272a"/>' + text(32,y+5,tick,14,'#a1a1aa')
    points = [(72+i*88,258-n*24) for i,n in enumerate(weekly)]
    path = ' '.join(f'{"M" if i==0 else "L"}{x},{y}' for i,(x,y) in enumerate(points))
    chart += f'<path d="{path} L1040,258 L72,258 Z" fill="{YELLOW}" opacity="0.10"/><path d="{path}" fill="none" stroke="{YELLOW}" stroke-width="3"/>'
    for i,((x,y),n) in enumerate(zip(points,weekly)):
        chart += f'<circle cx="{x}" cy="{y}" r="5" fill="{YELLOW}"><title>{n} active days</title></circle>'
        if i%2==0 or i==11: chart += text(x-22,285,(start+dt.timedelta(days=i*7)).strftime('%d %b'),13,'#a1a1aa')
    chart += text(32,323,'Active days per 7-day period · public contribution calendar',15,'#a1a1aa')
    (OUT/'activity.svg').write_text(svg('Weekly active days over the last twelve weeks',chart,348))
    body += '<path d="M32 180 H1068" stroke="#303036"/>'
    body += text(32, 217, 'TOP LANGUAGES / BY REPOSITORY COUNT', 16, YELLOW)
    for i,(language,count) in enumerate(counts.most_common(6)):
        y = 254+i*34
        body += text(32, y, language, 17)
        body += f'<rect x="220" y="{y-14}" width="{max(2,760*count/max(counts.values())):.1f}" height="12" rx="6" fill="{YELLOW}"/>'
        body += text(1020, y, count, 17)
    (OUT/'stats.svg').write_text(svg('Statistics from public owned repositories, excluding this profile',body,280+34*min(6,len(counts))))
    project_block = '\n\n'.join(cards) or 'Public projects will appear here when available.'
    readme = (ROOT/'README.md').read_text()
    for key,content in [('PROJECTS',project_block)]:
        pattern = rf'<!-- {key}:START -->.*?<!-- {key}:END -->'
        replacement = f'<!-- {key}:START -->\n{content}\n<!-- {key}:END -->'
        readme,count = re.subn(pattern, lambda _:replacement, readme, flags=re.S)
        if count != 1:
            raise ValueError(f'Expected one {key} marker pair')
    (ROOT/'README.md').write_text(readme)
    print(f'Generated {len(selected)} project cards, public stats, activity charts, and developer facts.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--owner', default='adityasync')
    parser.add_argument('--fixtures', type=Path, help='Directory with repos.json, pins.json, calendar.html for offline validation')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9-]+',args.owner):
        parser.error('Invalid GitHub owner')
    if args.fixtures:
        repos = json.loads((args.fixtures/'repos.json').read_text())
        repos = [r for page in repos for r in page] if repos and isinstance(repos[0],list) else repos
        pins = json.loads((args.fixtures/'pins.json').read_text())['data']['user']['pinnedItems']['nodes']
        pins = [r['name'] for r in pins]
        calendar = (args.fixtures/'calendar.html').read_text()
    else:
        repos = public_repos(args.owner)
        pins = pinned_names(args.owner)
        calendar = get(f'https://github.com/users/{args.owner}/contributions')
    generate(repos,pins,calendar,args.owner)

if __name__ == '__main__':
    main()

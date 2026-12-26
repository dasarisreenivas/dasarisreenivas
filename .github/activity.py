import datetime as dt
import json
import urllib.request
import urllib.parse
from pathlib import Path

user = 'dasarisreenivas'
today = dt.datetime.now(dt.timezone.utc).date()
start = today - dt.timedelta(days=29)

def api(path):
    req = urllib.request.Request('https://api.github.com/' + path, headers={'User-Agent':'profile-activity'})
    with urllib.request.urlopen(req, timeout=25) as res:
        return json.load(res)

def count(kind, query):
    data = api('search/' + kind + '?' + urllib.parse.urlencode({'q':query, 'per_page':1}))
    if data.get('incomplete_results'):
        raise RuntimeError('Incomplete results')
    return data['total_count']

account = api('users/' + user)
events = api(f'users/{user}/events/public?per_page=100')
repos = api(f'users/{user}/repos?per_page=100&type=owner')
rows = [
    ('Public profile', [('Repositories',account['public_repos']),('Stars earned',sum(r['stargazers_count'] for r in repos if not r['fork'])),('Followers',account['followers']),('Following',account['following'])]),
    (f'Public search  /  {start} to {today}', [
        ('Commits',count('commits',f'author:{user} author-date:{start}..{today}')),
        ('PRs opened',count('issues',f'author:{user} is:pr created:{start}..{today}')),
        ('PRs merged',count('issues',f'author:{user} is:pr merged:{start}..{today}')),
        ('Issues opened',count('issues',f'author:{user} is:issue created:{start}..{today}'))]),
    (f'Latest {len(events)} public events  /  as of {today}', [
        (label,sum(e['type']==kind+'Event' for e in events))
        for label,kind in [('Pushes','Push'),('Reviews','PullRequestReview'),('Comments','IssueComment'),('Creates','Create')]])
]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="410" viewBox="0 0 720 410">',
       '<rect width="720" height="410" fill="#171522"/>',
       '<style>text{font-family:monospace;fill:#fff8eb;font-size:11.7px}.n{fill:#d0ef8b;font-size:19.5px;font-weight:bold}.l{fill:#bba4ef;font-size:13px}@media(prefers-reduced-motion:reduce){.mask{display:none}}</style>']
def typed(x,y,value,style,delay):
    width = int(len(str(value))*({'n':19,'l':13,'':11}[style]))+3
    svg.append(f'<text x="{x}" y="{y}" class="{style}">{value}</text>')
    bg = "#302943" if x != 24 else "#171522"
    steps = len(str(value))
    values = ';'.join(str(x+int(width*i/steps)) for i in range(steps+1))
    svg.append(f'<rect class="mask" x="{x+width}" y="{y-26}" width="{width}" height="32" fill="{bg}" clip-path="url(#c{x}-{y})"><animate attributeName="x" values="{values};{x+width}" keyTimes="'+';'.join(str(round(i*.25/steps,5)) for i in range(steps+1))+f';1" calcMode="discrete" dur="10s" begin="{delay}s" repeatCount="indefinite"/></rect>')
    svg.append(f'<clipPath id="c{x}-{y}"><rect x="{x}" y="{y-26}" width="{width}" height="32"/></clipPath>')
typed(24,36,'GitHub activity','n',0)
for j,(heading,metrics) in enumerate(rows):
    y=80+j*115
    typed(24,y,heading,'l',0)
    for i,(label,value) in enumerate(metrics):
        x=24+i*173
        svg.append(f'<rect x="{x}" y="{y+12}" width="156" height="68" rx="6" fill="#302943"/>')
        typed(x+9,y+42,value,'n',0)
        typed(x+9,y+69,label,'',0)
svg.append('</svg>')
print(rows)
Path('assets/live/activity.svg').write_text('\n'.join(svg))

import collections
import calendar_art

languages = collections.Counter()
for repo in repos:
    if not repo['fork']:
        languages.update(api('repos/' + repo['full_name'] + '/languages'))
with urllib.request.urlopen(f'https://github.com/users/{user}/contributions', timeout=30) as response:
    calendar_art.render(response.read().decode(), languages)

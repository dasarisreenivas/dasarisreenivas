import collections
import math
import re
from datetime import date,timedelta
from pathlib import Path
from PIL import Image, ImageDraw


def render(calendar, languages):
    ids = dict(re.findall(r'data-date="([\d-]+)" id="([^"]+)"', calendar))
    counts = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>(No|[\d,]+) contribution', calendar))
    days = {date.fromisoformat(k): int(counts[v].replace(',', '')) if counts[v]!='No' else 0 for k,v in ids.items()}
    end = max(days)
    start = end - timedelta(days=364)
    values = [days[start+timedelta(days=i)] for i in range(365)]
    longest = current = 0
    for n in values[:-1]:
        current = current+1 if n else 0
        longest = max(current,longest)
    current += int(values[-1]>0)
    longest = max(current,longest)
    print(start,end,sum(values),current,longest)
    offset = (start.weekday()+1)%7
    grid = [divmod(i+offset,7)+(n,) for i,n in enumerate(values)]
    frames = []
    for frame in range(60):
        phase = frame*math.tau/60
        angle = .32+.19*math.sin(phase)
        c,s = math.cos(angle),math.sin(angle)
        im = Image.new('RGB',(480,162),'#171522')
        draw = ImageDraw.Draw(im)
        def point(x,y,z):
            u,v = (x-26)*8.5,(y-3)*12
            return round(240+c*u-s*v),round(96+.41*(s*u+c*v)-z)
        for x,y,n in sorted(grid,key=lambda p:p[0]*8.5*s+p[1]*12*c):
            height = 2+round(47*math.log1p(n)/math.log1p(max(1,max(values)))*(.93+.07*math.cos(phase-x*.22)))
            color = ('#39324f','#8372be','#bba4ef','#7edac1','#d0ef8b')[sum(n>=a for a in (1,3,6,12))]
            def shade(f):
                return tuple(int(int(color[i:i+2],16)*f) for i in (1,3,5))
            a,b,d,e = [point(x+i,y+j,height) for i,j in [(-.43,-.43),(.43,-.43),(.43,.43),(-.43,.43)]]
            def foot(p): return (p[0],p[1]+height)
            draw.polygon([b,d,foot(d),foot(b)],shade(.46))
            draw.polygon([e,d,foot(d),foot(e)],shade(.71))
            draw.polygon([a,b,d,e],color)
        frames.append(im.resize((960,324),Image.Resampling.NEAREST))
    frames[0].save('assets/live/calendar.png')
    frames[0].save('assets/live/calendar.gif',save_all=True,append_images=frames[1:],loop=0,duration=100)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 270" width="720" height="270">',
             '<rect width="720" height="270" fill="#171522"/>',
             '<style>text{font-family:monospace;fill:#fff8eb;font-size:14px}.head{fill:#d0ef8b;font-size:21px;font-weight:bold}.sub{fill:#bba4ef;font-size:13px}@media(prefers-reduced-motion:reduce){.wipe{display:none}}</style>']
    def text(x,y,val,style=''):
        parts.append(f'<text x="{x}" y="{y}" class="{style}">{val}</text>')
    text(24,25,'Contributions','head')
    text(305,24,f'{start}  /  {end}    OLDEST TO NEWEST','sub')
    for i,(key,n) in enumerate([('Contributions',sum(values)),('Current streak',current),('Best in 365 days',longest)]):
        text(24+230*i,52,key,'sub')
        text(24+230*i,78,str(n) if not i else f"{n} day"+('s' if n!=1 else ''),'head')
    text(24,119,'Most used languages','head')
    text(370,117,'Public non-fork repositories Â· bytes','sub')
    total = sum(languages.values())
    for i,(lang,n) in enumerate(collections.Counter(languages).most_common(6)):
        x,y = 24+345*(i%2),150+40*(i//2)
        text(x,y,lang)
        text(x+240,y,f'{100*n/total:.1f}%','sub')
        parts.append(f'<rect x="{x}" y="{y+8}" width="300" height="6" fill="#39324f"/>')
        w=round(300*n/total,1)
        color=['#d0ef8b','#bba4ef','#7edac1','#ffac82','#94abff','#f2c5ed'][i]
        parts.append(f'<rect x="{x}" y="{y+8}" width="{w}" height="6" fill="{color}"><animate attributeName="width" values="0;{w};{w}" keyTimes="0;.18;1" dur="10s" repeatCount="indefinite"/></rect>')
    coords=';'.join(map(str,range(0,721,9)))
    parts.append(f'<rect class="wipe" x="720" width="720" height="270" fill="#171522"><animate attributeName="x" values="{coords};720" keyTimes="'+ ';'.join(str(i/400) for i in range(81))+';1" calcMode="discrete" dur="10s" repeatCount="indefinite"/></rect></svg>')
    Path('assets/live/streak.svg').write_text('\n'.join(parts),encoding='utf8')

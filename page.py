
TG=[]
for y,w,t,a,s,b,u in G:
    s,u=float(s),float(u)
    TG+=[dict(year=y,week=w,type=t,team=a,opp=b,pf=s,pa=u,win=int(s>u)),dict(year=y,week=w,type=t,team=b,opp=a,pf=u,pa=s,win=int(u>s))]
base={'Championship':1,'3rd Place Bowl':3,'Consolation Bowl':5,'Toilet Bowl':7}
TS={}
for r in TG:
    s=TS.setdefault((r['year'],r['team']),dict(year=r['year'],team=r['team'],w=0,l=0,pf=0,rw=0,rl=0,rpf=0,finish=None,po=0))
    s['w']+=r['win'];s['l']+=1-r['win'];s['pf']+=r['pf']
    if r['type']=='Regular Season': s['rw']+=r['win'];s['rl']+=1-r['win'];s['rpf']+=r['pf']
    if r['type']=='Championship Semi': s['po']=1
    if r['type'] in base: s['finish']=base[r['type']]+(0 if r['win'] else 1)
for y,t,w,l,pf,fin in ST:
    w,l,pf,fin=int(w),int(l),float(pf),int(fin)
    TS[y,t]=dict(year=y,team=t,w=w,l=l,pf=pf,rw=w,rl=l,rpf=pf,finish=fin,po=int(fin<=4))
years=sorted({k[0] for k in TS})
teams=sorted({k[1] for k in TS})
e=html.escape
def f2(v): return '—' if v is None else f'{v:,.2f}'
def table(head,rows):
    return '<div class="sc"><table><tr>'+''.join(f'<th>{e(str(h))}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{e(str(c))}</td>' for c in r)+'</tr>' for r in rows)+'</table></div>'
def card(title,body,note=''):
    return f'<section><h2>{e(title)}</h2>'+(f'<p>{e(note)}</p>' if note else '')+body+'</section>'
ALL={}
for t in teams:
    rs=[TS[k] for k in TS if k[1]==t];done=[r for r in rs if r['finish']]
    g=sum(r['w']+r['l'] for r in rs);pf=sum(r['pf'] for r in rs)
    ALL[t]=dict(seasons=len(rs),w=sum(r['w'] for r in rs),l=sum(r['l'] for r in rs),pct=sum(r['w'] for r in rs)/g,ppg=pf/g,pf=pf,
      titles=sum(r['finish']==1 for r in done),po=sum(r['po'] for r in rs),last=sum(r['finish']==8 for r in done),
      avg=sum(r['finish'] for r in done)/len(done) if done else None)

def pct(x): return f'{100*x:.1f}%'
def n0(v): return f'{v:,.0f}'
def two(main,sub): return f'{e(str(main))}<small>{e(str(sub))}</small>'
def grid(head,rows,cls='',rowcls=None):
    """Cells are ready-made HTML."""
    return f'<div class="sc"><table class="{cls}"><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join(f'<tr class="{rowcls[i] if rowcls else ""}">'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for i,r in enumerate(rows))+'</table></div>'
def panels(items,cls='',group=''):
    return (f'<div class="panels {cls}" data-g="{group}"><div class="bar">'+''.join(f'<button type="button"'+(' aria-pressed="true"' if i==0 else ' aria-pressed="false"')+f'>{e(n)}</button>' for i,(n,_) in enumerate(items))+'</div>'
        +''.join('<div class="panel"'+('' if i==0 else ' hidden')+f'>{c}</div>' for i,(_,c) in enumerate(items))+'</div>')
def ordinal(n): return f"{n}{ {1:'st',2:'nd',3:'rd'}.get(n,'th')}"
def finish(n): return ('👑 ' if n==1 else '🚽 ' if n==8 else '')+ordinal(n)
def slug(t): return 'm-'+t.lower().replace(' ','-')
def tiles(items,cls=''): return f'<div class="tiles {cls}">'+''.join(f'<div><b>{v}</b><small>{k}</small></div>' for k,v in items)+'</div>'
current=sorted({r['team'] for r in TG if r['year']==years[-1]})
former=[t for t in teams if t not in current]
order=sorted(teams,key=lambda t:-ALL[t]['pct'])
def picker(active):
    link=lambda t:f'<a href="#{slug(t)}"'+(' aria-current="true"' if t==active else '')+(' class="old"' if t in former else '')+f'>{e(t)}</a>'
    return '<div class="picker">'+''.join(link(t) for t in current+former)+'</div>'
def pts_rows(rs): return grid(['Points','Manager','When'],[[f"<b>{f2(r['pf'])}</b>",two(r['team'],'vs '+r['opp']),two(r['year'],f"week {r['week']}")] for r in rs])
def margin_rows(rs): return grid(['Margin','Winner','When'],[[f"<b>{f2(r['pf']-r['pa'])}</b>",two(r['team'],f"beat {r['opp']} {r['pf']:.2f}–{r['pa']:.2f}"),two(r['year'],f"week {r['week']}")] for r in rs])

# league
crows=[]
for y in reversed(years):
    ts=[v for k,v in TS.items() if k[0]==y]
    at=lambda n:next((r['team'] for r in ts if r['finish']==n),'—')
    top=max(ts,key=lambda r:r['rpf'])
    crows.append([two(y,'' if any(r['finish'] for r in ts) else 'live'),f'<b>{e(at(1))}</b>',e(at(2)),e(at(3)),e(at(8)),two(top['team'],n0(top['rpf']))])
champions=grid(['Year','👑','2nd','3rd','🚽','Top scorer'],crows,'tight')
standings=grid(['Manager','Record','Win %','Pts/gm','👑','PO','🚽'],[[two(t,f"{a['seasons']} yrs · avg {a['avg']:.1f}" if a['avg'] else f"{a['seasons']} yrs"),f"{a['w']}–{a['l']}",pct(a['pct']),f"{a['ppg']:.1f}",a['titles'],a['po'],a['last']] for t in order for a in [ALL[t]]],'tight')
def place(y,t):
    r=TS.get((y,t))
    if not r: return ''
    f=r['finish']
    return f"{r['rw']}–{r['rl']}" if not f else '👑' if f==1 else '🚽' if f==8 else str(f)
finishes=grid(['Manager']+[f"’{y%100:02d}" if isinstance(y,int) else f'’{str(y)[2:]}' for y in years],[[e(t)]+[place(y,t) for y in years] for t in order],'tight')
H=collections.Counter()
for r in TG: H[r['team'],r['opp'],r['win']]+=1
h2h=grid(['']+[e(t) for t in order],[[e(t)]+['—' if t==o or not (H[t,o,1]+H[t,o,0]) else f'{H[t,o,1]}-{H[t,o,0]}' for o in order] for t in order],'tight h2h')
wins=[r for r in TG if r['win']]
league='<h1 class="page">League</h1>'+panels([
 ('Champions',card('Champions by season',champions)),
 ('Standings',card('All-time standings',standings,'PO is playoff appearances.')),
 ('Finishes',card('Final place by season',finishes,'Swipe sideways for more years. 2026 shows the record so far.')),
 ('Head-to-head',card('Head-to-head',h2h,"Read across a manager's row. Wins come first.")),
 ('High scores',card('Highest scores',pts_rows(sorted(TG,key=lambda r:-r['pf'])[:10]))),
 ('Low scores',card('Lowest scores',pts_rows(sorted(TG,key=lambda r:r['pf'])[:10]))),
 ('Blowouts',card('Biggest blowouts',margin_rows(sorted(wins,key=lambda r:r['pa']-r['pf'])[:10]))),
 ('Nail-biters',card('Closest games',margin_rows(sorted(wins,key=lambda r:r['pf']-r['pa'])[:10])))],'','league')
start=[r for r in P if r['slot'] not in('Bench','IR')]

# players
pyears=[]
for y in (2026,2025):
    wk=collections.defaultdict(list)
    for r in P:
        if r['year']==y: wk[r['manager'],r['week']].append(r)
    tot=collections.defaultdict(lambda:collections.Counter())
    for (m,w),rows in wk.items():
        act=0
        for r in rows:
            if r['slot'] not in('Bench','IR'): tot[m][r['slot']]+=r['points'];act+=r['points']
        pool=sorted([r for r in rows if r['slot']!='IR'],key=lambda r:-r['points']);used=[];best=0
        for pos,n in dict(QB=1,RB=2,WR=2,TE=1,K=1,**{'D/ST':1}).items():
            for r in [r for r in pool if r['position']==pos][:n]: used.append(id(r));best+=r['points']
        fx=next((r for r in pool if id(r) not in used and r['position'] in('RB','WR','TE')),None)
        if fx: best+=fx['points']
        tot[m]['Total']+=act;tot[m]['Left']+=best-act
    sl=['QB','RB','WR','TE','FLEX','K','D/ST','Total','Left']
    gp=collections.Counter(m for (m,w) in wk)
    hd=['Manager','QB','RB','WR','TE','FX','K','DST','Total','Bench','Coach']
    def coach(T,B): return f'<b class="coach">{100*T/(T+B):.1f}%</b>'
    def ptable(div,fmt):
        ms=sorted(tot,key=lambda m:-tot[m]['Total']/div(m))
        rows=[[e(m)]+[fmt(tot[m][s]/div(m)) for s in sl]+[coach(tot[m]['Total'],tot[m]['Left'])] for m in ms]
        rows.append(['Avg']+[fmt(sum(tot[m][s]/div(m) for m in ms)/len(ms)) for s in sl]+[coach(sum(tot[m]['Total'] for m in ms),sum(tot[m]['Left'] for m in ms))])
        return grid(hd,rows,'tight mini sortable',['']*len(ms)+['avg'])
    bypos=panels([('Total',ptable(lambda m:1,n0)),('Per game',ptable(lambda m:gp[m],lambda v:f'{v:.1f}'))],'sub','ppg')
    best=sorted([r for r in start if r['year']==y],key=lambda r:-r['points'])[:10]
    weeks=grid(['Points','Player','Week'],[[f"<b>{f2(r['points'])}</b>",two(r['player'],f"{r['manager']} · {r['position']}"),r['week']] for r in best])
    pyears.append((str(y),panels([('By position',card(f'{y} starter points by position',bypos+'<p class="note">🎯 <b>Coach</b> measures how well a manager sets their lineup. It is the points their starters scored divided by the points the best possible lineup from their roster would have scored that week (1 QB, 2 RB, 2 WR, 1 TE, 1 FLEX, 1 K, 1 D/ST, not counting IR). 100% means the best lineup every week.</p>','FX is FLEX. Bench is points left on the bench. Tap a column to sort.')),('Best weeks',card(f'{y} best player weeks',weeks))],'sub','pview')))
def agg(rows,key):
    c=collections.defaultdict(float)
    for r in rows: c[key(r)]+=r['points']
    return c
# The league drafts offline, so ESPN's pick order is wrong. Real snake order by year:
ORDER={2026:['Jack','Kevin','Pat Sr','Patrick','Mikey','Mike','Aidan','Owen'],
       2024:['Kevin','Mike','Pat Sr','Jack','Aidan','Patrick','Owen','Mikey']}
draft_years=sorted({int(x[0]) for x in DR},reverse=True)
def draft_key(y): return 'draft' if y==draft_years[0] else f'draft-{y}'
def draft_chips(active):
    items=[(draft_key(y),f'{y} results') for y in draft_years]+[('draft-orders','Draft orders')]
    return '<div class="chips sub">'+''.join(f'<a href="#{k}"'+(' aria-current="true"' if k==active else '')+f'>{n}</a>' for k,n in items)+'</div>'
drafts={}
for dy in draft_years:
    started=agg([r for r in start if r['year']==dy],lambda r:(r['player'],r['manager']))
    season=agg([r for r in P if r['year']==dy],lambda r:r['player'])
    picks=[(int(x[1]),x[4],x[5],x[6]) for x in DR if int(x[0])==dy]
    o=ORDER.get(dy)
    slot=lambda rd,m:o.index(m)+1 if rd%2 else len(o)-o.index(m)
    picks=sorted(picks,key=(lambda x:(x[0],slot(x[0],x[1]))) if o else (lambda x:(x[0],x[1])))
    body=''
    for rd in sorted({x[0] for x in picks}):
        rows=''.join('<tr>'+(f'<td>{rd}.{slot(rd,m)}</td>' if o else '')+f'<td>{e(n)}<small>{e(m)} · {e(pos)}</small></td><td>{f2(season.get(n,0))}</td><td>{f2(started.get((n,m),0))}</td></tr>' for r_,m,n,pos in picks if r_==rd)
        body+='<details'+(' open' if rd==1 else '')+f'><summary>Round {rd}</summary><div class="sc"><table class="board"><tr>'+('<th>Pick</th>' if o else '')+'<th>Player</th><th>Points</th><th>Started</th></tr>'+rows+'</table></div></details>'
    note=('Snake draft. ' if o else 'Pick order for this draft is missing, so each round is listed by manager. ')+(f'Points through week {LAST}. ' if dy==2026 else '')+'Points counts all weeks on any league roster. Started counts weeks in the drafter\'s lineup. Tap a round to open it.'
    drafts[draft_key(dy)]=draft_chips(draft_key(dy))+card(f'{dy} draft',body,note)
oy=sorted(set(ORDER)|set(draft_years),reverse=True)
drafts['draft-orders']=draft_chips('draft-orders')+card('First-round order by year',table(['Pick']+oy,[[i+1]+[ORDER[y][i] if y in ORDER else 'Missing' for y in oy] for i in range(8)]),'Snake draft: the order reverses every other round.')
NFL=[l.split() for l in '''2026 20.46 15.44 11.54 8.74 9.80 8.11
2025 19.71 14.39 10.63 7.91 9.78 8.35
2024 21.49 14.87 10.98 7.95 9.74 8.38
2023 19.61 13.31 11.77 7.79 8.92 8.80
2022 20.98 13.11 11.10 7.90 8.67 8.66
2021 21.18 14.06 11.62 9.13 9.07 8.40
2020 23.16 14.26 11.69 8.81 9.27 8.34
2019 20.71 14.54 10.96 8.98 8.52 9.66
2018 21.24 15.12 12.41 8.51 8.86 8.73
2017 18.89 13.33 10.42 7.91 10.08 10.21
2016 19.88 14.48 10.86 7.83 9.12 8.89
2015 20.42 11.87 12.39 9.94 8.98 9.66
2014 19.67 13.63 12.65 9.29 9.13 9.66
2013 19.39 13.80 12.15 9.43 9.66 10.63'''.split('\n')]
nfl=card('NFL points per game by position',table(['Season','QB','RB','WR','TE','K','D/ST'],NFL),"Top 8 QBs, 16 RBs, 16 WRs, 8 TEs, 8 kickers and 8 defenses per season, regular season only (2026 through week 13), scored with the league's 2026 rules. From nflverse data. Defense scores are close estimates.")

slots=['QB','RB','WR','TE','FLEX','K','D/ST'];col=dict(QB=1,RB=2,WR=3,TE=4,K=5,**{'D/ST':6})
def avg(y,m,s):
    v=[r['points'] for r in start if r['year']==y and r['slot']==s and (m is None or r['manager']==m)]
    return sum(v)/len(v) if v else None
views={}
for t in teams:
    a=ALL[t]
    mine=sorted([r for r in TG if r['team']==t],key=lambda r:-r['pf'])
    out=picker(t)+f'<h1 class="page">{e(t)}</h1>'+tiles([('Record',f"{a['w']}–{a['l']}"),('Win rate',pct(a['pct'])),('Pts/game',f"{a['ppg']:.1f}"),('Best score',f2(mine[0]['pf'])),('👑 Titles',a['titles']),('Playoffs',a['po']),('🚽 Toilet bowls',a['last']),('Total points',n0(a['pf']))],'four')
    rows=[];cls=[]
    for y in reversed(years):
        r=TS.get((y,t))
        if not r: continue
        cls.append({1:'first',8:'last'}.get(r['finish'],''))
        rows.append([y,finish(r['finish']) if r['finish'] else 'Live',f"{r['w']}–{r['l']}",pct(r['w']/(r['w']+r['l'])),f2(r['pf'])])
    season=card('Season by season',grid(['Season','Finish','Record','Win %','Points'],rows,'tight',cls),'Includes playoff and bowl games, except 2023 and 2024 (regular season only).')
    hh=sorted([(o,H[t,o,1],H[t,o,0]) for o in teams if o!=t and H[t,o,1]+H[t,o,0]],key=lambda r:-r[1]/(r[1]+r[2]))
    rivals=card('Head-to-head',grid(['Opponent','Record','Win %'],[[e(o),f'{w}–{l}',pct(w/(w+l))] for o,w,l in hh]))
    games=panels([('Best',card('Best games',pts_rows(mine[:5]))),('Worst',card('Worst games',pts_rows(mine[-5:][::-1])))],'sub','bw')
    items=[('Seasons',season),('Rivals',rivals),('Games',games)]
    py=[y for y in (2026,2025) if any(r['manager']==t and r['year']==y for r in start)]
    if py:
        pos=[];top=[]
        for y in py:
            nr=next(r for r in NFL if r[0]==str(y))
            pos.append((str(y),card(f'{y} average per starter',table(['Slot',t,'League','NFL'],[[x,f2(avg(y,t,x)),f2(avg(y,None,x)),nr[col[x]] if x in col else '—'] for x in slots]),'NFL is the top players at each position, picked with hindsight.')))
            c=collections.defaultdict(lambda:[0,0,''])
            for r in start:
                if r['manager']==t and r['year']==y: c[r['player']][0]+=r['points'];c[r['player']][1]+=1;c[r['player']][2]=r['position']
            top.append((str(y),card(f'{y} top starters',grid(['Player','Starts','Points'],[[two(n,p),k,f2(v)] for n,(v,k,p) in sorted(c.items(),key=lambda x:-x[1][0])[:10]]))))
        items+=[('Positions',panels(pos,'sub','myear')),('Players',panels(top,'sub','myear'))]
    views[slug(t)]=out+panels(items,'','manager')

# managers overview
glance=grid(['Manager','Record','Win %','Points','Avg'],[[f'<a href="#{slug(t)}">{e(t)}</a><small>{a["seasons"]} yrs · 👑{a["titles"]} 🚽{a["last"]}</small>',f"{a['w']}–{a['l']}",pct(a['pct']),n0(a['pf']),f"{a['ppg']:.1f}"] for t in order for a in [ALL[t]]],'tight')
managers=picker(None)+card('All-time at a glance',glance,'Avg is points per game. 2023 and 2024 count the regular season only.')


# random facts, rebuilt from the data every update
FACTS=[]
def F(x): FACTS.append(x)
def g(r): return f"{r['team']} ({f2(r['pf'])}, week {r['week']} of {r['year']})"
hi=max(TG,key=lambda r:r['pf']);lo=min(TG,key=lambda r:r['pf'])
F(f"The highest score in league history is {f2(hi['pf'])}, by {hi['team']} in week {hi['week']} of {hi['year']}. {hi['opp']} is still recovering.")
F(f"The lowest score ever is {f2(lo['pf'])}, by {lo['team']} in week {lo['week']} of {lo['year']}. Rumor has it the lineup was set by a golden retriever.")
bl=max(wins,key=lambda r:r['pf']-r['pa'])
F(f"The biggest blowout ever: {bl['team']} beat {bl['opp']} by {f2(bl['pf']-bl['pa'])} in week {bl['week']} of {bl['year']}. Thoughts and prayers.")
cl=min(wins,key=lambda r:r['pf']-r['pa'])
F(f"The closest game ever: {cl['team']} beat {cl['opp']} by {f2(cl['pf']-cl['pa'])} points in week {cl['week']} of {cl['year']}. Closer than a photo finish.")
hl=max([r for r in TG if not r['win']],key=lambda r:r['pf'])
F(f"{hl['team']} scored {f2(hl['pf'])} in week {hl['week']} of {hl['year']} and still lost to {hl['opp']}. Football is cruel.")
lw=min(wins,key=lambda r:r['pf'])
F(f"{lw['team']} won a game with just {f2(lw['pf'])} points in week {lw['week']} of {lw['year']}. Sometimes it's better to be lucky than good.")
tb=max(teams,key=lambda t:ALL[t]['last'])
F(f"{tb} has lost the Toilet Bowl {ALL[tb]['last']} times. At this point the trophy should just live at his house.")
nolast=[t for t in teams if ALL[t]['last']==0 and ALL[t]['seasons']>=5]
if nolast: F(f"{' and '.join(nolast)} {'have' if len(nolast)>1 else 'has'} never lost a Toilet Bowl. Smug, but earned.")
nt=[t for t in teams if ALL[t]['titles']==0 and ALL[t]['seasons']>=5]
for t in nt: F(f"{t} has played {ALL[t]['seasons']} seasons without a title. Patience is a virtue. So is drafting better.")
bw=max(teams,key=lambda t:ALL[t]['pct']);ww=min(teams,key=lambda t:ALL[t]['pct'])
F(f"{bw} has the best all-time win rate at {pct(ALL[bw]['pct'])}.")
if ALL[ww]['pct']<.5: F(f"{ww} wins {pct(ALL[ww]['pct'])} of the time. A coin flip would win 50%. Just saying.")
F(f"The league has played {len(G):,} games on record and scored {n0(sum(r['pf'] for r in TG))} points. That's a lot of Sundays.")
F(f"{len([t for t in teams if ALL[t]['titles']])} different managers have won a title. Parity, or everyone's equally mediocre? You decide.")
pairs=[(t,o,H[t,o,1],H[t,o,0]) for t in teams for o in teams if t<o and H[t,o,1]+H[t,o,0]>=10]
t,o,w,l=max(pairs,key=lambda p:abs(p[2]-p[3])/(p[2]+p[3]))
if l>w: t,o,w,l=o,t,l,w
F(f"{t} owns {o}, {w}–{l} all-time head-to-head. {o} might want to avoid eye contact at Thanksgiving.")
t,o,w,l=max(pairs,key=lambda p:p[2]+p[3])
if l>w: t,o,w,l=o,t,l,w
F(f"The most-played rivalry is {t} vs {o}: {w+l} games, and {t} leads {w}–{l}.")
seas=[v for v in TS.values() if v['year'] not in (2023,2024)]
bs=max(seas,key=lambda r:r['pf'])
F(f"The most points in a season is {f2(bs['pf'])}, by {bs['team']} in {bs['year']}.")
rep=[(y,t) for (y,t),v in TS.items() if v['finish']==1 and TS.get((y-1,t),{}).get('finish')==1]
for y,t in rep: F(f"{t} won back-to-back titles in {y-1} and {y}. Insufferable, probably.")
drop=[(y,t) for (y,t),v in TS.items() if v['finish']==8 and TS.get((y-1,t),{}).get('finish')==1]
for y,t in drop: F(f"{t} won the title in {y-1}, then lost the Toilet Bowl in {y}. From penthouse to porta-potty.")
up=[(y,t) for (y,t),v in TS.items() if v['finish']==1 and TS.get((y-1,t),{}).get('finish')==8]
for y,t in up: F(f"{t} lost the Toilet Bowl in {y-1}, then won the whole thing in {y}. Redemption arcs are real.")
# coach score and bench points, latest player season
cy=max(r['year'] for r in P)
wk2=collections.defaultdict(list)
for r in P:
    if r['year']==cy: wk2[r['manager'],r['week']].append(r)
act=collections.Counter();best=collections.Counter()
for (m,w),rows in wk2.items():
    act[m]+=sum(r['points'] for r in rows if r['slot'] not in('Bench','IR'))
    pool=sorted([r for r in rows if r['slot']!='IR'],key=lambda r:-r['points']);used=[];b=0
    for pos,n in dict(QB=1,RB=2,WR=2,TE=1,K=1,**{'D/ST':1}).items():
        for r in [r for r in pool if r['position']==pos][:n]: used.append(id(r));b+=r['points']
    fx=next((r for r in pool if id(r) not in used and r['position'] in('RB','WR','TE')),None)
    best[m]+=b+(fx['points'] if fx else 0)
cs={m:act[m]/best[m] for m in act}
hi_c=max(cs,key=cs.get);lo_c=min(cs,key=cs.get);left=max(act,key=lambda m:best[m]-act[m])
F(f"{hi_c} has the best coach score in {cy} at {pct(cs[hi_c])}. Actually reads the injury report.")
F(f"{lo_c} has the worst coach score in {cy} at {pct(cs[lo_c])}. The bench is for sitting, not for scoring.")
F(f"{left} has left {n0(best[left]-act[left])} points on the bench in {cy}. That's about {(best[left]-act[left])/(act[left]/len([1 for (m,w) in wk2 if m==left])):.0f} weeks of his scoring, just sitting there.")
bp=max([r for r in start if r['year']==cy],key=lambda r:r['points'])
F(f"The best player week of {cy}: {bp['player']} put up {f2(bp['points'])} for {bp['manager']} in week {bp['week']}.")
bb=max([r for r in P if r['year']==cy and r['slot']=='Bench'],key=lambda r:r['points'])
F(f"In week {bb['week']} of {cy}, {bb['manager']} benched {bb['player']}, who scored {f2(bb['points'])}. Bold strategy.")
dy=max(int(x[0]) for x in DR)
seasonpts=agg([r for r in P if r['year']==dy],lambda r:r['player'])
r1=[x for x in DR if int(x[0])==dy and int(x[1])<=2]
bust=min(r1,key=lambda x:seasonpts.get(x[5],0));steal=max([x for x in DR if int(x[0])==dy and int(x[1])>=8],key=lambda x:seasonpts.get(x[5],0))
F(f"{bust[4]} spent an early {dy} pick on {bust[5]}, who has {f2(seasonpts.get(bust[5],0))} points on league rosters. Hindsight is 20/20, but still.")
F(f"Steal of the {dy} draft: {steal[4]} took {steal[5]} in round {steal[1]}, and he has {f2(seasonpts.get(steal[5],0))} points on league rosters.")

# streaks (within a season, since some seasons have gaps in the data)
runs=[]
for t in teams:
    for y in years:
        gs=sorted([r for r in TG if r['team']==t and r['year']==y],key=lambda r:r['week'])
        i=0
        while i<len(gs):
            j=i
            while j+1<len(gs) and gs[j+1]['win']==gs[i]['win']: j+=1
            runs.append(dict(team=t,year=y,win=gs[i]['win'],n=j-i+1,a=gs[i]['week'],b=gs[j]['week'],live=(y==years[-1] and j==len(gs)-1)))
            i=j+1
for w in (1,0):
    top=max(r['n'] for r in runs if r['win']==w)
    best=[r for r in runs if r['win']==w and r['n']==top]
    who=' and '.join(f"{r['team']} ({r['year']}, weeks {r['a']}–{r['b']})" for r in best)
    if w: F(f"The longest winning streak on record is {top} straight games, by {who}. Unstoppable, briefly.")
    else: F(f"The longest losing streak on record is {top} straight games, by {who}. Someone check on {'him' if len(best)==1 else 'them'}.")
for r in runs:
    if r['live'] and r['n']>=3:
        F(f"{r['team']} has {'won' if r['win'] else 'lost'} {r['n']} straight in {r['year']}. "+("Somebody stop him." if r['win'] else "Rock bottom has a basement."))
# more draft facts
dp=[x for x in DR if int(x[0])==dy]
o=ORDER.get(dy)
def pk(x): return f"pick {x[1]}.{o.index(x[4])+1 if int(x[1])%2 else len(o)-o.index(x[4])}" if o and x[4] in o else f"round {x[1]}"
first=min(dp,key=lambda x:(int(x[1]),(o.index(x[4]) if o and x[4] in o else 0)))
if o: F(f"With the first pick of the {dy} draft, {first[4]} took {first[5]}. He has {f2(seasonpts.get(first[5],0))} points on league rosters.")
r1b=max([x for x in dp if int(x[1])==1],key=lambda x:seasonpts.get(x[5],0))
if r1b is not first: F(f"Best first-round pick of {dy}: {r1b[4]} took {r1b[5]} ({pk(r1b)}), now at {f2(seasonpts.get(r1b[5],0))} points.")
else: F(f"{first[5]} went first overall in {dy} and has been the best first-rounder since. Sometimes the obvious pick is obvious for a reason.")
st=agg([r for r in start if r['year']==dy],lambda r:(r['player'],r['manager']))
dsc={m:sum(st.get((x[5],m),0) for x in dp if x[4]==m) for m in {x[4] for x in dp}}
bm=max(dsc,key=dsc.get);wm=min(dsc,key=dsc.get)
F(f"Best {dy} draft: {bm}'s draft picks have scored {n0(dsc[bm])} points in his starting lineup, the most in the league.")
F(f"Worst {dy} draft: {wm}'s draft picks have scored just {n0(dsc[wm])} points in his starting lineup. The waiver wire thanks him for his business.")
onr={r['player'] for r in P if r['year']==dy}
gone=[x for x in dp if x[5] not in onr]
if gone: F(f"{len(gone)} of the {dy} draft picks were gone before week 1: "+', '.join(f"{x[5]} ({x[4]}, round {x[1]})" for x in gone)+". A cup of coffee, without the coffee.")
k=min([x for x in dp if x[6]=='K'],key=lambda x:int(x[1]))
F(f"The first kicker off the board in {dy} was {k[5]}, taken by {k[4]} in round {k[1]}. Nobody is ever in a hurry to draft a kicker.")
pos=collections.Counter((x[4],x[6]) for x in dp)
(m,p_),n=max(pos.items(),key=lambda kv:kv[1])
F(f"{m} drafted {n} {p_}s in {dy}. Committed to the bit.")
# home
done=[y for y in years if any(TS.get((y,t),{}).get('finish')==1 for t in teams)]
champ=next(t for t in teams if TS.get((done[-1],t),{}).get('finish')==1)
trophy=sorted(teams,key=lambda t:(-ALL[t]['titles'],ALL[t]['last'],t))
home=('<div class="hero"><h1>Feelendown FFL</h1>'
 f'<div class="years">{years[0]} – {years[-1]} · {len(years)} seasons</div>'
 "<p>Our league's record book: champions, toilet bowls, rivalries, drafts and every manager's history.</p>"
 f'<a class="champ" href="#{slug(champ)}"><span>👑</span><span><small>{done[-1]} champion</small><b>{e(champ)}</b></span></a></div>'
 +'<section class="fact"><div id="fact">Want some league trivia? Tap the button.</div><button type="button" id="factbtn">🎲 Random fact</button></section>'+'<div class="links">'+''.join(f'<a href="#{k}"><i>{i}</i>{n}</a>' for k,i,n in [('managers','👤','Managers'),('league','🏆','League'),('scoring','🏈','Scoring'),('draft','📋','Draft')])+'</div>'
 +card('Trophy case',grid(['Manager','Titles','Toilet bowls'],[[f'<a href="#{slug(t)}">{e(t)}</a>',"👑"*ALL[t]["titles"] or "—","🚽"*ALL[t]["last"] or "—"] for t in trophy]))
 +tiles([('Seasons',len(years)),('Managers',len(teams)),('Games',f'{len(G):,}'),('Champions',sum(ALL[t]['titles']>0 for t in teams))],'four')
 +f'<p class="foot">Through {years[-1]} week {LAST}. Updated {STAMP}. 2023 weekly scores stop after week 9, 2024 has final standings only, and player data covers 2025 and 2026. Tap any column header to sort a table.</p>')
scoring='<h1 class="page">Scoring</h1>'+panels(pyears+[('NFL averages',nfl.replace('<table>','<table class="tight">'))],'seg','pyear')
views=dict(home=home,managers=managers,league=league,scoring=scoring,**drafts,**views)
css="""
:root{--bg:#eef1ee;--card:#fff;--fg:#17201b;--mut:#5f6b63;--line:#e2e7e2;--accent:#1d6b47;--deep:#0f3d2a;--gold:#fbefc4;--flush:#f8e1d9;--shadow:0 1px 3px rgba(15,40,28,.09),0 4px 14px rgba(15,40,28,.05)}
@media(prefers-color-scheme:dark){:root{--bg:#101512;--card:#1a211d;--fg:#e9efea;--mut:#9aa89f;--line:#2b3630;--accent:#72cfa0;--deep:#0c2e20;--gold:#3d3516;--flush:#40241d;--shadow:none}}
*{box-sizing:border-box}[hidden]{display:none!important}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif}
header{background:var(--deep);position:sticky;top:0;z-index:5;box-shadow:0 2px 10px rgba(0,0,0,.18)}
header nav{max-width:44rem;margin:auto;display:flex;justify-content:space-between;overflow-x:auto;padding:0 4px}
header a{padding:13px 8px;color:#bcd6c8;text-decoration:none;white-space:nowrap;font-weight:600;font-size:.9rem}
header a[aria-current]{color:#fff;box-shadow:inset 0 -3px #f2c94c}
main{max-width:44rem;margin:auto;padding:12px}a{color:var(--accent)}
h1.page{font:800 1.7rem/1.2 Georgia,serif;margin:12px 2px 10px}h2{font-size:1.02rem;margin:0 0 8px}p{color:var(--mut);font-size:.8rem;margin:0 0 8px}
section{background:var(--card);border-radius:14px;padding:12px 10px;margin-bottom:12px;box-shadow:var(--shadow);min-width:0}
.sc{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.86rem;font-variant-numeric:tabular-nums}
th,td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}th{color:var(--mut);font-weight:600;font-size:.72rem;text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:0}td:first-child,th:first-child{position:sticky;left:0;background:var(--card);font-weight:600}
td small{display:block;color:var(--mut);font-weight:400;font-size:.72rem;white-space:normal}
table.tight{font-size:.8rem}.tight th,.tight td{padding:6px 4px}table.mini{font-size:.7rem}.mini th,.mini td{padding:7px 1.5px}.mini th{letter-spacing:0;font-size:.6rem;text-transform:none}.mini td:first-child{max-width:4.2rem;overflow:hidden;text-overflow:ellipsis}
.h2h{font-size:.72rem}.h2h th{text-transform:none;font-size:.7rem;white-space:normal;letter-spacing:0}
th{cursor:pointer;user-select:none}th.up::after{content:"▲";font-size:.55rem}th.dn::after{content:"▼";font-size:.55rem}
tr.avg td{background:var(--line);font-weight:700}b.coach{background:var(--gold);border-radius:4px;padding:1px 2px}
tr.first td{background:var(--gold)}tr.last td{background:var(--flush)}
.bar{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.bar button{font:600 .84rem system-ui,sans-serif;padding:8px 12px;border:0;border-radius:99px;background:var(--card);color:var(--fg);box-shadow:var(--shadow);cursor:pointer}
.bar button[aria-pressed=true]{background:var(--accent);color:var(--card)}
.seg>.bar{background:var(--line);border-radius:12px;padding:3px;gap:3px;flex-wrap:nowrap}.seg>.bar button{flex:1;border-radius:9px;background:none;box-shadow:none}.seg>.bar button[aria-pressed=true]{background:var(--deep);color:#fff}
.sub>.bar button{padding:5px 12px;box-shadow:none;border:1px solid var(--line)}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:12px}
.tiles div{background:var(--card);border-radius:12px;padding:9px 3px;text-align:center;box-shadow:var(--shadow)}.tiles b{display:block;font:700 1.05rem Georgia,serif}.tiles small{display:block;color:var(--mut);font-size:.66rem}
.picker{display:grid;grid-template-columns:repeat(5,1fr);gap:5px;margin-bottom:6px}
.picker a{padding:8px 2px;text-align:center;border-radius:10px;background:var(--card);color:var(--fg);text-decoration:none;font-size:.8rem;font-weight:600;box-shadow:var(--shadow)}
.picker a.old{color:var(--mut);font-weight:400;font-style:italic}.picker a[aria-current]{background:var(--accent);color:var(--card)}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chips.sub{margin:4px 0 12px}.chips a{padding:8px 12px;border-radius:99px;background:var(--card);color:var(--fg);text-decoration:none;font-weight:600;font-size:.84rem;box-shadow:var(--shadow)}.chips a[aria-current]{background:var(--accent);color:var(--card)}
details{border-bottom:1px solid var(--line)}summary{padding:11px 4px;cursor:pointer;font-weight:600}details .sc{margin-bottom:10px}
.board td,.board th{white-space:normal}
.hero{background:linear-gradient(150deg,#0f3d2a,#1d6b47);color:#fff;border-radius:18px;padding:20px 16px;text-align:center;margin-bottom:12px}
.hero h1{font:800 2.3rem/1.1 Georgia,serif;margin:0}.hero .years{color:#f2c94c;font-weight:700;margin-top:4px}.hero p{color:#d5e6dc;font-size:.9rem;margin:8px auto 14px;max-width:30rem}
.champ{display:inline-flex;gap:12px;align-items:center;background:rgba(255,255,255,.12);border:1px solid rgba(242,201,76,.6);border-radius:14px;padding:8px 22px;color:#fff;text-decoration:none;text-align:left}
.champ>span:first-child{font-size:2rem}.champ small{display:block;color:#d5e6dc}.champ b{font:700 1.4rem Georgia,serif}
.links{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:12px}
.links a{background:var(--card);border-radius:12px;padding:9px 0;text-align:center;text-decoration:none;color:var(--fg);font-size:.72rem;font-weight:600;box-shadow:var(--shadow)}.links i{display:block;font-style:normal;font-size:1.3rem}
.foot{margin-top:8px}.fact{text-align:center;padding:14px}#fact{font-size:.95rem;min-height:3.6em;display:flex;align-items:center;justify-content:center;margin-bottom:10px}#fact.pop{animation:pop .35s ease}@keyframes pop{from{opacity:0;transform:translateY(6px)}}#factbtn{font:700 .95rem system-ui,sans-serif;padding:10px 22px;border:0;border-radius:99px;background:#f2c94c;color:#17201b;cursor:pointer;box-shadow:var(--shadow)}p.note{margin:10px 0 0;padding-top:10px;border-top:1px solid var(--line)}p.note b{color:var(--fg)}
"""
js="""var views=document.querySelectorAll('.view'),nav=document.querySelectorAll('header a'),picked={};
function pick(p,i){[].forEach.call(p.children[0].children,function(b,j){b.setAttribute('aria-pressed',i===j)});[].forEach.call(p.children,function(c,j){if(j)c.hidden=j-1!==i})}
document.querySelectorAll('.bar button').forEach(function(b){b.onclick=function(){var p=b.parentNode.parentNode;picked[p.dataset.g]=b.textContent;pick(p,[].indexOf.call(b.parentNode.children,b))}});
function show(){var k=location.hash.slice(1);if(!document.getElementById('v-'+k))k='home';
views.forEach(function(v){v.hidden=v.id!=='v-'+k});var top=k.indexOf('m-')===0?'managers':k.indexOf('draft')===0?'draft':k;
document.getElementById('v-'+k).querySelectorAll('.panels').forEach(function(p){var i=[].map.call(p.children[0].children,function(b){return b.textContent}).indexOf(picked[p.dataset.g]);if(i>=0)pick(p,i)});
nav.forEach(function(a){if(a.hash==='#'+top)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});window.scrollTo(0,0)}
document.querySelectorAll('table').forEach(function(t){var hs=t.rows[0].cells;[].forEach.call(hs,function(h,i){h.onclick=function(){
var rows=[].slice.call(t.rows,1),avg=rows.filter(function(r){return r.classList.contains('avg')}),body=rows.filter(function(r){return !r.classList.contains('avg')});
function k(r){var c=r.cells[i];if(!c)return null;var v=(c.childNodes[0]||c).textContent.trim(),m=v.replace(/,/g,'').match(/-?\\d+(\\.\\d+)?/);return m?parseFloat(m[0]):(v==='—'||v===''?null:v.toLowerCase())}
var nums=body.filter(function(r){return typeof k(r)==='number'}).length,num=nums*2>=body.length;
var was=h.classList.contains('up')?'up':h.classList.contains('dn')?'dn':'',up=was?was==='dn':(!num||/^(Finish|Pick|Round)$/.test(h.textContent));
[].forEach.call(hs,function(x){x.classList.remove('up','dn')});
body.sort(function(a,b){var x=k(a),y=k(b);if(x===null||y===null)return (x===null)-(y===null);if(typeof x!==typeof y)return typeof x==='number'?-1:1;return (x<y?-1:x>y?1:0)*(up?1:-1)});
h.classList.add(up?'up':'dn');body.concat(avg).forEach(function(r){r.parentNode.appendChild(r)})}})});
var FACTS=__FACTS__,last=-1;document.getElementById('factbtn').onclick=function(){var i;do{i=Math.floor(Math.random()*FACTS.length)}while(i===last&&FACTS.length>1);last=i;var f=document.getElementById('fact');f.textContent=FACTS[i];f.classList.remove('pop');void f.offsetWidth;f.classList.add('pop')};
addEventListener('hashchange',show);show();"""
js=js.replace('__FACTS__',json.dumps(FACTS).replace('</','<\\/'))
menu=[('home','Home'),('managers','Managers'),('league','League'),('scoring','Scoring'),('draft','Draft')]
page=('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Feelendown FFL</title><meta name="claude:search" content="A fantasy football league history site with a home page, manager pages, standings, player stats and draft results. Readers switch between sections using the top menu and section buttons."><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><style>'+css+'</style></head><body><header><nav>'
 +''.join(f'<a href="#{k}">{n}</a>' for k,n in menu)+'</nav></header><main>'+''.join(f'<div class="view" id="v-{k}" hidden>{v}</div>' for k,v in views.items())+'</main><script>'+js+'</script></body></html>')
open(OUT,'w').write(page)

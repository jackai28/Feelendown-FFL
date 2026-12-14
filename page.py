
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
champs=[]
for y in reversed(years):
    ts=[v for k,v in TS.items() if k[0]==y]
    at=lambda n:next((r['team'] for r in ts if r['finish']==n),'—')
    top=max(ts,key=lambda r:r['rpf'])
    champs.append([y if any(r['finish'] for r in ts) else f'{y} (in progress)',at(1),at(2),at(3),at(8),top['team'],f2(top['rpf'])])
order=sorted(teams,key=lambda t:-ALL[t]['pct'])
standings=[[t,a['seasons'],a['w'],a['l'],f"{a['pct']:.3f}",f2(a['ppg']),f2(a['pf']),a['titles'],a['po'],a['last'],'—' if a['avg'] is None else f"{a['avg']:.1f}"] for t in order for a in [ALL[t]]]
finishes=[[t]+[(lambda r: '' if not r else r['finish'] or f"{r['rw']}–{r['rl']}")(TS.get((y,t))) for y in years] for t in order]
H=collections.Counter()
for r in TG: H[r['team'],r['opp'],r['win']]+=1
h2h=[[t]+['—' if t==o or not (H[t,o,1]+H[t,o,0]) else f'{H[t,o,1]}–{H[t,o,0]}' for o in order] for t in order]
def games(rows): return table(['Points','Manager','Opponent','Season','Week'],[[f2(r['pf']),r['team'],r['opp'],r['year'],r['week']] for r in rows])
def margins(rows): return table(['Margin','Winner','Loser','Score','Season','Week'],[[f2(r['pf']-r['pa']),r['team'],r['opp'],f"{r['pf']:.2f}–{r['pa']:.2f}",r['year'],r['week']] for r in rows])
wins=[r for r in TG if r['win']]
league=(card('Champions by season',table(['Season','Champion','Runner-up','3rd','Last','Top scorer','Their points'],champs))
 +card('All-time standings',table(['Manager','Seasons','W','L','Win %','Pts/game','Points','Titles','Playoffs','Last places','Avg finish'],standings))
 +card('Final place by season',table(['Manager']+years,finishes),'2026 shows the record so far.')
 +card('Head-to-head',table(['']+order,h2h),"Read across a manager's row. Wins come first.")
 +card('Highest scores',games(sorted(TG,key=lambda r:-r['pf'])[:10]))+card('Lowest scores',games(sorted(TG,key=lambda r:r['pf'])[:10]))
 +card('Biggest blowouts',margins(sorted(wins,key=lambda r:r['pa']-r['pf'])[:10]))+card('Closest games',margins(sorted(wins,key=lambda r:r['pf']-r['pa'])[:10])))

start=[r for r in P if r['slot'] not in('Bench','IR')]
# player sections
players=''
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
    players+=card(f'{y} starter points by position',table(['Manager']+sl[:-1]+['Left on bench'],[[m]+[f2(c[s]) for s in sl] for m,c in sorted(tot.items(),key=lambda x:-x[1]['Total'])]))
    best=sorted([r for r in start if r['year']==y],key=lambda r:-r['points'])[:10]
    players+=card(f'{y} best player weeks',table(['Points','Player','Pos','Manager','Week'],[[f2(r['points']),r['player'],r['position'],r['manager'],r['week']] for r in best]))
def agg(rows,key):
    c=collections.defaultdict(float)
    for r in rows: c[key(r)]+=r['points']
    return c
started=agg([r for r in start if r['year']==2025],lambda r:(r['player'],r['manager']))
season=agg([r for r in P if r['year']==2025],lambda r:r['player'])
draft=card('2025 draft',table(['Pick','Manager','Player','Pos','Started for drafter','Season total'],[[f'{r}.{p}',m,n,pos,f2(started.get((n,m),0)),f2(season.get(n,0))] for y,r,p,o,m,n,pos in DR]),'Season total counts all weeks on any league roster.')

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
mgr={}
for t in teams:
    a=ALL[t]
    tiles='<div class="tiles">'+''.join(f'<div><small>{k}</small><b>{v}</b></div>' for k,v in [('Record',f"{a['w']}–{a['l']}"),('Win rate',f"{a['pct']:.3f}"),('Titles',a['titles']),('Playoffs',a['po']),('Last places',a['last']),('Points per game',f2(a['ppg']))])+'</div>'
    s=f'<h2>{e(t)}</h2>'+tiles
    py=[y for y in (2026,2025) if any(r['manager']==t and r['year']==y for r in start)]
    for y in py:
        nr=next(r for r in NFL if r[0]==str(y))
        s+=card(f'{y} average per starter',table(['Slot',t,'League','NFL'],[[x,f2(avg(y,t,x)),f2(avg(y,None,x)),nr[col[x]] if x in col else '—'] for x in slots]),'The NFL column is the top players at each position, picked with hindsight.')
    s+=card('Season by season',table(['Season','Finish','W','L','Points'],[[y,r['finish'] or '—',r['w'],r['l'],f2(r['pf'])] for y in reversed(years) for r in [TS.get((y,t))] if r]),'2023 and 2024 are regular season only.')
    s+=card('Head-to-head',table(['Opponent','W','L'],sorted([[o,H[t,o,1],H[t,o,0]] for o in teams if o!=t and H[t,o,1]+H[t,o,0]],key=lambda r:r[2]-r[1])))
    mine=sorted([r for r in TG if r['team']==t],key=lambda r:-r['pf'])
    s+=card('Best games',games(mine[:5]))+card('Worst games',games(mine[-5:][::-1]))
    for y in py:
        c=collections.defaultdict(lambda:[0,0,''])
        for r in start:
            if r['manager']==t and r['year']==y: c[r['player']][0]+=r['points'];c[r['player']][1]+=1;c[r['player']][2]=r['position']
        s+=card(f'{y} top starters',table(['Player','Pos','Starts','Points'],[[n,p,k,f2(v)] for n,(v,k,p) in sorted(c.items(),key=lambda x:-x[1][0])[:10]]))
    mgr[t]=s
tabs=[('league','League',league),('players','Players',players),('draft','Draft',draft),('nfl','NFL averages',nfl)]+[('m'+str(i),t,mgr[t]) for i,t in enumerate(teams)]
css='''
:root{--bg:#faf9f6;--card:#fff;--fg:#1c1b19;--mut:#6b675f;--line:#e4e1d8}
@media(prefers-color-scheme:dark){:root{--bg:#171614;--card:#201f1c;--fg:#eceae4;--mut:#a09c92;--line:#35332e}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif}
main{max-width:70rem;margin:auto;padding:16px}h1{font:400 2rem Georgia,serif;margin:8px 0}h2{font-size:1.1rem;margin:0 0 8px}
p{color:var(--mut);font-size:.85rem}nav{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0}
button{font:inherit;padding:6px 14px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);cursor:pointer}
button[aria-pressed=true]{background:var(--fg);color:var(--bg)}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin-bottom:12px;min-width:0}
.sc{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.85rem;font-variant-numeric:tabular-nums}
th,td{padding:5px 8px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}th{color:var(--mut);font-weight:600}
td:first-child,th:first-child{position:sticky;left:0;background:var(--card);font-weight:600}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:8px;margin-bottom:12px}
.tiles div{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}.tiles small{display:block;color:var(--mut)}.tiles b{font:400 1.6rem Georgia,serif}
'''
js="""var b=document.querySelectorAll('nav button');function show(k){b.forEach(function(x){x.setAttribute('aria-pressed',x.dataset.t===k)});document.querySelectorAll('.tab').forEach(function(p){p.hidden=p.id!==k});}
b.forEach(function(x){x.onclick=function(){show(x.dataset.t)}});show('league');"""
page=('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Feelendown FFL History</title><style>'+css+'</style></head><body><main><h1>Feelendown FFL History</h1><p>Scores 2013 through 2026 week '+str(LAST)+'. Updated '+STAMP+'. 2023 and 2024 weekly scores are incomplete: 2023 stops after week 9 and 2024 has final standings only. Player data covers 2025 and 2026.</p><nav>'
 +''.join(f'<button type="button" data-t="{k}">{e(n)}</button>' for k,n,_ in tabs)+'</nav>'+''.join(f'<div class="tab" id="{k}" hidden>{c}</div>' for k,_,c in tabs)+'</main><script>'+js+'</script></body></html>')
open(OUT,'w').write(page)

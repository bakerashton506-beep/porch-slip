"""Lists upcoming games for the morning stories: his teams, plus favorites of -200 or bigger."""
import json,subprocess,datetime as D
S='https://site.api.espn.com/apis/site/v2/sports/'
def get(u):
    for _ in range(3):
        try: return json.loads(subprocess.check_output(['curl','-sS','-m','25',u]))
        except Exception as e: err=e
    print('!! did not load',u,err); return {}
now=D.datetime.now(D.timezone.utc);et=now-D.timedelta(hours=5)
def days(n): return [(et+D.timedelta(days=i)).strftime('%Y%m%d') for i in range(n)]
P=[('football/college-football','&groups=80&limit=200',7),('football/nfl','',7),('baseball/college-baseball','&limit=400',1),('basketball/nba','',1),('hockey/nhl','',1),('basketball/mens-college-basketball','&groups=50&limit=400',1)]
for p,q,n in P:
    for d in days(n):
        for e in get(f'{S}{p}/scoreboard?dates={d}{q}').get('events',[]):
            c=e['competitions'][0]
            if e['status']['type']['state']!='pre': continue
            o=(c.get('odds') or [None])[0]; ml=(o or {}).get('moneyline',{}); h=ml.get('home',{}).get('close',{}).get('odds');a=ml.get('away',{}).get('close',{}).get('odds')
            f=lambda x:int(x) if x and x.lstrip('+-').isdigit() else 0
            mine=any(t['team']['displayName'] in('Pittsburgh Steelers','Georgia Tech Yellow Jackets') for t in c['competitors'])
            if not mine and (p.endswith('mens-college-basketball') or min(f(h),f(a))>-200): continue
            s=get(f'{S}{p}/summary?event={e["id"]}')
            ids=[str(t['team']['id']) for t in c['competitors']]
            nw=[(x['headline'],x.get('description','')) for x in (s.get('news') or {}).get('articles',[]) if any(str(k.get('teamId',''))in ids for k in x.get('categories',[]))][:5]
            print('## HIS TEAM' if mine else '##',p,e['id'],e['name'],e['date'],'| ML open/now home',ml.get('home',{}).get('open',{}).get('odds'),h,'away',ml.get('away',{}).get('open',{}).get('odds'),a,'|',(o or {}).get('details'),(o or {}).get('overUnder'),'|',[t['team']['abbreviation']+' '+(t.get('records') or [{}])[0].get('summary','') for t in c['competitors']],[n.get('headline') for n in c.get('notes',[])])
            for t in s.get('lastFiveGames',[]): print('  L5',t['team']['abbreviation'],[x.get('gameResult','')+' '+x.get('score','')+' '+x.get('opponent',{}).get('abbreviation','') for x in t.get('events',[])])
            for t in s.get('injuries',[]) or []: print('  INJ',t['team']['abbreviation'],[(i['athlete']['displayName'],i['status'],i['athlete'].get('position',{}).get('abbreviation')) for i in t.get('injuries',[])][:8])
            for x in nw: print('  NEWS',x)

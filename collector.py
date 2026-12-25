#!/usr/bin/env python3
"""TIPSTER AI public-data collector. Uses ESPN public endpoints; no API key.
Data is indicative, cached by GitHub Actions, and never treated as bookmaker odds.
"""
import json, os, time
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

BASE='https://site.api.espn.com/apis/site/v2/sports'
SOCCER={
 'Brasileirão':'soccer/bra.1',
 'Premier League':'soccer/eng.1',
 'La Liga':'soccer/esp.1',
 'Serie A italiana':'soccer/ita.1',
 'Bundesliga':'soccer/ger.1',
 'Ligue 1':'soccer/fra.1',
}
UTC=datetime.now(timezone.utc)

def get_json(url):
    req=Request(url, headers={'Accept':'application/json','User-Agent':'TIPSTER-AI/1.2 (scheduled public-data collector)'})
    with urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode('utf-8'))

def safe_get(url):
    try:
        return get_json(url), None
    except Exception as e:
        return None, str(e)[:240]

def team_name(c):
    t=c.get('team') or {}
    return t.get('displayName') or t.get('name') or 'Equipe não identificada'

def normalize_event(ev, league, sport):
    comp=(ev.get('competitions') or [{}])[0]
    competitors=comp.get('competitors') or []
    home=next((x for x in competitors if x.get('homeAway')=='home'), competitors[0] if competitors else {})
    away=next((x for x in competitors if x.get('homeAway')=='away'), competitors[1] if len(competitors)>1 else {})
    status=((ev.get('status') or comp.get('status') or {}).get('type') or {})
    venue=comp.get('venue') or {}
    return {
      'id':str(ev.get('id','')), 'sport':sport, 'league':league,
      'name':ev.get('name') or f"{team_name(home)} x {team_name(away)}",
      'date':ev.get('date'), 'status':status.get('description') or status.get('detail') or 'Status indisponível',
      'status_state':status.get('state','unknown'), 'completed':bool(status.get('completed')),
      'home':team_name(home), 'away':team_name(away),
      'home_score':home.get('score'), 'away_score':away.get('score'),
      'venue':venue.get('fullName'), 'neutral':bool(comp.get('neutralSite',False)),
    }

def walk_entries(obj):
    if isinstance(obj, dict):
        entries=obj.get('entries')
        if isinstance(entries,list) and entries and isinstance(entries[0],dict) and ('team' in entries[0] or 'stats' in entries[0]):
            return entries
        for v in obj.values():
            got=walk_entries(v)
            if got: return got
    elif isinstance(obj,list):
        for v in obj:
            got=walk_entries(v)
            if got: return got
    return []

def stat_value(entry, *names):
    stats=entry.get('stats') or []
    for s in stats:
        if str(s.get('name','')).lower() in [n.lower() for n in names] or str(s.get('abbreviation','')).lower() in [n.lower() for n in names]:
            return s.get('displayValue', s.get('value'))
    return None

def collect_standings(league, path):
    url=f'https://site.api.espn.com/apis/v2/sports/{path}/standings'
    data,err=safe_get(url)
    if err: return {'available':False,'error':err,'top5':[]}
    entries=walk_entries(data)
    rows=[]
    for e in entries:
        team=e.get('team') or {}
        if not team: continue
        rows.append({'team':team.get('displayName') or team.get('name'),
          'wins':stat_value(e,'wins','W'), 'losses':stat_value(e,'losses','L'),
          'points':stat_value(e,'points','PTS'), 'rank':stat_value(e,'playoffSeed','rank','seed')})
    return {'available':bool(rows),'top5':rows[:5],'total_teams':len(rows),'source':'ESPN standings'}

def extract_player_rows(summary, event):
    box=(summary or {}).get('boxscore') or {}
    out=[]
    for team_block in box.get('players') or []:
        team=team_block.get('team') or {}
        for stat_group in team_block.get('statistics') or []:
            labels=stat_group.get('labels') or []
            for athlete in stat_group.get('athletes') or []:
                vals=athlete.get('stats') or []
                row={str(k).upper():v for k,v in zip(labels,vals)}
                name=(athlete.get('athlete') or {}).get('displayName')
                if not name: continue
                def pick(*keys):
                    for k in keys:
                        if k in row:
                            try: return float(str(row[k]).replace(':','.'))
                            except: pass
                    return None
                out.append({'player':name,'team':team.get('displayName'), 'date':event.get('date'),
                    'game_id':event.get('id'), 'minutes':row.get('MIN'), 'points':pick('PTS'),
                    'rebounds':pick('REB'), 'assists':pick('AST'), 'source':'ESPN box score'})
    return out

def main():
    now=datetime.now(timezone.utc)
    start=(now-timedelta(days=10)).strftime('%Y%m%d')
    end=(now+timedelta(days=14)).strftime('%Y%m%d')
    result={'generated_at':now.isoformat(),'source':'ESPN public endpoints','source_type':'unofficial_public_feed',
      'disclaimer':'Dados públicos sujeitos a alteração e indisponibilidade. Não são odds de casas de apostas. O feed ESPN não oferece garantia de serviço.',
      'football':{},'nba':{'games':[],'players_recent':[],'status':'pending'},'errors':[]}
    all_soccer=[]
    for league,path in SOCCER.items():
        data,err=safe_get(f'{BASE}/{path}/scoreboard?dates={start}-{end}&limit=300')
        if err:
            result['errors'].append({'source':league,'error':err})
            games=[]
        else:
            games=[normalize_event(e,league,'football') for e in data.get('events',[])]
            all_soccer.extend(games)
        result['football'][league]={'games':games,'standings':collect_standings(league,path),'status':'ok' if not err else 'unavailable'}
        time.sleep(.25)
    # NBA schedule/results
    data,err=safe_get(f'{BASE}/basketball/nba/scoreboard?dates={start}-{end}&limit=300')
    if err:
        result['errors'].append({'source':'NBA scoreboard','error':err})
    else:
        nba_games=[normalize_event(e,'NBA','basketball') for e in data.get('events',[])]
        result['nba']['games']=nba_games
        result['nba']['status']='ok'
        # Pull summaries only for recent completed games, capped to keep scheduled runs polite.
        recent=sorted([g for g in nba_games if g['completed'] and g.get('id')], key=lambda x:x.get('date') or '', reverse=True)[:35]
        players=[]
        for game in recent:
            summary,serr=safe_get(f'{BASE}/basketball/nba/summary?event={game["id"]}')
            if serr:
                result['errors'].append({'source':'NBA boxscore '+game['id'],'error':serr})
            else:
                players.extend(extract_player_rows(summary,game))
            time.sleep(.35)
        result['nba']['players_recent']=players
        result['nba']['boxscores_collected']=len(recent)
    result['football']['all_games_count']=len(all_soccer)
    result['nba']['games_count']=len(result['nba']['games'])
    result['health']={'football_competitions_ok':sum(1 for x in result['football'].values() if isinstance(x,dict) and x.get('status')=='ok'),
      'football_competitions_total':len(SOCCER),'nba_feed_ok':result['nba']['status']=='ok','errors_count':len(result['errors'])}
    os.makedirs('data',exist_ok=True)
    with open('data/radar.json','w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,separators=(',',':'))
    print(json.dumps(result['health'],ensure_ascii=False))

if __name__=='__main__': main()

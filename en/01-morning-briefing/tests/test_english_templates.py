from pathlib import Path
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
import jinja2,yaml
D=Path(__file__).resolve().parents[1]/'configuration-en'
def load(n):return yaml.safe_load((D/n).read_text())
now=datetime(2026,12,28,7,30,tzinfo=timezone.utc)
env=jinja2.Environment()
env.globals.update(now=lambda:now, as_local=lambda x:x,as_datetime=lambda x:datetime.fromisoformat(x),as_timestamp=lambda x,default=0: x.timestamp() if isinstance(x,datetime) else datetime.fromisoformat(x).timestamp(),today_at=lambda _:now.replace(hour=0,minute=0,second=0),timedelta=timedelta)
env.filters['string']=str
base=load('09-script-briefing-actualites.yaml')['sequence']; vars0=base[0]['variables']; t=base[3]['variables']; msg=base[4]['variables']['message']; news=base[5]['variables']['actualites_texte']; append=base[6]['variables']['message']
def render(s,**kw):return ' '.join(env.from_string(s).render(**kw).split())
def calc(forecast=True, calendar=True, events=None, state='rainy', unit='°C'):
 env.globals.update(states=lambda _:state,state_attr=lambda _,a:unit if a=='temperature_unit' else [])
 d=dict(vars0); d['previsions']={d['meteo']:{'forecast':[{'datetime':'2026-12-28T12:00:00+00:00','condition':'rainy','temperature':8}]} if forecast else {}};d['agenda']={d['calendrier']:{'events':events or []}} if calendar else {};d['meteo_texte']=render(t['meteo_texte'],**d);d['agenda_texte']=render(t['agenda_texte'],**d);d['message']=render(msg,**d);return d['message']
e={'summary':'Test appointment','start':'2026-12-28T09:30:00+00:00'}
assert calc(events=[e])=='Good morning! Today, rain, forecast high of 8 degrees Celsius. 1 event today. At 09:30: Test appointment. Have a great day!'
assert 'No appointments today.' in calc();assert 'The calendar is unavailable.' in calc(calendar=False) and 'No appointments' not in calc(calendar=False)
assert 'Daily forecast unavailable. Currently, rain.' in calc(forecast=False);assert 'Weather is unavailable.' in calc(forecast=False,state='unavailable')
assert 'All day: All day event.' in calc(events=[{'summary':'All day event','start':'2026-12-28'}]);assert '8 degrees Fahrenheit' in calc(unit='°F');assert '4 events today.' in calc(events=[e,e,e,e]) and calc(events=[e,e,e,e]).count('Test appointment')==3
x=calc();assert 'Have a great day!' in x
articles=[{'title':'Newest','ts':now.timestamp()-120},{'title':'Middle','ts':now.timestamp()-300},{'title':'Older','ts':now.timestamp()-600},{'title':'Fourth','ts':now.timestamp()-900},{'title':'Stale','ts':now.timestamp()-90000},{'title':'Future','ts':now.timestamp()+60}]
env.globals['state_attr']=lambda *_:articles
n=render(news);assert n.index('Newest')<n.index('Middle')<n.index('Older') and 'Fourth' not in n and 'Stale' not in n and 'Future' not in n
final=render(append,message=x,actualites_texte=n);assert final.count('Have a great day!')==1 and final.endswith('Have a great day!') and 'Newest' in final
# Check the fallback on a stale feed and data is appended after AI.
env.globals['state_attr']=lambda *_:[{'title':'Old','ts':now.timestamp()-100000}]
assert render(news)=='No recent headlines are available in the news feed.'
for p in sorted(D.glob('*.yaml')):yaml.safe_load(p.read_text())
for n in ('06-script-briefing-ia.yaml','10-script-briefing-ia-actualites.yaml'):
 seq=load(n)['sequence'];assert seq[0]['variables']['autoriser_partage_ia'] is False
 assert seq[-1]['action']=='tts.speak'
 ai=next(i for i,s in enumerate(seq) if 'if' in s);assert 'RSS' not in seq[ai]['then'][0]['data']['instructions'] and '<DONNEES>' in seq[ai]['then'][0]['data']['instructions']
 if n.startswith('10'):assert any('actualites_texte' in s.get('variables',{}) for s in seq[ai+1:])
assert load('03-automatisation.yaml')['actions'][0]['action']=='script.morning_briefing'
assert load('04-bouton-dashboard.yaml')['tap_action']['perform_action']=='script.morning_briefing'
print('PASS: 10 YAML parsed; English weather/calendar/news/Jinja cases; ordering, 24-hour freshness, no duplicate ending, consent defaults, AI/news isolation, script targets. No live HA engine or speaker tested.')
# Cache template check using synthetic Feedreader entries, not a live Home Assistant event bus.
import ast
cache=load('07-cache-actualites.yaml')['template'][0]
assert cache['triggers'][0]['event_type']=='feedreader';assert cache['triggers'][0]['event_data']['feed_url']=='https://www.lemonde.fr/rss/une.xml'
cache_template=cache['sensor'][0]['attributes']['articles']
def event(title,link,stamp,prev):
 data={'title':title,'link':link}
 if stamp is not None:data['published_parsed']=stamp.utctimetuple()
 return ast.literal_eval(render(cache_template,this=SimpleNamespace(attributes={'articles':prev}),trigger=SimpleNamespace(event=SimpleNamespace(data=data))))
prev=[]
prev=event('<b>Example A</b>','https://example.test/a',now-timedelta(hours=3),prev)
prev=event('Example B','https://example.test/b',now-timedelta(hours=2),prev)
prev=event('Example A revised','https://example.test/a',now-timedelta(hours=1),prev)
assert [x['title'] for x in prev]==['Example A revised','Example B']
assert event('Future','https://example.test/f',now+timedelta(hours=1),prev)==prev
assert event('Undated','https://example.test/u',None,prev)==prev
for i in range(20):prev=event(f'Extra {i}',f'https://example.test/{i}',now-timedelta(minutes=i),prev)
assert len(prev)==10 and prev[0]['title']=='Extra 0' and prev[-1]['title']=='Extra 9'
seq=load('06-script-briefing-ia.yaml')['sequence'];ai=next(s for s in seq if 'if' in s);tpl=ai['then'][1]['variables']['message'];assert render(tpl,reformulation={'data':''},message='base')=='base';assert render(tpl,reformulation={'data':'x'*651},message='base')=='base';assert render(tpl,reformulation={'data':'Natural greeting'},message='base')=='Natural greeting'
print('PASS: RSS cache timestamp, order, dedup/retention, missing/future dates; optional AI fallback and maximum output.')

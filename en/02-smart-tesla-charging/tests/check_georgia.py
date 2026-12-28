from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import math,yaml
P=Path(__file__).resolve().parents[1]
cfg=yaml.safe_load((P/'georgia-power-overnight-demo.yaml').read_text());v=cfg['variables'];assert v['hc_debut']=='23:00' and v['hc_fin']=='07:00' and not v['priorite_super'];assert {x.get('at') for x in cfg['triggers'] if x['trigger']=='time'}=={'23:00:00','07:00:00'}
Z=ZoneInfo('America/New_York')
def local(s):return datetime.fromisoformat(s).replace(tzinfo=Z)
def schedule(s,soc,target,speed):
 now=local(s);start=now.replace(hour=23,minute=0,second=0);end=now.replace(hour=7,minute=0,second=0)
 if now<end:start-=timedelta(days=1)
 else:end+=timedelta(days=1)
 need=max(0,math.ceil((target-soc)*60/speed));return start,end,need,(end.timestamp()-start.timestamp())/3600,start<=now<end and soc<target
cases=[('2026-12-27T22:59:00',65,75,5,False,8),('2026-12-27T23:00:00',65,75,5,True,8),('2026-12-28T02:00:00',65,75,5,True,8),('2026-12-28T06:59:00',65,75,5,True,8),('2026-12-28T07:00:00',65,75,5,False,8),('2026-12-28T03:00:00',75,75,5,False,8),('2027-03-14T03:00:00',65,75,5,True,7),('2027-11-07T03:00:00',65,75,5,True,9)]
for s,soc,target,speed,allowed,hours in cases:
 a,b,n,h,ok=schedule(s,soc,target,speed);assert (ok,h)==(allowed,hours),(s,ok,h);print(s,'PASS',n,'min required',h,'elapsed hours','request eligible:',ok)
assert schedule('2026-12-28T00:00:00',25,80,5)[2]==660
print('PASS: YAML shape + time triggers; 8 pure-time cases including DST; 1 duration example. No HA or vehicle commands.')

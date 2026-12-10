"""Show 01: 따르는 점. A 5+3 eighth-note shadow tango, interrupted by a map legend."""
from pathlib import Path
import json,random,sys
root=Path(__file__).parent
marks=json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else {}
dur=marks.get('duration',28)
rng=random.Random(80920); notes=[]
def note(t,inst,pitch,vol,span,pan,**extra):
    if 0<=t<dur-.05:notes.append(dict(s=round(t,4),instrument=inst,semi=pitch,gain=round(vol,4),length=span,pan=pan,**extra))
reveal=marks.get('reveal',23.2);last=23.2
# Plucked A-minor(add9) cellar groove, low-centered cello and airy wood, varied modalities.
for bar in range(24):
    b=.364; t=bar*8*b
    if t>=dur-1:break
    rootnote=[0,-2,-5,-4,0,3,-2,-5][bar%8]
    for tick,p,g in [(0,0,.73),(3,7,.45),(5,0,.65),(7,12,.39)]:
        st=t+tick*b
        if reveal-.6<st<reveal+.6 or st>=last:continue
        note(st,'plucked',rootnote+p,g*rng.uniform(.93,1.02),.24,(-1)**tick*.09)
    for tick,p in [(1,0),(4.5,3),(6,2)]:
        st=t+tick*b
        if st<2.5 or st>=last or reveal-.66<st<reveal+.7 or (bar%2 and tick!=6):continue
        note(st,'wood',rootnote+[-3,0,4][int(tick)%3]+p,.24,.22,.23,echo=.079,echo_gain=.16)
    for tick in [0,1.5,2,3.5,4,5.5,6,7.5]:
        st=t+tick*b
        if st<2 or st>=last or reveal-.8<st<reveal+.5:continue
        note(st,'brush',rng.uniform(-3,2),.155 if tick%2==0 else .083,.09,-.22)
# Major-six wink, rhythm dislocated from the threatening ostinato.
for dt,p in [(0,0),(.14,4),(.33,7),(.54,12),(1.04,9)]:
    note(last+dt,'wood',p,.53,.48,.15,echo=.102,echo_gain=.16)
note(last+.01,'plucked',3,.74,.48,-.15)
note(last+1.0,'plucked',-2,.52,.55,-.15)
for dt,p in [(2.18,7),(2.50,4),(3.15,3),(3.71,0)]:note(last+dt,'wood',p,.27,.30,.14)
note(last+3.72,'plucked',0,.48,.5,-.1)
def l(key,g=1,p=0,sec=.35,**kw):return dict(key=key,gain=g,semi=p,length=sec,**kw)
def fx(name,time,g,pan,layers):return dict(name=name,s=round(marks.get(name,time),4),gain=g,pan=pan,layers=layers)
# Two voices in the interface: paper for the buyer; softly latched metal for the seller.
cues=[
fx('지도 진입',0.0,.54,-.13,[l('k/bookOpen',.86,-3,.30),l('k/cloth3',.37,5,.20)]),
fx('판매자 카드',1.2,.48,.20,[l('k/metalClick',.58,4,.08),l('marimba',.47,8,.18,delay=.033)]),
fx('접속 표시',2.4,.41,.06,[l('k/beltHandle1',.67,9,.12)]),
fx('대화 바텀시트 열기',3.6,.46,-.08,[l('k/bookFlip2',.78,5,.20),l('k/dropLeather',.22,7,.09,delay=.07)]),
fx('구매자 말풍선',4.8,.48,-.22,[l('k/bookPlace2',.62,8,.09),l('k/cloth2',.37,5,.15)]),
fx('판매자 답',6.1,.48,.20,[l('k/metalClick',.61,4,.08),l('marimba',.44,8,.21,delay=.033)]),
fx('지도 전환',7.3,.48,-.06,[l('k/cloth3',.74,-4,.23,reverse=True)]),
fx('위치 이동',8.3,.47,-.22,[l('k/footstep04',.74,1,.22)]),
fx('방향 틀기',9.5,.45,-.14,[l('k/footstep01',.69,0,.23),l('k/cloth1',.33,4,.16,delay=.045)]),
fx('위치 반응',10.8,.43,.04,[l('k/beltHandle1',.54,6,.12),l('claves',.35,-4,.06)]),
fx('카메라 재정렬',12.1,.48,.12,[l('k/bookFlip3',.68,8,.23),l('marimba',.24,4,.16)]),
fx('채팅 재진입',13.3,.46,-.08,[l('k/bookOpen',.75,3,.19)]),
fx('타이핑 시작',14.5,.44,-.18,[l('k/bookPlace3',.55,12,.065),l('k/bookPlace2',.35,10,.06,delay=.09),l('k/bookPlace1',.32,14,.06,delay=.205)]),
fx('메시지 송신',15.7,.53,-.19,[l('k/bookPlace2',.69,8,.09),l('k/cloth2',.39,5,.16)]),
fx('상대 타이핑',17.0,.41,.18,[l('k/metalLatch',.50,12,.069),l('k/metalClick',.41,10,.077,delay=.12)]),
fx('전 아직 집인데요',18.1,.59,.19,[l('k/metalClick',.66,4,.09),l('marimba',.48,8,.20,delay=.033),l('k/dropLeather',.32,-9,.23)]),
fx('지도 축소',19.4,.48,-.08,[l('k/bookFlip1',.78,0,.26,reverse=True)]),
fx('주황 핀 정지',20.7,.46,.20,[l('k/metalLatch',.6,7,.14),l('claves',.33,4,.10,delay=.04)]),
fx('파란 점 터치',22.0,.53,-.18,[l('k/beltHandle2',.64,7,.12),l('k/bookPlace1',.34,12,.09)]),
fx('내 위치',23.2,.62,-.03,[l('k/bookClose',.65,-5,.22),l('claves',.33,5,.10,delay=.036)]),
fx('읽음',24.6,.43,.18,[l('k/metalClick',.53,6,.075),l('marimba',.37,12,.16)]),
fx('썼다가 지우기',26.0,.50,-.16,[l('k/bookFlip3',.55,11,.13,reverse=True),l('k/bookPlace2',.36,13,.07,delay=.13),l('k/beltHandle1',.27,8,.075,delay=.24)]),
fx('지도 복귀',27.3,.56,.02,[l('k/bookClose',.64,1,.23),l('k/metalLatch',.28,7,.11,delay=.043)]),
]
json.dump(dict(title='따르는 점 / shadow tango',duration=dur,music_gain=.57,palette={'plucked':dict(key='pizz',lp=4200,decay=.17),'wood':dict(key='marimba',hp=300,lp=5800,decay=.16),'brush':dict(key='shaker',hp=3200,lp=11000)},notes=notes,cues=cues),open(root/'plans/01.json','w'),ensure_ascii=False,indent=1)

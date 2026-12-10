"""Seven snoozes: the same two-note brass-pan call grows into a percussion argument."""
import json,random
from pathlib import Path
R=Path(__file__).parent;N=[];C=[];rng=random.Random(7004)
def l(k,g=1,p=0,w=.17,**kw):return dict(key=k,gain=g,semi=p,length=w,**kw)
def c(t,name,lay,g=.53,pan=0):C.append(dict(s=t,name=name,layers=lay,gain=g,pan=pan))
def n(t,j,p,g,w,pan=0,**kw):
 if 0<=t<D-.08:N.append(dict(s=round(t,4),instrument=j,semi=p,gain=g,length=w,pan=pan,**kw))
def ring(t,i):
 # Sources stay recognisable; each snooze adds a physically different layer or rhythm, never a louder sine.
 layers=[l('k/metalPot2',.59,i%3+1,.13,decay=.055,pan=-.1),l('k/metalPot2',.55,i%3+6,.15,decay=.07,delay=.12,pan=.1)]
 if i>=2:layers+=[l('claves',.35,0,.09,delay=.24)]
 if i>=3:layers+=[l('k/metalLatch',.38,4,.1,delay=.026),l('k/metalLatch',.27,7,.11,delay=.178)]
 if i>=4:layers+=[l('snare',.42,-2,.11,delay=.30,decay=.052)]
 if i>=5:layers+=[l('k/metalPot3',.36,-8,.32,delay=.035),l('k/doorClose_3',.28,-3,.2,delay=.26)]
 if i>=6:layers+=[l('k/handleCoins2',.47,6,.27,delay=.31),l('k/bookPlace1',.42,3,.09,delay=.44)]
 if i>=7:layers+=[l('k/metalPot1',.51,11,.20,delay=.48),l('snare',.49,3,.10,delay=.55)]
 c(t,f'알람 {i} / {["", "양철 두 음","클라베 응답","바늘 잠금쇠","스네어 충돌","묵직한 팬","동전 우수수","타악 총출동"][i]}',layers,.57+i*.016)
def tap(t,id,i=2):c(t,id,[l('k/bookPlace3',.61,8,.084),l('k/beltHandle1',.39,i,.083,delay=.049)],.5)
def shuf(t,id):c(t,id,[l('k/cloth4',.67,-2,.25),l('k/cloth1',.35,2,.22,delay=.138)],.59,-.22)
def score():
 q=.4 # 150 BPM. Pickup, skittering ghost notes and heel-stomp downstrokes, not a synth arpeggiator.
 for bar in range(23):
  t=q*4*bar;h=[0,0,-5,-3,0,3,-2,5][bar%8]
  if t>D-.2:break
  for p in [0.,1.75,2,3.5]:
   a=t+p*q
   if a<SIL[0]-.04 or a>SIL[1]+.05:n(a,'boot',-6 if p==0 else -3,.71 if (p%1)<.1 else .30,.12,-.08)
  for p in [1,3]:
   a=t+p*q
   if a<SIL[0]-.05 or a>SIL[1]+.08:n(a,'snappy',1+p,.41,.108,.10)
  for p,v in [(0,0),(.5,7),(2,12),(2.75,7),(3.5,9)]:
   a=t+p*q
   if a<SIL[0]-.055 or a>SIL[1]+.08:n(a,'rubber',h+v,.35 if not p else .23,.16,-.17+.07*p)
  for p in ([.25,.75,1.25,2.5,3.25,3.75] if bar%2 else [.5,1.5,2.5,3.5]):
   a=t+p*q
   if 3<a<SIL[0]-.1:n(a,'bed',rng.choice([4,6,8]),.14,.061,.32 if p>2 else -.23)
D=27;SIL=(17.80,18.26)
score()
c(0,'아파트 도어와 침대',[l('k/doorClose_1',.57,-1,.25),l('k/dropLeather',.41,-4,.30)],.52)
c(.7,'첫 창 반짝',[l('k/beltHandle2',.61,7,.10),l('claves',.29,1,.08)],.52,.3)
c(1.6,'제목 도장',[l('k/bookClose',.60,-6,.21),l('snare',.31,2,.11,delay=.032)],.58)
shuf(2.5,'침대로 들어가기')
c(3.2,'알람 7개 장전',[l('k/metalLatch',.53,1,.13),l('k/handleCoins',.51,7,.20,delay=.09),l('k/metalClick',.38,12,.07,delay=.22)],.58)
for i,t in enumerate([4.0,5.8,7.6,9.4,11.2,13.0,14.8],1):ring(t,i)
for i,t in enumerate([4.7,6.5,8.3,10.1,11.9,13.7],1):tap(t,f'무시 {i} / 이불 속 버튼',1+i)
c(15.5,'벌떡',[l('k/cloth4',.81,1,.24),l('k/creak1',.48,5,.23,delay=.041),l('k/footstep05',.51,-3,.18,delay=.18)],.64,-.09)
c(16.5,'옆집 창',[l('k/doorOpen_1',.61,5,.26),l('k/metalClick',.35,2,.08,delay=.147)],.54,.29)
# OFF restoration reads as a silence first; post-silence dry switch lands at 18.26.
c(18.26,'옆집 알람 OFF / 정적 뒤 스위치',[l('k/metalClick',.63,-4,.085)],.44,.20)
shuf(19.2,'옆집 뒤척임')
c(20.6,'첫 알람 되감기',[l('k/handleCoins',.54,6,.42,reverse=True),l('k/bookFlip2',.41,-1,.21,reverse=True,delay=.153)],.6)
c(21.8,'첫 알람 다시 연주',[l('k/metalPot2',.59,2,.13,decay=.06),l('k/metalPot2',.53,7,.15,decay=.08,delay=.12)],.56)
c(23.3,'모든 창 켜짐',[l('k/metalLatch',.57,4,.11,pan=-.33),l('k/beltHandle1',.49,6,.10,delay=.071),l('k/metalClick',.5,9,.08,delay=.13,pan=.31),l('snare',.34,-3,.16,delay=.23)],.61)
tap(24.7,'마지막 닫기',4)
shuf(25.7,'다시 눕기')
c(26.6,'원래 침대 / 첫 프레임 픽업',[l('k/dropLeather',.48,-4,.20),l('k/doorClose_1',.37,-1,.18,delay=.1)],.55)
P=dict(title='우리 집 알람이었네 / 7 snooze stomp',duration=D,music_gain=.46,console_drive=3.2,aac_bitrate="320k",mutes=[SIL],palette={'boot':dict(key='k/footstep02',lp=540,decay=.074),'snappy':dict(key='snare',hp=520,lp=6300,decay=.037),'rubber':dict(key='pizz',hp=92,lp=3100,decay=.065),'bed':dict(key='k/cloth3',hp=2650,lp=6900,decay=.032)},notes=N,cues=sorted(C,key=lambda x:x['s']))
(R/'plans/05.json').write_text(json.dumps(P,ensure_ascii=False,indent=1)+'\n')

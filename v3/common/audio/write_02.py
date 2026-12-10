"""Zero-TTS checkout groove: bassoon ostinato, rims made of tabletop and coins."""
from pathlib import Path
import json,random,sys
R=Path(__file__).parent;marks=json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else {}
D=marks.get('duration',29); final=marks.get('reveal',24.8); rng=random.Random(1108)
notes=[];cue=[]
def n(t,key,q,vol,leng,pan=0,**more):
 if t<0 or t>D-.07:return
 notes.append(dict(s=round(t,4),instrument=key,semi=q,gain=round(vol,3),length=leng,pan=pan,**more))
# At the checkout line: tight funk at 116 bpm, backbeats with accented off-sixteenths and brass-like reed bass.
q=60/116
for bar in range(17):
 t=bar*4*q
 if t>D-.32:break
 chord=[3,3,8,6,3,1,6,-2][bar%8]
 for tick,p,g in [(0,0,.67),(.75,12,.31),(1.5,0,.52),(2.75,7,.50),(3.5,10,.46)]:
  a=t+tick*q
  if final-.46<a<final+.27 or (bar%4==3 and tick==.75):continue
  n(a,'reed',chord+p,g,.17 if tick else .21,.02,decay=.167)
 for v in [0,2.,2.75]:
  a=t+v*q
  if abs(a-final)<.3:continue
  n(a,'paperKick',-11,.77 if v!=2.75 else .35,.118,-.045)
 for v in [1,3]:
  a=t+v*q
  if abs(a-final)<.3:continue
  n(a,'rim',-2 if bar%2 else 1,.42,.12,.13)
 for v in ([.5,1.,1.75,2.5,3.25,3.75] if bar%2 else [.5,1.5,2.5,3.5]):
  a=t+v*q
  if a<1.2 or abs(a-final)<.42:continue
  n(a,'coinhat',rng.uniform(5,9),rng.uniform(.12,.21),.051,-.36 if v<2 else .29)
 # Low-impact muted syncopated steel pot note. No electronic scanner oscillator.
 if bar%4 in (0,2):
  for v in [1.25,3.75]:
   a=t+v*q
   if abs(a-final)>.60:n(a,'clang',2 if v<3 else 7,.14,.105,-.24)
def l(key,gain=1,pitch=0,length=.24,**kw):return dict(key=key,gain=gain,semi=pitch,length=length,**kw)
B=l('k/bookPlace2',.64,4,.14); P=l('k/bookFlip2',.54,4,.22);bot=l('k/bookClose',.52,-7,.24)
def scan(k):return [l('k/metalClick',.56,k+5,.055),l('k/metalPot2',.52,k+14,.10,hp=940,decay=.021,delay=.028)]
def count(k,num):
 a=[l('k/beltHandle2',.51,7+k,.065),l('k/metalLatch',.37,7+k,.064,delay=.083)]
 if num==3:a.append(l('k/beltHandle1',.33,10+k,.062,delay=.153))
 return a
def coins(g=0):return [l('k/handleCoins',.77,g,.27,hp=650),l('k/bookPlace1',.34,4,.11)]
def roll():return [l('k/bookFlip1',.55,8,.13),l('k/metalLatch',.32,12,.07,delay=.099),l('k/bookFlip2',.37,6,.13,delay=.14)]
def c(name,s,g,pan,layer):
 cue.append(dict(name=name,s=round(marks.get(name,s),4),gain=g,pan=pan,layers=layer))
c('액정 켬',0,.52,0,[l('k/metalLatch',.6,2,.17),l('k/cloth1',.21,4,.20)])
c('무료배송 도장',.85,.54,-.06,[B,bot])
c('더 낸 금액 +9000',2.2,.62,.03,coins(-2)+[l('k/bookClose',.49,-11,.21,delay=.09)])
c('가상 조건',3.5,.43,-.15,[P])
c('비교 기준선',4.6,.44,-.12,count(1,2))
c('장바구니 18000',5.7,.56,-.15,scan(2))
c('배송 3000',6.9,.48,.14,count(2,3))
c('실제 합계 21000',8.1,.57,-.19,coins(3))
c('선택 전환',9.3,.5,.08,roll())
c('상품 12000 추가',10.5,.54,.15,scan(4))
c('배송비 0',11.7,.47,.17,[l('k/metalClick',.6,7,.08),l('k/cloth3',.41,8,.17,reverse=True)])
c('합계 30000',13,.56,.12,coins(1))
c('차액 +9000',14.4,.62,.05,[l('k/metalPot1',.58,-5,.21,lp=4000),bot,l('k/handleCoins2',.4,4,.21,delay=.12)])
c('새 영수증',16,.55,-.12,roll()+[l('k/bookPlace3',.32,5,.14,delay=.22)])
c('바구니 28100',17.2,.52,-.15,scan(-1))
c('배송비 3000',18.4,.49,.11,count(-1,3))
c('합계 31100',19.6,.55,-.16,coins(-1))
c('상품 1900 추가',20.8,.54,.12,scan(3))
c('무료배송 적용',22,.51,.15,[B,l('k/metalLatch',.46,8,.1,delay=.033)])
c('두번째 합계 30000',23.4,.54,.13,coins(4))
c('절약 −1100',24.8,.61,-.06,[l('k/handleCoins2',.66,4,.25),l('k/metalPot3',.38,10,.22,decay=.13,delay=.075)])
c('손익 경계 27000',26.2,.54,0,count(4,3)+[B])
c('재봉선 도장',27.5,.57,-.11,[l('k/bookClose',.59,-3,.25),l('k/cloth2',.42,-1,.11),l('k/metalClick',.29,6,.08,delay=.076)])
c('종이 잘림',28.6,.56,.03,[l('k/bookFlip3',.72,6,.18),l('k/metalLatch',.5,9,.10,delay=.059)])
pak=dict(title='무료배송 산수 / POS Pocket Funk',duration=D,music_gain=.49,palette={'reed':dict(key='bassoon',lp=4400),'paperKick':dict(key='k/bookClose',lp=420,decay=.063),'rim':dict(key='snare',hp=400,lp=5600,decay=.044),'coinhat':dict(key='k/handleCoins2',hp=4400,lp=12500,decay=.022),'clang':dict(key='k/metalPot2',hp=580,lp=3200,decay=.045)},notes=notes,cues=cue)
(R/'plans/02.json').write_text(json.dumps(pak,ensure_ascii=False,indent=1)+'\n')

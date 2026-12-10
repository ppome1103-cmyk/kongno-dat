"""Proof in counterpoint: an original rotating mallet canon; scored dots and chalk, 28s."""
from pathlib import Path
import json
R=Path(__file__).parent;D=28;N=[];C=[]
def n(t,q,g,l,pan,k):
 if t>=0 and t<D-.05:N.append(dict(s=round(t,4),instrument=k,semi=q,gain=g,length=l,pan=pan))
# Independent phrases 7 against 5 imply a web; no percussion backbeat or cello ostinato.
for j in range(63):
 t=.10+j*.438
 if 6.96<t<7.35 or 14.43<t<14.90 or 21.82<t<22.25 or 23.13<t<23.59 or t>26.4:continue
 note=[0,7,14,4,11,2,9][j%7]+([0,-2,-3,2][(j//14)%4])
 n(t,note-5,.18 if j%7 else .35,.43 if j%7 else .70,-.45+.13*(j%7),'wood')
 if 9.8<t<21.80 and j%2==0:n(t+.147,note+7,.16,.37,.35-.07*(j%5),'glass')
for j in range(15):
 t=8.0+j*1.267
 if t>26.6 or abs(t-23.4)<.44:continue
 n(t,[-8,-5,-1,2,-6][j%5],.18,.62,.20,'glass')
for t,p in [(24.0,3),(24.33,7),(24.74,10),(26.6,0),(26.85,4),(27.13,7),(27.52,12)]:
 n(t,p,.23,.50,.23,'glass')
def l(k,g=1,p=0,w=.19,**kw):return dict(key=k,gain=g,semi=p,length=w,**kw)
def chord(p,d=.035):return [l('marimba',.53,p,.26),l('k/metalPot2',.21,p+6,.20,hp=850,decay=.10,delay=d)]
def chalk(p):return [l('k/cloth4',.67,p,.19,hp=1800,lp=6600),l('k/bookPlace2',.23,p+8,.085,delay=.064)]
def dots(n,p):
 return [l(['claves','k/beltHandle1','k/bookPlace1','k/metalClick'][i%4],.66*.89**i,p+i*1.2,.075,delay=i*(.072 if n<5 else .052),hp=550,pan=-.2+.085*i) for i in range(n)]
def swipe(p):return [l('k/cloth2',.58,p,.25,reverse=True,hp=990),l('k/bookFlip2',.36,p+4,.16,delay=.055)]
def c(t,name,layers,g=.48,pan=0):C.append(dict(s=t,name=name,layers=layers,gain=g,pan=pan))
c(0,'질문',chord(2),.57)
c(1.2,'분필 시작',chalk(0),.52,-.12)
c(2.5,'23명 점무리',dots(5,2),.54)
c(3.7,'나 선택',chord(5)+dots(1,1),.54,-.27)
c(4.9,'한쌍씩 연결',dots(3,3),.52,-.20)
c(6,'22쌍',dots(4,4),.55,-.13)
c(7.2,'5.86퍼센트',chord(0)+chalk(-2),.59,-.18)
c(8.5,'시점 교체',swipe(-3),.53)
c(9.8,'아무 두 명',dots(2,8),.54,.19)
c(11,'두번째 줄',dots(3,4),.54,-.23)
c(12.2,'세번째 줄',dots(4,6),.53,.23)
c(13.4,'그물 형성',dots(7,2)+[l('k/cloth1',.31,-4,.35,reverse=True)],.54)
c(14.7,'253쌍',chord(9)+[l('k/bookPlace3',.52,-3,.15)],.59)
c(16,'여집합 전환',swipe(1),.57)
c(17.2,'모두 다름',chalk(2)+dots(1,6),.50)
c(18.4,'364 나누기 365',dots(2,4),.48,-.20)
c(19.6,'363 나누기 365',dots(3,6),.50,.20)
c(20.8,'곱 이어짐',dots(6,3),.54)
c(22,'49.27퍼센트',chord(5)+chalk(-2),.59,-.18)
c(23.4,'여사건 50.73퍼센트',chord(12)+[l('k/bookPlace1',.37,-7,.21),l('k/metalPot3',.22,9,.37,decay=.13,delay=.10)],.66,.15)
c(24.8,'두 조건 비교',dots(2,5)+[l('marimba',.30,12,.25,delay=.16)],.53)
c(26,'기본 가정',chalk(-1),.52)
c(27.3,'판서 종료',swipe(-2)+[l('k/bookPlace2',.41,4,.13,delay=.13)],.53)
pak=dict(title='23명의 생일 / 보라색 칠판 위 캐논',duration=D,music_gain=.74,palette={'wood':dict(key='marimba',lp=5700,decay=.245,echo=.160,echo_gain=.12),'glass':dict(key='k/metalPot1',hp=475,lp=5150,decay=.13,echo=.219,echo_gain=.15)},notes=N,cues=C)
(R/'plans/04.json').write_text(json.dumps(pak,ensure_ascii=False,indent=1)+'\n')

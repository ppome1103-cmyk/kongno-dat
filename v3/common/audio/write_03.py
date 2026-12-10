"""MCO / pressroom elegy, an original slowly breathing score built from CC0 recordings."""
from pathlib import Path
import json,random
R=Path(__file__).parent;D=30; N=[]; C=[];rng=random.Random(990923)
def n(t,k,p,g,w,pan=0,**kw):
 if 0<=t<D-.09:N.append(dict(s=round(t,4),instrument=k,semi=p,gain=g,length=w,pan=pan,**kw))
q=60/84
for j in range(10):
 t=j*4*q 
 if t>D-1:break
 # Each dusty bar swells without a drum loop. Reversed note calls and receding typography.
 h=[-10,-5,-9,-12,-10,-8,-13,-12,-10,-7][j]
 n(t+.05,'cello',h,.49,1.3,-.11)
 n(t+1.25*q,'foghorn',h+6,.24,.75,.11,echo=.16,echo_gain=.19)
 n(t+2.6*q,'cello',h+5,.27,.75,.05,reverse=True)
 if j%2==0:n(t+3.22*q,'stop',-9,.18,.38,.08,echo=.13)
 for bt in ([1,3] if j<6 else [0.5,1.5,3]):
  a=t+bt*q
  if abs(a-24.7)<.7:continue
  n(a,'paper',rng.choice([-2,0,3]),.13 if bt<2 else .09,.13,-.30 if j%2 else .26)
def l(key,g=1,p=0,w=.32,**opts):return dict(key=key,gain=g,semi=p,length=w,**opts)
def cue(t,n,layers,p=0,g=.58):C.append(dict(s=t,name=n,gain=g,pan=p,layers=layers))
def flip(i,p):return [l('k/bookFlip'+str(i),.86,p,.38),l('k/cloth2',.28,p-5,.26,delay=.07)]
def ink(p=0):return [l('k/bookPlace2',.57,p,.15),l('k/beltHandle1',.33,8+p,.09,delay=.022)]
def pin(p):return [l('k/metalClick',.70,8+p,.085,hp=750),l('k/bookPlace1',.53,5+p,.095)]
def radar(p):return [l('k/metalPot3',.43,4+p,.26,hp=900,lp=4200,decay=.082),l('claves',.28,4+p,.10,echo=.22,echo_gain=.29)]
def keys(seq):
 return [l(['k/metalLatch','k/beltHandle2','k/metalClick','k/bookPlace3'][i%4],.62-i*.055,int(p),.083,delay=i*.073,lp=5600) for i,p in enumerate(seq)]
cue(0,'무전 절단',[l('k/creak3',.55,13,.13,hp=900),l('k/metalLatch',.72,0,.18,delay=.029)],.08)
cue(1.2,'헤드라인 활자',ink(-4)+[l('k/bookClose',.38,-5,.24)],-.12)
cue(2.4,'통신 끊김',radar(1)+[l('k/creak1',.38,16,.11,delay=.065)],.15)
cue(3.6,'날짜 스탬프',ink(2),-.1)
cue(4.8,'지구 지도 펼침',flip(2,-3),-.19,.62)
cue(6,'콜로라도 핀',pin(-1),-.31,.58)
cue(7.2,'캘리포니아 핀',pin(3),.27,.58)
cue(8.4,'전송자료 타자',keys([4,8,2,5]),-.1)
cue(9.6,'파일 열기',flip(1,-1),.15)
cue(10.8,'운동량 메모',keys([6,8,1]),-.18,.55)
cue(12,'송신측 숫자 1',ink(0),-.22)
cue(13.2,'파운드힘초 밑줄',[l('k/cloth4',.66,2,.31,hp=800),l('k/bookPlace3',.24,10,.09,delay=.12)],-.22,.56)
cue(14.4,'수신측 숫자 1',ink(3),.24)
cue(15.6,'뉴턴초 밑줄',[l('k/cloth3',.70,6,.27,hp=800),l('k/metalClick',.29,6,.1,delay=.12)],.22,.57)
cue(16.8,'두 지면 겹침',flip(3,1)+[l('k/bookFlip2',.42,-1,.25,delay=.12)],0,.61)
cue(18,'4.45배 차이',ink(-5)+[l('k/metalPot2',.47,-8,.48,lp=1450,decay=.19)],.05,.69)
cue(19.4,'확대경 놓임',[l('k/metalLatch',.52,-5,.19),l('k/bookPlace2',.43,-4,.20,delay=.05)],-.18)
cue(20.7,'궤도 그래프',flip(1,3)+radar(-1),.09)
cue(22.1,'예상 궤도',radar(1),-.23,.57)
cue(23.4,'실제 접근',radar(-3)+[l('k/cloth1',.4,-5,.46,reverse=True)],.22,.6)
cue(24.7,'마지막 신호 절단',[l('k/creak3',.68,16,.12,hp=990),l('k/metalLatch',.55,-1,.17,delay=.07),l('k/dropLeather',.47,-8,.20,delay=.15)],0,.67)
cue(26,'최종 기사 문장',keys([1,5,6,3]),-.14,.56)
cue(27.3,'증거 도장',ink(-7)+[l('k/bookClose',.56,-3,.32)],0,.64)
cue(28.5,'NASA 출처 페이지',flip(3,-4),.11,.55)
pak=dict(title='화성기후궤도선 / 편집국의 마지막 교신',duration=D,music_gain=.58,palette={'cello':dict(key='pizz',lp=1050,decay=.62),'foghorn':dict(key='bassoon',lp=1200,reverse=True),'stop':dict(key='k/metalPot1',lp=1250,decay=.19),'paper':dict(key='k/bookPlace3',hp=420,lp=2600,decay=.032)},notes=N,cues=C)
(R/'plans/03.json').write_text(json.dumps(pak,ensure_ascii=False,indent=1)+'\n')

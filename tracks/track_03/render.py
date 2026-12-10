from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,random,os
P=os.path.dirname(__file__);W,H=1080,1920
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(n):return ImageFont.truetype(F,n)
def duck(im,x,y,s=1,col='#FFD350'):
 l=Image.new('RGBA',(400,350));d=ImageDraw.Draw(l)
 # sculpted sticker silhouette, creamy border
 d.ellipse((34,149,333,295),fill=col,outline='white',width=12);d.ellipse((198,43,337,198),fill=col,outline='white',width=12)
 d.polygon([(302,110),(379,132),(310,159)],fill='#F8934B',outline='white',width=7)
 d.ellipse((111,177,248,247),fill='#EDB638');d.arc((111,177,248,247),0,180,fill='#D89A28',width=4)
 d.ellipse((276,88,291,106),fill='#182C43');d.ellipse((278,89,283,94),fill='white')
 d.arc((214,68,294,137),180,257,fill='#FFEB9F',width=10)
 l=l.resize((int(400*s),int(350*s)),Image.Resampling.LANCZOS)
 shadow=Image.new('RGBA',im.size);sd=ImageDraw.Draw(shadow);sd.ellipse((x+30*s,y+275*s,x+350*s,y+320*s),fill=(0,15,40,65));shadow=shadow.filter(ImageFilter.GaussianBlur(12));im.alpha_composite(shadow);im.alpha_composite(l,(int(x),int(y)))
def toy(im,k,x,y,sz):
 # Original specimen stickers, rendered large and resampled once for smooth silhouettes.
 if k==0: return duck(im,x,y,sz/400)
 l=Image.new('RGBA',(400,350)); q=ImageDraw.Draw(l)
 ink='#163747'
 def e(box,col,edge='white',w=9):q.ellipse(box,fill=col,outline=edge,width=w)
 if k==1:
  for box in [(84,218,150,280),(225,213,298,277),(267,120,381,222)]:e(box,'#88DBF1')
  e((37,106,299,249),'#56AFCD');q.arc((52,103,270,251),195,304,fill='#A3EBF4',width=11)
  q.line([(103,131),(148,175),(201,153),(219,118)],fill='#327D98',width=6);q.line([(148,175),(132,213)],fill='#327D98',width=6)
  e((334,150,348,166),ink,ink,1)
 elif k==2:
  for box in [(49,200,163,271),(234,198,348,270),(72,104,326,260)]:e(box,'#7BC891')
  for lx in (108,229):
   e((lx,71,lx+65,151),'#91D79D');e((lx+25,91,lx+41,112),ink,ink,1)
  q.arc((140,155,251,209),10,170,fill='#245C55',width=7)
 else:
  e((21,208,177,266),'#AD685D');e((103,134,290,266),'#DF836B')
  e((146,82,321,235),'#E88B74')
  for lx in (149,268):e((lx,63,lx+47,117),'#E88B74')
  for lx in (190,257):e((lx,137,lx+13,152),ink,ink,1)
  e((197,161,273,202),'#F6C3A0','#F6C3A0',1);e((222,165,244,181),ink,ink,1)
  q.rounded_rectangle((221,190,238,209),radius=3,fill='#FFF6DA')
 l.thumbnail((sz,int(sz*350/400)),Image.Resampling.LANCZOS);im.alpha_composite(l,(int(x),int(y)))
def text(d,pos,t,size=36,fill='white'):d.text(pos,t,font=font(size),fill=fill,anchor='mm')
def tile(d,x,y,s=1):
 pts=[(x,y),(x+300*s,y+110*s),(x,y+220*s),(x-300*s,y+110*s)]
 d.polygon([(x-300*s,y+110*s),(x,y+220*s),(x,y+285*s),(x-300*s,y+175*s)],fill='#116582')
 d.polygon([(x,y+220*s),(x+300*s,y+110*s),(x+300*s,y+175*s),(x,y+285*s)],fill='#0B435D')
 d.polygon(pts,fill='#3DC1C8');d.line(pts+[pts[0]],fill='#81E5DF',width=3)
def arrow(d,points,c='#9FEFE1',w=8):
 d.line(points,fill=c,width=w,joint='curve');a,b=points[-2:];ang=math.atan2(b[1]-a[1],b[0]-a[0]);d.polygon([b,(b[0]-28*math.cos(ang-.55),b[1]-28*math.sin(ang-.55)),(b[0]-28*math.cos(ang+.55),b[1]-28*math.sin(ang+.55))],fill=c)
for i in range(14):
 random.seed(13)
 phase=i/13;top=(18-int(phase*10),48-int(phase*25),75-int(phase*30));bottom=(38-int(phase*20),130-int(phase*75),151-int(phase*60))
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 for y in range(H):
  a=y/H;d.line((0,y,W,y),fill=tuple(int(top[k]*(1-a)+bottom[k]*a) for k in range(3)))
 # atmosphere: light source shifts daytime into moonlight
 if i<8:d.ellipse((750,280,890,420),fill=('#FFDDB2' if i>4 else '#FBE8A9'))
 else:
  d.ellipse((780,295,868,383),fill='#D8F6EB')
  for n in range(34):
   x=random.randrange(80,1000);y=random.randrange(210,620);d.ellipse((x,y,x+3,y+3),fill='#B4D4E0')
 d.rounded_rectangle((70,94,400,153),radius=29,fill='#123B52',outline='#41788A',width=2);text(d,(235,121),'바다의 분실물 파일',26,'#AFE9E3')
 text(d,(970,121),f'{i+1:02d}',27,'#91C9D2')
 # perspective water planes and wave marks
 tile(d,540,670,1.75)
 for k in range(25):
  x=random.randrange(95,970);y=random.randrange(835,1080)
  d.arc((x,y,x+58,y+16),0,180,fill='#8AE1DA',width=3)
 if i in [0,13]:
  duck(im,250,560,1.6);d=ImageDraw.Draw(im);text(d,(540,1160),'실화 기반 시각적 재구성',30,'#D0F7EF')
 elif i==1:
  # dimensional cargo ship
  d.polygon([(190,800),(800,800),(925,735),(840,920),(295,920)],fill='#E6EDF0',outline='#FFF6DB',width=5)
  d.polygon([(295,920),(840,920),(795,980),(340,980)],fill='#E86C59')
  for j,c in enumerate(['#EFAB63','#4CB2A8','#9D96DB']):
   x=275+j*160;d.rectangle((x,635,x+145,805),fill=c,outline='#F2F5E9',width=5)
   for z in range(5):d.line((x+15+z*27,650,x+15+z*27,790),fill='#FFFFFF55',width=3)
  for j in range(17):x=100+j*57;d.line((x,430,x-70,620),fill='#99BDCC',width=5)
 elif i==2:
  d.polygon([(280,670),(720,590),(825,820),(385,900)],fill='#DF9471',outline='white',width=8)
  d.polygon([(385,900),(825,820),(825,1000),(385,1080)],fill='#985A57',outline='white',width=8)
  duck(im,305,610,.9)
 elif i==3:
  d.rounded_rectangle((95,352,985,1196),radius=35,fill='#F1EDE1',outline='#DEE2CB',width=5)
  text(d,(540,442),'분실 화물 명세',54,'#264D58');text(d,(540,547),'장난감 총 28,800개',68,'#183E53')
  d.line((152,624,928,624),fill='#B0BCAF',width=4)
  for k,(xx,yy) in enumerate([(205,635),(613,635),(205,893),(613,893)]):
   toy(im,k,xx,yy,245);text(d,(xx+125,yy+193),['오리','거북이','개구리','비버'][k],36,'#22434A')
 elif i==4:
  for k,(xx,yy,sz) in enumerate([(692,530,235),(104,902,246),(504,756,222),(316,627,174)]):
   d.arc((xx-110,yy+sz*.71,xx+sz*.64,yy+sz*.94),5,160,fill='#AFEFDA',width=5);toy(im,k,xx,yy,sz)
 elif i==5:
  d.polygon([(80,900),(250,810),(410,960),(590,1000),(900,1140),(230,1160)],fill='#E3D2B3')
  duck(im,310,680,1)
  for j in range(9):d.ellipse((200+j*57,1010+(j%3)*20,214+j*57,1025+(j%3)*20),fill='#B5AB96')
 elif i==6:
  duck(im,200,650,1.15);d=ImageDraw.Draw(im)
  d.ellipse((640,590,890,840),outline='#FCF2C6',width=25);d.line((835,810,955,975),fill='#E6A272',width=35)
  text(d,(762,713),'?',110,'#FFF4C1')
 elif i==7:
  d.rounded_rectangle((160,510,925,1110),radius=30,fill='#EAF1E8',outline='white',width=7)
  for x in range(190,920,80):d.line((x,530,x,1080),fill='#C4DBD5',width=2)
  for y in range(550,1090,75):d.line((180,y,900,y),fill='#C4DBD5',width=2)
  pts=[(250,960),(400,790),(570,850),(750,620)];arrow(d,pts,'#258C94',9)
  for x,y in pts:d.ellipse((x-12,y-12,x+12,y+12),fill='#E37659')
  duck(im,490,690,.6)
 elif i==8:
  duck(im,300,660,1.05);d=ImageDraw.Draw(im)
  arrow(d,[(180,650),(370,560),(650,580),(850,660)],'#F5E5BB',12)
  arrow(d,[(170,1090),(350,1010),(590,1035),(870,980)],'#ADF5DB',12)
  text(d,(300,490),'바람',40);text(d,(830,1090),'해류',40)
 elif i==9:
  # A cutaway contrasts with the top-down current map that follows.
  d.rounded_rectangle((97,515,983,1180),radius=45,fill='#BADDD6',outline='#E5E9CF',width=7)
  text(d,(540,590),'수면 아래를 보면',52,'#214854')
  pts=[(104+k,875+int(26*math.sin(k/115))) for k in range(0,873,8)]
  d.polygon(pts+[(969,1120),(104,1120)],fill='#226982');d.line(pts,fill='#EEFADE',width=8)
  for k in range(3):
   h=939+k*59; arrow(d,[(165,h),(345,h-14),(520,h+6),(710,h-8),(870,h+2)],'#7DD0C9',6)
  toy(im,1,403,688,245)
 elif i==10:
  for k in range(3):
   pts=[]
   for a in range(10,330,7):t=math.radians(a+k*50);pts.append((540+(330-k*70)*math.cos(t),870+(175-k*30)*math.sin(t)))
   arrow(d,pts,'#A4F0DB',9)
  duck(im,370,660,.85)
 elif i==11:
  # A beachcomber's record of a real museum specimen rather than repeating the map.
  d.rounded_rectangle((125,385,955,1220),radius=24,fill='#F4EBCE',outline='#E2D3B5',width=8)
  text(d,(540,495),'해안 발견 기록',66,'#294956')
  d.rectangle((230,585,850,958),fill='#A9D4C9');toy(im,3,344,584,391)
  text(d,(540,1037),'발견 장소  ·  알래스카 시트카',38,'#294956')
  text(d,(540,1110),'비버 장난감  /  박물관 소장',36,'#426569')
 elif i==12:
  duck(im,260,670,1.05);d=ImageDraw.Draw(im)
  d.ellipse((290,630,810,1150),outline='#FFB8A1',width=19);d.line((360,700,740,1080),fill='#FFB8A1',width=19)
 # lower space purposefully reserved for root captions
 d=ImageDraw.Draw(im);d.line((80,1380,1000,1380),fill='#498A99',width=2)
 text(d,(540,1770),'FRIENDLY FLOATEES  /  1992',22,'#79AEB9')
 im.convert('RGB').save(f'{P}/{i:02d}.png')
thumb=Image.new('RGB',(1080,960),'#142D40')
for i in range(14):
 im=Image.open(f'{P}/{i:02d}.png');im.thumbnail((216,384));thumb.paste(im,((i%5)*216,(i//5)*320))
thumb.save(f'{P}/contact.jpg')

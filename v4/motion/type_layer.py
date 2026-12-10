"""Optically measured native-timed Korean dialogue captions and perspectival evidence lettering."""
from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw
import numpy as np, math, re
from ink_comp import cv
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
SERIF='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SAFE=(68,220,920,1500)
@lru_cache(120)
def font(px,face=FONT):return ImageFont.truetype(face,px,index=1)
def rgb(c):return tuple(bytes.fromhex(c.replace('#','')))
def normal(s):return re.sub('[^0-9a-zA-Z가-힣]','',s)
def groups(lines,palette=None):
    out=[]
    for i,l in enumerate(lines):
        ws=[w for w in l.get('words',[]) if w.get('text','').strip()]
        if not ws: raise ValueError(f'{i}: no true word timings')
        # Map provider tokens to original screenplay punctuation and word spacing, with deterministic guard.
        source=l['text'].strip().split()
        if len(ws)==len(source) and all(normal(w['text'])==normal(k) for w,k in zip(ws,source)):
            ws=[{**w,'text':k} for w,k in zip(ws,source)]
        g=[];chunks=[]
        for w in ws:
            text=w['text'].strip()
            if len(text)>14: raise ValueError(f'Unbroken token >14; phrase editor required: {text}')
            prev=g[-1] if g else None
            if g and (len(' '.join(x['text'] for x in g+[w]))>14 or (float(w['start'])-float(prev['end'])>.24)
                      or prev['text'].endswith(('?','!','.','…')) and len(' '.join(x['text'] for x in g))>=4):
                chunks.append(g);g=[]
            g.append(w)
        if g:chunks.append(g)
        # Merge tiny end fragments by moving a word off the previous phrase when feasible.
        for j in range(1,len(chunks)):
            bef,cur=chunks[j-1],chunks[j]
            if len(' '.join(x['text'] for x in cur))<=3 and len(bef)>1 and not bef[-1]['text'].endswith(('.','?','!')):
                if len(' '.join(x['text'] for x in [bef[-1]]+cur))<=14:cur.insert(0,bef.pop())
        # Preserve the director's sentence breaks and exact punctuation when an exact series of
        # native token boundaries spans those authored phrases. No within-token timing invention.
        preferred=l.get('subtitle_chunks',[]);author_g=[];j=0
        for phrase0 in preferred:
            target=normal(phrase0);arr=[];acc=''
            while j<len(ws) and len(acc)<len(target):
                arr.append(ws[j]);acc+=normal(ws[j]['text']);j+=1
            if not arr or acc!=target or len(phrase0)>14:author_g=[];break
            author_g.append(arr)
        if preferred and author_g and j==len(ws) and len(author_g)==len(preferred):
            chunks=author_g;preferred_text=list(preferred)
        else:preferred_text=[]
        for chunk_no,g in enumerate(chunks):
            if not g:continue
            phrase=preferred_text[chunk_no] if preferred_text else ' '.join(w['text'].strip() for w in g)
            hi=l.get('accent',l.get('keyword','')); hi=hi if isinstance(hi,str) else ''
            speaker=l.get('speaker','')
            out.append(dict(id=l.get('id',i),speaker=speaker,text=phrase,start=round(g[0]['start'],5),end=round(g[-1]['end'],5),
                            source_words=[{'text':w['text'],'start':round(w['start'],5),'end':round(w['end'],5)} for w in g],accent=hi if hi and hi in phrase else '',tone=(palette or {}).get(speaker,'#FFE7AB'),speaker_label=(l.get('label','') if chunk_no==0 else ''),natural_end=round(g[-1]['end'],5)))
    for i,c in enumerate(out):
        # Hold across intra-utterance whitespace for visual calm (onset is the actual provider time).
        if i+1<len(out) and c['id']==out[i+1]['id']:
            c['end']=min(out[i+1]['start'], c['end']+.14)
    return out
def box_for(d,pt,f,stroke):return d.textbbox((0,0),pt,font=f,stroke_width=stroke)
def cap_sprite(c,track=1):
    col=rgb(c['tone']);opening=c['id'];phrase=c['text'];em=c['accent'];font_px=69
    idx=phrase.find(em) if em else -1; parts=[(phrase,False)] if idx<0 else [(phrase[:idx],False),(em,True),(phrase[idx+len(em):],False)]
    parts=[(p,e) for p,e in parts if p]
    for px in range(font_px,39,-1):
        widths=[font(px+3 if e else px).getlength(p) for p,e in parts]
        if sum(widths)<=803:break
    color=(255,249,227) if track==1 else (250,247,227);emc=col
    # A narrow ink backplate only behind the current phrase. No dead box outside text.
    W=min(851,math.ceil(sum(widths))+50);H=155 if track==1 else 126
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
    bx0,by0,bx1,by1=0,14,W-1,111
    if track==1:
        # Drama captions are lettered into the art, not thick app-style lozenges. An offset
        # outline is enough to survive the bride's white gown. Small named tags allow muted use
        # without recognizing either actor from captions by color alone.
        label=c.get('speaker_label','')
        if label:
            tagfont=font(23);tw=int(tagfont.getlength(label))+27
            dx=max(8,(W-tw)//2);dt=2
            d.rounded_rectangle((dx,dt,dx+tw,dt+36),radius=10,fill=(21,24,24,212))
            d.ellipse((dx+4,dt+15,dx+10,dt+21),fill=(*col,255))
            d.text((dx+15,dt+17),label,font=tagfont,anchor='lm',fill=(*col,255))
        d.rounded_rectangle((2,67,13,89),radius=3,fill=(*col,255),outline=(27,30,29,245),width=2)
    else:
        d.polygon([(1,24),(W-7,13),(W-1,98),(10,110)],fill=(29,33,31,238))
    x=22 if track==1 else 23
    for (part,is_em),dx in zip(parts,widths):
        f=font(px+3 if is_em else px)
        baseline=80 if track==1 else 61
        if track==1:
            d.text((x+1,baseline+2),part,font=f,anchor='lm',fill=(10,14,16,170),stroke_width=6,stroke_fill=(10,14,16,170))
        d.text((x,baseline),part,font=f,anchor='lm',fill=(*((emc if is_em else color)),255),stroke_width=4 if track==1 else 1,stroke_fill=(20,22,23,255))
        x+=dx
    bbox=im.getbbox();return im.crop(bbox)
def cap_placement(sprite,track,anchor=None):
    X,Y=anchor or (498,1336 if track==1 else 1345)
    x=round(X-sprite.width/2);y=round(Y-sprite.height/2);l,t,r,b=SAFE
    x=max(l,min(x,r-sprite.width));y=max(t,min(y,b-sprite.height))
    coords=[x,y,x+sprite.width,y+sprite.height]
    if x<l or y<t or coords[2]>r or coords[3]>b:raise ValueError(f'caption unsafe {coords}')
    return coords
def overlay(bgr,sprite,xy,w=1080):
    x0,y0,x1,y1=xy
    if w!=1080:
        scl=w/1080;x0,y0,x1,y1=(round(v*scl) for v in xy)
        sprite=sprite.resize((x1-x0,y1-y0),Image.Resampling.LANCZOS)
    rgba=np.asarray(sprite);roi=bgr[y0:y1,x0:x1]
    if roi.shape[:2]!=rgba.shape[:2]:raise ValueError((roi.shape,rgba.shape,xy))
    a=rgba[:,:,3:4].astype(np.uint16)
    roi[:]=((roi.astype(np.uint16)*(255-a)+rgba[:,:,:3][:,:,::-1].astype(np.uint16)*a+127)//255).astype(np.uint8)
def evidence_layer(src,lettering):
    """Overlay authored Korean characters only onto the blank art evidence. Coordinates within covered plate, TL/TR/BR/BL."""
    if not lettering:return src
    h,w=src.shape[:2]
    q=np.asarray(lettering['quad'],np.float32)*[w-1,h-1];q=np.float32(q)
    rows=lettering['text'];rows=[rows] if isinstance(rows,str) else rows
    if not 1<=len(rows)<=4:raise ValueError('one short artifact, 1..4 lines')
    sw=880;sh=round(sw*((np.linalg.norm(q[0]-q[3])+np.linalg.norm(q[1]-q[2]))/(np.linalg.norm(q[0]-q[1])+np.linalg.norm(q[2]-q[3])+1e-4)))
    sh=max(80,min(sh,1100));im=Image.new('RGBA',(sw,sh));d=ImageDraw.Draw(im)
    if lettering.get('style')=='incoming':
        d.rounded_rectangle((10,5,sw-8,sh-6),radius=min(44,sh*.19),fill=(250,245,230,248),outline=(188,175,153,240),width=3)
        d.polygon([(13,sh*.26),(0,sh*.15),(12,sh*.17)],fill=(246,242,226,248))
    color=rgb(lettering.get('color','#272422'))
    px=max(20,min(127,round(sh/(len(rows)*1.25))))
    while max(font(px).getlength(r) for r in rows)>sw*.92 and px>12:px-=1
    for j,row in enumerate(rows):d.text((sw*.045,sh*(j+.5)/len(rows)),row,font=font(px),anchor='lm',fill=(*color,250))
    H=cv.getPerspectiveTransform(np.float32([[0,0],[sw,0],[sw,sh],[0,sh]]),q)
    warped=cv.warpPerspective(np.array(im),H,(w,h),flags=cv.INTER_LANCZOS4)
    a=warped[:,:,3].astype(np.float32)/255
    return cv.blendLinear(src,np.ascontiguousarray(warped[:,:,2::-1]),1-a,a)

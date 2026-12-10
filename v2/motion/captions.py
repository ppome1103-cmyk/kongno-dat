"""Build native-timed, independently verifiable Korean kinetic caption events."""
import math, re, os
from pathlib import Path
from PIL import ImageFont
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def ass_time(s):
    h,cs=divmod(max(0,round(s*100)),360000); m,cs=divmod(cs,6000); s,cs=divmod(cs,100)
    return f'{h}:{m:02}:{s:02}.{cs:02}'
def esc(s):return str(s).replace('\\','／').replace('{','〔').replace('}','〕').replace('\n',' ')
def build(words,shots,duration):
    words=sorted([dict(w,text=esc(w.get('text',w.get('word',''))).strip()) for w in words if w.get('text',w.get('word','')).strip()],key=lambda w:w['start'])
    group=[]; groups=[]; idx=0
    font=ImageFont.truetype(FONT,65,index=1)
    for i,w in enumerate(words):
        w['_next']=words[i+1]['start'] if i+1<len(words) else duration
        start=max(0,float(w['start'])); end=min(duration,float(w.get('end',start+w.get('duration',.2))))
        if end <= start:continue
        w.update(start=start,end=end)
        while idx+1 < len(shots) and start>=shots[idx+1]['start']:idx+=1
        old=group[-1] if group else None
        s=' '.join(x['text'] for x in group+[w])
        if group and (len(group)>=4 or old['shot']!=idx or start-old['end']>.14 or font.getlength(s)>687 or start-group[0]['start']>1.32 or old['text'].endswith(('.','?','!'))):
            groups.append(group); group=[]
        w['shot']=idx; group.append(w)
    if group:groups.append(group)
    head='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Noto Sans CJK KR,65,&H00E4E7EA,&H00E4E7EA,&H000E1016,&H6406080D,-1,0,0,0,100,100,0,0,1,4,2,5,105,173,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    out=[]; audit=[]; tick=30
    for g in groups:
        ix=g[0]['shot']; shot=shots[ix]
        col='41CAFF' if shot.get('action') not in ('hit','glitch') else '707CFF'
        center=510; y=int(shot.get('subtitle_y',1330)); y=max(300,min(1430,y))
        width=font.getlength(' '.join(w['text'] for w in g)); fontsize=min(int(shot.get('subtitle_size',65)),max(30,int(65*758/max(1,width))))
        for k,w in enumerate(g):
            t=w['start']; en=min(w['end']+.035, w['_next'])
            if en-t<.013:continue
            # Whole-line transform is minimal and relaxes within two frames.
            px=center+((1 if k%2 else -1) if shot.get('action') in ('hit','glitch') else 0)
            tags=r'{\an5\pos(%d,%d)\fs%d\fscx102\fscy102\t(0,90,\fscx100\fscy100)\bord4.2\shad1.9}'%(px,y,fontsize)
            line=' '.join((r'{\1c&H'+((col if piece.get('keyword',True) else 'C5EAF5') if j==k else 'DFE1E3')+r'&}'+piece['text']) for j,piece in enumerate(g))
            out.append(f'Dialogue: 0,{ass_time(t)},{ass_time(en)},D,,0,0,0,,{tags}{line}')
            audit.append(dict(word=w['text'],provider_start=round(t,4),provider_end=round(w['end'],4),planned_start=round(t,2),planned_end=round(en,2),video_frame=math.ceil(t*tick-1e-8),uncertainty='projected provider word onset, not independent alignment',xspan=[round(center-min(695,width)*.53-6),round(center+min(695,width)*.53+6)],yspan=[y-56,y+56]))
    return head+'\n'.join(out)+'\n',audit

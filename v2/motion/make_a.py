"""Map approved direction and Typecast to the 26 authored A-plates. No fallback timing."""
from pathlib import Path
import argparse,json,sys
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--round',type=int,default=0);p.add_argument('--allow-pending',action='store_true');a=p.parse_args()
    d=Path(__file__).resolve().parents[1]; plan=json.loads((d/'story/track_a.json').read_text());voice_file=d/'sound'/f'work_a/round{a.round}/words_a.json'; voice=json.loads((voice_file if voice_file.exists() else d/'sound/words_a.json').read_text())
    # sound word offsets already include native word alignment through compression/trim.
    cuts=[(0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(5,.50),(6,0),(7,0),(8,0),(9,0),(10,0),(11,0),(12,0),(13,0),(14,0),(15,0),(15,.52),(16,0),(17,0),(18,0),(18,.52),(19,0),(20,0),(21,0),(21,.52)]
    # Practical points of attention. Source images may override based on actual photographed prop.
    moves=['hit','slide','rack','reach','push','orbit','slide','rack','reverse','follow','slide','reach','rack','dolly','orbit','push','follow','rack','reverse','dolly','tension','rack','orbit','reach','hit','reverse']
    focus=[(.55,.46),(.48,.42),(.53,.45),(.5,.55),(.50,.47),(.47,.46),(.49,.61),(.52,.54),(.55,.44),(.47,.55),(.45,.48),(.55,.57),(.5,.61),(.50,.41),(.48,.52),(.5,.54),(.51,.50),(.46,.53),(.52,.39),(.50,.52),(.52,.43),(.47,.52),(.53,.52),(.50,.5),(.49,.54),(.5,.44)]
    direction=json.loads((d/'story/track_a_shots.json').read_text())['shots']
    assert len(direction)==26
    cuts=[(sh['phrase'],sh['slice']) for sh in direction]
    focus=[sh['focus'] for sh in direction]
    mapt={'impact':'hit','dolly':'dolly','handheld':'handheld','track_right':'track_right','track_left':'track_left','parallax':'orbit','rack':'rack','tilt':'tilt','slide':'slide','orbit':'orbit','rake':'rake','pullback':'reverse'}
    moves=[mapt.get(sh['motion'],'push') for sh in direction]
    overrides={}
    for r in range(1,a.round+1):
        o=d/'motion'/f'polish_r{r}.json'
        if o.exists():
            for k,v in json.loads(o.read_text()).items():overrides.setdefault(k,{}).update(v)
    p=voice['phrases'];f=lambda s:round(s*30)/30
    t=[f(p[i]['start']+(p[i]['end']-p[i]['start'])*v) for i,v in cuts]+[f(voice['duration'])]
    t[0]=0
    out=[]
    ids=list(range(1,len(cuts)+1))
    if a.round>=1:
        frozen=list(zip(cuts,moves,focus,ids))
        combos=sorted([*frozen,((5,.78),'rack',[.52,.6],27),(((20,.34) if a.round>=2 else (17,.56)),'rake',[.48,.55],28)],key=lambda it:it[0])
        cuts,moves,focus,ids=map(list,zip(*combos))
        t=[f(p[i]['start']+(p[i]['end']-p[i]['start'])*v) for i,v in cuts]+[f(voice['duration'])];t[0]=0
    # Keep the exit walking cue and kneeling image tied to what is actually spoken.
    if a.round>=1:
        # '한쪽' begins the one-knee action in Line 20; use provider marks, not a fixed guess.
        at=next((w['start'] for w in voice['words'] if w['line']==19 and '한쪽' in w['text']),None)
        if at is not None:t[ids.index(24)]=f(at)
    if a.round>=2:
        t[ids.index(9)]=f(t[ids.index(9)]+.24);t[ids.index(10)]=f(t[ids.index(10)]-.30)
        t[ids.index(28)]=f(next(w['start'] for w in voice['words'] if w['line']==20 and '장갑' in w['text']))
    for (ix,fraction),start,end,action,xy,j in zip(cuts,t[:-1],t[1:],moves,focus,ids):
        img=d/f'visual/frames/A{j:02}.jpg';mask=d/f'visual/masks/A{j:02}.png'
        if not mask.exists():mask=d/f'motion/mattes/A{j:02}.png'
        if a.round>=1 and j==13:
            img=d/'visual/revisions/A13_r1.jpg';mask=d/'visual/revisions/A13_r1_matte.png'
        if not img.exists() and not a.allow_pending:raise FileNotFoundError(img)
        item=dict(image=str(img),start=start,end=end,action=action,focus=list(xy),lamp_x=.46 if j%3==0 else .67,flicker=j in (1,9,16,19),dip=j==24,whiteflash=False)
        item['storyboard_id']=j
        if a.round>=2:item['subtitle_size']=82 if j in (1,8,25) else 75
        item['prop_motion']={4:'pass_photo',10:'swivel',12:'pass_photo',13:'nudge',15:'swivel',23:'lower',24:'lower'}.get(j,'')
        item['practical']={1:'pa_cuts',2:'platform',3:'glass_knock',5:'raking_photo',6:'raking_photo',16:'raking_photo',20:'raking_photo',28:'raking_photo'}.get(j,'')
        if mask.exists():item['mask']=str(mask)
        item.update(overrides.get(str(j),{}))
        if item.pop('hand_matte',False):item['mask']=str(d/f'motion/mattes/A{j:02}.png')
        if item.pop('mirror',False):
            from PIL import Image,ImageOps
            for k in ('image','mask'):
                if k in item:
                    orig=Path(item[k]); dest_img=a.out.resolve().parent/(orig.stem+'_mirror'+orig.suffix)
                    with Image.open(orig) as art: ImageOps.mirror(art).save(dest_img,**({'quality':98} if orig.suffix.lower()=='.jpg' else {}))
                    item[k]=str(dest_img)
            item['focus'][0]=1-item['focus'][0]
        if item.pop('pa_print',False):
            from diegetic import pa
            plate=a.out.resolve().parent/'a01_pa.jpg';pa(img,plate);item['image']=str(plate)
        if item.pop('end_walk',False):
            item['walk_mattes']={k:str(d/f'visual/revisions/A26_{k}.png') for k in ('mother','son','keyring')}
        if item.pop('board',False):
            from diegetic import board
            plate=a.out.resolve().parent/'a14_board.jpg';board(img,plate);item['image']=str(plate)
        out.append(item)
    dest=a.out.resolve();dest.parent.mkdir(parents=True,exist_ok=True)
    import os
    for item in out:
        for key in ('image','mask'):
            if key in item:item[key]=os.path.relpath(item[key],dest.parent)
    # Keep the plain wording intact; select motif words for color rather than desynchronizing to copy.
    words=voice['words']
    for w in words:
        k=plan['lines'][w['line']]['keyword'];w['keyword']=any(sub in w['text'] or w['text'].strip('.,?! ') in sub for sub in k.split())
    dest.write_text(json.dumps(dict(title=plan['title'],duration=t[-1],round=a.round,shots=out,words=words),ensure_ascii=False,indent=2))
    print(len(out),'shots',len(words),'native words;',t[-1],'sec;',max(b-a for a,b in zip(t,t[1:])),'longest cut (dynamic not still)')
if __name__=='__main__':main()

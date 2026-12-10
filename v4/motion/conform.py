"""Conform two real track WAVs + purpose-drawn cells to the approved shot design.
Run from any cwd. Input scheme source art filenames A01/B01 etc; explicit art_profiles support revised plates.
"""
from pathlib import Path
import json, argparse, os, sys
from conform_times import fit_cuts,remap
ROOT=Path(__file__).resolve().parents[1]
REL=Path(__file__).resolve().parent
MOVES={1:'tilt_down right press drop swivel press left withdraw right tilt_up rack doubt slide_l left press right lock doubt deadpan withdraw snap pivot press release right tilt_up retreat drop'.split(),2:'press drop swivel withdraw right press follow orbit snap dolly press swivel hold slide_l snap rack withdraw tilt_down enter release catch right deadpan tilt_down drop swivel punch'.split()}
ACTS={1:'lean recoil lean pass pass nod pass lean recoil lean pass nod pass lean nod lean none nod lean recoil recoil lean nod lean nod pass lean pass'.split(),2:'lean nod lean nod recoil lean lean pass nod lean lean nod pass pass recoil none nod pass lean pass recoil nod lean nod pass nod nod'.split()}
# Repeated original drawings are intentionally shown from differentiated areas, not in unrelated aesthetics.
SELECT_SCALE={1:[1.025,1.00,1.26,1.00,1.00,1.00,1.12,1.12,1.00,1.01,1.00,1.04,1.13,1.15,1.00,1.04,1.0,1.17,1.02,1.09,1.19,1.07,1.12,1.19,1.00,1.00,1.06,1.00],
              2:[1.04,1.02,1.00,1.00,1.20,1.17,1.00,1.05,1.18,1.03,1.00,1.20,1.19,1.0,1.14,1.01,1.16,1.00,1.03,1.07,1.00,1.04,1.15,1.00,1.14,1.02,1.06]}
def read(p):return json.loads(p.read_text())
def pickplate(art,id):
    for folder in [art/'plates',art/'frames',art]:
        for ext in ['png','jpg','webp','jpeg']:
            p=folder/(id+'.'+ext)
            if p.is_file():return p
    avail=[p for p in art.rglob('*') if p.is_file() and p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'} and p.stem.split('_')[0]==id and 'mask' not in str(p).lower()]
    if len(avail)==1:return avail[0]
    raise FileNotFoundError(f'No unique art file for {id} in {art}: {avail}')
def rel(p):return os.path.relpath(p,REL)
def build(n):
    design=read(ROOT/f'track{n}.json');snd=ROOT/'audio'/f't{n}';audio=read(snd/'timeline.json');D=audio['duration'];art=ROOT/'visual'/f'track{n}';profiles_path=REL/f'art_profile_{n}.json'
    profiles=read(profiles_path) if profiles_path.exists() else {'plates':{},'shots':{}}
    lines=audio['lines'];al={l['id']:l for l in lines};designlines={l['id']:l for l in design['lines']}
    seen_sp=set()
    for l in lines:
        orig={**designlines[l['id']],**profiles.get('lines',{}).get(l['id'],{})};l['keyword']=orig['keyword'];l['subtitle_chunks']=orig['subtitle_chunks']
        if n==1 and l['speaker'] not in seen_sp:l['label']={'소연':'신부 · 소연','진아':'친구 · 진아'}.get(l['speaker'],l['speaker'])
        seen_sp.add(l['speaker'])
    # Fit all prescribed turns, then fractional within-turn cuts. For internal keywords give actual onset priority if
    # it sits within the approved beat (avoid accidentally cutting at line onset for a later intra-line boundary).
    desire=[];locked=[];ev=[];ww=[w['start'] for l in lines for w in l['words']];fin=[]
    for i,s in enumerate(design['shots']):
        dl=designlines[s['line_id']]; line=al[s['line_id']]; p=(s['start']-dl['start'])/max(.05,dl['end']-dl['start'])
        if abs(p)<.03:
            t=line['start'];locked.append(i)
        else:
            t=line['start']+(line['end']-line['start'])*p
            for word in line['words']:
                if abs(t-word['start'])<.2 and (s['keyword'] in word['text'] or word['text'] in s['keyword']):
                    t=word['start'];break
        desire.append(0 if i==0 else t)
        if 'insert' in s:ev.append(i)
    # With approved paper sequence, show the clipping on glass through the real '슥' rub.
    # Shift in-cut and preceding two-shot so the full wipe is finished before cutting to the cloth.
    use_backup=(n==2 and len(list((art/'plates').glob('T2S*.jpg')))<len(design['shots']) and (art/'backup'/'B12.png').is_file())
    if use_backup:
        rub=next(w['start'] for w in al['t2_10']['words'] if w['text']=='슥')
        desire[12]=rub-2.49;desire[13]=rub+.28
        desire[19]=next(w['start'] for w in al['t2_13']['words'] if '살구색' in w['text'])
        locked=list(set(locked+[12,13,19]))
    cuts=fit_cuts(desire,D,ww,ev,locked)
    for i,s in enumerate(design['shots']):
        canonical=s['plate']; plate=canonical
        if use_backup:f=pickplate(art/'backup',canonical)
        else:
            try:f=pickplate(art,s['id']);plate=s['id']
            except FileNotFoundError:f=pickplate(art,canonical)
        cfg=profiles.get('plates',{}).get(plate,{}).copy()
        cfg.update(profiles.get('shots',{}).get(s['id'],{}))
        if use_backup:cfg.update(profiles.get('backup_shots',{}).get(s['id'],{}))
        # For freshly drawn 27-per-27 boards, design each new crop from what's actually in the new picture.
        # Default portrait stays open; do not inherit zoom intended to break up 12 repeated plates.
        base_zoom=SELECT_SCALE[n][i] if canonical==plate else 1.0
        o=dict(id=s['id'],start=cuts[i]/30,plate=rel(f),focus=s['focus'],move=MOVES[n][i],acting=ACTS[n][i],zoom=base_zoom);o.update(cfg)
        for df in [art/'masks'/(plate+'.png'),art/'plates'/(plate+'.mask.png'),art/'mattes'/(plate+'.png')]:
            if df.is_file() and 'subject_poly' not in cfg:o['mask']=rel(df);break
        if o.get('mask') and not (REL/o['mask']).is_file():o['mask']=rel(art/o['mask'])
        if o.get('events'):
            from copy import deepcopy
            o['events']=deepcopy(o['events'])
            for e in o['events']:
                trigger=e.pop('word',None)
                if trigger:
                    native=al[s['line_id']]['words']
                    hits=[w for w in native if trigger in w['text']]
                    if hits:e['time']=hits[0]['start']
        if o.get('loose_ink'):
            o['loose_ink']=dict(o['loose_ink'])
            trigger=o['loose_ink'].pop('word',None)
            cue_line=o['loose_ink'].pop('line_id',s['line_id']);hits=[w for w in al[cue_line]['words'] if trigger and trigger in w['text']]
            if hits:o['loose_ink']['time']=hits[0]['start']
        if s.get('insert'):
            if 'evidence' not in o:raise ValueError('Need visually calibrated evidence quad for '+s['id'])
            o['evidence']['text']=s['insert']['text']
        fin.append(o)
    speakers={'소연':'#FFC19C','진아':'#95DED0','모서리':'#F38F72'}
    doc=dict(track=n,title=design['title'],duration=D,palette=speakers,lines=lines,shots=fin,audio=rel(snd/'master.wav'))
    outf=REL/f'track{n}_conform.json'
    outf.write_text(json.dumps(doc,indent=2,ensure_ascii=False));return outf
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('track',type=int,choices=[1,2]);a=p.parse_args();print(build(a.track))

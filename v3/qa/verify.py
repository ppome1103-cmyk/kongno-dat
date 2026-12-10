#!/usr/bin/env python3
"""Audit the encoded deliverable. Designed to flag, NOT automatically approve, candidate cuts."""
import argparse, hashlib, json, math, re, subprocess
from fractions import Fraction
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

def pipe(cmd): return subprocess.check_output(cmd)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def stream(p,fil,w,h):
    cmd=['ffmpeg','-v','error','-threads','2','-i',str(p),'-map','0:v:0','-vf',fil,'-fps_mode','passthrough','-threads','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    return np.frombuffer(pipe(cmd), np.uint8).reshape(-1,h,w,3)
def packet_audio(p):
    return hashlib.sha256(pipe(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c:a','copy','-f','adts','pipe:1'])).hexdigest()
def metrics(p):
    a=subprocess.run(['ffmpeg','-nostats','-hide_banner','-threads','2','-i',str(p),'-map','0:a:0','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
    j=json.JSONDecoder().raw_decode(a[a.rindex('{'):])[0]
    return float(j['input_i']),float(j['input_tp'])
def intervals(starts):
    groups=[]
    for k in starts:
        if groups and k<=groups[-1][1]:groups[-1][1]=k+9
        else:groups.append([k,k+9])
    return [[round(i/6,3),round(j/6,3)] for i,j in groups]
def visual(p):
    # 6Hz; area downsample then Gaussian blur suppresses grain/noisy pixels. Check the spatial
    # map of the *maximum* excursion in each 1.5s window (so periodic loops are not mistaken for stills).
    small=stream(p,r"select=not(mod(n\,5)),scale=108:192:flags=area,gblur=sigma=0.85",108,192)
    scores=[]; low=[]; borders=[]
    for i in range(0,len(small)-9):
        w=small[i:i+10,7:-7,4:-4].astype(np.int16)
        change=(w.max(axis=0)-w.min(axis=0)).max(axis=-1)
        # A moving map dot, cursor etc. registers even if it occupies <5% of the entire frame.
        tiles=np.array([np.mean(t>11) for r in np.array_split(change,8,axis=0) for t in np.array_split(r,6,axis=1)])
        score=round(float((change>11).mean()),4);tile=round(float(tiles.max()),3)
        scores.append([round(i/6,3),score,tile])
        if score<.004 and tile<.12:low.append(i)
    for i,x in enumerate(small):
        if i%6:continue
        y=x.max(axis=-1)
        borders.append([float((e<9).mean()) for e in [y[:2,:],y[-2:,:],y[:,:2],y[:,-2:]]])
    return {'sampling_hz':6,'low_motion_candidates_s':intervals(low),'lowest_spatial_excursions':[{'t':t,'frame_fraction':v,'peak_tile_fraction':u} for t,v,u in sorted(scores,key=lambda s:s[1])[:5]],'edge_black_fraction_over_seconds':dict(zip(['top','bottom','left','right'],np.round(np.mean(np.array(borders)>.99,axis=0),3).tolist()))}
def contact(p,out):
    fr=stream(p,r'select=not(mod(n\,30)),scale=162:288:flags=lanczos',162,288)
    canv=Image.new('RGB',(170*7,314*math.ceil(len(fr)/7)),'#10151a'); d=ImageDraw.Draw(canv)
    for n,im in enumerate(fr):
        x=4+170*(n%7);y=3+314*(n//7)
        canv.paste(Image.fromarray(im),(x,y));d.text((x,y+291),f'{n:02}s  /  F{n*30:03}',fill='#d7e0e5')
    canv.save(out);return len(fr)
def run(a):
    p=Path(a.movie);out=Path(a.out);out.mkdir(exist_ok=True,parents=True);tag=f'show_{a.show}_{a.round}'
    data=json.loads(pipe(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]))
    v=next(x for x in data['streams'] if x['codec_type']=='video');s=next((x for x in data['streams'] if x['codec_type']=='audio'),{})
    dur=float(v['duration']);fail=[];manual=['Review grid + legibility at actual phone scale, every flagged motion/matte interval, bounds and staging. Verify provenance from source and licensed cue manifest. No automatic artistic pass.']
    def ck(cond,label):
        if not cond:fail.append(label)
    ck((v.get('width'),v.get('height'),v.get('codec_name'),s.get('codec_name'))==(1080,1920,'h264','aac'),'encoding')
    ck(Fraction(v['avg_frame_rate'])==30 and Fraction(v['r_frame_rate'])==30,'fps')
    ck(25<=dur<=35,'duration');ck(abs(float(s.get('duration',0))-dur)<.09,'A/V end mismatch')
    j={'movie':p.name,'sha256':digest(p),'resolution':[v['width'],v['height']],'video_codec':v['codec_name'],'audio_codec':s.get('codec_name'),'fps':v['avg_frame_rate'],'frames':int(v.get('nb_frames',0)),'duration_s':dur,'hard_fail':fail,'open_manual_checks':manual}
    if s:
        l,t=metrics(p);j.update(integrated_lufs=l,true_peak_dbtp=t)
        ck(-16<=l<=-14,'LUFS');ck(t<0,'true peak')
    j['grid_count']=contact(p,out/f'grid_{tag}.png');j['motion_matte']=visual(p)
    aud=json.loads(Path(a.audit).read_text()) if a.audit else {};events=aud.get('independent_cues',[])
    valid=[e for e in events if 0<=float(e['second'])<dur and len(e.get('sources',[]))>0]
    j['valid_manifest_cues']=len(valid);ck(len({(e['second'],e['name']) for e in valid})>=15,'missing/insufficient valid independent foley cues')
    if a.music and s:
        ref=Path(a.music);j['sound_source_bytes_match_audit']=digest(ref)==aud.get('m4a_sha256')
        j['mux_AAC_packets_match_reference']=packet_audio(ref)==packet_audio(p)
        ck(j['sound_source_bytes_match_audit'] and j['mux_AAC_packets_match_reference'],'AAC packet or source mismatch (review remux/re-encode before sign-off)')
    else:manual.append('No matching pre-mux audio supplied; zero-TTS provenance not verified')
    (out/f'metrics_{tag}.json').write_text(json.dumps(j,indent=2,ensure_ascii=False));print(json.dumps(j,ensure_ascii=False));return bool(fail)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('movie');ap.add_argument('--show',required=True);ap.add_argument('--round',required=True);ap.add_argument('--audit');ap.add_argument('--music');ap.add_argument('--out',default=str(Path(__file__).resolve().parent));raise SystemExit(run(ap.parse_args()))

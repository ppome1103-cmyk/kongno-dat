"""Verify final encodes, audio loudness, scene provenance, and likely blackouts."""
import hashlib,json,re,subprocess as sp
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LIMITS=((40,50),(45,55),(50,60),(35,45),(25,35))
def read(args):
    return sp.check_output(args,text=True)
def inspect(path):
    n=int(path.name.split('_')[1])
    folder=ROOT/'tracks'/f'track_{n:02}'
    meta=json.loads(read(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    v,a=(next(x for x in meta['streams'] if x['codec_type']==t) for t in ('video','audio'))
    seconds=float(v['duration'])
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['pix_fmt'],a['codec_name'])==('h264',1080,1920,'30/1','yuv420p','aac')
    assert LIMITS[n-1][0]<=seconds<=LIMITS[n-1][1]
    assert abs(seconds-float(a['duration']))<.06
    script=json.loads((folder/'track.json').read_text())
    timings=json.loads((folder/'timestamps.json').read_text())
    assert 12<=len(script['scenes'])==len(timings)<=18
    assert all(x['engine']=='Typecast' and x['source']==s['tts'] and x['words'] for x,s in zip(timings,script['scenes']))
    res=sp.run(['ffmpeg','-nostdin','-v','info','-i',str(path),'-vf','scale=270:480,blackdetect=d=0.15:pic_th=0.99:pix_th=0.08','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
    loudness=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',res)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',res)[-1])
    black=re.findall(r'black_start:([\d.]+).*?black_duration:([\d.]+)',res)
    assert peak < 0 and loudness > -30
    return dict(track=n,filename=path.name,seconds=round(seconds,3),scenes=len(timings),voice=timings[0].get('voice'),audio_lufs=loudness,audio_peak_dbtp=peak,black_segments=black,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
    import sys
    clips=sorted((ROOT/'outputs').glob('track_*.mp4'))
    if len(sys.argv)>1: clips=[p for p in clips if p.name.split('_')[1] in sys.argv[1:]]
    print(json.dumps([inspect(p) for p in clips],ensure_ascii=False,indent=2))

"""Measure visible caption mask per CFR frame from the rendered video's exact libass track.
The keying background makes dark stroke and shadow count (unlike black matte).
The measured box is the complete cue, including inactive context neighbors and stroke.
Use --fast if previewing: skips the pixel measurement entirely and exits.
"""
import sys,re,json,subprocess as sp,math
from pathlib import Path
def measure(video):
    video=Path(video).resolve(); meta=json.loads(video.with_suffix('.motion.json').read_text())
    dur=meta['frames']/30
    captions=meta['caption_targets']
    ass=video.with_suffix('.ass')
    # cropless, positive RGB field both distinct in chroma and brightness from subtitle tones
    filt=f'format=rgb24,ass={ass},colorkey=0x31c569:0.045:0,format=rgba,alphaextract,bbox=min_val=16'
    r=sp.run(['ffmpeg','-nostdin','-threads','1','-filter_threads','2','-v','info','-f','lavfi','-i',f'color=c=0x31c569:s=1080x1920:r=30:d={dur:.5f}','-vf',filt,'-frames:v',str(meta['frames']),'-an','-f','null','-'],stderr=sp.PIPE,check=True,text=True)
    parsed={int(n):tuple(map(int,[x0,y0,x1,y1])) for n,x0,x1,y0,y1 in re.findall(r'n:(\d+) pts:\d+ pts_time:\S+ x1:(\d+) x2:(\d+) y1:(\d+) y2:(\d+)',r.stderr)}
    out=[]
    for c in captions:
        # libass centisecond format imposes max one frame rounding; verify nonempty raster
        f0=math.ceil(c['planned_start']*30-1e-7);f1=math.ceil(c['planned_end']*30-1e-7)
        nums=[n for n in range(f0,f1) if n in parsed]
        if not nums:
            out.append(dict(text=c['word'],source_start=c['provider_start'],source_end=c['provider_end'],actual_start=None,actual_end=None,max_bbox=None,error='no raster during planned event'));continue
        boxes=[parsed[n] for n in nums];bb=[min(b[0] for b in boxes),min(b[1] for b in boxes),1+max(b[2] for b in boxes),1+max(b[3] for b in boxes)]
        out.append(dict(text=c['word'],source_start=c['provider_start'],source_end=c['provider_end'],actual_start=round(nums[0]/30,4),actual_end=round((nums[-1]+1)/30,4),max_bbox=bb))
    video.with_suffix('.captions.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    fail=[x for x in out if x['max_bbox'] is None or not(0<=x['max_bbox'][0]<x['max_bbox'][2]<=920 and 220<=x['max_bbox'][1]<x['max_bbox'][3]<=1500)]
    print(f'{len(out)} projected words / {len(parsed)} nonempty rendered frames / {len(fail)} clipped or missing')
    if fail:print(str(fail[:5]))
    return out,fail
if __name__=='__main__':measure(sys.argv[1])

"""Inkless steam wisps and angled light pulse for opening / microwave bookend."""
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import math,json,os,subprocess
p=Path(__file__).resolve().parent.parent
for i in (0,15):
    base=Image.open(p/f'{i:02d}.png').convert('RGB').resize((810,1440),Image.Resampling.LANCZOS)
    out=p/'motion'/f'heat_{i:02d}.mp4'
    enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size','810x1440','-framerate','30','-i','-','-an','-vf','scale=1080:1920:flags=lanczos','-filter_threads','1','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    for n in range(72):
        t=n/30;u=n/71; im=base.copy()
        if i==0:
            # Work on a local transparent steam tile, in a 210x373 composition coordinate system.
            clouds=Image.new('RGBA',(340,310));d=ImageDraw.Draw(clouds)
            for k,(sx,sy,h) in enumerate([(126,275,143),(168,274,164),(201,276,123)]):
                # Continuous eddies originate near surface and travel upward.
                for z in range(26):
                    q=z/26; q2=(z+1)/26
                    def px(a):
                        return (sx+11*math.sin(8*a-4*t+k)*(a+.25)+9*a,sy-h*a)
                    alpha=round(128*math.sin(math.pi*q)**.75*(.65+.35*math.sin(q*7-t*3+k)))
                    d.line((px(q),px(q2)),fill=(255,253,246,alpha),width=round(4+7*q))
            soft=clouds.filter(ImageFilter.GaussianBlur(3));im.paste(soft,(235,256),soft)
            z=1.3-.11*u; cx,cy=.5,.38
        else:
            # Mask glass only; keep bowl and exterior controls readable.
            plate=Image.new('RGBA',(810,1440));d=ImageDraw.Draw(plate)
            energy=min(1,max(0,(t-.35)*4))*(.74+.26*math.sin(5.2*t))
            xform=lambda pos:tuple(round(v*810/210) for v in pos)
            d.polygon([xform(v) for v in [(43,100),(120,119),(120,176),(43,158)]],fill=(247,119,32,round(60*energy)))
            d.polygon([xform(v) for v in [(126,133),(139,136),(139,149),(126,146)]],fill=(130,255,112,round((90+100*(math.sin(8*t)>0))*energy)))
            plate=plate.filter(ImageFilter.GaussianBlur(2));im.paste(plate,(0,0),plate)
            z=1.07+.19*(1-math.cos(math.pi*u))/2;cx,cy=.45,.39
        cw,ch=810/z,1440/z; x,y=(810-cw)*cx,(1440-ch)*cy;im=im.resize((810,1440),Image.Resampling.BICUBIC,(x,y,x+cw,y+ch));enc.stdin.write(im.tobytes())
    enc.stdin.close(); assert not enc.wait()
    path=p/'track.json';m=json.loads(path.read_text());m['scenes'][i]['video']='motion/'+out.name;tmp=p/'track.thermal.tmp';tmp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,path)
    print('heat',i,flush=True)

#!/usr/bin/env python3
"""Compare 1s R0/R1 samples and optionally targeted examples. Not an editorial signoff."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from verify import stream,digest
ap=argparse.ArgumentParser();ap.add_argument('before',type=Path);ap.add_argument('after',type=Path);ap.add_argument('--show',required=True);ap.add_argument('--times',default='0,3,10,16,20,24');a=ap.parse_args();root=Path(__file__).resolve().parent
def frames(p):return stream(p,r'select=not(mod(n\,30)),scale=216:384:flags=area',216,384)
b=frames(a.before);c=frames(a.after);n=min(len(b),len(c));d=np.abs(b[:n].astype(np.int16)-c[:n].astype(np.int16)).max(axis=-1)
values=np.mean(d>16,axis=(1,2));sel=[int(x) for x in a.times.split(',') if 0<=int(x)<n]
sheet=Image.new('RGB',(len(sel)*224,800),'#192025');draw=ImageDraw.Draw(sheet)
for k,i in enumerate(sel):
    x=4+k*224;sheet.paste(Image.fromarray(b[i]),(x,0));sheet.paste(Image.fromarray(c[i]),(x,406));draw.text((x,385),f'{i:02d}s A / B ({values[i]*100:.1f}%)')
sheet.save(root/f'delta_show_{a.show}.jpg',quality=89)
(root/f'delta_show_{a.show}.json').write_text(json.dumps({'r0_sha256':digest(a.before),'r1_sha256':digest(a.after),'sampled_frames_each':[len(b),len(c)],'changed_pixel_fraction_gt16_each_second':values.round(5).tolist(),'compared_seconds':sel},indent=2))

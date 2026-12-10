"""Make a two-second review sheet from the actual decoded MP4 (not source art)."""
import argparse,subprocess,json,math,tempfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

p=argparse.ArgumentParser()
p.add_argument('video',type=Path);p.add_argument('out',type=Path)
p.add_argument('--seconds',default=2.,type=float)
a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(a.video)]))
with tempfile.TemporaryDirectory() as folder:
  folder=Path(folder)
  secs=[i*a.seconds for i in range(math.ceil(dur/a.seconds))]
  for i,t in enumerate(secs):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-threads','1','-ss',str(t),'-i',str(a.video),'-an','-vf','scale=162:288','-frames:v','1','-threads','1',str(folder/f'{i:03}.png')],check=True)
  cols=5
  w,h=174,313
  canvas=Image.new('RGB',(cols*w,math.ceil(len(secs)/cols)*h),'#e8e3da')
  pen=ImageDraw.Draw(canvas)
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',13)
  for i,t in enumerate(secs):
    x,y=i%cols*w+6,i//cols*h+4
    canvas.paste(Image.open(folder/f'{i:03}.png'),(x,y))
    pen.text((x,y+290),f'{t:06.2f}s / {round(t*30):04d}f',fill='#242520',font=font)
  canvas.save(a.out,optimize=True)
  a.out.with_suffix('.json').write_text(json.dumps({'source':a.video.name,'duration_sec':dur,'sample_sec':secs},indent=2)+'\n')

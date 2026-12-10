import concurrent.futures,json,pathlib,re,hashlib,urllib.request,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'cc0';ROOT.mkdir(exist_ok=True)
sounds=[('snip','Breviceps',445965),('buzz','StarTowerStudio',424986),('wrap','G.M_Isaac',860166),('hall','klankbeeld',171462),('dryer','Breviceps',457028)]
def get(x):
 name,u,n=x;page=f'https://freesound.org/people/{u}/sounds/{n}/'
 req=urllib.request.Request(page,headers={'User-Agent':'Mozilla/5.0'});html=urllib.request.urlopen(req,timeout=40).read().decode('utf-8','replace')
 cand=re.findall(r'https://cdn\.freesound\.org/previews/[^"\s<>]+?\.(?:mp3|ogg)',html);urls=[s for s in cand if '-hq.' in s] or cand
 print(name,urls[:2],flush=True)
 if not urls:raise RuntimeError(f'No preview: {name}')
 url=next((s for s in urls if s.endswith('.ogg')),urls[0]);data=urllib.request.urlopen(url,timeout=40).read();path=ROOT/(name+Path(url).suffix)
 if name in ('hall','dryer'):
  import subprocess as sp
  start=8 if name=='hall' else 3
  data=sp.run(['ffmpeg','-nostdin','-v','error','-i','pipe:0','-ss',str(start),'-t','12','-ac','1','-ar','24000','-b:a','56k','-f','mp3','pipe:1'],input=data,stdout=sp.PIPE,check=True).stdout
 path.write_bytes(data);return {'id':name,'creator':u,'source':page,'file':path.name,'preview':url,'license':'CC0 1.0','sha256':hashlib.sha256(data).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 out=list(ex.map(get,sounds))
(ROOT/'sources.json').write_text(json.dumps(out,indent=2))

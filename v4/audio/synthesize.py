"""v4 Typecast bridge. Runs only in a private-memory Actions process. Publishes no secret or unencrypted audio."""
import argparse,base64,concurrent.futures,datetime,email.utils,hashlib,json,os,pathlib,random,re,subprocess,tempfile,time,urllib.error,urllib.request,zipfile
from pathlib import Path
BASE='https://api.typecast.ai'
def request(req):
 for i in range(7):
  try:
   with urllib.request.urlopen(req,timeout=72) as r: return r.read()
  except urllib.error.HTTPError as e:
   if i>=6 or e.code not in (429,408,425,500,502,503,504): raise RuntimeError(f'Typecast HTTP {e.code}') from None
   try: d=float(e.headers.get('Retry-After',''))
   except: d=0
  except (TimeoutError,ConnectionError,urllib.error.URLError):
   if i>=6:raise RuntimeError('Typecast transport failed') from None
   d=0
  time.sleep(min(90,max(d,2**i*2)+random.uniform(.1,1)))
def main():
 p=argparse.ArgumentParser();p.add_argument('spec',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 key=os.environ['TYPECAST_API_KEY'];auth={'X-API-KEY':key,'Content-Type':'application/json'}
 js=json.loads(a.spec.read_text());assert js['kind'] in ('cast_test','production')
 cat=json.loads(request(urllib.request.Request(BASE+'/v3/voices?model=ssfm-v31',headers=auth)));voices=cat if isinstance(cat,list) else cat['voices']; profiles={v['voice_id']:v for v in voices}
 with tempfile.TemporaryDirectory() as d:
  d=Path(d);dr=d/'raw';dr.mkdir()
  def gen(l):
   vid=l['voice_id'];tid=l['id'];v=profiles[vid]
   assert re.fullmatch(r'(test|t1|t2)[_-][0-9]{2}',tid)
   assert .999<=float(l['tempo'])<=1.151 and -5<=int(l['pitch'])<=5
   assert 0<=float(l['intensity'])<=2 and l['emotion'] in next(m['emotions'] for m in v['models'] if m['version']=='ssfm-v31')
   obj=dict(text=l['text'],voice_id=vid,language='KOR',model='ssfm-v31',output={'tempo':l['tempo'],'audio_pitch':int(l['pitch']),'audio_format':'mp3'},prompt={'emotion_type':'preset','emotion_preset':l['emotion'],'emotion_intensity':l['intensity']})
   raw=request(urllib.request.Request(BASE+'/v1/text-to-speech/stream/with-timestamps?granularity=word',headers=auth,data=json.dumps(obj).encode()))
   snd=[];words=[]
   for ln in raw.splitlines():
    if not ln.strip():continue
    b=json.loads(ln);snd.extend([base64.b64decode(b['audio'],validate=True)] if b.get('audio') else [])
    words.extend({'text':w['text'],'start':float(w['start']),'end':float(w['end'])} for w in b.get('words',[]) if 'text' in w and 'start' in w and 'end' in w)
   assert snd and words and all(w['end']>=w['start']>=0 for w in words)
   audio=b''.join(snd);(dr/(tid+'.mp3')).write_bytes(audio)
   (dr/(tid+'.json')).write_text(json.dumps(dict(id=tid,actor=v['voice_name'],use_cases=v.get('use_cases'),request={k:obj[k] for k in ('text','model','voice_id','language','output','prompt')},words=words,sha256=hashlib.sha256(audio).hexdigest()),ensure_ascii=False))
   print(tid, len(words),'word timings OK',flush=True);time.sleep(.67)
  lines=js['lines']; assert 1<=len(lines)<=64 and len(set(l['id'] for l in lines))==len(lines)
  with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex: list(ex.map(gen,lines))
  archive=d/'lines.zip'
  with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
   for f in sorted(dr.iterdir()): z.write(f,f.name)
  subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-cbc','-in',str(archive),'-outform','DER','-out',str(a.out),str(Path(__file__).with_name('recipient.crt'))],check=True)
  print('Encrypted',len(lines),'lines. sha256:',hashlib.sha256(a.out.read_bytes()).hexdigest())
if __name__=='__main__': main()

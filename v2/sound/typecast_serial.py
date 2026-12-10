"""Synthesize only requested film script into ephemeral encrypted transfer artifact.
Input JSON: {"voice_id":"tc_...", "lines":[{"text":str,"tempo":float}]}.
No source text, headers, or response bodies are printed to Actions logs.
"""
import argparse,base64,concurrent.futures,datetime,email.utils,json,os,pathlib,random,shutil,subprocess,tempfile,time,urllib.error,urllib.request,zipfile
from pathlib import Path
ENDPOINT='https://api.typecast.ai/v1/text-to-speech/stream/with-timestamps?granularity=word'
def ffprobe(p):
    return float(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries','format=duration','-of','csv=p=0',str(p)],text=True))
def again(sec,attempt):
    try: value=float(sec)
    except (TypeError,ValueError):
        try: value=(email.utils.parsedate_to_datetime(sec)-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
        except Exception: value=0
    return min(120,max(value,2**attempt*3)+random.uniform(0,1))
def render(i,line,voice,root,key):
    voice=line.get('voice_id',voice)
    if not str(voice).startswith('tc_'):raise ValueError('Invalid voice')
    text=line['text'].strip();tempo=float(line.get('tempo',1))
    if not text or not .75<=tempo<=1.45:raise ValueError("Invalid line tempo or text.")
    payload=dict(text=text,voice_id=voice,model='ssfm-v31',language='KOR',output={'audio_format':'mp3','tempo':tempo})
    req=urllib.request.Request(ENDPOINT,data=json.dumps(payload).encode(),headers={'X-API-KEY':key,'Content-Type':'application/json'})
    for at in range(6):
        try:
            chunks=[];words=[]
            with urllib.request.urlopen(req,timeout=70) as response:
                for record in response:
                    if not record.strip():continue
                    data=json.loads(record)
                    if data.get('audio'): chunks.append(base64.b64decode(data['audio'],validate=True))
                    for w in data.get('words') or []:
                        if 'start' in w and 'end' in w: words.append({'text':w['text'],'start':float(w['start']),'end':float(w['end'])})
            if not chunks or not words: raise ValueError("Empty streamed audio or missing native word timestamps")
            p=root/f'{i:02}.mp3';p.write_bytes(b''.join(chunks));dur=ffprobe(p)
            assert all(w['end']>=w['start']>=0 for w in words) and dur>0
            (root/f'{i:02}.json').write_text(json.dumps(dict(index=i,source=text,voice_id=voice,engine='Typecast',model='ssfm-v31',tempo=tempo,duration=dur,words=words),ensure_ascii=False))
            print(f'line {i+1:02}: complete; native word offsets={len(words)}',flush=True)
            time.sleep(.65);return
        except urllib.error.HTTPError as exc:
            if exc.code not in (408,425,429,500,502,503,504) or at==5: raise RuntimeError(f'line {i+1} HTTP {exc.code}') from None
            pause=again(exc.headers.get('Retry-After'),at); print(f'line {i+1:02}: HTTP {exc.code}, waiting {pause:.1f}s',flush=True)
        except (urllib.error.URLError,TimeoutError,ConnectionError,ValueError) as exc:
            if at==5: raise RuntimeError(f'line {i+1} failed: {type(exc).__name__}') from None
            pause=again(None,at)
        time.sleep(pause)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('manifest',type=Path);ap.add_argument('cipher',type=Path);args=ap.parse_args()
    manifest=json.loads(args.manifest.read_text());lines=manifest['lines'];voice=manifest['voice_id']
    if not(1<=len(lines)<=35 and voice.startswith('tc_')):raise ValueError('Invalid manifest')
    key=os.environ.get('TYPECAST_API_KEY')
    if not key:raise SystemExit('TYPECAST_API_KEY missing')
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/'voice';root.mkdir()
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            list(pool.map(lambda p:render(p[0],p[1],voice,root,key),enumerate(lines)))
        bundle=Path(tmp)/'audio.zip'
        with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
            for p in sorted(root.iterdir()):z.write(p,p.name)
        args.cipher.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-cbc','-in',str(bundle),'-outform','DER','-out',str(args.cipher),str(Path(__file__).with_name('transfer_public.crt'))],check=True)
        print(f'{len(lines)}/{len(lines)} complete; only encrypted package retained.')
if __name__=='__main__':main()

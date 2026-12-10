"""Generate scene narration without exposing credentials; retain speech-engine word marks."""
import argparse, asyncio, json, os, pathlib, ssl, subprocess, urllib.request
import edge_tts
import edge_tts.communicate as edge_comm
edge_comm.SSL_CTX = ssl.create_default_context()
if os.path.isfile('/etc/ssl/certs/ca-certificates.crt'):
    edge_comm.SSL_CTX.load_verify_locations('/etc/ssl/certs/ca-certificates.crt')

def duration(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))

def typecast(text,target,track):
    key=os.getenv('TYPECAST_API_KEY')
    if not key:
        return False
    h={'X-API-KEY':key}
    preferred=os.getenv('TYPECAST_VOICE_ID_'+str(track)) or os.getenv('TYPECAST_VOICE_ID')
    if not preferred:
        raise RuntimeError('Typecast voice ID missing')
    data={'text':text,'voice_id':preferred,'model':'ssfm-v30','language':'kor','output':{'audio_format':'mp3'}}
    req=urllib.request.Request('https://api.typecast.ai/v1/text-to-speech',data=json.dumps(data).encode(),headers={**h,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=45) as f:
        target.write_bytes(f.read())
    duration(target)
    return True

async def render(folder):
    cfg=json.loads((folder/'track.json').read_text()); out=folder/'scratch_audio';out.mkdir(exist_ok=True)
    voice=cfg['voice']; rates=cfg.get('rate',['+8%','+12%','+4%','-4%','+12%'][cfg['track']-1]); sem=asyncio.Semaphore(3)
    async def one(i,s):
        target=out/f'{i:02}.mp3'; meta=out/f'{i:02}.json'; text=s['tts']
        if not text.strip(): return {'engine':'intentional pause','duration':0,'words':[]}
        if target.exists() and meta.exists():
            a=json.loads(meta.read_text())
            if a.get('source')==text and a.get('rate')==rates and a.get('voice')==voice:return a
        async with sem:
            for attempt in range(3):
                try:
                    words=[]; eng='edge-tts'
                    try: done=await asyncio.to_thread(typecast,text,target,cfg['track'])
                    except Exception: done=False
                    if done: eng='Typecast'
                    else:
                        with target.open('wb') as f:
                            speaker=edge_tts.Communicate(text,voice,rate=rates,pitch=cfg.get('pitch','+0Hz'),boundary='WordBoundary',connect_timeout=12,receive_timeout=24)
                            async for x in speaker.stream():
                                if x['type']=='audio': f.write(x['data'])
                                elif x['type']=='WordBoundary':
                                    words.append({'text':x['text'],'start':x['offset']/1e7,'duration':x['duration']/1e7})
                    a={'engine':eng,'duration':duration(target),'words':words,'source':text,'voice':voice,'rate':rates}
                    meta.write_text(json.dumps(a,ensure_ascii=False,indent=2)); return a
                except Exception:
                    if attempt==2: raise
                    await asyncio.sleep(1+attempt)
    a=await asyncio.gather(*(one(i,s) for i,s in enumerate(cfg['scenes'])))
    (folder/'timestamps.json').write_text(json.dumps(a,ensure_ascii=False,indent=2))
    print(folder, 'spoken length',round(sum(x['duration'] for x in a),2),'marks',sum(len(x['words']) for x in a),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',nargs='+',type=pathlib.Path)
    for f in p.parse_args().folder: asyncio.run(render(f))

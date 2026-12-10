import sys,subprocess as s,json,re,pathlib,os
i=sys.argv[1];p=next(pathlib.Path('outputs').glob('track_'+i+'_*.mp4')); wk=pathlib.Path('tracks')/('track_'+i)/'scratch_render';wav=wk/'mobile-master.wav';temp=p.parent/('.mobile-master-'+i+'.mp4');t=s.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',str(p)]).decode().strip()
def ff(args):
 r=s.run(['ffmpeg','-nostdin','-y','-hide_banner','-nostats']+list(map(str,args)),stderr=s.PIPE,check=True);return r.stderr.decode()
chain='[0:a]highpass=f=65,acompressor=threshold=0.12:ratio=2:attack=8:release=160,volume=1.25,asplit[v][vsc];[1:a][vsc]sidechaincompress=threshold=0.035:ratio=5:attack=20:release=180[bg];[v][bg]amix=inputs=2:normalize=0,alimiter=limit=0.94[a]'
ff(['-i',wk/'voice.wav','-i',wk/'score.wav','-filter_complex',chain,'-map','[a]','-t',t,'-c:a','pcm_f32le',wav])
target='loudnorm=I=-16.5:TP=-1.9:LRA=9'
source=ff(['-i',wav,'-af',target+':print_format=json','-f','null','-'])
j=json.JSONDecoder().raw_decode(source[source.rindex('{'):])[0];print(i,'Input',j,flush=True)
fx=target+':measured_I='+j['input_i']+':measured_TP='+j['input_tp']+':measured_LRA='+j['input_lra']+':measured_thresh='+j['input_thresh']+':offset='+j['target_offset']+':linear=true:print_format=json'
log=ff(['-i',p,'-i',wav,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',fx,'-t',t,'-ar','44100','-c:a','aac','-b:a','128k','-movflags','+faststart',temp]); print(i,log[log.rindex('{'):],flush=True)
def visual(f):
 return s.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:v:0','-c:v','copy','-f','hash','-hash','sha256','-'])
assert visual(temp)==visual(p)
os.replace(temp,p)
wav.unlink()
print(i,'video packets byte-identical; published locally')

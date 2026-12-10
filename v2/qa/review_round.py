"""Run once per completed A round. Pass the actual mux; never use music-free drafts.
python review_round.py /tmp/kng_v2_review/a_r0.mp4 R0
"""
import subprocess as sp,sys,json,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;root=H.parent;s=root/'sound';track='a'
f=Path(sys.argv[1]).resolve(); rd=sys.argv[2]
def exists_arg(k,path):return [k,str(path)] if path.is_file() else []
base=s/'work_a/round0' if rd.upper()=='R0' else s
stem=base/'dialogue.wav' if rd.upper()=='R0' else s/'work_a/dialogue.wav'
args=['--track',track,'--round',rd]
args+=exists_arg('--script',root/'story/track_a.json')+exists_arg('--shots',f.with_suffix('.json'))+exists_arg('--captions',f.with_suffix('.captions.json'))+exists_arg('--source-words',base/'words_a.json')+exists_arg('--stem',stem)+exists_arg('--sfx',base/'master_a.json')
sp.run([sys.executable,str(H/'verify.py'),str(f)]+args,check=True)

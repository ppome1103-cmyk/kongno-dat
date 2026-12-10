"""Mechanical checks only: working alignment / scores / silence / peaks, never a claim of human approval."""
from pathlib import Path
from collections import Counter
from scipy import ndimage
from subprocess import check_output
from prepare_dialogue import SR,read
from mix import measure
import json,sys,numpy as np
def parse(path):return json.loads(path.read_text())
def output(folder):
 t=parse(folder/'timeline.json');m=parse(folder/'mix_report.json');D=t['duration'];ls=t['lines'];q=[]
 for l in ls:
  assert l['words'] and all(l['start']-.001<=w['start']<=w['end']<=l['end']+.001 for w in l['words'])
  starts=np.array([w['start'] for w in l['words']]);assert (np.diff(starts)>=-.001).all()
  if len(starts)>1 and len(set(starts))<len(starts)*.9:q.append([l['id'],'suspect word collapse'])
 x=read(folder/'master.wav');assert abs(len(x)/SR-D)<.014
 hops=round(SR*.01);wrap=np.pad(x,(0,(-len(x))%hops));r=np.sqrt((wrap.reshape(-1,hops)**2).mean(axis=1)+1e-12)
 s=r<.0011;ii=np.flatnonzero(np.diff(np.r_[False,s,False]));b=[(round(a*.01,2),round(b*.01,2)) for a,b in ii.reshape(-1,2) if b-a>=25 and a>12 and b<len(r)-5]
 gaps=[(l['id'],round(l2['start']-l['end'],4)) for l,l2 in zip(ls,ls[1:])]
 for l,g in gaps:
  assert .079<=g<=.202 or .348<=g<=.502,(l,g)
 assert sum(g>=.35 for _,g in gaps)<=1
 assert m['sfx_count']==len(m['spotting']) and 20<=m['sfx_count']<=35
 assert 45<=D<=58
 final=measure(folder/'master.wav');stats=dict(duration=D,native_words=sum(len(l['words']) for l in ls),lines=len(ls),actors=dict(Counter(l['actor']['kor'] if isinstance(l['actor'],dict) else str(l['actor']) for l in ls)),lufs=final['input_i'],true_peak_dbtp=final['input_tp'],bed_duck_db=m['duck_dB'],foley=m['sfx_count'],music_note_events=len(m['score']['notes']),common_edit_speed=ls[0]['edit_tempo'],measured_turn_gaps=gaps,master_interior_dips_below_minus59db_longer_than_0_25=b,alignment_warnings=q)
 print(json.dumps(stats,ensure_ascii=False));(folder/'validation.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
 return stats
if __name__=='__main__':output(Path(sys.argv[1]))

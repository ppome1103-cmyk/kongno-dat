"""Generate a serial, fictional-dialogue-only job for the secured Actions worker."""
from pathlib import Path
import json
p=Path(__file__).resolve().parent
c={x['speaker']:x['voice_id'] for x in json.loads((p/'cast_audition.json').read_text())['lines']}
lines=[]
for i in (1,2):
 for l in json.loads((p.parent/f'track{i}.json').read_text())['lines']:
  out={k:l[k] for k in ('id','text','speaker','emotion','intensity','pitch','tempo')}
  out.update(voice_id=c[l['speaker']],gap=l['gap_after']); lines.append(out)
assert len(lines)==37 and all(1.05<=l['tempo']<=1.15 for l in lines)
(p/'jobs.json').write_text(json.dumps({'kind':'production','lines':lines},ensure_ascii=False,indent=2)+'\n')

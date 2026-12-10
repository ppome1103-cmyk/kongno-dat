"""A reproducible experiment, not the theoretical probability or an assumed observation."""
from random import Random
from math import prod
from datetime import date,timedelta
import json
def result():
 rng=Random(20261210); groups=[[rng.randrange(365) for _ in range(23)] for _ in range(1000)]
 hit=sum(len(set(row))<23 for row in groups)
 n,row=next((n,row) for n,row in enumerate(groups,1) if len(set(row))==22)
 i,j=next((i,j) for i in range(23) for j in range(i+1,23) if row[i]==row[j])
 return dict(seed=20261210,groups=1000,matching_groups=hit,p_fixed=1-(364/365)**22,p_any=1-prod((365-k)/365 for k in range(23)),sample_group=n,same_indices=[i,j],same_date=(date(2025,1,1)+timedelta(days=row[i])).strftime('%m-%d'),sample_birthdays_zero_based=row)
if __name__=='__main__':print(json.dumps(result(),indent=2))

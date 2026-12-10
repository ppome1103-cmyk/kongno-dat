import sys
from pathlib import Path
import shutil
from extract import split,ROOT
name,stem=sys.argv[1:]
p=next((ROOT.parents[2]/'generated_images').glob('exec-'+stem+'*.png'));f=ROOT/'sheets'/f'{name}.png';shutil.copyfile(p,f);split(f,2*int(name[1:])-1,2)

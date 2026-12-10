"""Expand the compact approved visual-source archive for an editing rerender.
The GitHub MP4s are exact checked masters; these are compact editing inputs.
"""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
root=Path(__file__).resolve().parent
with ZipFile(root/'APPROVED_IMAGE_SOURCES.zip') as z:
 for track,folder,prefix,n in [(1,'plates','A',15),(2,'backup','B',12)]:
  dest=root/f'track{track}'/folder; dest.mkdir(exist_ok=True,parents=True)
  for idx in range(1,n+1):
   name=f'{prefix}{idx:02d}'
   im=Image.open(BytesIO(z.read(f'track{track}/{name}.jpg'))).convert('RGB')
   im.resize((1080,1920),Image.Resampling.LANCZOS).save(dest/(name+'.png'),optimize=True)

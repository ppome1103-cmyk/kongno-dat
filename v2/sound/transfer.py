"""Unwrap an Actions download, decrypt with the LOCAL recipient key, and safely write phrase audio. Never pass the private key to Actions."""
import argparse,subprocess as sp,tempfile,zipfile,shutil,re,os
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('download',type=Path);p.add_argument('privatekey',type=Path);p.add_argument('destination',type=Path);a=p.parse_args();os.umask(0o077)
 with tempfile.TemporaryDirectory() as tmp:
  tmp=Path(tmp);cipher=tmp/'payload.p7m'
  if zipfile.is_zipfile(a.download):
   with zipfile.ZipFile(a.download) as z:
    objs=[n for n in z.namelist() if n.endswith('.p7m')]
    if len(objs)!=1:raise ValueError('Expected one encrypted CMS package')
    cipher.write_bytes(z.read(objs[0]))
  else:shutil.copy2(a.download,cipher)
  archive=tmp/'voices.zip'
  sp.run(['openssl','cms','-decrypt','-binary','-inform','DER','-in',str(cipher),'-inkey',str(a.privatekey),'-out',str(archive)],check=True)
  a.destination.mkdir(parents=True,exist_ok=True)
  with zipfile.ZipFile(archive) as z:
   names=z.namelist();assert 2<=len(names)<=70 and len(names)%2==0
   for n in names:
    if not re.fullmatch(r'[0-9]{2}\.(mp3|json)',n):raise ValueError('Unexpected file name')
    (a.destination/n).write_bytes(z.read(n))
 print(f'{len(names)//2} encrypted phrase pairs recovered locally.')
if __name__=='__main__': main()

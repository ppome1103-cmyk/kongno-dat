"""Fetch the documented CC0 source sound library and verify its original checksum."""
from pathlib import Path
from urllib.request import urlopen,Request
import hashlib,time,os,shutil
SOURCE='https://opengameart.org/sites/default/files/RPGsounds_Kenney.zip'
HASH='3ae398ad63e293f9c450bda22d5d81c3af69c74df66fc1400f33c012c0bbc231'
def obtain():
 dest=Path(__file__).resolve().parent/'cc0'/'kenney-rpg.zip'
 if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==HASH:return dest
 with urlopen(Request(SOURCE,headers={'User-Agent':'Kongno Shortform Asset Loader'}),timeout=65) as conn: data=conn.read()
 if hashlib.sha256(data).hexdigest()!=HASH:raise RuntimeError('Source changes detected; inspect and relicense before using')
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 return dest
if __name__=='__main__':print(obtain())

"""Final encoded 3D-motion evidence; distinguish camera transform from objects/screen FX.
Requires optionally a per-frame camera pose JSON. Optical proxy is NOT ground truth.
python motion_3d.py clip.mp4 report.json [camera.json]
"""
import json, subprocess as sp, sys, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage

def decode(p):
 raw=sp.check_output(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-vf','scale=135:240:flags=area,format=gray','-threads','1','-f','rawvideo','pipe:1'])
 return np.frombuffer(raw,'uint8').reshape(-1,240,135)
def camera(path):
 arr=json.loads(Path(path).read_text())
 if isinstance(arr,dict): arr=next((arr[k] for k in ('frames','camera','cameras','poses','records') if isinstance(arr.get(k),list)),[])
 def vec(el):
  if isinstance(el,list):return np.array(el).astype(float).ravel()
  if isinstance(el,dict):
   for k in ('matrix','matrix_world','matrixWorld','view','viewMatrix','camera_to_world'):
    if k in el: return np.array(el[k]).astype(float).ravel()
   parts=[]
   for k in ('position','world_position','location','eye','rotation','quaternion','quat','target','lookAt','look_at','focal','fov','lens','lens_mm'):
    if k in el: parts.extend(np.array(el[k]).astype(float).ravel().tolist())
   return np.array(parts)
  return np.array([])
 poses=np.asarray([vec(x) for x in arr]); assert poses.ndim==2 and poses.shape[1]>=3, 'unrecognised camera trace: supply world-matrix/pose per frame'
 dif=np.max(np.abs(np.diff(poses,axis=0)),axis=1)
 out=dict(samples=len(poses),changed_frame_pairs=int((dif>1e-6).sum()),fraction=float((dif>1e-6).mean()),cutoff=1e-6)
 if all(isinstance(x,dict) and len(x.get('position',[]))==3 for x in arr):
  xyz=np.asarray([x['position'] for x in arr],dtype=float); step=np.linalg.norm(np.diff(xyz,axis=0),axis=1)
  out.update(translation_sum_scene_units=round(float(step.sum()),6),translation_median_scene_units_per_frame=round(float(np.median(step)),6),translation_over_0_001_scene_units_fraction=round(float((step>.001).mean()),5))
 return out
def inspect(p,came=None):
 a=decode(p); n=len(a);height,width=a.shape[1:]
 # Raw decoded all frames: no file identities reused to infer render motion.
 digests=[hashlib.sha256(x.tobytes()).hexdigest() for x in a];same=[i+1 for i in range(n-1) if digests[i]==digests[i+1]]
 # Top 60% only (avoid most kinetic text). 3x3 distributed textured tiles. Smoothed pixel activity,
 # not optical-flow speed and not specific to the camera. Screen-wide stationary region remains inspectable.
 records=[]
 for i in range(n-1):
  x=a[i,:144].astype(np.int16);y=a[i+1,:144].astype(np.int16); d=np.abs(ndimage.gaussian_filter(x,.9)-ndimage.gaussian_filter(y,.9))
  tile=np.stack([d[yy:yy+38,xx:xx+40] for yy in (5,51,99) for xx in (3,46,90)])
  active=(tile.mean(axis=(1,2))>=.60)
  records.append(int(active.sum()))
 body=np.asarray(records)
 r=dict(frames=n,unique_downsampled_gray_frames=len(set(digests)),adjacent_duplicates=same,body_tile_moving_proxy_fraction=round(float((body>=5).mean()),5),body_tile_count=9,proxy_definition='Top-60% decoded image; ≥5 of 9 regions move by smoothed mean ≥0.60/255 pixel levels. Composition-level pixel proxy, not camera-specific.',per_second_active_fraction=[round(float((body[s:s+30]>=5).mean()),3) for s in range(0,len(body),30)])
 if came:r['camera_trace']=camera(came)
 return r
if __name__=='__main__':
 r=inspect(sys.argv[1],sys.argv[3] if len(sys.argv)>3 else None); Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ('per_second_active_fraction','adjacent_duplicates')})

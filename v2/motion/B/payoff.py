"""Final edit: independent opposing digit and asymmetric folded nose, physical contact/lift.
The upper index is the very same detailed mesh from the opening; the opposing bent thumb 
is moved underneath it and grips the folded end before the physically parented town rises.
Only the final sequence has new geometry. Earlier reviewed native frames are reusable."""
import math,bpy
from mathutils import Vector
import ribbons
def polish(R,A,assets,flag,world,anim,pa,F,T):
 hand=R['finger'];tx,ty,tz=A['townlabel']
 # Tie earlier town bands to the mini planet too: on lift they should not be left hanging.
 bpy.context.view_layer.update()
 for o in list(bpy.data.objects):
  if not o.parent and o.name.startswith(('11 /','12 /','13 /')):pa(o,world)
 # The loose yellow end folds back over the narrow tape: in 3D rather than a floating label.
 anim(flag,'scale',[(27.45,(.75,.87,.55)),(27.85,(.77,.87,2.09)),(28.4,(.77,.87,1.9)),(31.17,(.77,.87,1.9))])
 # A subtle dark crease on the reverse face gives the folded end two visible planes at phone size.
 crease=ribbons.curve_tube('dark crease across thin folded handle',[(-.118,-.021,.044),(.115,-.021,.044)],.0027,T['ink']);crease.parent=flag
 # Main index and protruding thumb move as one hand through the lift; thumb closes on a separate pivot.
 thumb=bpy.data.objects.new('hand / bent opposable thumb',None);bpy.context.collection.objects.link(thumb);thumb.parent=hand
 # local elliptical sections, taper into a compact rounded pad. The thumb exits under the palm, not beside the dewlap.
 sections=[(-.53,.01,-.06,.073,.07),(-.42,-.01,-.12,.105,.098),(-.31,-.025,-.165,.109,.091),(-.21,-.022,-.185,.104,.083),(-.10,-.015,-.174,.086,.070),(-.015,-.01,-.151,.068,.055),(.061,0,-.136,.042,.038),(.078,0,-.134,.005,.006)]
 vs=[(x,y+ry*math.cos(a*2*math.pi/20),z+rz*math.sin(a*2*math.pi/20)) for x,y,z,ry,rz in sections for a in range(20)]
 fs=[(20*j+k,20*j+(k+1)%20,20*(j+1)+(k+1)%20,20*(j+1)+k) for j in range(len(sections)-1) for k in range(20)]
 assets.mesh('bent warm thumb / compression pad',vs,fs,'skin',thumb,smooth=True)
 for x in (-.3,-.275):
  assets.tube('thumb knuckle crease',thumb,[(x,-.109,-.14),(x+.014,-.114,-.179),(x+.025,-.092,-.21)],.003,'rose')
 # In the close-up the physical scale reference is the top finger; the printed measurement stays in world space.
 anim(thumb,'scale',[(0,(.0001,)*3),(26.25,(.0001,)*3),(27.35,(1,1,1)),(31.2,(1,1,1))])
 anim(thumb,'location',[(27.45,(.012,-.025,-.16)),(28.65,(.019,-.015,-.14)),(29.32,(.045,.037,-.046)),(29.82,(.062,.044,-.016)),(30.2,(.067,.046,-.012)),(31.2,(.067,.046,-.012))])
 pts=[(27.72,(tx-1.38,ty-.59,tz+.9)),(28.45,(tx-.51,ty-.27,tz+.39)),(29.0,(tx-.25,ty-.134,tz+.18)),(29.53,(tx-.155,ty-.056,tz+.125)),(29.84,(tx-.129,ty-.033,tz+.112)),(30.14,(tx-.12,ty-.025,tz+.25)),(30.7,(tx-.077,ty-.02,tz+.94)),(31.2,(tx-.079,ty-.019,tz+.91))]
 for t,p in pts:hand.location=p;hand.keyframe_insert('location',frame=F(t))
 for t,dz in ((0,0),(29.80,0),(30.14,.13),(30.42,.50),(30.76,.86),(31.18,.8)):
  world.location=(27,0,dz);world.keyframe_insert('location',frame=F(t))
 # Control heading while rising so fingertip and end stay in contact, while revealing the actual model's layered base.
 for t in (29.8,30.75,31.2):world.rotation_euler=(0,0,0);world.keyframe_insert('rotation_euler',frame=F(t))
 # Grounded inked contact pool. Fade in as the actual ray-cast shadows separate from the raised block's base.
 # The world shader is spatial; no 2-D sticker/glow attached to the camera.
 mat=bpy.data.materials['seamless salmon to aquamarine'];n=mat.node_tree.nodes;l=mat.node_tree.links
 chrom=next(v for v in n if v.type=='VALTORGB');geom=next(v for v in n if v.type=='NEW_GEOMETRY')
 diff=next(v for v in n if v.type=='BSDF_DIFFUSE');em=next(v for v in n if v.type=='EMISSION')
 sub=n.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';l.new(geom.outputs['Position'],sub.inputs[0]);sub.inputs[1].default_value=(27,-.8,-.23)
 norm=n.new('ShaderNodeVectorMath');norm.operation='MULTIPLY';l.new(sub.outputs[0],norm.inputs[0]);norm.inputs[1].default_value=(1/5.1,1/3.0,1)
 leng=n.new('ShaderNodeVectorMath');leng.operation='LENGTH';l.new(norm.outputs[0],leng.inputs[0])
 mask=n.new('ShaderNodeValToRGB');mask.color_ramp.interpolation='EASE';mask.color_ramp.elements[0].position=.66;mask.color_ramp.elements[0].color=(1,1,1,1);mask.color_ramp.elements[1].position=1.0;mask.color_ramp.elements[1].color=(0,0,0,1);l.new(leng.outputs['Value'],mask.inputs[0])
 amt=n.new('ShaderNodeMath');amt.operation='MULTIPLY';l.new(mask.outputs[0],amt.inputs[0])
 for t,x in [(0,0),(29.72,0),(30.23,.42),(30.78,.92),(31.2,.92)]:amt.inputs[1].default_value=x;amt.inputs[1].keyframe_insert('default_value',frame=F(t))
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';l.new(amt.outputs[0],mix.inputs[0]);l.new(chrom.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.31,.53,.59,1);l.new(mix.outputs[0],diff.inputs[0]);l.new(mix.outputs[0],em.inputs[0])
 label=bpy.data.objects.get('1 cm type impressed on actual hinge')
 if label:
  label.location=(.008,-.061,.047);label.rotation_euler.x=.62;label.data.size=.063;label.data.extrude=.001

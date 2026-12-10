"""R1 creative changes based on the complete first-cut grid. True seamless cyclorama,
actual transfer-rail geometry, folded measuring gauge and parcel registration graphics."""
import bpy,math,numpy as np
from mathutils import Vector
import ribbons
def backdrop(floor,M):
 # One geometry sweep: level ground blends tangentially through a 9 m radius into a wall,
 # so the far end of the finite ground plane never makes a horizon stripe.
 floor.hide_render=True;ys=[-68,-18,0,9];zs=[-.24]*4
 for a in np.linspace(0,math.pi/2,36)[1:]:ys.append(9+10*math.sin(a));zs.append(9.76-10*math.cos(a))
 ys+=[19.,19.];zs+=[24.,65.]
 v=[(x,y,z) for y,z in zip(ys,zs) for x in (-200,200)];f=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(ys)-1)]
 m=bpy.data.meshes.new('bent seamless art paper');m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new('unbroken warm-to-cool paper cyclorama',m);bpy.context.collection.objects.link(o)
 for p in m.polygons:p.use_smooth=True
 mat=bpy.data.materials.new('seamless salmon to aquamarine');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear();geom=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Position'],sep.inputs[0]);rem=n.new('ShaderNodeMapRange');rem.inputs['From Min'].default_value=-2;rem.inputs['From Max'].default_value=30;l.new(sep.outputs[0],rem.inputs[0]);r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='EASE';ee=r.color_ramp.elements;ee[0].color=(.81,.47,.33,1);ee[1].color=(.23,.59,.64,1);e=ee.new(.48);e.color=(.72,.71,.50,1);l.new(rem.outputs[0],r.inputs[0]);em=n.new('ShaderNodeEmission');l.new(r.outputs[0],em.inputs[0]);diff=n.new('ShaderNodeBsdfDiffuse');l.new(r.outputs[0],diff.inputs[0]);mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.30;l.new(em.outputs[0],mix.inputs[1]);l.new(diff.outputs[0],mix.inputs[2]);so=n.new('ShaderNodeOutputMaterial');l.new(mix.outputs[0],so.inputs[0]);m.materials.append(mat)
 if hasattr(mat,'cycles'):mat.cycles.emission_sampling='NONE'
def guides(T,assets,R,anchor):
 for x in (3.4,4.1,4.8,5.5,6.2,6.9,7.6,8.3):
  h=.29+.07*math.sin(x)
  ribbons.curve_tube('registered glueline '+str(x),[(x,-.09,-.18),(x,.08,h),(x+.36,.13,h+.23)],.016,T['trim'])
  ribbons.curve_tube('guide fastener '+str(x),[(x-.10,-.20,-.18),(x+.17,-.2,-.18)],.023,T['ink'])
def gauge(flag,T,assets):
 p=flag;d=bpy.data.curves.new('1 cm actual wet-ink measure','FONT');d.body='1 cm';d.align_x='CENTER';d.align_y='CENTER';d.size=.064;d.extrude=.0012;d.materials.append(T['ink'])
 o=bpy.data.objects.new('1 cm type impressed on actual hinge',d);bpy.context.collection.objects.link(o);o.parent=p;o.location=(.004,-.054,.024);o.rotation_euler.x=.52
 for i in range(7):
  x=-.106+i*.033
  mark=ribbons.curve_tube('measure actual segment',[(x,-.079,.005),(x,-.055 if i%3==0 else -.066,.007)],.0017,T['ink']);mark.parent=p
def carrier(T):
 # Bright, diagonally striped adhesive head leaves stretched, narrowing suspense streaks.
 for x in (0.,.35,.72):
  ribbons.curve_tube('conveyor speed pin',[(4.0+x,.56,.01),(4.9+x,.56,.01)],.009,T['trim'])
def action_r1(R,anim,A):
 hand=R['finger']
 # Lateral approach to OUTER upper-left circumference. Do not stab the empty cardboard core.
 base=hand.location.copy()
 for t,p in [(0,(-.84,-.47,1.70)),(.31,(-.80,-.46,1.68)),(.63,(-.87,-.49,1.70)),(.92,(-.79,-.47,1.68)),(1.19,(-.91,-.48,1.74)),(1.53,(-.88,-.48,1.69)),(2.25,(-.80,-.49,1.66)),(2.66,(-1.02,-.52,1.77)),(3.12,(-1.10,-.54,1.81))]:
  hand.location=p;hand.keyframe_insert('location',frame=1+round(t*30))
 hand.location=base
 clip=R['clip'];anim(clip,'location',[(0,(-.03,.04,.18)),(2.9,(-.08,.04,.15)),(4.6,(-.12,.07,-.25)),(5.4,(-.12,.07,-.25))])
 # A tagged ceramic mug visibly flies to and tips over the open lid, then disappears below it.
 cup=R.get('desk_mug')
 if cup:
  anim(cup,'location',[(0,(0,0,0)),(7.68,(0,0,0)),(8.03,(.07,.06,.21)),(8.45,(.23,.31,.79)),(8.83,(.51,.72,1.12)),(9.12,(.51,.82,.78)),(9.38,(.51,.82,.18))])
  anim(cup,'rotation_euler',[(7.68,(0,0,0)),(8.36,(0,-.26,0)),(8.84,(.12,-.55,.1)),(9.31,(.2,-.14,.23))])
  anim(cup,'scale',[(0,(1,1,1)),(9.08,(1,1,1)),(9.39,(.001,.001,.001))])
 # Pop top crease apart as the cup drops. The double-wall carton remains a single detailed prop.
 for ch in list(R['parcel'].children):
  if ch.name.startswith('double-wall kraft top flap'):
   sg=1 if ch.location.y>0 else -1
   anim(ch,'rotation_euler',[(7.52,(0,0,0)),(8.25,(sg*.98,0,0)),(8.91,(sg*.92,0,0)),(9.33,(-sg*.13,0,0)),(9.62,(0,0,0))])

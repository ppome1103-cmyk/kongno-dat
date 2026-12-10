"""Graphic split-tone normal shading, a physical Cycles shadow lobe and contour rim.
No sampled glossy/world bounce noise in the art colour. Maintains actual cast contact shadows."""
import bpy
def setup():
 for m in list(bpy.data.materials):
  if not m.use_nodes:continue
  rgb=tuple(m.diffuse_color[:3]);N=m.node_tree.nodes;L=m.node_tree.links;N.clear()
  new=N.new;deflt=lambda n,k,v:setattr(n.inputs[k],'default_value',v)
  norm=new('ShaderNodeNewGeometry');dot=new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.38,-.47,.793);L.new(norm.outputs['Normal'],dot.inputs[0])
  r=new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';el=r.color_ramp.elements
  el[0].position=0;el[0].color=(.53,.60,.66,1);el[1].position=.65;el[1].color=(.99,.98,.96,1);e=el.new(.22);e.color=(.78,.83,.84,1)
  L.new(dot.outputs['Value'],r.inputs[0]);mul=new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[1].default_value=(*rgb,1);L.new(r.outputs[0],mul.inputs[2])
  emit=new('ShaderNodeEmission');L.new(mul.outputs[0],emit.inputs[0]);diff=new('ShaderNodeBsdfDiffuse');diff.inputs[0].default_value=(*rgb,1);mix=new('ShaderNodeMixShader');mix.inputs[0].default_value=.19 if 'sweep' not in m.name else .32;L.new(emit.outputs[0],mix.inputs[1]);L.new(diff.outputs[0],mix.inputs[2]);src=mix.outputs[0]
  if m.name!='m/ink' and 'sweep' not in m.name:
   facing=new('ShaderNodeLayerWeight');rim=new('ShaderNodeMath');rim.operation='GREATER_THAN';rim.inputs[1].default_value=.945;L.new(facing.outputs['Facing'],rim.inputs[0]);ink=new('ShaderNodeEmission');ink.inputs[0].default_value=(.031,.058,.062,1);outline=new('ShaderNodeMixShader');L.new(rim.outputs[0],outline.inputs[0]);L.new(src,outline.inputs[1]);L.new(ink.outputs[0],outline.inputs[2]);src=outline.outputs[0]
  oo=new('ShaderNodeOutputMaterial');L.new(src,oo.inputs[0])
  if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'

"""Korean birthday paradox. Continuous original vector backing in actual Manim CE."""
from manim import *
import math, os,json
from pathlib import Path
SIM=json.loads(Path(__file__).with_name("simulation.json").read_text());I,J=SIM["same_indices"]
import numpy as np
from itertools import combinations
config.pixel_width,config.pixel_height=1080,1920
config.frame_width,config.frame_height=9,16
config.frame_rate=30
config.background_color='#f2eee9'
def cm(v):return max(0,min(1,v))
def phase(t,a,b):
 u=cm((t-a)/(b-a));return u*u*(3-2*u)
def pt(x,y):return np.array([x,y,0.])
class Birthday(Scene):
 def construct(self):
  lavender='#7565b1';coral='#df765f';ink='#453c61';faint='#d9d0e2'; center=pt(-.40,.08)
  # Sparse ruled paper; diagonal marks and numerals are composed separately in Remotion.
  self.add(Rectangle(width=9,height=16,stroke_opacity=0,fill_opacity=1,fill_color='#f2eee9'))
  g=VGroup()
  for i in range(-13,14):
   g.add(Line(pt(i*.4,-8),pt(i*.4,8),stroke_width=.8,color='#d9d3db').set_opacity(.55))
  for j in range(-21,22):
   g.add(Line(pt(-4.5,j*.4),pt(4.5,j*.4),stroke_width=.8,color='#d9d3db').set_opacity(.55))
  self.add(g)
  def loc(i):
   a=math.pi/2 -2*math.pi*i/23
   return center+pt(2.27*math.cos(a),1.81*math.sin(a))
  ring=[loc(i) for i in range(23)]
  block=[center+pt(-2.24+(i%8)*.632,1.12-(i//8)*.88) for i in range(23)]
  def arcpack(pairs,color,width):
   v=VMobject(stroke_color=color,stroke_width=width,fill_opacity=0)
   for i,j in pairs:
    p1,p2=ring[i],ring[j];mid=.15*center+.425*p1+.425*p2
    v.start_new_path(p1);v.add_cubic_bezier_curve_to(mid,mid,p2)
   return v
  bundles=VGroup(*[arcpack([(i,j) for j in range(i+1,23)],lavender,2.2) for i in range(22)])
  spokes=VGroup(*[Line(ring[0],ring[i],color=coral,stroke_width=2.8) for i in range(1,23)])
  self.add(bundles,spokes)
  marker=Circle(radius=.20,stroke_color=coral,stroke_width=3).move_to(ring[0]); self.add(marker)
  dots=VGroup(*[Dot(ring[i],radius=.104,color=ink if i!=0 else coral) for i in range(23)])
  self.add(dots)
  pulse=Dot(ring[0],radius=.063,color=coral); hitArc=Line(ring[I],ring[J],stroke_color=coral,stroke_width=5)
  # Physical chalk chips dropping above two matching people in the illustrative ending.
  chips=VGroup(*[Line(pt(-.04,0),pt(.04,0),color=coral,stroke_width=3) for _ in range(9)]);self.add(chips)
  timer=ValueTracker(0.) 
  def anim(mob,dt):
   t=timer.get_value(); first=phase(t,2.6,4.65)*(1-phase(t,8.4,9.5));pairs=phase(t,9.1,14.65)*(1-phase(t,15.8,16.7));swap=phase(t,15.3,17.1)*(1-phase(t,22.2,23.6));finish=phase(t,22.8,24.1);wig=phase(t,.1,1.7)*(1-phase(t,2.1,2.9))
   for i,v in enumerate(bundles):v.set_stroke(opacity=.55*cm(pairs*23-i) +.065*finish)
   for i,v in enumerate(spokes):v.set_stroke(opacity=.70*cm(first*23-i))
   sel=int(t*1.9)%22+1;hop=(t*1.9)%1;
   pulse.move_to((1-hop)*ring[0]+hop*ring[sel]);pulse.set_opacity(first)
   hitArc.set_stroke(opacity=.84*finish)
   sample_progr=1+21*phase(t,18.3,21.8)
   for i,d in enumerate(dots):
    grow=cm((t+.48-(i%8)*.075)*1.6)
    p=(1-swap)*ring[i]+swap*block[i]+pt(wig*.045*math.sin(t*2+i),wig*.08*math.cos(t*2+i));d.move_to(p);d.set_opacity((.18+.82*grow)*(1 if swap<.75 or i<=sample_progr else .28))
    c=coral if (i==0 and first>.12) or (finish>.2 and i in (I,J)) else ink if i%3==0 else lavender
    d.set_color(c)
   marker.move_to((1-finish)*ring[0]+finish*ring[I]);marker.set_stroke(opacity=(.39+.26*math.cos(t*3))*(1-swap))
   for i,k in enumerate(chips):
    a=i*math.pi*2/9+.12*t;v=.20+.21*((t*.8+i/9)%1);k.move_to(ring[J]+pt(v*math.cos(a),v*math.sin(a)));k.set_stroke(opacity=finish*.8)
  self.remove(bundles,spokes,marker,dots,chips)
  # Group updater ensures Cairo does not cache the moving line Manim objects as static.
  moving=VGroup(bundles,spokes,hitArc,marker,dots,pulse,chips); self.add(moving)
  moving.add_updater(anim);anim(moving,0)
  self.play(timer.animate.set_value(28),run_time=28,rate_func=linear);moving.remove_updater(anim)

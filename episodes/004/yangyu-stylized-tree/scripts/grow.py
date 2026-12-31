import bpy,sys,math,random,argparse,json
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi,sqrt
P=argparse.ArgumentParser()
P.add_argument('--sun',type=float,default=-55)
P.add_argument('--out',required=True);P.add_argument('--seed',type=int,default=47)
P.add_argument('--types',default='oak,sakura,maple');P.add_argument('--density',type=float,default=1)
P.add_argument('--blend',type=float,default=.94);P.add_argument('--width',type=int,default=1920)
P.add_argument('--export',action='store_true');P.add_argument('--closeups',action='store_true')
p=P.parse_args(sys.argv[sys.argv.index('--')+1:])
out=Path(p.out).resolve();out.mkdir(parents=True,exist_ok=True)
if any(out.iterdir()):raise ValueError('Use a fresh output folder')
assert bpy.app.background and 0<=p.blend<=1 and .05<=p.density<=4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def rgb(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def tint(c,k):return tuple(x*k for x in c)
def mix(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def mat(name,leaf=False):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links.new
 n.clear()
 def node(kind,x,y):
  a=n.new('ShaderNode'+kind);a.location=(x,y);return a
 o=node('OutputMaterial',720,0);e=node('Emission',500,0);l(e.outputs[0],o.inputs[0])
 c=node('VertexColor',-750,240);c.layer_name='Brush' if leaf else 'Paint'
 if not leaf:l(c.outputs[0],e.inputs[0]);return m
 g=node('NewGeometry',-820,-80)
 d=node('VectorMath',-570,-50);d.operation='DOT_PRODUCT';d.label='Light direction';d.inputs[1].default_value=sun
 l(g.outputs['Normal'],d.inputs[0])
 r=node('ValToRGB',-300,-60);r.label='Shadow / Body / Sun'
 l(d.outputs['Value'],r.inputs[0]);ramp=r.color_ramp;ramp.interpolation='EASE'
 ramp.elements[0].position=.005;ramp.elements[1].position=.92
 for pos in [.23,.42,.64,.78]:ramp.elements.new(pos)
 for el,h in zip(ramp.elements,[pal[0],pal[0],pal[1],pal[1],pal[2],pal[2]]):el.color=(*rgb(h),1)
 mul=node('MixRGB',60,100);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
 l(c.outputs[0],mul.inputs[1]);l(r.outputs[0],mul.inputs[2]);l(mul.outputs[0],e.inputs[0])
 return m
az=math.radians(p.sun);sun=V((.676*sin(az),-.676*cos(az),.737)).normalized()
base=mat('Painted bark & landscape')
class Batch:
 def __init__(self):self.v=[];self.f=[];self.c=[];self.n=[]
 def face(self,vs,c,n=None):
  k=len(self.v);self.v.extend(vs);self.f.append(tuple(range(k,k+len(vs))));self.c.extend([(*c,1)]*len(vs))
  if n is not None:self.n.extend([n]*len(vs))
 def make(self,name,m=base):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update()
  color=mesh.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
  from array import array
  color.data.foreach_set('color',array('f',(v for c in self.c for v in c)))
  if self.n:
   color.name='Brush'
   paint=mesh.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
   rampnode=next(n for n in m.node_tree.nodes if n.type=='VALTORGB')
   def baked(i):
    shade=self.c[i][0];pos=max(0,self.n[i].dot(sun))
    v=rampnode.color_ramp.evaluate(pos)
    return (v[0]*shade,v[1]*shade,v[2]*shade,1)
   paint.data.foreach_set('color',array('f',(v for i in range(len(self.n)) for v in baked(i))))
   mesh.color_attributes.active_color_index=1;mesh.color_attributes.render_color_index=1
   mesh.polygons.foreach_set('use_smooth',[True]*len(self.f));mesh.normals_split_custom_set_from_vertices(self.n)
  obj=bpy.data.objects.new(name,mesh);col.objects.link(obj);mesh.materials.append(m)
  return obj
def layer(name):
 a=bpy.data.collections.new(name);sc.collection.children.link(a);return a
R=random.Random(p.seed);u=R.uniform;pick=R.choice
def tube(b,points,radii,color,sides=10):
 pts=list(map(V,points));last=None
 if len(pts)>3:
  tmp=[pts[0]];rr=[radii[0]]
  for i in range(len(pts)-1):
   for a in (.24,.76):
    tmp.append(pts[i].lerp(pts[i+1],a));rr.append(radii[i]*(1-a)+radii[i+1]*a)
  pts=tmp+[pts[-1]];radii=rr+[radii[-1]]
 noise=[u(.74,1.27) for i in range(sides)]
 for j,x in enumerate(pts):
  axis=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  right=axis.cross(V((0,1,0))).normalized();up=axis.cross(right)
  ring=[]
  for i in range(sides):
   a=2*pi*i/sides+.09*j
   v=cos(a)*right+sin(a)*up
   ring.append(x+v*radii[j]*(.94+.08*noise[i]))
  if last:
   for i in range(sides):
    n=((ring[i]+ring[i-1])*.5-x).normalized()
    b.face([last[i-1],last[i],ring[i],ring[i-1]],tint(color,noise[i]*(.42+1.05*max(0,n.dot(sun)))))
  last=ring
 b.face(last,color)
presets={
 'oak':('0d5052 419b55 c7e857','995538',.24,1,1),
 'sakura':('a44472 f790ae fff0e6','774353',-.45,1.12,.83),
 'maple':('841e39 ed491e ffc039','854133',.12,.84,1.18),
 'winter':('393553 76546a b69b8e','634156',.34,.94,1.11),
 'lowpoly':('144653 349982 bfdf66','905238',-.19,1,.88),
 'azure':('273068 377eb0 8effec','6e5070',-.28,.94,1.08)}
types=p.types.split(',');assets=[]
for index,key in enumerate(types):
 colors,bark,lean,w,h=presets[key];pal=colors.split();R.seed(p.seed+list(presets).index(key)*301+types[:index].count(key))
 col=layer('%02d - '%(index+1)+key);wood=Batch();fol=Batch()
 root=V(((index-(len(types)-1)/2)*6.05,0,0))
 trunk=[(0,0,-.08),(-.04,0,.28),(-lean*.43,.09,.96),(lean*.48,0,1.62),(lean,.12,2.07),(lean*.45,0,2.68),(-.14,0,3.28)]
 tube(wood,trunk,[.51,.33,.24,.23,.195,.135,.055],rgb(bark),18)
 for i in range(8):
  a=i*pi/4;v=V((cos(a),sin(a),0))
  tube(wood,[v*.1+V((0,0,.37)),v*.39+V((0,0,.1)),v*u(.62,1)+V((0,0,-.04))],[.19,.135,.015],rgb(bark),8)
 def tuft(center,scale,amount):
  if key=='winter':return
  if key=='lowpoly':
   def pt(i,j):
    a=i*pi/4;b=(j-2)*pi/4
    v=V((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
    return center+V([x*y for x,y in zip(v,scale)])
   for j in range(4):
    for i in range(8):
     vs=[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)]
     if j==0:vs.pop(0)
     if j==3:vs.pop()
     normal=(sum(vs,V())/len(vs)-center).normalized()
     fol.face(vs,(u(.8,1),)*3,normal)
   return
  for _ in range(int(amount*p.density)):
   a=u(0,2*pi);z=u(-1,1);d=sqrt(1-z*z);n=V((d*cos(a),d*sin(a),z))
   pt=center+V([x*y for x,y in zip(n,scale)])*u(.77,1.055)
   norm=(p.blend*n+(1-p.blend)*V((u(-1,1),u(-1,1),u(-1,1)))).normalized()
   # double-sided blades facing roughly outward
   v=(n+V((u(-.65,.65),u(-.65,.65),u(-.65,.65)))).normalized()
   if v.dot(V((0,-1,.1)))<0:v=-v
   dx=v.orthogonal().normalized();dy=v.cross(dx)
   theta=u(0,pi);size=u(.064,.152)*min(1.65,p.density**(-.33))
   A=(dx*cos(theta)+dy*sin(theta))*size;B=v.cross(A)*u(.36,.8)
   shade=u(.82,1.16)*(.89+.11*n.z)
   fol.face([pt-A,pt-B,pt+A,pt+B],(shade,shade,shade),norm)
 layout=[(-1.59,.12,2.69,.83),(1.49,.2,2.93,.91),(-.76,.78,3.51,1.04),(.62,.57,3.81,.94),(-.48,-.58,2.86,.89),(.77,-.66,3.13,.86),(-1.13,-.24,3.57,.81),(.03,-.1,4.14,1.02)]
 for j,(x,y,z,k) in enumerate(layout):
  tip=V((x*w+lean+u(-.16,.16),y,1.95+(z-1.95)*h+u(-.21,.21)))
  start=V(trunk[3 if j<2 else 4 if j<6 else 5])
  mid=start.lerp(tip,.54)+V((u(-.2,.2),u(-.16,.16),-.23))
  tube(wood,[start,mid,mid.lerp(tip,.62)+V((.12,0,.05)),tip],[.148,.115,.069,.021],rgb(bark))
  tuft(tip,(k*w,k*.91,k*.79*h),1950*k*k)
  for a in range(4):
   angle=1.57*a+u(-.5,.5);off=V((cos(angle)*k*.71*w,sin(angle)*k*.68,k*u(-.32,.44)))
   end=tip+off
   tube(wood,[mid,mid.lerp(end,.57)+V((0,0,-.06)),end],[.064,.046,.012],rgb(bark),6)
   tuft(end,(k*.49*w,k*.46,k*u(.34,.54)*h),465*k*k)
   if key=='winter':
    for q in [-1,1]:
     t=end+V((.32*q,u(-.21,.21),u(.27,.8)))
     tube(wood,[end,end.lerp(t,.5)+V((.08,0,0)),t],[.018,.012,.003],rgb(bark),5)
 if key=='winter':

  for i in range(9):
   c=V((u(-.5,.5),u(-.42,.42),.04));tube(fol,[c,c+V((.05,0,.08))],[.07,.025],rgb(bark),5)
 ob=wood.make(key+' | bark');lf=fol.make(key+' | roots',base) if key=='winter' else fol.make(key+' | crown',mat(key+' | three tones',True))
 ob.location=root;lf.location=root
 lf.shape_key_add(name='Basis');wind=lf.shape_key_add(name='Breeze')
 for pt in wind.data:
  if key=='winter':continue
  x,y,z=pt.co;pt.co.x+=.036*z*(.6+.4*sin(3*y+z));pt.co.z+=.034*sin(3*x+y)
 wind.driver_add('value').driver.expression='0.45+0.42*sin(frame*0.05236)'
 assets.append((ob,lf,root,pal))
 print(key,len(fol.f),'leaves',flush=True)
col=layer('Studio | meadow');bg=Batch();R.seed(431)
def panel(y,a,b,c,d,c1):bg.face([(-80,y,a),(80,y,b),(80,y,d),(-80,y,c)],c1)
for i in range(251):
 z=-10+i*.12;panel(22,z,z,z+.122,z+.122,mix(rgb('fff9cc'),rgb('63bde1'),min(1,max(0,(z-.6)/3.6))))
for x,z in [(-8,6.1),(5,5.5),(9,7),(-3,5.4)]:
 for i in range(34):
  a=x+u(-3,3);b=z+u(-.15,.25);k=u(.23,.9)*(1-abs(a-x)/4)
  bg.face([(a+cos(j*.2)*k*1.5,19,b-2.65+sin(j*.2)*k) for j in range(32)],rgb('fff9e4'))
for j,hue in enumerate(['a3d5ca','81bdad','6ba490']):
 for i in range(-200,200):
  x=i*.112;h1=1.22-j*.42+.48*sin(x*.71+j)+.27*sin(x*1.4)+u(0,.06)
  bg.face([(x,16-j*3,-4),(x+.112,16-j*3,-4),(x+.112,16-j*3,h1+.01),(x,16-j*3,h1)],rgb(hue))
bg.face([(-60,-40,0),(60,-40,0),(60,10,0),(-60,10,0)],rgb('b4ce60'))
for _,_,root,_ in assets:
 for i in range(17):
  x=root.x+.46+u(-1,1);y=u(-.43,.5)
  bg.face([(x+cos(j*.2)*1.44,y+sin(j*.2)*.65,.014) for j in range(32)],rgb('67934b'))
for i in range(5600):
 x=u(-12,12);y=u(-14,8);z=u(.038,.16)
 b=V((x,y,.016));a=V((.026,0,0))
 color=rgb(pick(['93b749','a1c64c','d7df64','f3ed84']))
 for j in range(3):bg.face([b-a,b+a,b+V((u(-.14,.14),0,z*u(.7,1.35)))],color)
 if i%15==0:
  k=u(.024,.065)
  bg.face([(x+cos(j*pi/4)*k,y,z+sin(j*pi/4)*k) for j in range(8)],rgb(pick(['fff7de','ffc42b','fffcee'])))
bg.make('Hills and wildflowers')
cam=bpy.data.cameras.new('Gallery');o=bpy.data.objects.new('Camera',cam);col.objects.link(o);sc.camera=o;cam.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=False;sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard';sc.render.fps=30;sc.frame_end=120
def shot(x,w,ratio,name):
 o.location=(x,-24,5.75);o.rotation_euler=(V((x,0,2.49))-o.location).to_track_quat('-Z','Y').to_euler()
 cam.ortho_scale=w;sc.render.resolution_x=p.width;sc.render.resolution_y=int(p.width*ratio)
 sc.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
if p.closeups:
 for i,(_,_,root,_) in enumerate(assets):shot(root.x,6.86,1,str(i+1)+'_'+types[i])
shot(0,6.16*len(types)+.68,min(1,7.7/(6.16*len(types)+.68)),'gallery')
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
   sp.shading.type='SOLID';sp.shading.light='FLAT';sp.shading.color_type='VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Grove.blend'),compress=True)

if p.export:
 for i,(tr,lf,root,palette) in enumerate(assets):
  bpy.ops.object.select_all(action='DESELECT')
  for ob in (tr,lf):
   ob.select_set(True);ob.location=(0,0,0)
   mesh=ob.data
   if mesh.color_attributes.get('Brush'):mesh.color_attributes.remove(mesh.color_attributes['Brush'])
   m=bpy.data.materials.new(ob.name+' RGB');m.use_nodes=True
   m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(1,1,1,1)
   mesh.materials[0]=m
  bpy.context.view_layer.objects.active=tr
  lf.data.shape_keys.driver_remove('key_blocks["Breeze"].value');lf.data.shape_keys.key_blocks['Breeze'].value=0
  prefix=str(out/(str(i+1)+'_'+types[i]))
  bpy.ops.export_scene.gltf(filepath=prefix+'.glb',use_selection=True,export_format='GLB',export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_morph=True)
  bpy.ops.export_scene.fbx(filepath=prefix+'.fbx',use_selection=True,add_leaf_bones=False,bake_anim=False,colors_type='SRGB')

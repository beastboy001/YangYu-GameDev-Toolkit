"""Painted groves, Blender 5.2. Bake three relightable color studies in linear RGB."""
import bpy, sys, math, argparse, random
from math import sin,cos,pi
from pathlib import Path
import numpy as np
from mathutils import Vector as V
P=argparse.ArgumentParser()
P.add_argument('--out',required=True);P.add_argument('--types',default='oak')
P.add_argument('--width',type=int,default=1920);P.add_argument('--seed',type=int,default=125)
P.add_argument('--density',type=float,default=1);P.add_argument('--detail',action='store_true')
p=P.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(p.out).resolve()
out.mkdir(exist_ok=True,parents=True)
assert bpy.app.background and not any(out.iterdir()) and .2<=p.density<=2
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
prompt=Path(__file__).resolve().parents[1]/'提示词.txt'
text=prompt.read_text('utf-8-sig')
bpy.data.texts.new('Brief').write(text)
def rgb(s):return ((np.array(list(bytes.fromhex(s)))/255+.055)/1.055)**2.4
def sat(x):return np.clip(x,0,1)
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-7)
def lerp(a,b,x):return a+(b-a)*np.asarray(x)[...,None]
def ramp(s,t):
 c=np.array([rgb(a) for a in s.split()]);y=sat(t)*(len(c)-1);k=np.minimum(y.astype(int),len(c)-2)
 return lerp(c[k],c[k+1],y-k)
def collection(name):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
def obj(name,verts,faces,colors,norm=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(name,me);group.objects.link(ob)
 if norm is not None:
  me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set_from_vertices(norm.tolist())
 m=bpy.data.materials.new(name);m.use_nodes=True;me.materials.append(m);nt=m.node_tree;nt.nodes.clear()
 def node(k,x,y):
  n=nt.nodes.new('ShaderNode'+k);n.location=(x,y);return n
 link=nt.links.new
 prev=None
 for j,(key,c) in enumerate(zip(['Day','West','East','Gold W','Gold E'],colors)):
  attr=me.color_attributes.new(name=key,type='FLOAT_COLOR',domain='POINT')
  attr.data.foreach_set('color',np.column_stack((c,np.ones(len(c)))).astype('f').ravel())
  v=node('VertexColor',-840,300-j*200);v.layer_name=key
  if j==0:prev=v.outputs[0];continue
  f=node('MixRGB',-600+190*(j-1),270-j*125);f.label=key
  if j>=3:f.blend_type='ADD'
  link(prev,f.inputs[1]);link(v.outputs[0],f.inputs[2]);prev=f.outputs[0]
  for frame,val in zip([1,61,121],[[0,1,0],[0,0,1],[0,1,0],[0,0,1]][j-1]):
   f.inputs[0].default_value=val;f.inputs[0].keyframe_insert('default_value',frame=frame)
 e=node('Emission',200,0);link(prev,e.inputs[0]);link(e.outputs[0],node('OutputMaterial',410,0).inputs[0])
 me.color_attributes.active_color_index=0
 return ob
trees=p.types.split(',');roots=[]
spec={
'oak':('123c45 166456 409952 95ca44 edf377',1,1,1),
'sakura':('753957 ad506b eb8298 ffbaba fff5df',1.08,.87,-1),
'maple':('621939 9f2135 dc4024 ff8128 ffdd59',.87,1.14,-.6),
'azure':('1d2943 214783 3482ae 55d8d6 c6fff2',1,1,.7)}
for idx,key in enumerate(trees):
 seed=p.seed+list(spec).index(key)*117+trees[:idx].count(key)
 R=random.Random(seed);u=R.uniform;G=np.random.default_rng(seed)
 group=collection(str(idx+1)+' '+key);root=(idx-(len(trees)-1)/2)*6.65;roots.append(root)
 palette,w,h,dir=spec[key]
 bv=[];bf=[];bn=[];uv=[];anchors=[];groupID=-1
 def limb(path,radii,sides=12,steps=5):
  origin=path[0];phaseID=groupID
  M=np.array([(*xyz,r) for xyz,r in zip(path,radii)])
  M=np.vstack((2*M[0]-M[1],M,2*M[-1]-M[-2]));samples=[]
  for i in range(1,len(M)-2):
   a,b,c,d=M[i-1:i+3]
   for t in np.arange(steps)/steps:
    samples.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))))
  samples=np.array(samples+[M[-2]]);axes=unit(np.gradient(samples[:,:3],axis=0))
  side=V((.3,1,.15));length=0;phase=u(0,7)
  for i,row in enumerate(samples):
   q=V(row[:3]);axis=V(axes[i]);side=(side-axis*axis.dot(side)).normalized();up=axis.cross(side)
   if i:length+=(q-old).length
   old=q
   for j in range(sides):
    a=j*2*pi/sides+.19*sin(length*2+phase)+.14*length
    n=side*cos(a)+up*sin(a);r=row[3]*(1+.047*sin(a*7+length)+.04*cos(a*4+phase))
    anchors.append((*origin,phaseID));k=len(bv);bv.append(tuple(q+n*r));bn.append(tuple(n));uv.append((a,phase,length))
    if i:
     l=k+1 if j<sides-1 else k+1-sides
     bf.append((k-sides,l-sides,l,k))
  bf.append(tuple(range(len(bv)-sides,len(bv))))
 trunk=[(0,0,-.1),(-.045*dir,0,.25),(-.19*dir,.03,.81),(-.12*dir,.04,1.26),(.09*dir,.02,1.69),(.25*dir,.04,2.18),(.18*dir,0,2.6),(-.15*dir,.09,3.3)]
 limb(trunk,[.59,.384,.296,.27,.284,.23,.16,.07],64,9)
 for i in range(9):
  a=i*.698+.2;v=V((cos(a),sin(a),0));q=V((-.14*dir,.03,0));side=V((-sin(a),cos(a),0))*u(-.2,.2)
  limb([q+V((0,0,u(.54,.89))),q+v*.21+V((0,0,.32)),v*.45+side+V((0,0,.113)),v*u(.79,1.27)+side*1.7+V((0,0,-.05))],[.059,.139,.092,.009],22)
 clusters=[]
 layout=[(-1.83,.24,2.53,.78),(1.77,.12,2.92,.91),(-.81,.73,3.44,1.09),(.91,.56,3.78,.86),(-.61,-.6,2.87,.86),(.57,-.62,3.19,1.03),(-1.19,-.23,3.68,.85),(-.18,.06,4.29,1.07)]
 for j,(x,y,z,k) in enumerate(layout):
  groupID=j
  tip=V(((x*w+u(-.16,.16))*dir/abs(dir),y,2.1+(z-2.1)*h+u(-.15,.15)))
  start=V(trunk[3 if j==0 else 4 if j in [1,4] else 5]);mid=start.lerp(tip,.54)+V((u(-.13,.13),u(-.23,.18),-.17))
  elbow=mid.lerp(tip,.54)+V((u(-.15,.15),-.08,-.1))
  limb([start-V((0,0,.18)),start.lerp(mid,.44)+V((0,.025,.06)),mid,elbow,tip],[.174,.15,.116,.076,.02],24)
  clusters.append((tip,(k*w,k*.94,k*.71*h),1,tip))
  for m in range(5):
   a=1.256*m+u(-.45,.45);end=tip+V((cos(a)*k*w*u(.63,.99),sin(a)*k*.78,k*u(-.39,.46)))
   limb([mid,mid.lerp(end,.48)+V((u(-.11,.11),.04,-.09)),end],[.062,.044,.01],9,3)
   l=k*u(.37,.61);clusters.append((end,(l*w,l*.88,l*h*u(.59,.88)),.64,tip))
 # Bark grain follows the bending trunk.
 a,m,t=np.array(uv).T;N=np.array(bn);Z=np.array(bv)[:,2]
 grain=.08*np.sin(14*a+2*np.sin(3*t+m))+.042*np.cos(27*a-3*t)+.039*np.sin(44*a+5*t)+.044*np.sin(24*a+6*np.sin(2*t+a*2)+t*9)*np.cos(3*t+a)
 bc=[];br=[]
 for L in unit(np.array([[-.62,-.63,.43],[-.48,.84,.28],[.56,.79,.28]])):
  light=N@L
  value=.36+.34*light+grain+.052*np.sin(t*7+a*3)-.18*sat(Z-1.32)
  bc.append(ramp('392535 553239 834637 b66c42 e7a266',value))
  br.append(sat((light-.32)*2)[:,None]*sat(.44+N[:,1])[:,None]*rgb('ffb13d')*.88)
 wood=obj(key+' | grain',bv,bf,bc+br[1:]);wood.location.x=root
 C=np.array([tuple(v[0]) for v in clusters]);S=np.array([v[1] for v in clusters]);pts=[];ns=[];loc=[];bud=[]
 for i,(q,sz,big,parent) in enumerate(clusters):
  count=int(7000*sz[0]*sz[2]*p.density)
  D=unit(G.normal(size=(count,3)));x,y,z=D.T
  rad=G.uniform(.695,1.08,count)+.055*np.sin(6*x+z*4)*np.cos(y*6-z*3)+.045*np.sin(8*z+x)
  A=C[i]+D*rad[:,None]*S[i]
  keep=np.ones(count,bool)
  for j in np.where(np.linalg.norm(C-C[i],axis=1)<2.3)[0]:
   if i!=j:keep &= np.sum(((A-C[j])/S[j])**2,axis=1)>.66
  bud.extend([(*C[i],i)]*int(keep.sum()));pts.extend(A[keep]);ns.extend(unit(.65*D[keep]+.35*unit(A[keep]-np.array(parent))));loc.extend(D[keep])
 X=np.array(pts);N=np.array(ns);n=len(X);x,y,z=X.T
 noise=G.normal(0,.05,n)+.045*np.sin(25*x+14*z)*np.sin(18*y+16*z)
 # Integrate approximate optical thickness through surrounding leaf clusters.
 colors=[];rims=[]
 for j,L in enumerate(unit(np.array([[-.56,-.4,.78],[-.46,.83,.32],[.55,.78,.3]]))):
  depth=np.zeros(n)
  for c,s in zip(C,S):
   v=(X-c)/s;ray=L/s
   a=ray@ray;b=np.sum(v*ray,axis=1);r=np.sqrt(np.maximum(0,b*b-a*(np.sum(v*v,axis=1)-.98)))
   depth+=np.maximum(0,(r-b)/a)-np.maximum(0,(-r-b)/a)
  shade=np.exp(-depth*1.9);dot=N@L
  val=.18+.45*dot+.28*shade+.09*(z-3.2)+noise
  if j:val=.25+.35*dot+.24*shade+.055*(z-3)+noise
  if '三阶卡通着色' in text:
   q=.5*sat((val-.22)/.14)+.5*sat((val-.57)/.16)
   color=ramp('115054 409b4c c2df53',q)*np.clip(1+noise[:,None]*1.08,.78,1.15)
  else:color=ramp(palette,val)
  if '环境遮蔽' in text:color*=.87+.13*sat((z[:,None]-2.5)*.74)
  if j:color=color*.79+rgb('361832')*.57
  colors.append(color)
  edge=sat((dot+.5)*1.6)*np.exp(-depth*3.6)*sat(.75+N[:,1]*.68+noise)
  rims.append(lerp(rgb('ff8017'),rgb('ffd349'),sat(edge*1.42))*edge[:,None]*1.72)
 # Curved lanceolate strokes with a shaded base and lighter tip.
 A=unit(G.normal(size=(n,3))*[1,.68,.62]+N*[.78,.7,.25]+[0,0,-.48])
 B=unit(np.cross(A,unit(G.normal(size=(n,3))*.44+[0,-1,.36])))
 length=G.uniform(.024,.093,(n,1))*p.density**(-.32);A*=length;B*=length*G.uniform(.37,.7,(n,1))
 VERT=np.stack([X-A,X-.36*A-B*.89,X+.36*A-B*.63,X+A+[0,0,-.017],X+.26*A+B*.78,X-.46*A+B*.82],axis=1)
 faces=np.arange(n*6).reshape(n,6)
 cs=[(v[:,None,:]*np.array([.72,.87,1,1.16,1.04,.9])[None,:,None]).reshape(-1,3) for v in colors+rims[1:]]
 import base64
 # Position, original face normal, clustered normal, pigment.
 xyz=VERT.reshape(-1,3)
 nf=unit(np.cross(A,B))
 nf[nf[:,1]>0]*=-1
 pigment=(noise[:,None]+np.array([-.065,-.025,0,.062,.033,-.012])).reshape(-1)
 points=np.vstack((np.column_stack((bv,bn,bn,grain-.65)),np.column_stack((xyz,nf.repeat(6,axis=0),N.repeat(6,axis=0),pigment))))
 ib=[]
 for poly in bf:
  for j in range(1,len(poly)-1):ib.extend([poly[0],poly[j],poly[j+1]])
 idxs=np.concatenate((np.asarray(ib),(faces[:,[0,1,2,0,2,3,0,3,4,0,4,5]]+len(bv)).ravel())).astype('<u4')
 data=np.round(points*4096).astype('<i2').tobytes()+idxs.tobytes()
 (out/'mesh.js').write_text('const vcount='+str(len(points))+',mesh64="'+base64.b64encode(data).decode()+'";')
 leaves=obj(key+' | brush',VERT.reshape(-1,3).tolist(),faces.tolist(),cs,N.repeat(6,axis=0));leaves.location.x=root
 leaves.shape_key_add(name='Basis');breeze=leaves.shape_key_add(name='Breeze')
 wv=VERT.copy();wv[:,:,0]+=(.014*z*(.61+.39*np.sin(4*y+z)))[:,None]
 breeze.data.foreach_set('co',wv.astype('f').ravel());breeze.driver_add('value').driver.expression='.5-.5*cos(frame*0.104719755)'
 growth=np.vstack((anchors,np.repeat(bud,6,axis=0)))
 (out/'grow.js').write_text('const buds64="'+base64.b64encode(growth.astype('<f4').tobytes()).decode()+'";')
 if '微风' in text:
  # phase shifted oscillation per leaf cluster using two independent shape keys
  breeze.driver_remove('value')
  phase=np.array(bud)[:,3]*.77
  for target,offset,trig in [(breeze,0,'sin'),(leaves.shape_key_add(name='Wind B'),1.570796,'cos')]:
   moved=VERT.copy();moved[:,:,0]+=(.012*z*np.cos(phase+offset))[:,None]
   target.data.foreach_set('co',moved.astype('f').ravel());target.slider_min=-1
   target.driver_add('value').driver.expression=trig+'(frame*0.104719755)'
 print(key,n,len(C),leaves.data.has_custom_normals,flush=True)
cam=bpy.data.cameras.new('Camera');o=bpy.data.objects.new('Camera',cam);group.objects.link(o);scene.camera=o;cam.type='ORTHO';cam.ortho_scale=6.55
o.location=(0,-18,4.5);o.rotation_euler=(V((0,0,2.52))-o.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES';scene.cycles.samples=5;scene.cycles.use_denoising=False;scene.render.resolution_percentage=100
scene.render.film_transparent=True;scene.view_settings.view_transform='Standard';scene.frame_end=121
scene.render.resolution_x=scene.render.resolution_y=1024
for frame in (61,16,1):
 scene.frame_set(frame);scene.render.filepath=str(out/('tree_%02d.png'%frame));bpy.ops.render.render(write_still=True)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
   sp.shading.type='SOLID';sp.shading.light='FLAT';sp.shading.color_type='VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Prompt.blend'),compress=True)



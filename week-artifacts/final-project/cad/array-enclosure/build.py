# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["cadquery==2.8.0","ezdxf==1.4.5","trimesh==5.2.5","numpy==2.5.5","cadquery-ocp==7.9.3.1.1","vtk==9.6.2"]
# ///
from pathlib import Path
import math,json,itertools,base64
import cadquery as cq,ezdxf,numpy as np,trimesh
from cadquery import Workplane as W
src=Path(__file__).resolve().parent
import gzip,tempfile,zipfile
root=src/'build'
root.mkdir(exist_ok=True)
def step_input(name):
 with tempfile.TemporaryDirectory() as temp:
  path=Path(temp)/name
  path.write_bytes(gzip.decompress((src/'inputs'/(name+'.gz')).read_bytes()))
  return cq.importers.importStep(str(path))
for d in ['cad','mount','stand','cut','test']:
 (root/d).mkdir(exist_ok=True)
T=4.6228
# acrylic strip hole 1, using the same laser settings
laser_radius=3.2/2
gap=0
depth=20
rim=depth+10.5
half=70
side=half+T/2
arm=52
slot=5.25
cheek=4.5
wide=slot+2*cheek
pilot=4.2
m2_pilot=1.75
angles=[10,20,30,42]
span=88
h=85
axis=16
back=14
down=14
hy=65-h
screw=80.25
cent=(60+gap)/2

seat=depth+2
edge=cent+30+.25
assert edge<half-2
def box(a,b,c,x=0,y=0,z=0):
 return W().box(a,b,c,centered=(True,True,False)).translate((x,y,z))
def bore(x,y,r,z=-1,l=50):
 return W().center(x,y).circle(r).extrude(l).translate((0,0,z))
def cross(y,z,r,x=-100,l=200):
 return W('YZ').center(y,z).circle(r).extrude(l).translate((x,0,0))
def socket(p,where,axis=(0,0,1),m2=False):
 # depth is measured inward from the mounting face
 if m2:
  profile=[(-1,2.35),(.6,2.35),(.9,m2_pilot),(11,m2_pilot)]
 else:
  # the extra space behind the brass catches displaced polymer
  profile=[(-1,5.3),(.5,5.3),(.85,pilot),(3,pilot),(3.7,5.6),(4.7,5.6),(5.4,4.2),(6.5,4.2)]
 pts=[(0,-1)]+[(d/2,z) for z,d in profile]+[(0,profile[-1][0])]
 tool=W('XZ').polyline(pts).close().revolve(360,(0,0),(0,1))
 if axis[0]: tool=tool.rotate((0,0,0),(0,1,0),90*axis[0])
 elif axis[2]<0: tool=tool.rotate((0,0,0),(1,0,0),180)
 return p.cut(tool.translate(where))
def insert(p,x,y):
 return socket(p,(x,y,0))
def turn(p,v,a):
 return p.rotate((0,0,0),v,a)
X=(1,0,0);Z=(0,0,1)
def pose(a):
 t=math.radians(a)
 s,c=math.sin(t),math.cos(t)
 b=(axis-back)*c+(hy+h+down)*s
 u=(hy+h+down)*c-(axis-back)*s
 return b,u+axis,b+math.sqrt(span**2-u**2)
feet=[pose(a)[2] for a in angles]
print(feet,flush=True)
def beam():
 p=box(half*2,9.5,seat,0,screw)
 for x in [-49,0,49]:
  p=insert(p,x,screw)
 for i in [-1,1]:
  for z in (6,15):
   p=socket(p,(i*half,screw,z),(-i,0,0))
 for i in [-1,1]:
  p=p.union(box(11,10,15,i*hx,72).edges('|Z').fillet(1))
  p=socket(p,(i*hx,hy0,15),(0,0,-1))
  p=p.union(box(half-edge,5,seat,i*(edge+half)/2,74.5))
  p=p.union(box(12,2,seat,i*27,75.5))
  p=p.cut(box(31,6,16,i*26,80.25,8).edges('|Z').fillet(2))
 p=p.union(box(20,7,20,0,73.2).edges('|Z').fillet(.7))
 return socket(p,(0,screw,seat),(0,0,-1))
hx=57.34339982308
hy0=71.59339982308
def clip():
 p=box(20,14.8,4,0,77.2,22).edges('|Z').fillet(2).cut(bore(0,screw,1.75))
 for i in [-1,1]:
  p=p.union(box(4,3,.5,i*7,72,21.6).edges('|Z').fillet(.6))
 return p
def button(x,y,z,l):
 p=bore(x,y,2.8,z,1.8).edges('>Z').fillet(.7).union(bore(x,y,1.5,z-l,l+.1))
 return p.cut(W().center(x,y).polygon(6,2.31).extrude(2).translate((0,0,z+.65)))
def fork(rail=False):
 lo,hi=(feet[0]-12,feet[-1]+12) if rail else (-16,16)
 mid=(hi+lo)/2
 p=box(wide if rail else 22,hi-lo,6,0,mid).edges('|Z').fillet(2)
 for i in [-1,1]:
  x=i*(slot/2+cheek/2)
  if rail:
   q=box(cheek,hi-lo,18,x,mid,5).edges('|X and >Z').fillet(3)
  else:
   q=box(cheek,16,11,x,0,5).union(cross(0,axis,8,x-cheek/2,cheek))
  p=p.union(q)
 for y in feet if rail else [0]:
  p=p.cut(cross(y,axis,1.7))
 for y in [lo+6,hi-6] if rail else [-11,11]:
  p=insert(p,0,y)
 return p
def cradle():
 p=box(92,76,6).edges('|Z').fillet(4).cut(box(50,34,10,0,0,-1).edges('|Z').fillet(4))
 for x in [-34,34]:
  for y in [-25,25]: p=insert(p,x,y)
 for x,y in screenholes:
  p=socket(p.union(bore(x,y,3,6,4)),(x,y,10),(0,0,-1),m2=True)
 return p
screenholes=[(-40.146573,32.171573),(-40.196573,-32.171573),(40.196573,-32.171573)]
def sidepanel():
 # local x points rearward, local y up
 p=box(rim+T,2*h,T,(T-rim)/2)
 p=p.union(bore(T+back,-h-down,7,0,T))
 end=(T+back,-h-down)
 start=(-8,-h+10)
 dx,dy=end[0]-start[0],end[1]-start[1]
 v=np.array([-dy,dx])*7/math.hypot(dx,dy)
 p=p.union(W().polyline([tuple(a+b) for a,b in [(start,v),(end,v),(end,-v),(start,-v)]]).close().extrude(T))
 p=p.cut(bore(*end,laser_radius))
 for i in [-1,1]:
  for z in (6,15): p=p.cut(bore(-z,i*screw,laser_radius))
 return p.cut(box(17,23,T+2,-depth+3,60,-1).edges('|Z').fillet(2))
def plate():
 p=box(half*2-.4,h*2,T)
 for i in [-1,1]:
  for x in [-49,0,49]: p=p.cut(bore(x,i*screw,laser_radius))
  for j in [-1,1]:
   p=p.cut(bore(i*arm,hy+j*11,laser_radius)).cut(bore(i*34,36+j*25,laser_radius))
 return p
def base():
 p=box(184,200,T,0,48).edges('|Z').fillet(7)
 for i in [-1,1]:
  for y in [-11,11]: p=p.cut(bore(i*side,y,laser_radius))
  for y in [feet[0]-6,feet[-1]+6]: p=p.cut(bore(i*arm,y,laser_radius))
 return p
link=W().slot2D(span+14,14,90).extrude(T).translate((0,span/2,0))
for y in [0,span]: link=link.cut(bore(0,y,laser_radius))
cut={'base':(base(),1),'back':(plate(),1),'side':(sidepanel(),2),'link':(link,2)}
spacer=box(7,6,5,-1,.6,0).edges('|Z').fillet(.7).cut(bore(0,0,1.75))
printed={'center_clip':(turn(clip(),X,180),2),'screw_beam':(beam(),2),'spacer':(spacer,4),'clevis':(fork(),4),'track':(fork(True),2),'tray':(cradle(),1)}
def export(p,n,q,laser=False,test=False):
 assert len(p.solids().vals())==1 and p.val().isValid(),n
 b=p.val().BoundingBox()
 print(n,q,[round(v,3) for v in [b.xlen,b.ylen,b.zlen]],flush=True)
 p=p.translate((-b.xmin,-b.ymin,-b.zmin))
 path=str(root/('test' if test else 'cut' if laser else 'mount' if n in ('screw_beam','spacer','center_clip') else 'stand')/f'{n}_x{q}')
 cq.exporters.export(p,path+'.step')
 if laser:
  cq.exporters.exportDXF(p.faces('>Z').translate((0,0,-T)),path+'.dxf')
  d=ezdxf.readfile(path+'.dxf')
  print(d.units,[e.dxftype() for e in d.modelspace()],flush=True)
  assert d.units==4 and not d.audit().errors
 else:
  cq.exporters.export(p,path+'.stl',tolerance=.015,angularTolerance=.06 if n in ('screw_beam','center_clip','spacer') else .08)
  mesh=trimesh.load(path+'.stl')
  assert mesh.is_volume and mesh.body_count==1,n
for n,(p,q) in cut.items(): export(p,n,q,True)
for n,(p,q) in printed.items(): export(p,n,q)
# assembly uses x across, y up, z toward the open front
A={};B={};meta={}
def put(group,n,p,label,color='#24547a',opacity=1):
 group[n]=p.val()
 meta[n]=(label,color,opacity)
def sheet(group,n,p,label='Panels'):
 put(group,n,p,label,'#86bed3',.42)
def head(group,n,x,y,z,direction=1,r=3,height=2):
 put(group,n,bore(x,y,r,z if direction==1 else z-height,height),'Fasteners','#475467')
def pin(group,n,x,y,z):
 # nominal shank, head and locking nut envelope
 p=cross(y,z,1.5,x-wide/2,20).union(cross(y,z,3,x-wide/2-2,2)).union(cross(y,z,3.25,x+wide/2,4.1))
 put(group,n,p,'Fasteners','#475467')
mock=step_input('module-mock.step')
# keep the board as supplied, with only the exposed portions of the cans
raw=mock.solids().vals()
assert len(raw)==62
pcb=max(raw,key=lambda a:a.Volume())
front=[]
centers=[]
for obj in raw:
 if obj is pcb: continue
 b=obj.BoundingBox()
 r=b.xlen/2
 x,y=(b.xmin+b.xmax)/2,(b.zmin+b.zmax)/2
 assert abs(b.zlen-2*r)<1e-5 and abs(obj.Volume()-math.pi*r*r*b.ylen)<1e-4
 front.append(cq.Solid.makeCylinder(r,-1.6-b.ymin,(x,b.ymin,y),(0,1,0)))
 if abs(r-4.95)<1e-5: centers.append((x,y))
assert len(centers)==60
cans=cq.Compound.makeCompound(front)
assert cans.isValid() and pcb.isValid()
distances=sorted((math.hypot(x-u-2*cent,y-v),x,y,u,v) for x,y in centers for u,v in centers)
internal=min(math.dist(a,b) for a,b in itertools.combinations(centers,2))
seam=dict(pcb_pitch=2*cent,nominal_gap=gap,min_center_distance=distances[0][0],min_seam_clearance=distances[0][0]-9.9,min_within_board=internal-9.9,close_pairs=sum(t[0]<10.01 for t in distances),front_width=2*cent+64.9)
assert seam['min_seam_clearance']>0 and internal>9.9
print(seam)
pair=cq.Assembly(name='Mated_pair')
sheet(A,'back',cut['back'][0].translate((0,0,-T)))
sheet(B,'base',cut['base'][0].translate((0,0,-T)),'Base')
put(A,'tray',turn(printed['tray'][0],(0,1,0),180).translate((0,36,-T)),'Carrier','#c65a21')
board=step_input('touchscreen.step').solids().first().translate((-133.575,102.05,0))
put(A,'controller',turn(board,(0,1,0),180).translate((0,36,-T-10)),'Controller PCB','#227c66')
put(A,'display',box(86,70,18.09,0,36,-T-29.6),'Screen envelope','#253747',.55)
seated_clip=clip()
assert seated_clip.val().isValid()
for i in [-1,1]:
 k=str(i)
 for name,solid,col in [('PCB',pcb,'#248469'),('Cans',cans,'#afbdcb' if i<0 else '#7c95af')]:
  part=turn(W(obj=solid),X,-90).translate((i*cent,0,depth))
  put(A,name+k,part,name,col)
  pair.add(part.val().translate((0,0,-depth)),name=name+k,color=cq.Color(*[int(col[j:j+2],16)/255 for j in (1,3,5)]))
 # reserve the previous rear envelope for the clearance test only

 put(A,'beam'+k,turn(printed['screw_beam'][0],Z,0 if i==1 else 180),'End rails')
 sheet(A,'side'+k,turn(cut['side'][0],(0,1,0),90).translate((side*i-T/2,0,0)),'Sides')
 put(A,'topFork'+k,turn(printed['clevis'][0],X,180).translate((arm*i,hy,-T)),'Rear hinges','#c65a21')
 put(B,'footFork'+k,printed['clevis'][0].translate((side*i,0,0)),'Base hinges','#c65a21')
 put(B,'track'+k,printed['track'][0].translate((arm*i,0,0)),'Tracks')
 pin(B,'pivot'+k,side*i,0,axis)
 pin(A,'upper'+k,arm*i,hy,-T-axis)
 for x in [-49,0,49]: head(A,f'end{i}_{x}',x,i*screw,-T,-1)
 put(A,'clip'+k,turn(seated_clip,Z,0 if i==1 else 180),'Clips','#e9a13b')
 put(A,'center'+k,button(0,i*screw,26,8),'Fasteners','#374258')
 for j in [-1,1]:
  x,y=j*hx,i*hy0
  put(A,f'direct{i}_{j}',button(x,y,21.6,12),'Module screws','#e69630')
  put(A,f'spacer{i}_{j}',box(7,6,5,x-j*1.0,y+.6,15).edges('|Z').fillet(.7).cut(bore(x,y,1.75)),'Spacers','#77bfe2')
 for j in [-1,1]:
  l=k+'_'+str(j)
  head(A,'rear'+l,arm*i,hy+j*11,0)
  head(A,'carrier'+l,34*i,36+j*25,0)
  head(B,'front'+l,side*i,j*11,-T,-1)
  head(B,'rail'+l,arm*i,feet[0]-6 if j<0 else feet[-1]+6,-T,-1)
  for z in [6,15]:
   put(A,f'wall{l}_{z}',cross(j*screw,z,3,half+T if i>0 else -half-T-2,2),'Fasteners','#475467')
  put(B,'pad'+l,bore(81*i,48+j*90,6,-T-5,5),'Feet','#252938')
def world(p,a):
 return p.translate((0,h+down,T+back)).rotate((0,0,0),X,90-a).translate((0,0,axis))
def links(a):
 L={}
 b,u,f=pose(a)
 for i in [-1,1]:
  p=turn(link,(0,1,0),90).translate((i*arm-T/2,0,0))
  p=turn(p,X,math.degrees(math.atan2(axis-u,f-b))).translate((0,b,u))
  put(L,f'link{i}',p,'Links','#eda23c',.9)
  pin(L,f'lock{i}',arm*i,f,axis)
 return L
print('volume',sum(p.Volume() for n,p in A.items() if n.startswith(('beam','clip','spacer')))/1000)
pair.export(str(root/'cad/flush_pair.step'))
seam['kernel_can_gap']=A['Cans-1'].distance(A['Cans1'])
assert abs(seam['kernel_can_gap']-seam['min_seam_clearance'])<1e-5
assert A['PCB-1'].distance(A['PCB1'])<1e-6
(root/'cad/seam.json').write_text(json.dumps(seam,indent=2))
report={}
def verify(parts,key,skip=False):
 bb={n:p.BoundingBox() for n,p in parts.items()}
 collisions=[]
 checks=0
 for n,k in itertools.combinations(parts,2):
  if skip and ((n in A and k in A) or (n in B and k in B)): continue
  if any(min(getattr(bb[j],ax+'max') for j in [n,k])-max(getattr(bb[j],ax+'min') for j in [n,k])<1e-6 for ax in 'xyz'): continue
  v=parts[n].intersect(parts[k]).Volume()
  checks+=1
  if abs(v)>1e-5: collisions.append((n,k,v))
 print(key,len(parts),checks,collisions,flush=True)
 report[key]=dict(parts=len(parts),boolean_checks=checks,intersections=collisions)
verify(A,'array')
reserve={str(i)+'_reserve':box(26.9,53.27,13.7,i*cent+.1,47.615,depth-13.7).val() for i in [-1,1]}
verify({**reserve,**{n:p for n,p in A.items() if not n.startswith(('PCB','Cans'))}},'rear_space')

verify(B,'stand')
for a in angles:
 allparts={**B,**{n:world(p,a) for n,p in A.items()},**links(a)}
 verify(allparts,str(a),True)
 report[str(a)]['foot_mm']=feet[angles.index(a)]
 if a==20:
  ass=cq.Assembly(name='Array')
  for n,p in allparts.items():
   label,color,alpha=meta[n]
   ass.add(p,name=n,color=cq.Color(*[int(color[j:j+2],16)/255 for j in (1,3,5)],alpha))
  ass.export(str(root/'cad/assembly_20.step'))
(root/'cad/checks.json').write_text(json.dumps(report,indent=2))
assert not any(row['intersections'] for row in report.values())
# cut-only layout, nominal outlines, no kerf offset
doc=ezdxf.new('R2010');doc.units=4
from ezdxf.addons import Importer
for n,positions in dict(base=[(8,8)],back=[(201,8)],side=[(350,8),(415,8)],link=[(480,8),(503,8)]).items():
 part,q=cut[n]
 for x,y in positions:
  d=ezdxf.readfile(root/'cut'/f'{n}_x{q}.dxf')
  imp=Importer(d,doc)
  for entity in d.modelspace():
   entity.translate(x,y,0)
   imp.import_entity(entity)
  imp.finalize()
doc.saveas(root/'cut/ALL_once_530x220.dxf')
assert not ezdxf.readfile(root/'cut/ALL_once_530x220.dxf').audit().errors
# test the two vertical entry directions and a horizontal beam end
coupon=box(54,12,6,27,6)
coupon=socket(coupon,(6,6,6),(0,0,-1))
coupon=insert(coupon,17,6)
coupon=coupon.union(box(10,12,4,49,6,6))
coupon=socket(coupon,(54,6,5),(-1,0,0))
coupon=socket(coupon.union(bore(28,6,3,6,4)),(28,6,10),(0,0,-1),m2=True)
coupon=coupon.cut(bore(38,6,1.7)).cut(box(4,4,10,0,0,-1))
export(coupon,'bore_strip',1,test=True)
test=box(50,15,T,25,7.5)
for j,r in enumerate([1.6,1.65,1.7,1.75,1.8]):
 test=test.cut(bore(5+10*j,7.5,r))
test=test.cut(box(4,4,8,0,0,-1))
export(test,'kerf_strip',1,True,True)
# viewer geometry shares the same transforms as the assembly
data=[];cfg=[]
def append(parts,frame,beta=None):
 for n,p in parts.items():
  g,col,alpha=meta[n]
  v,f=p.copy().tessellate(.08,.25)
  def enc(a,d):
   values=np.asarray(a)
   if d=='<i2': values=np.rint(values*100)
   assert values.min()>=np.iinfo(d).min and values.max()<=np.iinfo(d).max
   return base64.b64encode(values.astype(d).tobytes()).decode()
  data.append(dict(group=g,color=col,alpha=alpha,frame=frame,beta=beta,v=enc([q.toTuple() for q in v],'<i2'),f=enc(f,'<u2')))
append(A,'array');append(B,'world')
for a in angles:
 append(links(a),'world',a)
 t=math.radians(a)
 c,s=math.cos(t),math.sin(t)
 cfg.append(dict(beta=a,c=c,s=s,tB=(h+down)*s-(T+back)*c,tU=axis+(h+down)*c+(T+back)*s))
import collections
log={}
for n,q,expected,num in [('screw_beam',2,10,0),('tray',1,4,3),('track',2,2,0),('clevis',4,2,0),('bore_strip',1,3,1)]:
 p=cq.importers.importStep(str(root/('test' if n=='bore_strip' else 'mount' if n=='screw_beam' else 'stand')/f'{n}_x{q}.step'))
 dims=collections.Counter()
 for f in p.faces().vals():
  if f.geomType()!='CYLINDER':continue
  cyl=f._geomAdaptor().Cylinder()
  d=round(cyl.Radius()*2,4)
  bb=f.BoundingBox()
  axis=cyl.Axis().Direction()
  length=bb.zlen if abs(axis.Z())>.99 else bb.xlen if abs(axis.X())>.99 else bb.ylen
  dims[d,round(length,4)]+=1

 assert dims[5.3,.5]==dims[4.2,2.15]==dims[5.6,1.0]==expected
 assert dims[2.35,.6]==dims[1.75,9.1]==num
 log[n]=dict(quantity=q,m3_per_piece=expected,m2_per_piece=num)
(root/'cad/socket_checks.json').write_text(json.dumps(log,indent=2))

# keep full precision for manufacturing, and compress only the browser geometry
payload=gzip.compress(json.dumps([data,cfg],separators=(',',':')).encode(),mtime=0)
viewer='window.arrayData="'+base64.b64encode(payload).decode()+'";\n'
with zipfile.ZipFile(root/'fabrication.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
 for folder in ['mount','stand','cut','test']:
  for path in sorted((root/folder).iterdir()):
   if path.suffix in ('.dxf','.stl'): archive.write(path,path.relative_to(root))
(src/'viewer/model.js').write_text(viewer)
(root/'fabrication.zip').replace(src/'fabrication.zip')
print('CAD and checks in build/, refreshed fabrication.zip and viewer/model.js')

D=root
pts=set(centers)
s=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 820" width="1080" height="820">
<rect width="1080" height="820" fill="#f4f7fa"/>
<g font-family="Helvetica,Arial,sans-serif" fill="#153349">
<text x="60" y="55" font-size="30" font-weight="bold">Flush pair  /  front elevation</text>
<text x="60" y="89" font-size="19">120 transducers   ·   60 mm board pitch   ·   0.099 mm minimum nominal clearance</text>
<path d="M120 121H960V770H120Z" fill="#d9e4eb"/>''']
for i,color in [(-1,'#126d69'),(1,'#305a97')]:
 for x,z in pts:
  s.append(f'<circle cx="{540+(x+30*i)*7}" cy="{286-z*7}" r="34.65" fill="{color}"/>')
s.append('''<path d="M540 110V781" stroke="#ec9329" stroke-width="2.3" stroke-dasharray="6 4"/>
<text x="540" y="803" font-size="16" text-anchor="middle">PCB seam</text>
<text x="120" y="803" font-size="16" fill="#126d69">Left module</text><text x="960" y="803" font-size="16" text-anchor="end" fill="#305a97">Right module</text></g></svg>''')
(D/'cad/seam.svg').write_text(''.join(s))

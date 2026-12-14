async function start(){
const stage=document.getElementById('stage');
const bytes=Uint8Array.from(atob(window.arrayData),c=>c.charCodeAt(0));
const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
const [DATA,CFG]=await new Response(stream).json();
const r=new THREE.WebGLRenderer({antialias:true});
r.setPixelRatio(Math.min(2,devicePixelRatio));stage.appendChild(r.domElement);
const sc=new THREE.Scene();sc.background=new THREE.Color(0xf4f4f2);
const cam=new THREE.PerspectiveCamera(35,innerWidth/innerHeight,1,4000);const ctl=new OrbitControls(cam,r.domElement);
sc.add(new THREE.HemisphereLight(0xffffff,0x888899,1.1));const dl=new THREE.DirectionalLight(0xffffff,1.4);dl.position.set(300,400,-300);sc.add(dl);const dl2=new THREE.DirectionalLight(0xffffff,0.8);dl2.position.set(-250,150,350);sc.add(dl2);
const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u.buffer};
// convert the stand axes to the viewer coordinate system
const Mconv=new THREE.Matrix4().set(1,0,0,0, 0,0,1,0, 0,-1,0,0, 0,0,0,1);
const worldG=new THREE.Group();worldG.matrixAutoUpdate=false;worldG.matrix.copy(Mconv);sc.add(worldG);
const arrG=new THREE.Group();arrG.matrixAutoUpdate=false;sc.add(arrG);
const EX={Panels:[0,0,-32],PCB:[0,0,43],Cans:[0,0,60],"Rear hinges":[0,0,-52],Carrier:[0,0,-76],"Controller PCB":[0,0,-102],"Screen envelope":[0,0,-125],Clips:[0,0,82],"Module screws":[0,0,106],Spacers:[0,0,24]};
let pending=false;
function draw(){
 if(pending)return;
 pending=true;
 requestAnimationFrame(()=>{pending=false;r.render(sc,cam)});
}
ctl.addEventListener('change',draw);
const groups={};let beta=CFG[0].beta;
for(const m of DATA){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(Float32Array.from(new Int16Array(b64(m.v)),v=>v/100),3));g.setIndex(new THREE.BufferAttribute(new Uint16Array(b64(m.f)),1));g.computeVertexNormals();
 const mat=new THREE.MeshStandardMaterial({color:m.color,transparent:m.alpha<1,opacity:m.alpha,side:THREE.DoubleSide,roughness:.6,metalness:.05,depthWrite:m.alpha>=0.5});
 const mesh=new THREE.Mesh(g,mat);mesh.userData={sign:new THREE.Box3().setFromObject(mesh).getCenter(new THREE.Vector3()).x>0?1:-1,g:m.group,beta:m.beta,on:true};(m.frame==='array'?arrG:worldG).add(mesh);(groups[m.group]??=[]).push(mesh);
 if(m.alpha>=0.5)mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(g,35),new THREE.LineBasicMaterial({color:0x222222,transparent:true,opacity:.35})));}
function vis(){arrG.matrixWorldNeedsUpdate=true;draw();for(const k in groups)groups[k].forEach(m=>m.visible=(m.userData.g!=='Fasteners'||+document.getElementById('ex').value===0)&&m.userData.on&&(m.userData.beta==null||m.userData.beta===beta));}
function setBeta(b){beta=b;const c=CFG.find(x=>x.beta===b);arrG.matrix.copy(Mconv).multiply(new THREE.Matrix4().set(1,0,0,0, 0,c.s,-c.c,c.tB, 0,c.c,c.s,c.tU, 0,0,0,1));vis();
 document.querySelectorAll('#lean button').forEach(x=>x.setAttribute('aria-pressed',String(+x.dataset.b===b)));}
const L=document.getElementById('lean');for(const c of CFG){const b=document.createElement('button');b.textContent=c.beta+'°';b.dataset.b=c.beta;b.onclick=()=>setBeta(c.beta);L.append(b);}
const ui=document.getElementById('grp');
for(const k of Object.keys(groups)){const l=document.createElement('label');const c=document.createElement('input');c.type='checkbox';c.checked=true;c.onchange=()=>{groups[k].forEach(m=>m.userData.on=c.checked);vis();};l.append(c,' '+k);ui.append(l);}
const ex=document.getElementById('ex');ex.oninput=()=>{const t=ex.value/100;for(const k in groups){if(k==='Sides'){groups[k].forEach(m=>m.position.x=m.userData.sign*55*t);continue;}const o=EX[k];if(!o)continue;groups[k].forEach(m=>m.position.set(o[0]*t,o[1]*t,o[2]*t));}vis();};

const views={home:[.52,.31,1],front:[0,0,1],back:[0,0,-1],side:[1,0,0],top:[0,1,-.001]};
function frame(dir){
 const distance=Math.max(440,365/cam.aspect);
 ctl.target.set(0,100,-48);
 cam.position.copy(dir.normalize().multiplyScalar(distance).add(ctl.target));
 ctl.update();draw();
}
function resize(){
 const w=stage.clientWidth,h=stage.clientHeight;
 if(!w||!h)return;
 r.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();
 frame(cam.position.clone().sub(ctl.target));
}
for(const button of document.querySelectorAll('[data-view]')){
 button.onclick=()=>{
  if(button.dataset.view==='home'){
   ex.value=0;ex.oninput();
   for(const c of ui.querySelectorAll('input')){c.checked=true;c.onchange();}
   setBeta(20);
  }
  frame(new THREE.Vector3(...views[button.dataset.view]));
 };
}
setBeta(CFG[1].beta);resize();frame(new THREE.Vector3(...views.home));
new ResizeObserver(resize).observe(stage);
document.getElementById('status').hidden=true;
}
start().catch(err=>{
 document.getElementById('status').textContent='Viewer unavailable. Check WebGL and keep the viewer folder beside index.html.';
 console.error(err);
});

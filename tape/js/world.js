// The map: loading it, what is solid, where monsters can walk, and the lights that move.
import {T,V,cl,lerp,scene,load,forget,lit,lite,U,glowDot,seeded,camera,dot} from './core.js';
import {MeshBVH} from 'bvh';
export const MAPS={
  hub:{file:'./hub.glb',name:'The garage',fog:.012,sky:0x050607,amb:0x232830,light:1.5,top:4.9},
  forest:{file:'./forest.glb',name:'Blackpine Reserve',fog:.024,sky:0x141d23,amb:0x1c2830,light:2.1,top:34,outside:true},
  facility:{file:'./facility.glb',name:'Station 9',fog:.03,sky:0x040606,amb:0x101717,light:2.4,top:11.5},
  fort:{file:'./fort.glb',name:'Glasgow Fort',fog:.017,sky:0x10171e,amb:0x161e26,light:2.5,top:26,outside:true,reach:60,hard:true}};
export const world={name:'',map:null,spots:{},all:[],bvh:null,kinds:null,nav:null,root:new T.Group(),trees:null};scene.add(world.root);
let ranges=[];

/* ---------- lights that move. There is always the same number of them, so nothing has to be rebuilt while you play ---------- */
export const torch=new T.SpotLight(0xffe9c8,0,30,.5,.6,1.4),camLight=new T.SpotLight(0xdfeaff,0,20,.42,.7,1.4),mateTorch=new T.SpotLight(0xffe9c8,0,26,.5,.6,1.4),flares=[0,1].map(()=>new T.PointLight(0xff5a30,0,24,1.3));
for(const l of[torch,camLight,mateTorch])scene.add(l,l.target);scene.add(...flares);
/* real torches are not even: a hot middle, rings from the reflector and some dirt on the glass */
if(!lite){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),r=g.createRadialGradient(126,130,0,128,128,128);for(const[k,v]of[[0,255],[.2,250],[.34,190],[.42,165],[.47,188],[.53,150],[.7,120],[.78,132],[.84,96],[1,30]])r.addColorStop(k,`rgb(${v},${v*.985|0},${v*.95|0})`);g.fillStyle=r;g.fillRect(0,0,256,256);for(let i=0;i<26;i++){const a=i*2.4,q=20+i*4.1,x=128+Math.cos(a)*q,y=128+Math.sin(a)*q,s=5+i*7%17,d=g.createRadialGradient(x,y,0,x,y,s);d.addColorStop(0,'rgba(40,36,30,.17)');d.addColorStop(1,'rgba(40,36,30,0)');g.fillStyle=d;g.fillRect(0,0,256,256)}const t=new T.CanvasTexture(c);torch.map=t}
if(!lite){torch.castShadow=true;torch.shadow.mapSize.set(1024,1024);torch.shadow.camera.near=.3;torch.shadow.bias=-.002;torch.shadow.normalBias=.03}

export async function enter(name){
  const M=MAPS[name],g=await load(M.file),W=world;W.root.clear();W.name=name;W.map=M;
  scene.fog.color.setHex(M.sky);scene.fog.density=M.fog;scene.background.setHex(M.sky);U.amb.value.setHex(M.amb);U.light.value=M.light;W.lightBase=M.light;
  const ex=g.scene.userData,J=k=>typeof ex[k]==='string'?JSON.parse(ex[k]):ex[k];W.all=J('spots')||[];W.spots={};for(const s of W.all)W.spots[s.n]=s;
  W.nav=J('nav')?makeNav(J('nav')):null;W.root.add(g.scene);
  const P=[],kind=[];let n=0;const solid=(geo,mx,k)=>{const p=geo.attributes.position,I=geo.index,q=V(),c=I?I.count:p.count,a=new Float32Array(c*3);for(let i=0;i<c;i++){q.fromBufferAttribute(p,I?I.getX(i):i).applyMatrix4(mx).toArray(a,i*3)}P.push(a);n+=c;kind.push([n/3,k])};
  g.scene.updateMatrixWorld(true);const kinds=new Map(),meet=name==='forest'?edges(g.scene):null;
  g.scene.traverse(o=>{if(!o.isMesh)return;const m=o.material,nm=m.name;o.matrixAutoUpdate=false;
    if(!m.userData.ready){m.userData.ready=true;m.side=/leaves|canvas|cloth/.test(nm)?T.DoubleSide:T.FrontSide;m.shadowSide=T.DoubleSide;if(m.map)m.map.anisotropy=lite?2:8;if(lite)m.normalMap=null;if(nm.startsWith('glow')){m.emissive.copy(m.color).multiplyScalar(2.2);m.emissiveIntensity=1}else if(o.geometry.attributes._light)lit(m,{baked:true,meet:o.geometry.attributes.edge&&meet?.[/^hard_ground/.test(o.name)?0:1],wet:name==='facility'&&/concrete|tile|asphalt|stone/.test(nm)||(name==='fort'&&/asphalt|paving|tile/.test(nm)?.2:false)});else lit(m,{sway:M.outside?/leaves/.test(nm)?2:/pine|bark/.test(nm)?1:0:0})}
    if(!lite){o.castShadow=!nm.startsWith('glow');o.receiveShadow=true}
    if(o.name.startsWith('hard_'))solid(o.geometry,o.matrixWorld,nm)});
  W.trees=null;if(J('trees'))plant(g,J('trees'),solid);
  const all=new Float32Array(n*3);let at=0;for(const a of P){all.set(a,at);at+=a.length}
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(all,3));W.bvh=new MeshBVH(geo,{indirect:true,maxLeafTris:6});ranges=kind;return W}
/* the ground and the rock are two skins that share an edge. Find the points they share */
function edges(root){const L=[[],[]],seen=[new Set(),new Set()],p=V(),key=()=>Math.round(p.x*50)+','+Math.round(p.y*50)+','+Math.round(p.z*50);root.traverse(o=>{const i=/^hard_ground_/.test(o.name)?0:/^hard_rock_/.test(o.name)?1:-1;if(o.isMesh&&i>=0)L[i].push(o)});if(!L[0].length||!L[1].length)return null;
  for(const i of[0,1])for(const o of L[i]){const a=o.geometry.attributes.position;for(let k=0;k<a.count;k++){p.fromBufferAttribute(a,k).applyMatrix4(o.matrixWorld);seen[i].add(key())}}
  for(const i of[0,1])for(const o of L[i]){const a=o.geometry.attributes.position,e=new Float32Array(a.count);for(let k=0;k<a.count;k++){p.fromBufferAttribute(a,k).applyMatrix4(o.matrixWorld);e[k]=seen[1-i].has(key())?.5:0}o.geometry.setAttribute('edge',new T.BufferAttribute(e,1))}
  // the usual shade of each, so the borrowed patch is the right colour
  const tint=l=>{const s=[0,0,0];let n=0;for(const o of l){const c=o.geometry.attributes.color,e=o.geometry.attributes.edge;if(c)for(let k=0;k<c.count;k++)if(e.array[k]){s[0]+=c.getX(k);s[1]+=c.getY(k);s[2]+=c.getZ(k);n++}}return n?V(s[0]/n,s[1]/n,s[2]/n):V(1,1,1)};
  return[{map:L[1][0].material.map,side:1,tint:tint(L[1])},{map:L[0][0].material.map,side:-1,tint:tint(L[0])}]}
export const kindOf=f=>{for(const[e,k]of ranges)if(f<e)return k;return'rock'};

/* ---------- trees: a few shapes drawn many times. Close ones are detailed, far ones are simple ---------- */
function plant(g,list,solid){const lod={},m4=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler(),s=V(),p=V();const parts={};
  for(const o of[...g.scene.children])if(/^T_/.test(o.name)){(parts[o.name.split('.')[0].split('-')[0]]??=[]).push(o)}
  // boulders borrowed from the old forest kit keep moss masks where their colour should be
  {let rock=null;g.scene.traverse(o=>{if(o.isMesh&&/^hard_rock/.test(o.name))rock??=o.material});g.scene.traverse(o=>{if(!o.isMesh||!/w_rock|w_s_mossrock/.test(o.name)||o.userData.fixed)return;o.userData.fixed=true;const c=o.geometry.attributes.color,moss=/moss/.test(o.name);if(c)for(let i=0;i<c.count;i++){const r=c.getX(i),q=c.getY(i),b=c.getZ(i);if(moss||Math.abs(q-r)>.02||Math.abs(q-b)>.02||q<.05)c.setXYZ(i,.8,.8,.8)}if(!moss&&rock?.map&&!o.material.map)o.material.map=rock.map})}
  g.scene.traverse(o=>{if(o.isMesh&&o.name.startsWith('T_')){const k=o.name.split('-')[0];(lod[k]??=new Set).add(o);o.visible=false}});
  const T_={list:list.map(([k,x,y,z,a,sc])=>({k,x,y,z,a,s:sc,m:new T.Matrix4().compose(V(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(0,a,0)),V(sc,sc,sc))})),sets:[],t:0};
  for(const t of T_.list)for(const o of lod['T_'+t.k]||[])if(/pine|bark|rock/.test(o.name))solid(o.geometry,t.m,o.material.name);
  const kinds=[...new Set(T_.list.map(t=>t.k))];for(const k of kinds)for(const far of[0,1]){const n=T_.list.filter(t=>t.k===k).length;for(const o of lod[(far?'T_far_':'T_')+k]||[]){const i=new T.InstancedMesh(o.geometry,o.material,n);i.frustumCulled=false;i.count=0;if(!lite&&!far)i.castShadow=true;world.root.add(i);T_.sets.push({k,far,i})}}
  world.trees=T_;treeLod(0,true)}
export function treeLod(dt,now){const W=world.trees;if(!W||(W.t-=dt)>0&&!now)return;W.t=.5;camera.getWorldPosition(_a);const R=lite?20:34,far=lite?75:130;for(const s of W.sets){let n=0;const has=W.sets.some(q=>q.k===s.k&&q.far);for(const t of W.list){if(t.k!==s.k)continue;const d=Math.hypot(t.x-_a.x,t.z-_a.z),near=d<R||!has;if(d<far&&near===!s.far)s.i.setMatrixAt(n++,t.m)}s.i.count=n;s.i.instanceMatrix.needsUpdate=true}}

/* ---------- touching the world ---------- */
const hitT={point:V(),distance:0,faceIndex:-1},_a=V(),_b=V(),_d=V(),_ray=new T.Ray();
export const C={n:V(),d:0,f:-1},S={p:V(),n:V(),f:-1};
// nearest surface within r of p. C.n points away from it
export function near(p,r){const h=world.bvh.closestPointToPoint(p,hitT,0,r);if(!h||h.distance>=r)return false;C.d=h.distance;C.f=h.faceIndex;C.n.copy(p).sub(h.point);if(C.d>1e-6)C.n.divideScalar(C.d);else C.n.set(0,1,0);return true}
export function pushOut(p,r,out){out.set(0,0,0);for(let i=0;i<4&&near(_d.copy(p).add(out),r);i++)out.addScaledVector(C.n,r-C.d+.0005);return out}
// slide a ball of radius r along mv. True if something stops it, and S.p is where
export function cast(from,mv,r){const L=mv.length();if(near(from,r)&&(C.d<r-.002||mv.dot(C.n)<0)){S.n.copy(C.n);S.f=C.f;S.p.copy(from).addScaledVector(C.n,Math.max(0,r-C.d));return true}if(L<1e-7)return false;
  const n=Math.min(64,Math.ceil(L/(r*.6)));let lo=0,hi=-1;for(let i=1;i<=n;i++){if(near(_a.copy(from).addScaledVector(mv,i/n),r)){hi=i/n;break}lo=i/n}if(hi<0)return false;
  for(let i=0;i<7;i++){const m=(lo+hi)/2;if(near(_a.copy(from).addScaledVector(mv,m),r))hi=m;else lo=m}near(_a.copy(from).addScaledVector(mv,hi),r+.01);S.n.copy(C.n);S.f=C.f;S.p.copy(from).addScaledVector(mv,lo);return true}
export function ray(from,dir,max=200){_ray.origin.copy(from);_ray.direction.copy(dir);const h=world.bvh.raycastFirst(_ray,T.DoubleSide);return h&&h.distance<max?h:null}
export function blocked(a,b){_b.copy(b).sub(a);const L=_b.length();if(L<1e-4)return false;return!!ray(a,_b.divideScalar(L),L)}
export const floorAt=(x,y,z,max=60)=>{const h=ray(_a.set(x,y,z).clone(),V(0,-1,0),max);return h?h.point.y:null};

/* ---------- where monsters can walk: one letter for every square metre, worked out in Blender ---------- */
function makeNav(n){const N={...n,ok:(i,j)=>i>=0&&j>=0&&i<n.nx&&j<n.nz&&n.c[j*n.nx+i]==='1'};
  N.cell=(x,z)=>[Math.floor(x-n.x),Math.floor(z-n.z)];N.y=(x,z)=>{const[i,j]=N.cell(x,z);return N.ok(i,j)?n.h[j*n.nx+i]/20:null};
  N.at=(i,j)=>V(n.x+i+.5,n.h[j*n.nx+i]/20,n.z+j+.5);
  N.near=(x,z,r=6)=>{const[i,j]=N.cell(x,z);for(let k=0;k<=r;k++)for(let a=-k;a<=k;a++)for(let b=-k;b<=k;b++)if(Math.max(Math.abs(a),Math.abs(b))===k&&N.ok(i+a,j+b))return[i+a,j+b];return null};
  N.cells=[];for(let j=0;j<n.nz;j++)for(let i=0;i<n.nx;i++)if(N.ok(i,j))N.cells.push([i,j]);
  const g=new Float32Array(n.nx*n.nz),from=new Int32Array(n.nx*n.nz);
  // shortest way from a to b as a list of points, or null
  N.path=(a,b,cap=9000)=>{const s=N.near(a.x,a.z),e=N.near(b.x,b.z);if(!s||!e)return null;const nx=n.nx,S_=s[1]*nx+s[0],E=e[1]*nx+e[0];g.fill(1e9);g[S_]=0;from[S_]=-1;const heap=[[0,S_]],push=q=>{let i=heap.push(q)-1;while(i){const p=i-1>>1;if(heap[p][0]<=q[0])break;heap[i]=heap[p];i=p}heap[i]=q},pop=()=>{const t=heap[0],q=heap.pop();if(heap.length){let i=0;for(;;){let c=2*i+1;if(c>=heap.length)break;if(c+1<heap.length&&heap[c+1][0]<heap[c][0])c++;if(heap[c][0]>=q[0])break;heap[i]=heap[c];i=c}heap[i]=q}return t};
    let best=S_,bh=1e9,k=0;while(heap.length&&k++<cap){const[,c]=pop();if(c===E){best=c;break}const i=c%nx,j=(c-i)/nx,hh=Math.hypot(i-e[0],j-e[1]);if(hh<bh){bh=hh;best=c}for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){if(!a&&!b||!N.ok(i+a,j+b)||a&&b&&(!N.ok(i+a,j)||!N.ok(i,j+b)))continue;const q=c+a+b*nx,dy=Math.abs(n.h[q]-n.h[c]);if(dy>22)continue;const w=g[c]+(a&&b?1.414:1)+dy*.03;if(w<g[q]){g[q]=w;from[q]=c;push([w+Math.hypot(i+a-e[0],j+b-e[1]),q])}}}
    const L=[];for(let c=best;c>=0;c=from[c])L.push(N.at(c%nx,Math.floor(c/nx)));return L.reverse()};return N}

/* ---------- mist that drifts past, and the sky ---------- */
const mist=new T.Points(new T.BufferGeometry(),new T.PointsMaterial({map:dot,size:5,transparent:true,opacity:.05,depthWrite:false,color:0x8fa6b0,fog:true}));{const n=90,a=new Float32Array(n*3);for(let i=0;i<n*3;i++)a[i]=Math.random()*40-20;mist.geometry.setAttribute('position',new T.BufferAttribute(a,3));mist.frustumCulled=false;scene.add(mist)}
const dust=new T.Points(new T.BufferGeometry(),new T.PointsMaterial({map:dot,size:.025,transparent:true,opacity:.35,depthWrite:false,color:0xbfc8c4}));{const n=260,a=new Float32Array(n*3);for(let i=0;i<n*3;i++)a[i]=Math.random()*12-6;dust.geometry.setAttribute('position',new T.BufferAttribute(a,3));dust.frustumCulled=false;scene.add(dust)}
function drift(o,size,vx,vy,dt,h){const p=o.geometry.attributes.position,a=p.array;camera.getWorldPosition(_a);const w=(v,c,s)=>c+((v-c+s/2)%s+s)%s-s/2;for(let i=0;i<a.length;i+=3){a[i]=w(a[i]+vx*dt,_a.x,size);a[i+1]=w(a[i+1]+vy*dt,_a.y,h);a[i+2]=w(a[i+2]+vx*.6*dt,_a.z,size)}p.needsUpdate=true}
// dust only shows where your torch shines on it
dust.material.onBeforeCompile=s=>{Object.assign(s.uniforms,{bP:U.beamP,bD:U.beamD,bK:U.beamK});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec3 bP,bD;uniform float bK;varying float vB;').replace('#include <begin_vertex>','#include <begin_vertex>\nvec3 bq=(modelMatrix*vec4(position,1.)).xyz-bP;float bl=length(bq);vB=.12+bK*2.2*smoothstep(.86,.97,dot(bq/max(bl,.01),bD))/(1.+bl*bl*.12);vB*=smoothstep(.3,1.1,bl);');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vB;').replace('#include <opaque_fragment>','diffuseColor.a*=min(vB,2.4);\n#include <opaque_fragment>')};
/* wind comes and goes. The trees, the mist and the sound of it all follow this */
export const gust={k:.3,to:.3,t:0};
export const flicker={k:1,t:0};
export function tick(dt){U.time.value+=dt;if((gust.t-=dt)<0){gust.t=2+Math.random()*7;gust.to=Math.random()**1.6}gust.k+=(gust.to-gust.k)*Math.min(1,dt*.7);U.gust.value=gust.k;mist.visible=!!world.map?.outside;if(mist.visible)drift(mist,40,.2+gust.k*1.1,0,dt,7);drift(dust,12,.05,-.03,dt,6);treeLod(dt);
  flicker.t-=dt;flicker.k=lerp(flicker.k,flicker.t>0?(Math.random()<.5?.15:.9):1,.4);if(world.map)U.light.value=world.lightBase*flicker.k}

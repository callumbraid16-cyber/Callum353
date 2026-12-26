// Small things that make a place feel used: lamps that glow in wet air, and litter that rolls and rattles when somebody walks into it.
import {T,V,cl,rnd,scene,lite,seeded,lit,U,dot,renderer} from './core.js';
import {world,cast,S as HIT,floorAt} from './world.js';import {play} from './audio.js';import {P} from './player.js';
const sn=V(),size2=new T.Vector2(),_a=V(),_m=new T.Matrix4(),_q=new T.Quaternion(),ONE=V(1,1,1),HIDE=new T.Matrix4().makeScale(0,0,0);

/* ---------- halos: light catches the wet air round every lamp ---------- */
const haze=new T.Points(new T.BufferGeometry(),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{map:{value:dot},k:{value:.1},h:{value:700},on:U.light},vertexShader:'attribute vec4 c;varying vec3 v;uniform float h,on,k;void main(){vec4 q=modelViewMatrix*vec4(position,1.);q.xyz*=1.-min(.4,.5/max(.6,length(q.xyz)));float d=-q.z;v=c.rgb*k*min(1.4,on*.5)*smoothstep(.6,3.,d)*exp(-d*.022);gl_Position=projectionMatrix*q;gl_PointSize=min(900.,c.a*h/max(d,.5));}',fragmentShader:'uniform sampler2D map;varying vec3 v;void main(){gl_FragColor=vec4(v*texture2D(map,gl_PointCoord).a,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));haze.frustumCulled=false;haze.renderOrder=4;scene.add(haze);
function halos(){const cells=new Map(),p=V();world.root.traverse(o=>{if(!o.isMesh||!o.material.name?.startsWith('glow'))return;const a=o.geometry.attributes.position;for(let i=0;i<a.count;i+=2){p.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);const k=o.material.name+Math.round(p.x/3)+','+Math.round(p.y/3)+','+Math.round(p.z/3),c=cells.get(k);if(c){c.p.add(p);c.n++}else cells.set(k,{p:p.clone(),n:1,c:o.material.color})}});
  const L=[...cells.values()],pos=new Float32Array(L.length*3),col=new Float32Array(L.length*4),thin=Math.min(1,46/Math.max(1,L.length))**.6;L.forEach((e,i)=>{e.p.divideScalar(e.n).toArray(pos,i*3);const m=Math.max(e.c.r,e.c.g,e.c.b,.01);col.set([e.c.r/m*thin,e.c.g/m*thin,e.c.b/m*thin,world.map.outside?3.4:2.2],i*4)});
  haze.geometry.dispose();haze.geometry=new T.BufferGeometry();haze.geometry.setAttribute('position',new T.BufferAttribute(pos,3));haze.geometry.setAttribute('c',new T.BufferAttribute(col,4));haze.visible=L.length>0;haze.material.uniforms.k.value=world.map.outside?.1:.032}

/* ---------- cans and bottles. Everyone's own computer rolls them, and they start in the same places ---------- */
const lathe=(pts,n=12)=>{const g=new T.LatheGeometry(pts.map(([x,y])=>new T.Vector2(x,y)),n);g.rotateZ(Math.PI/2);return g};
const KIND=[{r:.035,g:lathe([[0,-.062],[.027,-.062],[.034,-.054],[.034,.05],[.027,.061],[.024,.057],[0,.056]]),m:{metalness:.75,roughness:.34},s:'can',c:[0xb8322a,0x2f5fa8,0xd8d8d2,0x3f8a4a,0xd9902c]},{r:.038,g:lathe([[0,-.12],[.033,-.12],[.038,-.11],[.038,.03],[.03,.06],[.013,.1],[.013,.125],[0,.125]]),m:{metalness:0,roughness:.12},s:'glass',c:[0x2f5a33,0x5a3a1c,0x9fb4b4]}];
for(const k of KIND){k.mesh=new T.InstancedMesh(k.g,lit(new T.MeshStandardMaterial(k.m)),24);k.mesh.frustumCulled=false;k.mesh.castShadow=!lite;k.mesh.count=0;scene.add(k.mesh)}
let L=[];const was=new Map();
export function begin(name,seed=0){halos();L=[];was.clear();for(const k of KIND)k.mesh.count=0;const N=world.nav;if(!N?.cells.length)return;const r=seeded((seed|0)+4242),n=lite?16:36,cnt=[0,0];
  for(let i=0;i<n;i++){const[a,b]=N.cells[Math.floor(r()*N.cells.length)],p=N.at(a,b),k=r()<.62?0:1,K=KIND[k],y=floorAt(p.x,p.y+.6,p.z,1.4),yaw=r()*6.28,c=K.c[Math.floor(r()*K.c.length)];if(y===null)continue;p.y=y+K.r;const o={k,i:cnt[k]++,p,v:V(),q:new T.Quaternion().setFromAxisAngle(V(0,1,0),yaw),on:false,snd:0};L.push(o);K.mesh.setColorAt(o.i,new T.Color(c));put(o)}
  KIND.forEach((K,k)=>{K.mesh.count=cnt[k];K.mesh.instanceMatrix.needsUpdate=true;if(K.mesh.instanceColor)K.mesh.instanceColor.needsUpdate=true})}
const put=o=>{const m=KIND[o.k].mesh;m.setMatrixAt(o.i,_m.compose(o.p,o.q,ONE));m.instanceMatrix.needsUpdate=true};
const rattle=(o,v)=>{if(o.snd>0)return;o.snd=.09;play(KIND[o.k].s,{p:o.p,g:cl(v*.16,.05,.7),r:rnd(.85,1.2),ref:3})};
function kick(o,dx,dz,sp){const l=Math.hypot(dx,dz)||1;o.v.set(dx/l*sp*1.15+rnd(-.4,.4),.5+sp*.22,dz/l*sp*1.15+rnd(-.4,.4));o.on=true;rattle(o,sp+1)}
/* who: [key, where their feet are, me] */
function foot(key,p,dt,mine){let w=was.get(key);if(!w){was.set(key,w={p:p.clone()});return}const vx=(p.x-w.p.x)/dt,vz=(p.z-w.p.z)/dt,s=Math.hypot(vx,vz);w.p.copy(p);if(s<.8||s>14)return;for(const o of L){const dx=o.p.x-p.x,dz=o.p.z-p.z;if(dx*dx+dz*dz>.1||Math.abs(o.p.y-p.y)>.4||o.v.lengthSq()>2)continue;kick(o,vx+dx*4,vz+dz*4,Math.min(6,s));if(mine)P.noise(cl(.18+s*.06,0,.5))}}
export function tick(dt,mates,foes){haze.material.uniforms.h.value=renderer.getDrawingBufferSize(size2).y*.68;if(!L.length||dt<=0)return;const f=V();
  if(!P.ghost){const y=floorAt(P.head.x,P.head.y,P.head.z,1.7);if(y!==null)foot('me',f.set(P.head.x,y+.04,P.head.z),dt,true)}
  for(const h of P.hands){const s=h.v?.length()||0;if(s>1.2)for(const o of L)if(o.p.distanceToSquared(h.p)<.018&&o.v.lengthSq()<2)kick(o,h.v.x,h.v.z,Math.min(6,s))}
  for(const[u,m]of mates)if(!m.ghost)foot(u,f.copy(m.p).setY((floorAt(m.p.x,m.p.y,m.p.z,2)??m.p.y)+.04),dt);for(const m of foes)if(m.on&&!m.hidden&&!['wait','fed','hang'].includes(m.st))foot(m,f.copy(m.p).setY((floorAt(m.p.x,m.p.y+.5,m.p.z,3)??m.p.y)+.04),dt);
  for(const o of L){o.snd-=dt;if(!o.on)continue;const R=KIND[o.k].r;let left=Math.min(dt,.05);o.v.y-=9.8*left;_a.copy(o.v).multiplyScalar(left);
    if(cast(o.p,_a,R)){o.p.copy(HIT.p);const n=sn.copy(HIT.n),d=o.v.dot(n);/* the rest of the step slides along what it hit */_a.addScaledVector(n,-_a.dot(n)+.0004);if(cast(o.p,_a,R*.98))o.p.copy(HIT.p);else o.p.add(_a);if(d<0){o.v.addScaledVector(n,-d*(d<-1?1.42:1));if(d<-.7)rattle(o,-d)}if(n.y>.5){const k=Math.exp(-left*(o.k?1:1.4));o.v.x*=k;o.v.z*=k}}else o.p.add(_a);
    const s=Math.hypot(o.v.x,o.v.z);if(s>.02){_q.setFromAxisAngle(_a.set(o.v.z/s,0,-o.v.x/s),s*left/R);o.q.premultiply(_q);/* it turns to roll on its side */_a.set(1,0,0).applyQuaternion(o.q);const want=V(o.v.z/s,0,-o.v.x/s);if(_a.dot(want)<0)want.negate();_q.setFromUnitVectors(_a,want);o.q.premultiply(_q.slerp(new T.Quaternion(),1-Math.min(1,left*6)))}
    if(s<.06&&Math.abs(o.v.y)<.25&&floorAt(o.p.x,o.p.y,o.p.z,R+.03)!==null){o.on=false;o.v.set(0,0,0)}if(o.p.y<-20){o.on=false;KIND[o.k].mesh.setMatrixAt(o.i,HIDE);KIND[o.k].mesh.instanceMatrix.needsUpdate=true;continue}put(o)}}
export const calm=()=>{haze.layers.disableAll()};
export const litter=()=>L;

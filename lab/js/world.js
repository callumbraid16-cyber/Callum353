// The facility: loading it, what is solid, how bright it is, and where monsters can walk.
import {T,V,cl,scene,load,lite,U,glowDot,camera} from './core.js';
import {MeshBVH} from 'bvh';
export const world={bvh:null,nav:null,spots:{},glows:[],rooms:[],shop:{},solids:[],start:null,homes:[],sand:null,out:false};
// The sandbox is a second map, 1 km to the east, so far away that the two never see each other. Each map keeps its own shapes and light
export const SX=1000,far=p=>p.x>SX/2;const PN=512,lab={},sand={};const of=p=>far(p)?sand:lab;
const picture=img=>{const c=document.createElement('canvas');c.width=c.height=PN;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(img,0,0,PN,PN);return x.getImageData(0,0,PN,PN).data};
const lightmap=async f=>{const t=await new T.TextureLoader().loadAsync(f);t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.channel=1;t.anisotropy=2;return t};
export async function enter(){
  const[g,map,light]=await Promise.all([load('./facility.glb?v=4'),fetch('./map.json?v=4').then(r=>r.json()),lightmap('./light.webp?v=4')]);
  Object.assign(world,{spots:map.spots,loot:[...map.loot,...map.vault],inVault:map.loot.length,cards:map.cards,rooms:map.rooms,height:map.height,shop:map.shop,tanks:map.tanks});lab.nav=world.nav=makeNav(map.nav,0,0,[24,38]);lab.homes=world.homes=[map.spots.m0,map.spots.m1];lab.start=world.start=map.spots.spawn;
  solidify(lab,g.scene,light);scene.add(g.scene);
  for(const[x,y,z,r]of map.glows){const s=glowDot(r?0xff2418:0xbfe0ff,r?2.1:2.4,r?.75:.17);s.position.set(x,y,z);s.red=!!r;s.o=s.material.opacity;scene.add(s);world.glows.push(s)}
  return world}
// get a map from Blender ready: its light, and the shapes you can touch
function solidify(Z,root,light){Z.pix=picture(light.image);root.updateMatrixWorld(true);const S=[],P=[],uvs=[];
  root.traverse(o=>{if(!o.isMesh)return;const m=o.material,shell=!!o.geometry.attributes.uv1,geo=o.geometry,p=geo.attributes.position,I=geo.index,n=I?I.count:p.count,a=new Float32Array(n*3),q=V();
    for(let i=0;i<n;i++){const k=I?I.getX(i):i;q.fromBufferAttribute(p,k).applyMatrix4(o.matrixWorld).toArray(a,i*3);if(shell)uvs.push(geo.attributes.uv1.getX(k),geo.attributes.uv1.getY(k))}if(!/^dec|^leaf[bf]/.test(m.name))(shell?S:P).push(a);
    o.matrixAutoUpdate=false;if(m.userData.ready)return;m.userData.ready=true;m.side=T.FrontSide;if(m.map)m.map.anisotropy=lite?2:8;if(lite){m.normalMap=null;m.metalnessMap=null}
    if(m.name==='dec'){m.transparent=true;m.depthWrite=false;m.polygonOffset=true;m.polygonOffsetFactor=m.polygonOffsetUnits=-2;o.renderOrder=1}
    if(m.name==='liquid'){m.transparent=true;m.opacity=.5;m.depthWrite=false}
    if(/^glow|liquid/.test(m.name)){m.vertexColors=false;if(Z===sand)return;m.userData.glow=m.emissiveIntensity;world.glowMats??=[];world.glowMats.push(m);return}
    if(m.name==='water'){m.transparent=true;m.opacity=.82}if(/^leaf[bf]/.test(m.name))m.side=T.DoubleSide;
    if(shell){m.lightMap=light;m.lightMapIntensity=U.range*Math.PI;m.vertexColors=true}else m.vertexColors=true;
    m.onBeforeCompile=s=>{s.uniforms.uTint=U.tint;s.uniforms.uPool=U.pool;s.uniforms.uHall=U.hall;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vFW;').replace('#include <project_vertex>','#include <project_vertex>\nvFW=(modelMatrix*vec4(transformed,1.)).xyz;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 uTint;uniform vec4 uPool[2];uniform float uHall;varying vec3 vFW;\nfloat gloomK(){if(vFW.x>500.)return 1.;vec2 a=abs(vFW.xz-vec2(28.,48.))-8.,b=abs(vFW.xz-vec2(46.,54.))-2.;float s=max(1.-smoothstep(-.2,1.6,min(max(a.x,a.y),max(b.x,b.y))),smoothstep(55.,56.5,vFW.z)),k=mix(uHall,1.,s);for(int i=0;i<2;i++)k*=1.-uPool[i].w*(1.-smoothstep(uPool[i].z*.4,uPool[i].z,distance(vFW.xz,uPool[i].xy)));return k;}')
      .replace('#include <lights_fragment_maps>','#include <lights_fragment_maps>\n'+(shell?'irradiance=(irradiance*uTint+vec3(.05,.056,.065))*gloomK();':`irradiance+=(vec3(.05,.056,.065)+vColor.rgb*uTint*${(U.range*Math.PI).toFixed(4)})*gloomK();`))
      // a little of the room's light bounces off shiny things
      .replace('#include <opaque_fragment>','{float fr=.04+.5*pow(1.-max(0.,dot(normal,normalize(vViewPosition))),4.);outgoingLight+=irradiance*.32*fr*(1.-roughnessFactor)*mix(vec3(1.),diffuseColor.rgb,metalnessFactor)+irradiance*.16*metalnessFactor*diffuseColor.rgb;}\n#include <opaque_fragment>');
      if(!shell)s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>','')};m.customProgramCacheKey=()=>'room'+shell});
  let n=0;for(const a of[...S,...P])n+=a.length;const all=new Float32Array(n);n=0;for(const a of S){all.set(a,n);n+=a.length}Z.tris=n/9;for(const a of P){all.set(a,n);n+=a.length}Z.uv=new Float32Array(uvs);
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(all,3));Z.bvh=new MeshBVH(geo,{indirect:true,maxLeafTris:8})}
/* ---------- the sandbox's own map: only fetched when somebody needs it ---------- */
let coming=null;export const enterSand=()=>coming??=(async()=>{const[g,map,light]=await Promise.all([load('./sandbox.glb?v=1'),fetch('./sandbox.json?v=1').then(r=>r.json()),lightmap('./sandlight.webp?v=1')]),at=p=>[p[0]+SX,p[1],p[2]];
  g.scene.position.x=SX;solidify(sand,g.scene,light);sand.nav=makeNav(map.nav,SX+map.origin[0],map.origin[1],[Math.floor(map.spawn[0]-map.origin[0]),Math.floor(map.spawn[2]-map.origin[1])]);sand.homes=[at(map.m0),at(map.m1)];sand.start=at(map.spawn);sand.door=at(map.door);
  const sky=new T.Mesh(new T.SphereGeometry(300,32,18),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{sun:{value:V(-.41,.74,.53).normalize()}},vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec3 v;uniform vec3 sun;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    void main(){vec3 d=normalize(v);float y=max(d.y,0.);vec3 c=mix(vec3(.62,.80,.95),vec3(.13,.36,.78),pow(y,.6));vec2 p=d.xz/(y+.18)*1.6;float q=n(p)*.5+n(p*2.1)*.27+n(p*4.3)*.15+n(p*9.)*.08;c=mix(c,vec3(1.),smoothstep(.5,.74,q)*smoothstep(.02,.22,y)*.9);float s=max(0.,dot(d,sun));c+=vec3(1.,.85,.55)*(pow(s,350.)*2.+pow(s,14.)*.16);gl_FragColor=vec4(c,1.);
    #include <colorspace_fragment>
    }`}));sky.position.set(SX,0,0);sky.renderOrder=-5;scene.add(g.scene,sky);world.sand=sand;return sand})().catch(e=>{coming=null;throw e});
// which map the game is being played on
export function use(on){world.out=on;const Z=on?sand:lab;world.nav=Z.nav;world.homes=Z.homes;world.start=Z.start;scene.fog.color.set(on?0xa9cdea:0x05070a);scene.background.copy(scene.fog.color);scene.fog.density=on?.0042:.017;camera.far=on?420:120;camera.updateProjectionMatrix()}
/* the lift door and the vault door: solid until they open */
export const door={shut:true,x0:0,x1:0,z:0,y:2.7},vault={shut:true,x0:0,x1:0,z:0,y:2.8},DOORS=[door,vault];
/* ---------- touching the world ---------- */
const hitT={point:V(),distance:0,faceIndex:-1},_a=V(),_b=V(),_d=V(),_ray=new T.Ray(),D=V(0,-1,0);
export const C={n:V(),d:0,f:-1},S={p:V(),n:V(),f:-1};
// nearest surface within r of p. C.n points away from it
export function near(p,r){const Z=of(p).bvh,h=Z&&Z.closestPointToPoint(p,hitT,0,r);let ok=h&&h.distance<r;if(ok){C.d=h.distance;C.f=h.faceIndex;C.n.copy(p).sub(h.point)}
  for(const door of DOORS)if(door.shut&&p.x>door.x0-r&&p.x<door.x1+r&&p.y<door.y+r){const dz=p.z-door.z,a=Math.max(0,Math.abs(dz)-.06);if(a<r&&(!ok||a<C.d)){ok=true;C.d=a;C.f=-1;C.n.set(0,0,Math.sign(dz)||-1);return true}}
  // blocks people have built, and other plain boxes
  for(const b of world.solids){const x=cl(p.x,b.x0,b.x1),y=cl(p.y,b.y0,b.y1),z=cl(p.z,b.z0,b.z1),dx=p.x-x,dy=p.y-y,dz=p.z-z,q=dx*dx+dy*dy+dz*dz;if(q>=r*r)continue;const a=Math.sqrt(q);if(ok&&a>=C.d)continue;ok=true;C.d=a;C.f=-1;if(a>1e-5)C.n.set(dx,dy,dz);else{const L=[p.x-b.x0,b.x1-p.x,p.y-b.y0,b.y1-p.y,p.z-b.z0,b.z1-p.z],i=L.indexOf(Math.min(...L)),s=i%2?1:-1;C.d=-L[i];C.n.set(i<2?s:0,i>1&&i<4?s:0,i>3?s:0);return true}}
  if(!ok)return false;if(C.d>1e-6)C.n.divideScalar(C.d);else C.n.set(0,1,0);return true}
export function pushOut(p,r,out){out.set(0,0,0);for(let i=0;i<4&&near(_d.copy(p).add(out),r);i++)out.addScaledVector(C.n,r-C.d+.0005);return out}
// slide a ball of radius r along mv. True if something stops it, and S.p is where
export function cast(from,mv,r){const L=mv.length();if(near(from,r)&&(C.d<r-.002||mv.dot(C.n)<0)){S.n.copy(C.n);S.f=C.f;S.p.copy(from).addScaledVector(C.n,Math.max(0,r-C.d));return true}if(L<1e-7)return false;
  const n=Math.min(64,Math.ceil(L/(r*.6)));let lo=0,hi=-1;for(let i=1;i<=n;i++){if(near(_a.copy(from).addScaledVector(mv,i/n),r)){hi=i/n;break}lo=i/n}if(hi<0)return false;
  for(let i=0;i<7;i++){const m=(lo+hi)/2;if(near(_a.copy(from).addScaledVector(mv,m),r))hi=m;else lo=m}near(_a.copy(from).addScaledVector(mv,hi),r+.01);S.n.copy(C.n);S.f=C.f;S.p.copy(from).addScaledVector(mv,lo);return true}
const wall=(from,dir,max)=>{_ray.origin.copy(from);_ray.direction.copy(dir);const h=of(from).bvh?.raycastFirst(_ray,T.DoubleSide);return h&&h.distance<max?h:null};
export function ray(from,dir,max=200){let h=wall(from,dir,max);for(const b of world.solids){let t0=0,t1=h?h.distance:max,ax=-1;for(let i=0;i<3&&t0<t1;i++){const k='xyz'[i],o=from[k],d=dir[k],lo=b[k+0],hi=b[k+1];if(Math.abs(d)<1e-8){if(o<lo||o>hi)t1=-1;continue}const a=((d>0?lo:hi)-o)/d,c=((d>0?hi:lo)-o)/d;if(a>t0){t0=a;ax=i}t1=Math.min(t1,c)}if(t0<t1&&ax>=0){const n=V();n.setComponent(ax,-Math.sign(dir['xyz'[ax]]));h={distance:t0,point:V().copy(dir).multiplyScalar(t0).add(from),normal:n,box:b,faceIndex:-1}}}return h}
export function blocked(a,b){_b.copy(b).sub(a);const L=_b.length();if(L<1e-4)return false;for(const door of DOORS)if(door.shut&&(a.z-door.z)*(b.z-door.z)<0&&a.x>door.x0-1&&a.x<door.x1+1&&b.x>door.x0-1&&b.x<door.x1+1)return true;return!!ray(a,_b.divideScalar(L),L)}
export const roomAt=p=>world.rooms[Math.floor(p.z/4)]?.[Math.floor(p.x/4)]??'.';
/* the light on the floor under p, read from the baked picture */
const lin=v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4;
// how much of the lamps' light is left at p: the halls are dim, and it is darkest round the monsters (the same sums as gloomK above)
const sm=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
export function gloom(p){if(far(p))return 1;const s=Math.max(1-sm(-.2,1.6,Math.min(Math.max(Math.abs(p.x-28),Math.abs(p.z-48))-8,Math.max(Math.abs(p.x-46),Math.abs(p.z-54))-2)),sm(55,56.5,p.z));let k=U.hall.value+(1-U.hall.value)*s;for(const q of U.pool.value)k*=1-q.w*(1-sm(q.z*.4,q.z,Math.hypot(p.x-q.x,p.z-q.y)));return k}
export function lightAt(p,out){const Z=of(p),h=wall(p,D,Z===sand?40:8);let u=-1,v=0;if(h&&h.faceIndex<Z.tris){const i=h.faceIndex*6,a=Z.uv;u=(a[i]+a[i+2]+a[i+4])/3;v=(a[i+1]+a[i+3]+a[i+5])/3;
    const pa=Z.bvh.geometry.attributes.position,A=V().fromBufferAttribute(pa,h.faceIndex*3),B=V().fromBufferAttribute(pa,h.faceIndex*3+1),E=V().fromBufferAttribute(pa,h.faceIndex*3+2),w=T.Triangle.getBarycoord(h.point,A,B,E,V());if(w){u=a[i]*w.x+a[i+2]*w.y+a[i+4]*w.z;v=a[i+1]*w.x+a[i+3]*w.y+a[i+5]*w.z}}
  if(u<0)return Z===sand?out.lerp(_c.setRGB(1.25,1.3,1.35),.25):out;const pix=Z.pix,k=((cl(v,0,.999)*PN|0)*PN+(cl(u,0,.999)*PN|0))*4,s=U.range*(Z===sand?.8:1.5),t=U.tint.value,K=gloom(p);return out.lerp(_c.setRGB(lin(pix[k])*s*t.r+.02,lin(pix[k+1])*s*t.g+.022,lin(pix[k+2])*s*t.b+.026).multiplyScalar(K),.25)}
const _c=new T.Color();

/* ---------- where monsters can walk. Each square metre says which sides are open: 1 north, 2 east, 4 south, 8 west ---------- */
function makeNav(R,ox,oz,seed){const W=R[0].length,H=R.length,c=new Uint8Array(W*H);R.forEach((r,j)=>[...r].forEach((x,i)=>c[j*W+i]=parseInt(x,16)));const N={W,H,c};
  N.cell=p=>{const i=Math.floor(p.x-ox),j=Math.floor(p.z-oz);return i<0||j<0||i>=W||j>=H?-1:j*W+i};N.at=k=>V(ox+k%W+.5,0,oz+Math.floor(k/W)+.5);
  N.near=p=>{const a=N.cell(p);if(a>=0&&c[a])return a;let b=-1,bd=30;const I=Math.floor(p.x-ox),J=Math.floor(p.z-oz);for(let j=J-4;j<=J+4;j++)for(let i=I-4;i<=I+4;i++)if(i>=0&&j>=0&&i<W&&j<H&&c[j*W+i]){const d=(i+.5+ox-p.x)**2+(j+.5+oz-p.z)**2;if(d<bd){bd=d;b=j*W+i}}return b};
  const o=[[1,0,-1,-W],[2,1,0,1],[4,0,1,W],[8,-1,0,-1]],from=new Int32Array(W*H);
  // keep to squares joined to the main corridor
  {const seen=new Uint8Array(W*H);let q=[seed[1]*W+seed[0]];seen[q[0]]=1;while(q.length){const k=q.pop();for(const[b,,,d]of o)if(c[k]&b&&!seen[k+d]){seen[k+d]=1;q.push(k+d)}}N.free=[];for(let k=0;k<c.length;k++)if(!seen[k])c[k]=0;else N.free.push(k)}
  // every step costs the same (a slanted step is two), so a plain spreading search finds the shortest way
  N.path=(a,b)=>{const s=N.near(a),e=N.near(b);if(s<0||e<0)return[];from.fill(-1);from[e]=e;const q=[e];for(let h=0;h<q.length&&from[s]<0;h++){const k=q[h];for(const[bit,,,d]of o)if(c[k]&bit&&from[k+d]<0){from[k+d]=k;q.push(k+d)}}if(from[s]<0)return[];const L=[];for(let k=s;k!==e;k=from[k])L.push(k);L.push(e);return L.map(N.at)};
  // can something walk straight from a to b?
  N.clear=(a,b)=>{const L=Math.hypot(b.x-a.x,b.z-a.z),n=Math.ceil(L/.2);for(const s of[-.24,.24]){const sx=-(b.z-a.z)/(L||1)*s-ox,sz=(b.x-a.x)/(L||1)*s-oz;let k=-1;for(let i=0;i<=n;i++){const x=Math.floor(a.x+sx+(b.x-a.x)*i/n),z=Math.floor(a.z+sz+(b.z-a.z)*i/n),m=z*W+x;if(!c[m])return false;if(k>=0&&m!==k){const dx=x-k%W,dz=z-Math.floor(k/W),bx=dx>0?2:8,bz=dz>0?4:1;if(dx&&dz){if(!(c[k]&bx&&c[k]&bz&&c[k+dx]&bz&&c[k+dz*W]&bx))return false}else if(!(c[k]&(dx?bx:bz)))return false}k=m}}return true};
  return N}
export function tick(){for(const s of world.glows){const t=U.tint.value;s.material.opacity=s.o*(s.red?.75+.25*Math.sin(performance.now()*.004+s.position.x):t.g)*gloom(s.position)}for(const m of world.glowMats)m.emissiveIntensity=m.userData.glow*(/tube/.test(m.name)?.1+.9*U.tint.value.g:1)}

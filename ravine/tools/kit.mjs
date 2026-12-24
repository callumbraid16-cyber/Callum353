// Shared building kit: random numbers, shapes, light baking and the .glb writer. Used by the build_*.mjs files
import * as T from 'three';import fs from 'node:fs';import {Worker} from 'node:worker_threads';
const t0=Date.now(),log=(...a)=>console.log(((Date.now()-t0)/1000).toFixed(1)+'s',...a);
let seed=20260;const R=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},rr=(a,b)=>a+(b-a)*R();
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
/* ---------- noise ---------- */
const PM=new Uint8Array(512);{const p=[...Array(256).keys()];for(let i=255;i;i--){const j=R()*(i+1)|0;[p[i],p[j]]=[p[j],p[i]]}for(let i=0;i<512;i++)PM[i]=p[i&255]}
const gr=(h,x,y,z)=>{h&=15;const u=h<8?x:y,v=h<4?y:h===12||h===14?x:z;return((h&1)?-u:u)+((h&2)?-v:v)},fd=t=>t*t*t*(t*(t*6-15)+10);
function noise(x,y,z){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z);x-=X;y-=Y;z-=Z;const u=fd(x),v=fd(y),w=fd(z),i=X&255,j=Y&255,k=Z&255,A=PM[i]+j,AA=PM[A&255]+k,AB=PM[(A+1)&255]+k,B=PM[i+1]+j,BA=PM[B&255]+k,BB=PM[(B+1)&255]+k;
  return mix(mix(mix(gr(PM[AA],x,y,z),gr(PM[BA],x-1,y,z),u),mix(gr(PM[AB],x,y-1,z),gr(PM[BB],x-1,y-1,z),u),v),mix(mix(gr(PM[AA+1],x,y,z-1),gr(PM[BA+1],x-1,y,z-1),u),mix(gr(PM[AB+1],x,y-1,z-1),gr(PM[BB+1],x-1,y-1,z-1),u),v),w)}
// a part is a separate thing in the same file; its pieces are named part|material
let part='';const setPart=p=>{part=p?p+'|':''};
const M={};const mat=n=>M[part+n]||(M[part+n]={P:[],N:[],U:[],C:[],I:[],k:n.startsWith('leaves')?1:0});
const vtx=(m,p,n,u,v,c=1)=>{m.P.push(p.x,p.y,p.z);m.N.push(n.x,n.y,n.z);m.U.push(u,v);m.C.push(c);return m.P.length/3-1};
/* ---------- shapes ---------- */
// box: centre, size (x is the long, grain direction), rotation
function box(m,c,s,q,o={}){m=mat(m);const su=o.su||1.4,ou=R(),ov=R(),tint=o.tint||rr(.78,1.08),h=[s.x/2,s.y/2,s.z/2];
  for(const[ax,u,v]of[[0,2,1],[1,0,2],[2,0,1]])for(const d of[1,-1]){const n=V().setComponent(ax,d),b=[];for(const[i,j]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=V();p.setComponent(ax,d*h[ax]);p.setComponent(u,i*h[u]);p.setComponent(v,j*h[v]);const uu=p.getComponent(u)/su+ou,vv=p.getComponent(v)/su+ov;b.push(vtx(m,p.applyQuaternion(q).add(c),n.clone().applyQuaternion(q),uu,vv,tint))}
    const a=V().setComponent(u,1).cross(V().setComponent(v,1)).getComponent(ax)*d>0;m.I.push(...(a?[b[0],b[1],b[2],b[0],b[2],b[3]]:[b[0],b[2],b[1],b[0],b[3],b[2]]))}}
const Q=(y=0,x=0,z=0)=>new T.Quaternion().setFromEuler(new T.Euler(x,y,z,'YXZ')),along=(a,b,roll=0)=>{const x=b.clone().sub(a).normalize(),z=V().crossVectors(x,V(0,1,0));if(z.lengthSq()<1e-4)z.set(0,0,1);z.normalize();const y=V().crossVectors(z,x);return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z)).multiply(new T.Quaternion().setFromAxisAngle(V(1,0,0),roll))};
const beam=(m,a,b,h,w=h,o)=>box(m,a.clone().lerp(b,.5),V(a.distanceTo(b),h,w),along(a,b),o);
// tube along a path. rad(i,t,angle) gives the radius
function tube(m,path,rad,sides,o={}){m=mat(m);const n=path.length,ur=o.ur||1,vs=o.vs||1.6,tint=o.tint||rr(.85,1.05),off=R();let len=0,base=[],up=null;
  const rows=path.map((p,i)=>{const t=V().subVectors(path[Math.min(n-1,i+1)],path[Math.max(0,i-1)]).normalize();if(!up)up=Math.abs(t.y)>.9?V(1,0,0):V(0,1,0);const b=V().crossVectors(t,up).normalize(),a=V().crossVectors(b,t).normalize();up=a;if(i)len+=p.distanceTo(path[i-1]);
    const ring=[];for(let s=0;s<=sides;s++){const an=s%sides/sides*6.28318,r=rad(i,i/(n-1),an);ring.push(p.clone().addScaledVector(a,Math.cos(an)*r).addScaledVector(b,Math.sin(an)*r))}return{ring,len,p}});
  rows.forEach((w,i)=>{for(let s=0;s<=sides;s++){const d1=V().subVectors(rows[Math.min(n-1,i+1)].ring[s],rows[Math.max(0,i-1)].ring[s]),d2=V().subVectors(w.ring[(s+1)%sides],w.ring[(s+sides-1)%sides]),nn=d2.cross(d1).normalize();if(nn.dot(V().subVectors(w.ring[s],w.p))<0)nn.negate();const v=vtx(m,w.ring[s],nn,s/sides*ur+off,w.len/vs,tint);if(!s)base.push(v)}});
  const dirOK=()=>{const A=rows[0].ring[0],B=rows[0].ring[1],D=rows[1].ring[0];return V().subVectors(B,A).cross(V().subVectors(D,A)).dot(V().subVectors(A,rows[0].p))>0},ok=dirOK();
  for(let i=0;i<n-1;i++)for(let s=0;s<sides;s++){const a=base[i]+s,b=a+1,c=base[i+1]+s,d=c+1;m.I.push(...(ok?[a,b,d,a,d,c]:[a,d,b,a,c,d]))}
  if(o.cap!==false)for(const e of[0,n-1]){const w=rows[e],nn=V().subVectors(w.p,path[e?n-2:1]).normalize(),c=vtx(m,w.p,nn,.5,.5,tint),b=w.ring.slice(0,sides).map((q,s)=>vtx(m,q,nn,.5+Math.cos(s/sides*6.283)*.3,.5+Math.sin(s/sides*6.283)*.3,tint));for(let s=0;s<sides;s++)m.I.push(...((e?ok:!ok)?[c,b[s],b[(s+1)%sides]]:[c,b[(s+1)%sides],b[s]]))}}
const rope=(a,b,sag=0,r=.018,k=8)=>tube('rope',[...Array(k+1)].map((_,i)=>a.clone().lerp(b,i/k).add(V(0,-sag*4*(i/k)*(1-i/k),0))),()=>r,5,{ur:1,vs:.2,cap:false});
/* ---------- lanterns: light is baked in per group, so each group can flicker on its own ---------- */
const lanterns=[];
// parts modelled in Blender (maps/*.py write them): every .json named on the command line. o: where, q: turned, k: size (a number or a vector), as: {material: another}
const BL=Object.assign({},...process.argv.slice(2).filter(f=>f.endsWith('.json')).map(f=>JSON.parse(fs.readFileSync(f))));
function blend(name,o=V(),q=Q(),k=1,tint=1,as={}){const s=k.isVector3?k:V(k,k,k);for(const n in BL[name]||no(name)){const g=BL[name][n],m=mat(as[n]||n),b=m.P.length/3;for(let i=0;i<g.P.length/3;i++)vtx(m,V(g.P[i*3],g.P[i*3+1],g.P[i*3+2]).multiply(s).applyQuaternion(q).add(o),V(g.N[i*3],g.N[i*3+1],g.N[i*3+2]).divide(s).normalize().applyQuaternion(q),g.U[i*2],g.U[i*2+1],g.C[i]*tint);for(const i of g.I)m.I.push(b+i)}}
const no=n=>{throw Error('no part '+n+': run it from package.json')};
// the layout hangs on the order of the random numbers: this uses up as many as the older, plainer shape did
const skip=n=>{while(n--)R()};
function lantern(p,g,i=1,hang=.35){if(hang)rope(p.clone().add(V(0,hang+.17,0)),p.clone().add(V(0,.21,0)),0,.008,1);blend('lantern',p,Q(R()*6),1,1,{glowX:'glow'+g});skip(24);lanterns.push({p:p.toArray(),g,i})}
function disc(n,c,r,tint=1,f=()=>0){const m=mat(n),K=r>1?14:2,S=r>1?64:14,row=[];for(let k=0;k<=K;k++)row.push([...Array(S)].map((_,s)=>{const a=s/S*6.28318,q=r*k/K,x=Math.cos(a)*q,z=Math.sin(a)*q;return vtx(m,V(c.x+x,c.y+f(x,z),c.z+z),V(0,1,0),.5+x/r*.5,.5+z/r*.5,tint)}));for(let k=0;k<K;k++)for(let s=0;s<S;s++){const a=row[k][s],b=row[k][(s+1)%S],d=row[k+1][s],e=row[k+1][(s+1)%S];m.I.push(a,e,d);if(k)m.I.push(a,b,e)}}
function blob(n,c,s,q=Q(),A=12,B=8,tint=1,pw=1){const m=mat(n),id=[];for(let i=0;i<=B;i++)for(let j=0;j<=A;j++){const p=i/B*Math.PI,a=j/A*6.28318,u=V(Math.sin(p)*Math.cos(a),Math.cos(p),Math.sin(p)*Math.sin(a)),w=V(...u.toArray().map(v=>Math.sign(v)*Math.abs(v)**pw));id.push(vtx(m,w.multiply(s).applyQuaternion(q).add(c),u.clone().divide(s).normalize().applyQuaternion(q),j/A,i/B,tint))}for(let i=0;i<B;i++)for(let j=0;j<A;j++){const a=id[i*(A+1)+j],b=id[i*(A+1)+j+1],d=id[(i+1)*(A+1)+j],e=id[(i+1)*(A+1)+j+1];m.I.push(a,b,e,a,e,d)}}
// a flat sign from the 2x2 picture sheet
function sign(c,n,cell,w,sheet='signs'){const m=mat(sheet),r=V(0,1,0).cross(n).normalize(),u0=cell%2*.5,v0=(cell>>1)*.5,b=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>vtx(m,c.clone().addScaledVector(r,i*w/2).add(V(0,j*w/2,0)).addScaledVector(n,.03),n,u0+(i+1)/4,v0+(1-j)/4));m.I.push(b[0],b[1],b[2],b[0],b[2],b[3]);
  if(cell<2||sheet==='boards')box('wood',c.clone().addScaledVector(n,.005),V(w+.05,w+.05,.04),new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(r,V(0,1,0),n)))}
// bake the light and write ../<file>
let ground=()=>0;const setGround=f=>{ground=f};
function boulder(x,z,s,sink=.35,y){const g=new T.IcosahedronGeometry(1,5),p=g.attributes.position,o=R()*99,sc=V(rr(.8,1.3),rr(.6,.95),rr(.8,1.2)),f=v=>{let q=1+.34*noise(v.x*1.1+o,v.y*1.1+o,v.z*1.1)+.13*noise(v.x*2.7+o,v.y*2.7+o,v.z*2.7)+.05*noise(v.x*6+o,v.y*6+o,v.z*6);return v.clone().multiply(sc).multiplyScalar(s*q)};
  const m=mat('rock'),c=V(x,(y??ground(x,z))+s*(sc.y-sink-.3),z),map=new Map();for(let i=0;i<p.count;i++){const v=V().fromBufferAttribute(p,i),key=v.toArray().map(q=>q.toFixed(4)).join();if(!map.has(key)){const a=V(0,1,0).cross(v);if(a.lengthSq()<1e-6)a.set(1,0,0);a.normalize();const b=v.clone().cross(a),e=.05,w=f(v),n=f(v.clone().addScaledVector(a,e).normalize()).sub(w).cross(f(v.clone().addScaledVector(b,e).normalize()).sub(w)).normalize();if(n.dot(v)<0)n.negate();const u=w.add(c);map.set(key,vtx(m,u,n,(u.x+u.z*.5)/3,(u.y+u.z*.5)/3))}m.I.push(map.get(key))}}
function clump(p,d,s){const m=mat('leaves'),tint=rr(.7,1.12);for(let i=0;i<4;i++){const dir=d.clone().multiplyScalar(.9).add(V(rr(-1,1),rr(-.45,.7),rr(-1,1))).normalize(),side=V().crossVectors(dir,V(rr(-.5,.5),1,rr(-.5,.5))).normalize(),nrm=V().crossVectors(side,dir).normalize();if(nrm.y<0)nrm.negate();const L=s*rr(.85,1.25),o=p.clone().addScaledVector(dir,-.12*L),id=[];
    for(let k=0;k<=2;k++)for(const u of[-.5,.5]){const f=k/2,q=o.clone().addScaledVector(dir,L*f).addScaledVector(side,u*L).add(V(0,-.22*L*f*f,0));id.push(vtx(m,q,nrm.clone().multiplyScalar(.6).add(V(0,.5,0)).addScaledVector(dir,.35*f).addScaledVector(side,u*.5).normalize(),u+.5,1-f,tint*mix(.55,1,f)))}
    m.I.push(id[0],id[1],id[3],id[0],id[3],id[2],id[2],id[3],id[5],id[2],id[5],id[4])}}
// more: extra textures for materials that are not in the usual list
async function save(file,title,extras,textured=true,more={}){
log('bake');
/* ---------- bake ---------- */
const names=Object.keys(M),sab=(A,a)=>{const s=new SharedArrayBuffer(a.length*4);new A(s).set(a);return s};let P=[],N=[],kind=[],oP=[],oI=[];
for(const n of names){const m=M[n];m.o=P.length/3;for(const v of m.P)P.push(v);for(const v of m.N)N.push(v);for(let i=0;i<m.P.length/3;i++)kind.push(m.k);if(!/leaves|glow|rope|signs|boards|fungus|glass/.test(n)){const b=oP.length/3;for(const v of m.P)oP.push(v);for(const i of m.I)oI.push(i+b)}}
const nv=P.length/3,kS=new SharedArrayBuffer(nv);new Uint8Array(kS).set(kind);const D={P:sab(Float32Array,P),N:sab(Float32Array,N),kind:kS,occP:sab(Float32Array,oP),occI:sab(Uint32Array,oI),ao:new SharedArrayBuffer(nv*4),sky:new SharedArrayBuffer(nv*4),glow:new SharedArrayBuffer(nv*20),lanterns,of:4};
await Promise.all([0,1,2,3].map(id=>new Promise((ok,no)=>new Worker(new URL('./bake.mjs',import.meta.url),{workerData:{...D,id}}).on('message',ok).on('error',no))));
const ao=new Float32Array(D.ao),sky=new Float32Array(D.sky),glow=new Float32Array(D.glow);
/* ---------- write the .glb ---------- */
const bin=[],views=[],acc=[];let off=0;const view=(b,target)=>{b=Buffer.from(b.buffer??b,b.byteOffset??0,b.byteLength);const pad=(4-b.length%4)%4;bin.push(b,Buffer.alloc(pad));views.push({buffer:0,byteOffset:off,byteLength:b.length,...(target&&{target})});off+=b.length+pad;return views.length-1};
const accessor=(a,ct,type,count,target,x={})=>{acc.push({bufferView:view(a,target),componentType:ct,count,type,...x});return acc.length-1};
const images=[],textures=[],seenT={},tex=f=>{if(seenT[f]!==undefined)return{index:seenT[f]};seenT[f]=textures.length;const mime=f.endsWith('png')?'image/png':'image/jpeg';images.push({bufferView:view(fs.readFileSync(new URL('./tex/'+f,import.meta.url))),mimeType:mime,name:f});textures.push({source:images.length-1,sampler:0});return{index:textures.length-1}};
const materials=[],meshes=[],nodes=[];const TX={ground:1,rock:1,bark:1,wood:1,softwood:1,shingle:1,concrete:1,heart:1,rings:1,tile:1,panel:1};
for(const full of names){const n=full.split('|').pop(),m=M[full],c=m.P.length/3;if(!c||n==='occl')continue;const col=new Uint8Array(c*4),gl=new Uint8Array(c*4),sk=new Uint8Array(c*4);
  for(let i=0;i<c;i++){const k=m.o+i,a=cl(mix(.22,1,Math.pow(ao[k],1.15))*m.C[i],0,1)*255;col.set([a,a,a,255],i*4);for(let q=0;q<4;q++)gl[i*4+q]=cl(Math.sqrt(glow[k*5+q]/6),0,1)*255;sk[i*4]=cl(sky[k]*1.25,0,1)*255;sk[i*4+1]=cl(Math.sqrt(glow[k*5+4]/6),0,1)*255}
  const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<m.P.length;i++){const v=Math.fround(m.P[i]);lo[i%3]=Math.min(lo[i%3],v);hi[i%3]=Math.max(hi[i%3],v)}
  const nb={normalized:true},pr={attributes:{POSITION:accessor(new Float32Array(m.P),5126,'VEC3',c,34962,{min:lo,max:hi}),NORMAL:accessor(new Float32Array(m.N),5126,'VEC3',c,34962),TEXCOORD_0:accessor(new Float32Array(m.U),5126,'VEC2',c,34962),COLOR_0:accessor(col,5121,'VEC4',c,34962,nb),...(full.startsWith('g_')&&file==='shop.glb'?{}:{_GLOW:accessor(gl,5121,'VEC4',c,34962,nb),_SKY:accessor(sk,5121,'VEC4',c,34962,nb)})},indices:c<65536?accessor(new Uint16Array(m.I),5123,'SCALAR',m.I.length,34963):accessor(new Uint32Array(m.I),5125,'SCALAR',m.I.length,34963),material:materials.length};
  const g=n.startsWith('glow'),k={name:n,pbrMetallicRoughness:{metallicFactor:/^(soft)?metal$/.test(n)?.6:0,roughnessFactor:n==='metal'?.55:n==='wood'?.82:.95}};if(textured===true&&TX[n]){k.pbrMetallicRoughness.baseColorTexture=tex(n.replace('soft','')+'.jpg');k.normalTexture=tex(n.replace('soft','')+'_n.jpg')}if(textured===true&&n==='leaves'){k.pbrMetallicRoughness.baseColorTexture=tex('leaves.png');k.alphaMode='MASK';k.alphaCutoff=.4;k.doubleSided=true}if(textured?.[n]||more[n]){const q=textured?.[n]||more[n];k.pbrMetallicRoughness.baseColorTexture=tex(q.c);if(q.n)k.normalTexture=tex(q.n);if(q.mask){k.alphaMode='MASK';k.alphaCutoff=q.mask;k.doubleSided=true}}if(textured===true&&/signs|boards/.test(n))k.pbrMetallicRoughness.baseColorTexture=tex(n+'.jpg');
  const f={metal:[.05,.045,.04,1],rope:[.2,.15,.09,1],cloth:[.13,.15,.1,1],wax:[.62,.54,.4,1],fungus:[.45,.62,.5,1],glass:[.5,.8,.7,1],steel:[.2,.22,.24,1],paint:[.55,.56,.53,1],hazard:[.7,.38,.03,1],chink:[.2,.175,.14,1],rug:[.075,.024,.02,1],pane:[.05,.07,.08,1],stripe:[.62,.1,.07,1],bedding:[1,.42,.3,1],frame:[.24,.24,.25,1],iron:[.07,.055,.045,1],softfoam:[.5,.42,.22,1],softmetal:[.05,.045,.04,1],softsteel:[.2,.22,.24,1],softiron:[.07,.055,.045,1],softrope:[.2,.15,.09,1],softhazard:[.7,.38,.03,1],softwax:[.62,.54,.4,1],softwire:[.03,.03,.035,1]}[n];if(f)k.pbrMetallicRoughness.baseColorFactor=f;if(n==='fungus')k.emissiveFactor=[.008,.11,.07];if(g){k.emissiveFactor=[1,.62,.25];k.pbrMetallicRoughness.baseColorFactor=[1,.7,.35,1]}
  materials.push(k);meshes.push({name:full,primitives:[pr]});nodes.push({name:full,mesh:meshes.length-1});log(full.padEnd(9),c,'verts',m.I.length/3,'tris')}
const js={asset:{version:'2.0',generator:'ravine build_map.mjs'},scene:0,scenes:[{name:title,nodes:nodes.map((_,i)=>i),extras}],nodes,meshes,materials,textures,images,samplers:[{magFilter:9729,minFilter:9987,wrapS:10497,wrapT:10497}],accessors:acc,bufferViews:views,buffers:[{byteLength:off}]};
let J=Buffer.from(JSON.stringify(js));J=Buffer.concat([J,Buffer.alloc((4-J.length%4)%4,32)]);const h=Buffer.alloc(20);h.write('glTF',0);h.writeUInt32LE(2,4);h.writeUInt32LE(28+J.length+off,8);h.writeUInt32LE(J.length,12);h.writeUInt32LE(0x4E4F534A,16);const bh=Buffer.alloc(8);bh.writeUInt32LE(off,0);bh.writeUInt32LE(0x004E4942,4);
fs.writeFileSync(new URL('../'+file,import.meta.url),Buffer.concat([h,J,bh,...bin]));log('done',((28+J.length+off)/1e6).toFixed(1)+' MB',nv,'verts',lanterns.length,'lights');
}
const reseed=n=>{seed=n};
// build something without changing the random numbers of whatever comes after it
const keep=(n,f)=>{const s=seed;seed=n;f();seed=s};
export {keep,skip,blend,BL,T,log,R,reseed,setPart,setGround,boulder,clump,rr,V,cl,ss,mix,noise,M,mat,vtx,box,Q,along,beam,tube,rope,lanterns,lantern,disc,blob,sign,save};

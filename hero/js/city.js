// The cities, each built from a seed so it is always the same. Also what you can bump into.
import {T,V,cl,lerp,seeded,scene as world,sunSize,makeSky,dot,paintM,pic,lite,mergeGeometries,part,block,cyl,ball,pill,soft,metal,melt,time,HAZE,screen,touch} from './core.js';
import {GLTFLoader} from 'loader';
/* the maps. pitch: metres from one block to the next, n: blocks run from -n to n, top: how high you can go,
   time: how much longer missions last, roof and reach: how high and how far away their roofs are, near: how far away cars and people move closer */
export const MAPS={heights:{name:'Halcyon Heights',seed:41,pitch:72,road:20,n:7,top:640,time:1,roof:1,reach:[190,120],near:340,bin:280,fog:.00082,shade:640,hills:1500,sign:1},
  titan:{name:'Titan Bay',seed:77,pitch:150,road:40,n:8,top:1250,time:1.7,roof:2.4,reach:[330,240],near:520,bin:640,fog:.00052,shade:1500,hills:2350,sign:3.2},
  // these two are modelled in Blender (tools/maps.py): kit is the file with their blocks
  ember:{name:'Ember Mesa',kit:'ember',seed:12,pitch:120,road:34,n:5,top:900,time:1.35,roof:1.6,reach:[230,170],near:430,bin:460,fog:.0005,shade:960,sea:0x1f6a70,
    sky:{name:'sky_ember',u:.6,el:.52,sun:0xffd3a0,power:4.4,env:1.5,bg:1.15,haze:0xc4b4b4,expo:1.02}},
  vesper:{name:'Vesper Port',kit:'vesper',night:true,seed:31,pitch:100,road:30,n:6,top:950,time:1.3,roof:1.7,reach:[220,160],near:390,bin:460,fog:.00075,shade:900,sea:0x0a1a3a,
    sky:{name:'sky_vesper',u:.62,el:.8,sun:0x8fa6ff,power:1.1,env:3.4,bg:1.3,haze:0x2c1c40,expo:1.15}}};
export let MAP=MAPS.heights,PITCH=72,ROAD=20,N=7,EDGE=0;export const WATER=-5;
let scene=new T.Group();world.add(scene);         // everything in the city goes in here, so a map can be taken away again
export const HQ={x:0,z:0,y:0},boxes=[];
let R=seeded(41);const r=(a,b)=>a+R()*(b-a),any=a=>a[Math.floor(R()*a.length)];

/* ---------- bumping into things ---------- */
const CELL=20,grid=new Map(),key=(x,z)=>(x+500)*1000+z+500;
export function solid(x0,x1,y0,y1,z0,z1,tag=''){const b={x0,x1,y0,y1,z0,z1,tag,seen:0};boxes.push(b);for(let i=Math.floor(x0/CELL);i<=Math.floor(x1/CELL);i++)for(let j=Math.floor(z0/CELL);j<=Math.floor(z1/CELL);j++){const k=key(i,j);(grid.get(k)||grid.set(k,[]).get(k)).push(b)}return b}
export const landAt=(x,z)=>Math.max(Math.abs(x),Math.abs(z))<EDGE?0:WATER;
let stamp=0;
// a straight line through the city: {t,n:normal,box}
export function ray(o,d,max=100,out={n:V(),p:V()}){stamp++;let best=max,hit=null,ax=0,sg=1;const inv=[1/(d.x||1e-9),1/(d.y||1e-9),1/(d.z||1e-9)];
  if(d.y<0){for(const y of[0,WATER]){const t=(y-o.y)*inv[1];if(t>0&&t<best&&landAt(o.x+d.x*t,o.z+d.z*t)===y){best=t;hit='ground';ax=1;sg=1}}}
  let i=Math.floor(o.x/CELL),j=Math.floor(o.z/CELL);const si=d.x>0?1:-1,sj=d.z>0?1:-1,dx=Math.abs(CELL*inv[0]),dz=Math.abs(CELL*inv[2]);let tx=((i+(si>0?1:0))*CELL-o.x)*inv[0],tz=((j+(sj>0?1:0))*CELL-o.z)*inv[2],t=0;
  for(let g=0;g<200&&t<=best;g++){for(const b of grid.get(key(i,j))||[]){if(b.seen===stamp)continue;b.seen=stamp;
      let a=(b.x0-o.x)*inv[0],c=(b.x1-o.x)*inv[0],lo=Math.min(a,c),hi=Math.max(a,c),k=0;a=(b.y0-o.y)*inv[1];c=(b.y1-o.y)*inv[1];let l=Math.min(a,c);if(l>lo){lo=l;k=1}hi=Math.min(hi,Math.max(a,c));a=(b.z0-o.z)*inv[2];c=(b.z1-o.z)*inv[2];l=Math.min(a,c);if(l>lo){lo=l;k=2}hi=Math.min(hi,Math.max(a,c));
      if(lo<=hi&&lo>0&&lo<best){best=lo;hit=b;ax=k;sg=-Math.sign([d.x,d.y,d.z][k])}}
    if(tx<tz){t=tx;tx+=dx;i+=si}else{t=tz;tz+=dz;j+=sj}}
  if(!hit)return null;out.t=best;out.box=hit;out.n.set(ax===0?sg:0,ax===1?sg:0,ax===2?sg:0);out.p.copy(d).multiplyScalar(best).add(o);return out}
// keeps a ball outside every wall. Moves p, and gives back the wall's direction (or null)
const _n=V();
export function push(p,rad){let any=null;for(let i=Math.floor((p.x-rad)/CELL);i<=Math.floor((p.x+rad)/CELL);i++)for(let j=Math.floor((p.z-rad)/CELL);j<=Math.floor((p.z+rad)/CELL);j++)for(const b of grid.get(key(i,j))||[]){
    const x=cl(p.x,b.x0,b.x1),y=cl(p.y,b.y0,b.y1),z=cl(p.z,b.z0,b.z1),dx=p.x-x,dy=p.y-y,dz=p.z-z,d=dx*dx+dy*dy+dz*dz;if(d>=rad*rad)continue;
    if(d>1e-8){const l=Math.sqrt(d);_n.set(dx/l,dy/l,dz/l);p.addScaledVector(_n,rad-l)}else{const e=[p.x-b.x0,b.x1-p.x,p.z-b.z0,b.z1-p.z,b.y1-p.y],k=e.indexOf(Math.min(...e));_n.set(k===0?-1:k===1?1:0,k===4?1:0,k===2?-1:k===3?1:0);p.addScaledVector(_n,e[k]+rad)}
    any=_n}return any}
export const floorAt=(p,out)=>{const h=ray(p,DOWN,1400,out);return h?h.p.y:landAt(p.x,p.z)};const DOWN=V(0,-1,0);

/* ---------- drawing ---------- */
class Heap{constructor(m,shadow=true){this.m=m;this.shadow=shadow;this.bins=new Map()}
  bin(x,z){const k=Math.floor((x+560)/MAP.bin)+','+Math.floor((z+560)/MAP.bin);return this.bins.get(k)||this.bins.set(k,{p:[],n:[],u:[],c:[],i:[]}).get(k)}
  quad(a,b,c,d,n,uv,col,low=1){const B=this.bin((a[0]+c[0])/2,(a[2]+c[2])/2),k=B.p.length/3;B.p.push(...a,...b,...c,...d);for(let i=0;i<4;i++){B.n.push(...n);const s=i<2?low:1;B.c.push(col[0]*s,col[1]*s,col[2]*s)}B.u.push(uv[0],uv[1],uv[2],uv[1],uv[2],uv[3],uv[0],uv[3]);B.i.push(k,k+1,k+2,k,k+2,k+3)}
  done(){for(const B of this.bins.values()){const g=new T.BufferGeometry();for(const[k,a,s]of[['position',B.p,3],['normal',B.n,3],['uv',B.u,2],['color',B.c,3]])g.setAttribute(k,new T.Float32BufferAttribute(a,s));g.setIndex(B.i);const o=new T.Mesh(g,this.m);o.castShadow=this.shadow;o.receiveShadow=true;o.matrixAutoUpdate=false;scene.add(o)}}}
const wallM=(n,o={})=>new T.MeshStandardMaterial({map:pic(n),normalMap:pic(n+'_n',{srgb:false}),roughnessMap:pic(n+'_r',{srgb:false}),metalnessMap:pic(n+'_r',{srgb:false}),roughness:1,metalness:1,vertexColors:true,...o});
const plain=(n,o={})=>new T.MeshStandardMaterial({map:pic(n),roughness:.95,metalness:0,vertexColors:true,...o});
let H,mats;const kitMats={};
const makeMats=()=>({brick:wallM('brick'),deco:wallM('deco'),glass:wallM('glass',{envMapIntensity:1.9,color:0xffffff}),grid:wallM('grid'),shops:wallM('shops'),stone:plain('roof',{color:0xffffff}),roof:plain('roof'),road:plain('road',{color:0xa8abb2}),pave:plain('pave',{color:0xc9c6c0}),
  grass:new T.MeshStandardMaterial({color:0x5e8240,roughness:1,vertexColors:true}),line:new T.MeshStandardMaterial({color:0xd8d6cc,roughness:.9,vertexColors:true,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4})});
// the two Blender cities have their own walls. glow is light itself, and pool is the light a lamp throws on the ground
const flat=(c,rough=.85,metal=0)=>new T.MeshStandardMaterial({color:c,roughness:rough,metalness:metal,vertexColors:true});
const litM=(n,o)=>{const m=wallM(n,{emissive:0xffffff,emissiveMap:pic(n+'_e'),emissiveIntensity:1.7,...o});m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance*=vColor.rgb;')};m.customProgramCacheKey=()=>'lit';return m};   // each building has its own colour of light
const makeKitMats=()=>MAP.night?{neon:litM('neon'),flats:litM('flats'),shops:wallM('shops',{emissive:0xffffff,emissiveMap:pic('shops'),emissiveIntensity:.95}),panel:flat(0x59637c,.6,.25),paint:flat(0xffffff,.6,.1),glow:new T.MeshBasicMaterial({vertexColors:true,toneMapped:false}),
    pool:new T.MeshBasicMaterial({map:dot,vertexColors:true,transparent:true,blending:T.AdditiveBlending,depthWrite:false,fog:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-6}),stone:plain('roof',{color:0x596074}),road:plain('road',{color:0x565d70,roughness:.42,metalness:.25}),pave:plain('pave',{color:0x6c7284,roughness:.6}),grass:flat(0x24443a,1),line:new T.MeshStandardMaterial({color:0x9aa0b4,roughness:.7,vertexColors:true,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4})}
  :{cliff:wallM('cliff',{metalness:0}),carve:wallM('carve',{metalness:0}),adobe:wallM('adobe',{metalness:0}),sand:plain('sand',{color:0xffffff}),plaster:flat(0xcda07c,.95),paint:flat(0xffffff,.85),stone:plain('roof',{color:0xc08a68}),road:plain('road',{color:0xc49a7c}),pave:plain('pave',{color:0xd6a27c}),grass:plain('sand',{color:0xffe6cc}),line:new T.MeshStandardMaterial({color:0xf0dcc0,roughness:.9,vertexColors:true,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4})};
/* a kit from Blender: every block's faces by material, what you can bump into, and its flat roofs */
const kits={};async function loadKit(n){if(kits[n])return kits[n];const g=await new GLTFLoader().loadAsync(`./maps/${n}.glb`),K={};g.scene.updateMatrixWorld(true);
  for(const o of g.scene.children){const u=o.userData,k=K[o.name]={name:o.name,tall:u.tall||0,w:u.w||1,top:u.top||0,boxes:JSON.parse(u.boxes||'[]'),roofs:JSON.parse(u.roofs||'[]'),parts:[]};
    o.traverse(m=>{if(!m.isMesh)return;const a=m.geometry.attributes,c=a.color,C=new Float32Array(c.count*3);for(let i=0;i<c.count;i++){C[i*3]=c.getX(i);C[i*3+1]=c.getY(i);C[i*3+2]=c.getZ(i)}k.parts.push({mat:m.material.name,p:a.position.array,n:a.normal.array,u:a.uv.array,c:C,i:m.geometry.index.array})})}
  return kits[n]=K}
const TURN=[[1,0],[0,1],[-1,0],[0,-1]];
// puts a block down at x,z, turned q quarter turns
function lay(k,x,z,q=0){const[c,s]=TURN[q%4],X=(a,b)=>a*c+b*s,Z=(a,b)=>b*c-a*s;
  const li=MAP.night?any([[1,1,1],[.55,.7,1],[1.1,.75,.5],[.3,.32,.4],[.75,.6,.95],[.45,.85,.85],[.18,.18,.22]]):W3;
  for(const P of k.parts){const w=P.mat==='neon'||P.mat==='flats'?li:W3,B=H[P.mat].bin(x,z),o=B.p.length/3,n=P.p.length/3;for(let i=0;i<n;i++){const a=i*3;B.p.push(X(P.p[a],P.p[a+2])+x,P.p[a+1],Z(P.p[a],P.p[a+2])+z);B.n.push(X(P.n[a],P.n[a+2]),P.n[a+1],Z(P.n[a],P.n[a+2]));B.u.push(P.u[i*2],1-P.u[i*2+1]);B.c.push(P.c[a]*w[0],P.c[a+1]*w[1],P.c[a+2]*w[2])}for(const i of P.i)B.i.push(i+o)}
  for(const[x0,x1,y0,y1,z0,z1,tag]of k.boxes){const a=X(x0,z0),b=X(x1,z1),d=Z(x0,z0),e=Z(x1,z1);solid(Math.min(a,b)+x,Math.max(a,b)+x,y0,y1,Math.min(d,e)+z,Math.max(d,e)+z,tag)}
  for(const[a,b,y,w,d]of k.roofs)roofs.push({x:X(a,b)+x,z:Z(a,b)+z,y,w:q%2?d:w,d:q%2?w:d,kind:'kit'})}
const geo=P=>{const g=new T.BufferGeometry();for(const[k,a,s]of[['position',P.p,3],['normal',P.n,3],['uv',P.u.map((v,i)=>i%2?1-v:v),2],['color',P.c,3]])g.setAttribute(k,new T.Float32BufferAttribute(a,s));g.setIndex([...P.i]);return g};
let K_=null,last_='';
function kitBlock(x,z,i,j,far){if(!far){lay(K_.hq,x,z);HQ.y=K_.hq.top+.02;return}
  const L=Object.values(K_).filter(k=>k.tall&&k.name!==last_&&(far<2.3?k.tall>=130:far<4.2?k.tall>=45:k.tall<205));let t=R()*L.reduce((s,k)=>s+k.w,0),k=L[0];for(const q of L){k=q;if((t-=q.w)<0)break}last_=k.name;lay(k,x,z,Math.floor(R()*4))}
// what crosses the streets: stone arches in Ember Mesa, the raised railway in Vesper Port. The two middle streets stay clear for the giant crane
function crossings(){if(MAP.night){for(const j of[2,-4])for(let i=-N;i<=N;i++){lay(K_.span,i*PITCH,(j+.5)*PITCH);if((i+j+20)%5===0)lay(K_.train,i*PITCH+20,(j+.5)*PITCH)}for(const i of[3,-4])for(let j=-N;j<=N;j++){lay(K_.span,(i+.5)*PITCH,j*PITCH,1);if((i+j+20)%6===1)lay(K_.train,(i+.5)*PITCH,j*PITCH,1)}}
  else for(let i=-N;i<=N;i++)for(let j=-N;j<=N;j++){if(i<N&&i!==0&&i!==-1&&R()<.3)lay(K_.span,(i+.5)*PITCH,j*PITCH+r(-24,24));if(j<N&&R()<.16)lay(K_.span,i*PITCH+r(-24,24),(j+.5)*PITCH,1)}
  for(const P of K_.ring.parts){const m=new T.Mesh(geo(P),H[P.mat].m);m.frustumCulled=false;m.matrixAutoUpdate=false;scene.add(m)}}
function lightPool(x,z,s,c,y=.3){H.pool.quad([x-s,y,z+s],[x+s,y,z+s],[x+s,y,z-s],[x-s,y,z-s],[0,1,0],[0,0,1,1],c)}
// four walls of a box. bw and bh: how many metres one copy of the picture covers
function walls(h,x0,x1,y0,y1,z0,z1,bw,bh,col,low=1){const o=Math.floor(R()*4)/4,v=Math.floor(R()*4)/4,b=(y1-y0)/bh,U=l=>o+l/bw,w=x1-x0,d=z1-z0;
  h.quad([x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1],[0,0,1],[o,v,U(w),v+b],col,low);h.quad([x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0],[0,0,-1],[o,v,U(w),v+b],col,low);
  h.quad([x1,y0,z1],[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[1,0,0],[o,v,U(d),v+b],col,low);h.quad([x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0],[-1,0,0],[o,v,U(d),v+b],col,low)}
const under=(h,x0,x1,y,z0,z1,s,col)=>h.quad([x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1],[0,-1,0],[x0/s,z0/s,x1/s,z1/s],col);
const top=(h,x0,x1,y,z0,z1,s,col)=>h.quad([x0,y,z1],[x1,y,z1],[x1,y,z0],[x0,y,z0],[0,1,0],[x0/s,-z1/s,x1/s,-z0/s],col);
const crate=(h,x0,x1,y0,y1,z0,z1,s,col)=>{walls(h,x0,x1,y0,y1,z0,z1,s,s,col);top(h,x0,x1,y1,z0,z1,s,col)};
const W3=[1,1,1];
export const roofs=[];              // flat roofs you can stand on: {x,z,y,w,d}
function tower(cx,cz,w,d,hgt,kind){w=Math.round(w/3)*3;d=Math.round(d/3)*3;const tint=kind==='brick'?any([[.72,.68,.66],[.55,.5,.5],[.8,.72,.62],[.62,.42,.38]]):kind==='glass'?any([[1,1,1],[.85,1.05,1],[1.1,1,.85]]):any([[1,1,1],[.9,.93,1],[1,.92,.82],[.78,.8,.82]]),st=[.86,.82,.75];
  let y=4.6,x0=cx-w/2,x1=cx+w/2,z0=cz-d/2,z1=cz+d/2;walls(H.shops,x0,x1,0,y,z0,z1,24,4.6,W3,.6);crate(H.stone,x0-.35,x1+.35,y-.1,y+.55,z0-.35,z1+.35,6,st);
  const tiers=hgt>150?4:hgt>90||kind==='deco'&&hgt>45?3:kind==='brick'||hgt<30?1:R()<.5?2:1,share=tiers===4?[.42,.27,.19]:[.55,.27];let left=hgt;y+=.55;const base=y;
  for(let k=0;k<tiers;k++){const h=Math.max(7,Math.round((k===tiers-1?left:hgt*share[k])/3.5)*3.5);left-=h;walls(H[kind],x0,x1,y,y+h,z0,z1,12,14,tint,k?1:.72);solid(x0,x1,k?y-1:0,y+h+.35,z0,z1,'wall');y+=h;
    crate(H.stone,x0-.45,x1+.45,y-.5,y+.3,z0-.45,z1+.45,6,kind==='glass'?[.45,.47,.5]:st);top(H.roof,x0+.2,x1-.2,y+.35,z0+.2,z1-.2,5,W3);y+=.35;
    // a low wall round the roof
    const e=.35,ph=.8;if(lite&&MAP.id==='titan')rim(x0,x1,y,z0,z1,e,ph,st);if(!(lite&&MAP.id==='titan'))for(const q of[[x0,x1,z0,z0+e],[x0,x1,z1-e,z1],[x0,x0+e,z0,z1],[x1-e,x1,z0,z1]])crate(H.stone,q[0],q[1],y,y+ph,q[2],q[3],6,st);
    if(k<tiers-1){const i=3;if(x1-x0<16||z1-z0<16){left=0;break}x0+=i;x1-=i;z0+=i;z1-=i}}
  const f={x:cx,z:cz,y,w:x1-x0,d:z1-z0,kind};roofs.push(f);return f}

// the low wall round a roof. Headsets get a simpler one
function rim(x0,x1,y,z0,z1,e,ph,st){const h=H.stone;if(!lite){for(const q of[[x0,x1,z0,z0+e],[x0,x1,z1-e,z1],[x0,x0+e,z0,z1],[x1-e,x1,z0,z1]])crate(h,q[0],q[1],y,y+ph,q[2],q[3],6,st);return}
  walls(h,x0,x1,y,y+ph,z0,z1,6,6,st);const u=[0,0,(x1-x0)/6,ph/6],a=x0+e,b=x1-e,c=z0+e,d=z1-e,t=y+ph;h.quad([a,y,c],[b,y,c],[b,t,c],[a,t,c],[0,0,1],u,st);h.quad([b,y,d],[a,y,d],[a,t,d],[b,t,d],[0,0,-1],u,st);h.quad([a,y,d],[a,y,c],[a,t,c],[a,t,d],[1,0,0],u,st);h.quad([b,y,c],[b,y,d],[b,t,d],[b,t,c],[-1,0,0],u,st)}
/* the giants of Titan Bay: skyscrapers a whole block wide, with stone ribs up the corners and a band every 56 metres */
const giants=[];
function giant(cx,cz,w,d,hgt,kind,crown=true){w=Math.round(w/4)*4;d=Math.round(d/4)*4;const tint=kind==='brick'?any([[.72,.6,.54],[.6,.5,.48],[.82,.74,.64]]):kind==='glass'?any([[1,1,1],[.8,1.05,1.02],[1.12,.98,.8],[.7,.8,.95]]):any([[1,1,1],[.88,.92,1],[1,.9,.78],[.74,.77,.8]]),st=kind==='glass'?[.5,.53,.57]:any([[.86,.82,.75],[.7,.68,.66],[.92,.84,.72]]);
  let x0=cx-w/2,x1=cx+w/2,z0=cz-d/2,z1=cz+d/2,y=9.2;walls(H.shops,x0,x1,0,4.6,z0,z1,24,4.6,W3,.6);walls(H.shops,x0,x1,4.6,y,z0,z1,24,4.6,W3);crate(H.stone,x0-1,x1+1,y-.2,y+1.6,z0-1,z1+1,6,st);y+=1.6;
  const n=hgt>420?5:hgt>240?4:hgt>140?3:2,share=n===5?[.36,.25,.17,.13]:n===4?[.42,.28,.18]:n===3?[.5,.3]:[.68];let left=hgt,first=0;
  for(let k=0;k<n;k++){const h=Math.max(14,Math.round((k===n-1?left:hgt*share[k])/14)*14),W=x1-x0,D=z1-z0,p=Math.min(3.4,W*.05),t=1;left-=h;walls(H[kind],x0,x1,y,y+h,z0,z1,12,14,tint,k?1:.7);solid(x0,x1,k?y-2:0,y+h+.5,z0,z1,'wall');
    for(const[a,b]of[[x0-.7,z0-.7],[x1+.7-p,z0-.7],[x0-.7,z1+.7-p],[x1+.7-p,z1+.7-p]])walls(H.stone,a,a+p,y,y+h+2.4,b,b+p,6,6,st);
    if(kind!=='glass'&&W>40)for(const q of[-.17,.17]){walls(H.stone,cx+q*W-t,cx+q*W+t,y,y+h,z0-.55,z1+.55,6,6,st);walls(H.stone,x0-.55,x1+.55,y,y+h,cz+q*D-t,cz+q*D+t,6,6,st)}
    for(let q=56;q<h-20;q+=56)(lite?(a,b,c,d,e,f,g,s,t)=>walls(a,b,c,d,e,f,g,s,s,t):crate)(H.stone,x0-.5,x1+.5,y+q,y+q+2.6,z0-.5,z1+.5,6,st.map(v=>v*.8));
    y+=h;crate(H.stone,x0-.9,x1+.9,y-2,y+.45,z0-.9,z1+.9,6,st);top(H.roof,x0+.3,x1-.3,y+.5,z0+.3,z1-.3,7,W3);y+=.5;if(!k)first=y;
    rim(x0,x1,y,z0,z1,.6,1,st);
    if(k<n-1){const i=Math.max(4,Math.min(W,D)*.115);if(W-i*2<18||D-i*2<18)break;x0+=i;x1-=i;z0+=i;z1-=i}}
  const f={x:cx,z:cz,y,w:x1-x0,d:z1-z0,kind,spire:crown&&hgt>330&&R()<.75};roofs.push(f);giants.push({x:cx,z:cz,w,d,y:first});return f}
// a bridge you can swing from, land on or run along. ax: which way it goes
function bridge(x0,x1,y,z0,z1,h,kind='grid'){walls(H.stone,x0,x1,y,y+1.4,z0,z1,6,6,[.7,.68,.66]);walls(H[kind],x0,x1,y+1.4,y+h,z0,z1,12,14,W3);crate(H.stone,x0,x1,y+h-.8,y+h,z0-.4,z1+.4,6,[.7,.68,.66]);under(H.stone,x0,x1,y,z0,z1,6,[.55,.54,.53]);solid(x0,x1,y,y+h,z0,z1,'wall')}
// a building with a hole through it, big enough to swing or fly through
function gate(x,z,s,hgt){const k=any(['deco','grid']),st=[.84,.78,.7],l=s*.3,gap=Math.round(hgt*.6/14)*14,q=R()<.5;for(const e of[-1,1]){const o=e*(s-l)/2,a=q?[x+o-l/2,x+o+l/2,z-s/2,z+s/2]:[x-s/2,x+s/2,z+o-l/2,z+o+l/2];walls(H.shops,a[0],a[1],0,4.6,a[2],a[3],24,4.6,W3,.6);crate(H.stone,a[0]-.6,a[1]+.6,4.5,5.6,a[2]-.6,a[3]+.6,6,st);walls(H[k],a[0],a[1],5.6,gap,a[2],a[3],12,14,W3,.7);solid(a[0],a[1],0,gap+1,a[2],a[3],'wall')}
  const a=[x-s/2,x+s/2,z-s/2,z+s/2],y=gap+Math.round(hgt*.4/14)*14;under(H.stone,...a.slice(0,2),gap,...a.slice(2),6,[.6,.57,.53]);crate(H.stone,a[0]-1,a[1]+1,gap,gap+3,a[2]-1,a[3]+1,6,st);walls(H[k],a[0],a[1],gap+3,y,a[2],a[3],12,14,W3);crate(H.stone,a[0]-1,a[1]+1,y-2,y+.45,a[2]-1,a[3]+1,6,st);top(H.roof,a[0]+.3,a[1]-.3,y+.5,a[2]+.3,a[3]-.3,7,W3);solid(a[0],a[1],gap,y+.5,a[2],a[3],'wall');roofs.push({x,z,y:y+.5,w:s,d:s,kind:k})}

export const cars=[];export let carSets=[];
export const people={list:[]};
const trees=[],lamps=[];
export const PARK={x:0,z:0};
function wipe(){for(const L of[boxes,roofs,giants,cars,people.list,trees,lamps,tiles,SLOTS,HEAVY])L.length=0;grid.clear();
  scene.traverse(o=>{if(!o.isMesh)return;o.geometry.dispose();if(o.isInstancedMesh)o.dispose();if(o.material.isMeshBasicMaterial){o.material.map?.dispose();o.material.dispose()}});world.remove(scene);scene=new T.Group();world.add(scene)}
export async function build(id='heights'){wipe();MAP=MAPS[id]||MAPS.heights;MAP.id=id;PITCH=MAP.pitch;ROAD=MAP.road;N=MAP.n;EDGE=N*PITCH+PITCH/2+6;PARK.x=2*PITCH;PARK.z=-PITCH*1.5;R=seeded(MAP.seed);world.fog.density=MAP.fog;await makeSky(MAP.sky);sunSize(MAP.shade);const huge=MAP.id==='titan',kit=!!MAP.kit;if(kit){K_=await loadKit(MAP.kit);last_=''}
  const M=kit?kitMats[MAP.id]??=makeKitMats():mats??=makeMats();H={};for(const k in M)H[k]=new Heap(M[k],!['roof','road','pave','grass','line','glow','pool'].includes(k));
  for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const s=EDGE/3*2,x=i*s,z=j*s;top(H.road,x-s/2,x+s/2,0,z-s/2,z+s/2,9,W3)}
  walls(H.stone,-EDGE,EDGE,WATER-4,0,-EDGE,EDGE,8,8,[.5,.5,.5]);
  for(let i=-N;i<=N;i++)for(let j=-N;j<=N;j++){const x=i*PITCH,z=j*PITCH,h=(PITCH-ROAD)/2,park=i===2&&(j===-1||j===-2)||i===-5&&(j===3||j===4)||i===5&&j===5||i===-4&&j===-5||huge&&i===-1&&j===3;
    crate(H.pave,x-h,x+h,-.1,.18,z-h,z+h,5,W3);if(kit&&!MAP.night)top(H.sand,x-h+3.5,x+h-3.5,.2,z-h+3.5,z+h-3.5,16,W3);
    // lines on the road
    const Y=[.95,.72,.2],da=lite&&huge?2:1;for(const s of[-1,1]){if(s>0&&i===N&&j===N)continue;}
    if(i<N){const c=x+PITCH/2;for(let k=-h+3;k<h-3;k+=6*da)top(H.line,c-.08,c+.08,.02,z+k,z+k+3*da,4,Y);for(const e of[-1,1])for(let k=-ROAD/2+1;k<ROAD/2-.6;k+=1.3*da)top(H.line,c+k,c+k+.65*da,.02,z+e*(h-1.4)-1.2,z+e*(h-1.4)+1.2,4,W3)}
    if(j<N){const c=z+PITCH/2;for(let k=-h+3;k<h-3;k+=6*da)top(H.line,x+k,x+k+3*da,.02,c-.08,c+.08,4,Y);for(const e of[-1,1])for(let k=-ROAD/2+1;k<ROAD/2-.6;k+=1.3*da)top(H.line,x+e*(h-1.4)-1.2,x+e*(h-1.4)+1.2,.02,c+k,c+k+.65*da,4,W3)}
    if(park){top(H.grass,x-h+3,x+h-3,.24,z-h+3,z+h-3,6,W3);for(let k=0;k<(huge?70:kit?34:20);k++){const a=r(-h+5,h-5),b=r(-h+5,h-5);if(Math.hypot(a,b)>7)trees.push([x+a,z+b,r(.9,1.5)])}top(H.pave,x-h,x+h,.27,z-1.6,z+1.6,5,W3);top(H.pave,x-1.6,x+1.6,.28,z-h,z+h,5,W3);continue}
    for(const s of[-1,1])for(const t of huge?[-.8,-.45,-.1,.25,.6,.9]:[-.55,.1,.7]){if(R()<.8)trees.push([x+s*(h-1.6),z+t*h,r(.55,.8)]);if(R()<.7)trees.push([x+t*h,z+s*(h-1.6),r(.5,.75)])}
    lamps.push([x-h+1,z-h+1,Math.PI/4*3],[x+h-1,z+h-1,-Math.PI/4]);if(MAP.night){lamps.push([x+h-1,z-h+1,Math.PI/4],[x-h+1,z+h-1,-Math.PI/4*3]);for(const a of[-1,1])for(const b of[-1,1])lightPool(x+a*(h+.4),z+b*(h+.4),11,[.42,.3,.16]);for(let k=0;k<3;k++){const c=any([[.03,.3,.28],[.34,.03,.17],[.05,.1,.38],[.32,.16,.03]]),a=r(-h,h),s=R()<.5?-1:1;R()<.5?lightPool(x+a,z+s*(h+3),r(9,15),c,.05):lightPool(x+s*(h+3),z+a,r(9,15),c,.05)}}
    const far=Math.hypot(i,j);
    if(huge){titanBlock(x,z,i,j,far);continue}
    if(kit){kitBlock(x,z,i,j,far);continue}
    if(!far){const a=tower(x,z,42,42,98,'deco');roofs.pop();let y=a.y;walls(H.deco,-9,9,y,y+84,-9,9,12,14,W3);solid(-9,9,y,y+84.35,-9,9,'wall');y+=84;crate(H.stone,-12,12,y-1.2,y,-12,12,6,[.8,.77,.7]);solid(-12,12,y-1.2,y,-12,12,'hq');top(H.roof,-11.8,11.8,y+.02,-11.8,11.8,5,W3);HQ.y=y+.02;continue}
    const big=cl(235-far*27+r(-45,70),26,300),kinds=far<4.6?['glass','deco','glass','grid']:['brick','brick','grid','deco','glass'];
    if(far<4.6&&R()<.6)tower(x,z,r(33,42),r(33,42),big,any(kinds));
    else if(R()<.5){const s=R()<.5;for(const e of[-1,1])tower(x+(s?e*11.6:0),z+(s?0:e*11.6),s?21:42,s?42:21,big*r(.5,1),any(kinds))}
    else for(const a of[-1,1])for(const b of[-1,1]){if(R()<.08){trees.push([x+a*11,z+b*11,1.5]);continue}tower(x+a*11.6,z+b*11.6,21,21,big*r(.4,.95),any(kinds))}}
  if(huge)bridges();if(kit)crossings();
  for(const h of Object.values(H))h.done();
  if(!kit)clutter();homeRoof();plants();sea();await traffic();crowd();return MAP}
function titanBlock(x,z,i,j,far){
  if(!far){const f=giant(x,z,100,100,392,'deco',false);roofs.pop();giants.pop();let y=f.y;for(const[s,h]of[[22,84],[14,70],[9,42]]){walls(H.deco,-s,s,y,y+h,-s,s,12,14,W3);solid(-s,s,y-1,y+h+.4,-s,s,'wall');y+=h;crate(H.stone,-s-.8,s+.8,y-1.6,y,-s-.8,s+.8,6,[.86,.82,.75])}
    crate(H.stone,-12,12,y-1.2,y,-12,12,6,[.8,.77,.7]);under(H.stone,-12,12,y-1.2,-12,12,6,[.6,.58,.54]);solid(-12,12,y-1.2,y,-12,12,'hq');top(H.roof,-11.8,11.8,y+.02,-11.8,11.8,5,W3);HQ.y=y+.02;return}
  const big=cl(820-far*66+r(-190,170),120,900),kinds=far<5?['glass','glass','deco','grid']:['deco','grid','glass','brick'];
  // the old town: a few blocks of ordinary buildings, which show how big everything else is
  if(far>1.5&&R()<.15){for(const a of[-1,0,1])for(const b of[-1,0,1])tower(x+a*35,z+b*35,30,30,r(28,84),any(['brick','brick','deco']));return}
  if(far>1.5&&R()<.09)return gate(x,z,96,r(190,330));
  const q=R();if(q<.56)giant(x,z,r(80,100),r(80,100),big,any(kinds));
  else if(q<.82){const s=R()<.5,k=any(kinds),h=big*r(.65,.95);for(const e of[-1,1])giant(x+(s?e*29:0),z+(s?0:e*29),s?40:92,s?92:40,e>0?h:h*r(.75,1),k);for(let y=h*.12;y<h*.25;y+=Math.max(30,h*.12)){const Y=Math.round(y);s?bridge(x-9,x+9,Y,z-6,z+6,9,k):bridge(x-6,x+6,Y,z-9,z+9,9,k)}}
  else for(const a of[-1,1])for(const b of[-1,1])giant(x+a*28,z+b*28,44,44,big*r(.4,.75),any(kinds),false)}
// long bridges high over the streets, from one giant to the next
function bridges(){const at=(x,z)=>giants.find(g=>g.x===x&&g.z===z&&g.w>70&&g.d>70);for(const g of[...giants]){if(g.w<70||g.d<70)continue;for(const[a,b]of[[1,0],[0,1]]){const o=at(g.x+a*PITCH,g.z+b*PITCH);if(!o||R()<.35)continue;const y=Math.round(Math.min(g.y,o.y)*r(.45,.85));if(y<45)continue;a?bridge(g.x+g.w/2,o.x-o.w/2,y,g.z-7,g.z+7,10):bridge(g.x-7,g.x+7,y,g.z+g.d/2,o.z-o.d/2,10)}}}

const tiles=[];function inst(g,m,all,f,far=lite?300:620){const bins=new Map(),w=MAP.id!=='titan'?140:far>1000?1300:lite?200:260;for(const q of all){const k=Math.floor((q[0]+560)/w)+','+Math.floor((q[q.length>3?2:1]+560)/w);(bins.get(k)||bins.set(k,[]).get(k)).push(q)}for(const L of bins.values()){const o=one(g,m,L,f);o.computeBoundingSphere();o.frustumCulled=true;tiles.push({o,far,c:o.boundingSphere.center})}}
export const hideCity=v=>{scene.visible=!v};
export const nearby=p=>{for(const t of tiles)t.o.visible=Math.hypot(t.c.x-p.x,t.c.z-p.z)<t.far};
const one=(g,m,list,f,shadow=true)=>{const o=new T.InstancedMesh(g,m,list.length),d=new T.Object3D();list.forEach((q,i)=>{d.position.set(0,0,0);d.rotation.set(0,0,0);d.scale.setScalar(1);f(d,q,i);d.updateMatrix();o.setMatrixAt(i,d.matrix)});o.castShadow=shadow;o.receiveShadow=true;o.frustumCulled=false;scene.add(o);return o};
function clutter(){const tank=mergeGeometries([part(cyl(1.6,1.7,3,14),0x7a5236,{p:[0,4,0]}),part(new T.ConeGeometry(1.95,1.2,14),0x4a4d50,{p:[0,6.1,0]}),...[2.9,4,5.1].map(y=>part(new T.TorusGeometry(1.7,.05,4,18),0x2e3032,{p:[0,y,0],r:[Math.PI/2,0,0]})),...[[-1,-1],[1,-1],[-1,1],[1,1]].map(([a,b])=>part(new T.BoxGeometry(.16,2.6,.16),0x3a3d40,{p:[a,1.3,b]})),part(new T.BoxGeometry(2.6,.14,2.6),0x3a3d40,{p:[0,2.45,0]})]),
    ac=mergeGeometries([part(block(2.6,1.5,1.8,.06),0xa9adab,{p:[0,.95,0]}),part(cyl(.6,.6,.12,16),0x2a2c2d,{p:[-.6,1.74,0]}),part(cyl(.6,.6,.12,16),0x2a2c2d,{p:[.62,1.74,0]}),part(new T.BoxGeometry(2.2,.2,.2),0x4a4c4c,{p:[0,.1,.6]}),part(new T.BoxGeometry(2.2,.2,.2),0x4a4c4c,{p:[0,.1,-.6]}),...[-.6,-.2,.2,.6].map(y=>part(new T.BoxGeometry(2.2,.1,.05),0x6d706f,{p:[0,.95+y*.7,.92]}))]),
    hut=mergeGeometries([part(block(3,2.7,3.4,.05),0xb3aa9b,{p:[0,1.35,0]}),part(new T.BoxGeometry(.06,2,1),0x4d5a5c,{p:[1.52,1.05,.4]}),part(new T.BoxGeometry(3.3,.16,3.7),0x5a5c5c,{p:[0,2.75,0]})]),
    mast=mergeGeometries([part(cyl(.08,.2,13,6),0xb8bcc0,{p:[0,6.5,0]}),...[5,8,10.5].map((y,i)=>part(new T.BoxGeometry(2.4-i*.6,.08,.08),0xb8bcc0,{p:[0,y,0]})),part(ball(.22,8,6),0xd03a2a,{p:[0,13.1,0]})]),L={tank:[],ac:[],hut:[],mast:[]};
  for(const f of roofs){const c=[[-1,-1],[1,-1],[1,1],[-1,1]].sort(()=>R()-.5),at=q=>[f.x+q[0]*(f.w/2-3.4),f.y,f.z+q[1]*(f.d/2-3.4),Math.floor(R()*4)*Math.PI/2],box=(a,w,h,d)=>solid(a[0]-w,a[0]+w,a[1],a[1]+h,a[2]-d,a[2]+d,'prop');
    if(f.w<11||f.d<11)continue;const a=at(c[0]);if((f.kind==='brick'||f.kind==='deco')&&R()<.7){L.tank.push(a);box(a,1.7,6.4,1.7)}else{L.hut.push(a);box(a,1.6,2.8,1.6)}for(const q of[c[1],c[2]])if(R()<.75){const b=at(q);L.ac.push(b);box(b,1.2,1.7,1.2)}if(f.spire){L.mast.push([f.x,f.y,f.z,0,6]);solid(f.x-1,f.x+1,f.y,f.y+78,f.z-1,f.z+1,'prop')}else if(f.y>90&&R()<.8)L.mast.push(at(c[3]))}
  const put=(d,q)=>{d.position.set(q[0],q[1],q[2]);d.rotation.y=q[3];d.scale.setScalar(q[4]||1)};inst(tank,soft,L.tank,put);inst(ac,metal,L.ac,put,lite?200:460);inst(hut,soft,L.hut,put);inst(mast,metal,L.mast,put,3000);
  // signs on roofs. Made-up brands only
  const ads=[['HALCYON','HEIGHTS','#f4efe0','#c2452d'],['RIVER','RADIO 88','#143a4a','#f0c14a'],['FIZZWELL','drink it cold','#e8f1ea','#1c7a63'],['NORTHLINE','trams every 5 min','#e4b13c','#21303c'],['OKO','noodles till late','#b83a34','#fbeede']];
  roofs.filter(f=>f.y>25&&f.y<120*MAP.roof**1.3&&f.w>14*MAP.sign).sort(()=>R()-.5).slice(0,lite?10:18).forEach((f,i)=>{const[a,b,bg,fg]=ads[i%ads.length],s=screen(12,5,512,{toneMapped:true,fog:true,transparent:false,color:0xd8d8d8});s.draw((g,w,h)=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.fillStyle=fg;g.fillRect(14,14,w-28,6);g.fillRect(14,h-20,w-28,6);g.textAlign='center';g.font='900 92px "Barlow Condensed",Impact,sans-serif';g.fillText(a,w/2,115,w-60);g.font='600 42px "Barlow Condensed",sans-serif';g.fillText(b,w/2,170,w-60)});
    const g=new T.Group(),q=i%4*Math.PI/2;s.m.position.set(0,5,.14);const back=melt([part(new T.BoxGeometry(12.3,5.3,.2),0x3a3d40,{p:[0,5,0]}),...[-4.5,0,4.5].map(x=>part(new T.BoxGeometry(.2,4,.2),0x3a3d40,{p:[x,1.5,-.4]}))]);back.castShadow=true;g.add(back,s.m);const off=(i%2?f.w:f.d)/2-1.2;g.position.set(f.x+Math.sin(q)*off,f.y,f.z+Math.cos(q)*off);g.rotation.y=q;g.scale.setScalar(MAP.sign);g.updateMatrixWorld();scene.add(g)});
}
// the landing ring and the mast on your own roof
function homeRoof(){
  const pad=new T.Mesh(mergeGeometries([new T.RingGeometry(4.2,4.6,56),new T.RingGeometry(3.1,3.2,56),new T.PlaneGeometry(.5,3.2).translate(-.95,0,0),new T.PlaneGeometry(.5,3.2).translate(.95,0,0),new T.PlaneGeometry(1.9,.5)].map(g=>{g=g.toNonIndexed();return g})),new T.MeshStandardMaterial({color:0xf0e6cf,roughness:.9,emissive:MAP.night?0x1fd8c4:0,emissiveIntensity:.9}));pad.rotation.x=-Math.PI/2;pad.position.set(0,HQ.y+.03,3);pad.receiveShadow=true;scene.add(pad);
  // the Beacon: the hero tower's mast
  const b=melt([part(cyl(.25,.7,26,10),0xd8d4c8,{p:[0,13,0]}),part(ball(1.3,20,14),0xe88a4a,{p:[0,26.5,0]}),...[8,14,20].map(y=>part(new T.TorusGeometry(1.1-y*.03,.09,6,24),0xd8d4c8,{p:[0,y,0],r:[Math.PI/2,0,0]}))]);b.position.set(-9.6,HQ.y,-9.6);b.castShadow=true;scene.add(b);solid(-10.2,-9,HQ.y,HQ.y+26,-10.2,-9,'prop')}

function plants(){if(MAP.id==='ember'){for(const P of K_.tree.parts)inst(geo(P),H[P.mat].m,lite?trees.filter((q,i)=>i%5<3):trees,(d,q)=>{d.position.set(q[0],.15,q[1]);d.scale.setScalar(q[2]*1.25);d.rotation.y=q[0]*7});lampPosts();return}
  const leaf=[];const rr=seeded(5);for(const[x,y,z,s]of lite?[[0,5.3,0,2],[1.1,4.5,.5,1.45],[-1,4.7,-.5,1.5]]:[[0,5.2,0,1.9],[1.2,4.5,.5,1.35],[-1.1,4.7,.6,1.4],[.2,4.4,-1.2,1.35],[-.4,6.3,-.2,1.25]]){const g=new T.IcosahedronGeometry(s,lite?1:2),p=g.attributes.position,h=new Map();for(let i=0;i<p.count;i++){const k=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>v.toFixed(2)).join();if(!h.has(k))h.set(k,.84+rr()*.34);const m=h.get(k);p.setXYZ(i,p.getX(i)*m,p.getY(i)*m*.88,p.getZ(i)*m)}const nn=g.attributes.normal,v=V();for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).normalize();nn.setXYZ(i,v.x,v.y,v.z)}const q=part(g,0x4f7a34,{p:[x,y,z]}),c=q.attributes.color,Q=q.attributes.position;for(let i=0;i<c.count;i++){const k=cl((Q.getY(i)-3)/4,.25,1.15)*(.85+rr()*.3);c.setXYZ(i,c.getX(i)*k*1.1,c.getY(i)*k,c.getZ(i)*k)}leaf.push(q)}
  leaf.push(part(cyl(.14,.24,4.2,7),0x54402e,{p:[0,2.1,0]}));
  inst(mergeGeometries(leaf),soft,lite?trees.filter((q,i)=>i%5<3):trees,(d,q)=>{d.position.set(q[0],.15,q[1]);d.scale.setScalar(q[2]);d.rotation.y=q[0]*7});
  lampPosts()}
function lampPosts(){if(MAP.night)inst(part(block(.95,.16,.42,.04),0xffd9a0,{p:[1.9,6.2,0]}),H.glow.m,lamps,(d,q)=>{d.position.set(q[0],.15,q[1]);d.rotation.y=q[2]},900);
  const lamp=mergeGeometries([part(cyl(.07,.11,6.4,8),0x2f4a48,{p:[0,3.2,0]}),part(cyl(.2,.24,.7,10),0x2f4a48,{p:[0,.35,0]}),part(new T.BoxGeometry(2.1,.09,.09),0x2f4a48,{p:[1,6.35,0]}),part(block(.8,.14,.3,.04),0xe9e4d2,{p:[1.9,6.28,0]})]);inst(lamp,metal,lamps,(d,q)=>{d.position.set(q[0],.15,q[1]);d.rotation.y=q[2]},lite?160:400)}

function sea(){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),im=g.createImageData(256,256),f=(x,y)=>{let s=0;for(const[a,b,k]of[[1,2,1],[3,-1,.7],[-2,5,.45],[7,3,.3],[5,-8,.22],[-11,6,.15]])s+=Math.sin((x*a+y*b)*Math.PI*2/256+a)*k;return s};
  for(let y=0;y<256;y++)for(let x=0;x<256;x++){const i=(y*256+x)*4;im.data[i]=128+(f(x+1,y)-f(x-1,y))*260;im.data[i+1]=128+(f(x,y+1)-f(x,y-1))*260;im.data[i+2]=255;im.data[i+3]=255}g.putImageData(im,0,0);const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.setScalar(260);
  const m=new T.Mesh(new T.CircleGeometry(4200,48),new T.MeshStandardMaterial({color:MAP.sea??0x17546a,roughness:.16,metalness:.25,normalMap:t}));m.rotation.x=-Math.PI/2;m.position.y=WATER;m.material.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <normal_fragment_maps>','vec2 wu=vNormalMapUv;float fr=exp(-length(vViewPosition)*.0014);vec2 w1=texture2D(normalMap,wu).xy*2.-1.,w2=texture2D(normalMap,mat2(.8,.6,-.6,.8)*wu*.231).xy*2.-1.,w3=texture2D(normalMap,mat2(.28,-.96,.96,.28)*wu*.047).xy*2.-1.;normal=normalize(tbn*normalize(vec3(w1*.55*fr+w2*.5*(.25+.75*fr)+w3*.4,1.7)));')};m.onBeforeRender=()=>t.offset.set(time.value*.03,time.value*.021);scene.add(m);
  if(MAP.kit)return;
  // hills across the water
  {const rr=seeded(9),pr=Array.from({length:512},()=>rr()),n2=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g),h=(a,b)=>pr[(Math.imul(a,73)+Math.imul(b,179)&511)];return(h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v},
    ridge=(x,y)=>{let s=0,m=.5,w=1;for(let q=0;q<(lite?4:5);q++){let v=1-Math.abs(n2(x,y)*2-1);v*=v*w;w=Math.min(1,v*1.8);s+=v*m;m*=.5;x=x*2.07+19;y=y*2.07+7}return s},A=lite?220:420,B=lite?18:34,k=MAP.hills/1500,g=new T.PlaneGeometry(1,1,A,B),p=g.attributes.position,C=new Float32Array(p.count*3);
  for(let j=0;j<=B;j++)for(let i=0;i<=A;i++){const q=j*(A+1)+i,w=i/A*Math.PI*2,v=j/B,d=(MAP.hills-260*k)+v*1150*k,x=Math.cos(w)*d,z=Math.sin(w)*d,gap=.35+.65*Math.min(1,Math.max(0,(n2(x*.0011/k+40,z*.0011/k+40)-.18)*2.6)),h=ridge(x*.0017/k+50,z*.0017/k+50)*gap*820*k*Math.sin(Math.min(1,v*1.25+.02)*Math.PI*.5)*(1-.35*v)-26,r=(n2(x*.02,z*.02)-.5)*.05,up=Math.min(1,Math.max(0,(h/k-230)/160));p.setXYZ(q,x,WATER+h,z);C[q*3]=.075+.17*up+r;C[q*3+1]=.115+.115*up+r;C[q*3+2]=.06+.15*up+r}
  g.computeVertexNormals();g.setAttribute('color',new T.BufferAttribute(C,3));const hm=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:.95,side:T.DoubleSide}));hm.frustumCulled=false;scene.add(hm)}}

/* ---------- cars: every one can be picked up and thrown ---------- */
const COL=[0xb8bcc0,0x24282c,0xa8332a,0x2c4f7c,0xd8d4c8,0x3f6b52,0xd89a34,0x6d2f4a];
export const HEAVY=[];
let carFile;async function traffic(){const g=await(carFile??=new GLTFLoader().loadAsync('../ravine/cars.glb')),L=lite?0:1,get=n=>{let q=null;g.scene.traverse(o=>{if(o.name===n)q=o});if(!q)return null;q.updateWorldMatrix(true,false);let e=q.geometry.clone();
      const f=new T.BufferGeometry();for(const k of['position','normal','color']){const a=e.attributes[k],n=3,b=new Float32Array(a.count*n);for(let i=0;i<a.count;i++){b[i*3]=a.getX(i);b[i*3+1]=a.getY(i);b[i*3+2]=a.getZ(i)}f.setAttribute(k,new T.BufferAttribute(b,n))}f.setIndex(e.index);f.applyMatrix4(q.matrixWorld);return f};
  const slots=[];for(let i=-N;i<N;i++)for(let j=-N;j<=N;j++){const x=i*PITCH+PITCH/2,z=j*PITCH;for(const s of[-1,1])for(const k of MAP.id==='titan'?[-34,0,34]:[0])slots.push({x:x+s*(ROAD/2-1.5),z:z+k+r(-14,14),a:s>0?0:Math.PI})}
  // cars that drive: round and round a few blocks
  const loops=[];for(let k=0;k<(lite?14:34);k++){const i=Math.floor(r(-N,N-1)),j=Math.floor(r(-N,N-1)),w=1+Math.floor(r(0,Math.min(3,N-i-1))),h=1+Math.floor(r(0,Math.min(3,N-j-1))),o=PITCH/2,e=3.2;loops.push({drive:{x0:i*PITCH+o+e,x1:(i+w)*PITCH+o-e,z0:j*PITCH+o+e,z1:(j+h)*PITCH+o-e,d:r(0,400),v:r(7,11)}})}
  slots.sort(()=>R()-.5);SLOTS.push(...slots);const all=[...slots.slice(0,lite?26:70).map(s=>(s.used=true,{...s,slot:s})),...loops];const sets=[0,1,2,3].map(()=>[]);all.forEach((q,i)=>{const k=i%4;q.k=k;sets[k].push(q)});
  const shiny=new T.MeshPhysicalMaterial?new T.MeshStandardMaterial({vertexColors:true,roughness:.28,metalness:.35}):metal,trim=new T.MeshStandardMaterial({vertexColors:true,roughness:.4,metalness:.3});
  sets.forEach((list,k)=>{const P=get(`car_${k}_${L}_paint`),Q=get(`car_${k}_${L}_trim`);P.computeBoundingBox();const b=P.boundingBox,c=b.getCenter(V());for(const e of[P,Q])e.translate(-c.x,-b.min.y,-c.z);const size=b.getSize(V()),long=size.x>size.z;for(const e of[P,Q])if(long)e.rotateY(Math.PI/2);
    const n=list.length,a=new T.InstancedMesh(P,shiny,n),t=new T.InstancedMesh(Q,trim,n);for(const e of[a,t]){e.frustumCulled=false;e.receiveShadow=true;e.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(e)}const h=size.y;
    let glow=null;if(MAP.night){const W=size.x,D=size.z,w=Math.min(W,D)/2-.35,l=Math.max(W,D)/2+.01;glow=new T.InstancedMesh(mergeGeometries([-1,1].flatMap(s=>[part(new T.BoxGeometry(.42,.16,.06),0xfff2d0,{p:[s*w,h*.42,l]}),part(new T.BoxGeometry(.46,.13,.06),0xff1a14,{p:[s*w,h*.5,-l]})])),H.glow.m,n);glow.frustumCulled=false;glow.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(glow)}
    list.forEach((s,i)=>{const o=new T.Object3D(),car={type:'car',o,p:o.position,q:o.quaternion,v:V(),w:V(),r:1.9,half:h/2,h,len:Math.max(size.x,size.z),mass:4,rest:!s.drive,drive:s.drive,held:null,set:k,i,home:s,sync(){o.updateMatrix();a.setMatrixAt(i,o.matrix);t.setMatrixAt(i,o.matrix);a.instanceMatrix.needsUpdate=t.instanceMatrix.needsUpdate=true;if(glow){glow.setMatrixAt(i,o.matrix);glow.instanceMatrix.needsUpdate=true}}};a.setColorAt(i,new T.Color(COL[(i*3+k)%COL.length]));o.position.set(s.x||0,0,s.z||0);o.rotation.y=s.a||0;car.sync();cars.push(car)})})}
const SLOTS=[];
// the city is too big to fill with cars and people, so the ones far behind you move to the streets around you
let turnI=0;function follow(p){const c=cars[turnI++%cars.length],R=(a,b)=>a+Math.random()*(b-a);if(c&&!c.held&&Math.hypot(c.p.x-p.x,c.p.z-p.z)>MAP.near){if(c.drive){const e_=MAP.near/PITCH-.8,i=cl(Math.round(p.x/PITCH+R(-e_,e_-1)),-N,N-2),j=cl(Math.round(p.z/PITCH+R(-e_,e_-1)),-N,N-2),o=PITCH/2,e=4,w=Math.random()<.5&&i<N-2?2:1;c.drive={x0:i*PITCH+o+e,x1:(i+w)*PITCH+o-e,z0:j*PITCH+o+e,z1:(j+1)*PITCH+o-e,d:R(0,300),v:R(8,13)};c.a=undefined}
    else if(c.rest&&c.home.slot){for(let k=0;k<12;k++){const s=SLOTS[Math.floor(Math.random()*SLOTS.length)],d=Math.hypot(s.x-p.x,s.z-p.z);if(s.used||d>MAP.near*.88||d<70)continue;c.home.slot.used=false;s.used=true;c.home={...s,slot:s};c.p.set(s.x,0,s.z);c.o.rotation.set(0,s.a,0);c.sync();break}}}
  const q=people.list[turnI%(people.list.length||1)];if(q&&Math.hypot(q.x-p.x,q.z-p.z)>PITCH*2.64){q.x=cl(Math.round(p.x/PITCH+R(-2,2)),-N,N)*PITCH;q.z=cl(Math.round(p.z/PITCH+R(-2,2)),-N,N)*PITCH}}
export function drive(dt,p){if(p){follow(p);follow(p)}for(const c of cars){const d=c.drive;if(!d||c.held)continue;d.d+=d.v*dt;const w=d.x1-d.x0,h=d.z1-d.z0,L=2*(w+h);let s=d.d%L,x,z,a;if(s<w){x=d.x0+s;z=d.z0;a=Math.PI/2}else if((s-=w)<h){x=d.x1;z=d.z0+s;a=0}else if((s-=h)<w){x=d.x1-s;z=d.z1;a=-Math.PI/2}else{s-=w;x=d.x0;z=d.z1-s;a=Math.PI}
    c.p.set(x,0,z);const e=c.a??a;let k=a-e;k=Math.atan2(Math.sin(k),Math.cos(k));c.a=e+k*Math.min(1,dt*5);c.o.rotation.set(0,c.a,0);c.sync()}}

/* ---------- people ---------- */
export function person(skin,top_,legs,hair,pose=0){const ball=(r,a,b)=>new T.SphereGeometry(r,lite?8:a,lite?6:b),pill=(r,l,n)=>new T.CapsuleGeometry(r,l,lite?1:3,lite?6:n),P=[],S=[],add=(g,c,o,l=0,y=0)=>{const q=part(g,c,o),n=q.attributes.position.count,a=new Float32Array(n*2);for(let i=0;i<n;i++){a[i*2]=l;a[i*2+1]=y}q.setAttribute('limb',new T.BufferAttribute(a,2));P.push(q)};
  add(ball(.115,12,10),skin,{p:[0,1.6,0],s:[.92,1.12,1]});add(ball(.122,12,8),hair,{p:[0,1.645,-.018],s:[.96,1,1]});add(cyl(.05,.06,.12,8),skin,{p:[0,1.46,0]});add(pill(.15,.32,10),top_,{p:[0,1.2,0],s:[1.2,1,.72]});add(pill(.135,.08,10),legs,{p:[0,.95,0],s:[1.15,1,.8]});
  for(const s of[-1,1]){add(pill(.072,.68,8),legs,{p:[s*.09,.5,0]},s,.92);add(block(.1,.08,.25,.03),0x26221f,{p:[s*.09,.05,.04]},s,.92);const up=pose&&(pose===2||s>0);
    if(up){add(pill(.045,.24,8),top_,{p:[s*.26,1.52,0],r:[0,0,-s*.5]},5,1.38);add(pill(.038,.3,8),skin,{p:[s*.33,1.82,0]},5,1.38)}else{add(pill(.047,.24,8),top_,{p:[s*.225,1.24,0],r:[0,0,s*.09]},-s*.8,1.4);add(pill(.036,.26,8),skin,{p:[s*.25,.98,.03],r:[-.15,0,s*.05]},-s*.8,1.4)}}
  return mergeGeometries(P)}
// arms and legs swing in the shader, so a whole crowd costs almost nothing
export function walkM(move){const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.85});m.onBeforeCompile=s=>{s.uniforms.uT=time;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 limb;uniform float uT;').replace('#include <begin_vertex>',`#include <begin_vertex>
    #ifdef USE_INSTANCING
    float ph=instanceMatrix[0].x*9.+instanceMatrix[1].y*4.+float(gl_InstanceID)*1.7;
    #else
    float ph=0.;
    #endif
    if(limb.x>4.){float a=sin(uT*7.+ph)*.35;vec2 d=transformed.xy-vec2(0.,limb.y);transformed.x+=-sin(a)*d.y;}
    else if(limb.x!=0.){float a=limb.x*sin(uT*7.5+ph)*${move.toFixed(2)};float y=transformed.y-limb.y;transformed.z+=-sin(a)*y;transformed.y=limb.y+y*cos(a)-transformed.z*0.;}`)};m.customProgramCacheKey=()=>'walk'+move;return m}
const SK=[0x8d5a3c,0xd9a27c,0x5c3a28,0xe8bd9a],TP=[0xc2583c,0x3d6d8a,0xe0d9c8,0x5d7f55,0xd9a53a,0x6d4a76],LG=[0x2b3444,0x4a4238,0x1f2022,0x6d6a60];
export const somebody=(pose,k=Math.floor(Math.random()*24))=>person(SK[k%4],TP[k%6],LG[(k*3)%4],[0x1c1512,0x4a2f1c,0x8a8580,0x2b1b12][k%4],pose);
function crowd(){const n=lite?9:20,h=(PITCH-ROAD)/2-3.2;for(let k=0;k<6;k++){const m=new T.InstancedMesh(somebody(0,k),walkM(.55),n);m.frustumCulled=false;m.receiveShadow=true;scene.add(m);for(let i=0;i<n;i++){const a=Math.floor(r(-3,4)),b=Math.floor(r(-3,4));people.list.push({m,i,x:a*PITCH,z:b*PITCH,h:h+r(-.3,1.4),d:r(0,400),v:r(1.1,1.7)*(R()<.5?-1:1)})}}}
const _o=new T.Object3D();export function stroll(dt,near){for(const p of people.list){p.d+=p.v*dt;const L=p.h*8,s=((p.d%L)+L)%L,k=Math.floor(s/(p.h*2)),u=s-k*p.h*2-p.h,h=p.h;const[x,z,a]=k===0?[u,-h,Math.PI/2]:k===1?[h,u,0]:k===2?[-u,h,-Math.PI/2]:[-h,-u,Math.PI];_o.position.set(p.x+x,.18,p.z+z);_o.rotation.y=a+(p.v<0?Math.PI:0);_o.updateMatrix();p.m.setMatrixAt(p.i,_o.matrix);p.m.instanceMatrix.needsUpdate=true}}

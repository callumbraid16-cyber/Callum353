// Gorilla bodies: your friends, you (only cameras and mirrors see that one), and your own hands.
// The models are the ones sculpted in Blender for The Ravine (ape.glb and hand.glb).
import {T,V,cl,load,lit,lite,scene,glowDot,wrap,L_SELF} from './core.js';
import {ray} from './world.js';import {mine} from './state.js';
const R='../ravine/';let APE=null,HAND=null;export const HATS={};
// a colour is three digits, 0 to 9: red, green, blue
export const furC=n=>{const d=String(n).padStart(3,'0');return new T.Color().setRGB(+d[0]/9,+d[1]/9,+d[2]/9,T.SRGBColorSpace).multiplyScalar(1.5).addScalar(.012)};
export async function loadApes(gear){const[a,h]=await Promise.all([load(R+(lite?'ape_lite.glb':'ape.glb')),load(R+(lite?'hand_lite.glb':'hand.glb'))]);APE={};a.scene.traverse(o=>{if(o.isMesh){APE[o.name]=o.geometry;if(o.material.map)APE.pic=o.material}});const u=h.scene.userData;HAND={joints:u.joints,parents:u.parents,tip:u.tip};h.scene.traverse(o=>{if(o.isMesh){HAND[o.name]=o.geometry;HAND.pic=o.material}})}
/* fur and skin: the picture holds the colour and your own colour tints the fur (alpha of the vertex colour) more than bare skin */
function apeMat(col,pic,rough=1,glow=.035,near=true){const m=new T.MeshStandardMaterial({vertexColors:true,roughness:rough,color:col});if(pic){m.map=pic.map;if(!lite)m.normalMap=pic.normalMap}lit(m,near?{glow}:{glow,near});const f=m.onBeforeCompile;m.onBeforeCompile=s=>{f(s);if(pic)s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','diffuseColor.rgb=mix(mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.333))),.72)*1.25,diffuseColor.rgb,vColor.a);\n#include <map_fragment>').replace('#include <color_fragment>','diffuseColor.rgb*=vColor.rgb;')};m.customProgramCacheKey=()=>'ape'+!!pic;return m}
let mineM=null,cuffM=null;export const paint=()=>{if(mineM){mineM.color.copy(furC(mine.fur));cuffM.color.copy(furC(mine.fur))}};
// a bending hand. The sculpted one is a right hand; the left is its mirror image
export function makeHand(left,own,mat){if(!HAND)return null;if(own&&!mineM){mineM=apeMat(0xffffff,HAND.pic,.62);cuffM=apeMat(0xffffff,HAND.pic,1);paint()}const at=HAND.joints,B=at.map(()=>new T.Bone());B.forEach((b,i)=>{const p=HAND.parents[i],o=p<0?[0,0,0]:at[p];b.position.set(at[i][0]-o[0],at[i][1]-o[1],at[i][2]-o[2]);if(p>=0)B[p].add(b)});
  const m=new T.SkinnedMesh(own?HAND.hand:HAND.handfar,own?mineM:mat);m.add(B[0]);m.updateMatrixWorld(true);m.bind(new T.Skeleton(B));m.frustumCulled=false;m.B=B;m.f=[.12,.12,0];if(own){const c=new T.Mesh(HAND.cuff,cuffM);c.scale.set(.82,.82,.5);c.position.z=.036;m.add(c)}if(left)m.scale.x=-1;return m}
const BEND=[1.25,1.6,1];export function bend(m,f,k){for(let i=0;i<3;i++)m.f[i]+=(f[i]-m.f[i])*k;const[a,g,t]=m.f;for(let q=0;q<2;q++){const c=q?g:a;for(let j=0;j<3;j++)m.B[1+q*3+j].rotation.set(-BEND[j]*c,j?0:(q?-.05:.05)*(1-c)+(q?.1:-.1)*c,0)}m.B[7].rotation.set(-.5*t,-.7*t,.25*t);m.B[8].rotation.set(-.1*t,-.7*t,0);m.B[9].rotation.set(0,-.6*t,0)}

// where the end of the index finger is, however bent it is
export const fingertip=(m,o)=>m.B[3].localToWorld(o.fromArray(HAND.tip).sub(d0.fromArray(HAND.joints[3])));

const DOWN=V(0,-1,0),UPV=V(0,1,0),s0=V(),e0=V(),t0=V(),d0=V(),po=V(),H=V(),yq=new T.Quaternion();
const limb=(o,a,b,len,yw,w=1)=>{d0.copy(b).sub(a);const l=d0.length()||.001;o.position.copy(a);o.quaternion.setFromUnitVectors(DOWN,d0.divideScalar(l)).multiply(yq.setFromAxisAngle(UPV,yw));o.scale.set(w,cl(l/len,.45,2.2),w)};
function tag(n,col){const c=document.createElement('canvas');c.width=512;c.height=96;const x=c.getContext('2d');x.font='700 56px "Barlow Condensed",sans-serif';x.textAlign='center';x.textBaseline='middle';x.lineWidth=10;x.lineJoin='round';x.strokeStyle='#000c';x.strokeText(n,256,50,490);x.fillStyle='#fff';x.fillText(n,256,50,490);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const s=new T.Sprite(new T.SpriteMaterial({map:t,transparent:true,depthWrite:false,fog:true}));s.scale.set(.9,.17,1);return s}
/* flags in a pose: 1 real hands (VR), 2 torch on, 4 recording, 8 ghost, 16 holds something left, 32 right, 64 grabbed, 128 looking into a viewfinder */
export class Ape{
  constructor({name='',fur=0,hat='',self=false,wrong=false}={}){this.name=name;this.fur=fur;this.hat='';this.self=self;this.wrong=wrong;this.p=V();this.q=new T.Quaternion();this.d=V(0,0,-1);this.h=[0,1].map(()=>({p:V(),q:new T.Quaternion()}));this.fl=0;this.by=0;this.ph=0;this.sp=0;this.floor=0;this.ft=0;this.snap=true;this.at=0;this.wear=hat;this.arm=wrong?1.5:1}
  build(){const g=this.g=new T.Group();this.furM=apeMat(furC(this.fur),APE.pic);const paw=apeMat(0xffffff,HAND.pic,.85);paw.color=this.furM.color;const eye=apeMat(this.wrong?0x000000:0xffffff,null,.1);this.mats=[this.furM,paw,eye];this.b={};const add=(n,k)=>{const o=new T.Mesh(APE[n],this.furM);if(!lite)o.castShadow=true;this.b[k]=o;g.add(o)};add('head','head');this.b.head.add(new T.Mesh(APE.eyes,eye));add('torso','torso');for(const i of[0,1]){add('upper','u'+i);add('fore','f'+i);add('leg','l'+i);const h=this.b['h'+i]=makeHand(!i,false,paw);g.add(h)}
    if(this.wrong)for(const s of[-1,1]){const e=glowDot(0xffffff,.012);e.position.set(s*.04,.02,-.135);this.b.head.add(e)}
    this.bulb=glowDot(0xfff0d0,.16);g.add(this.bulb);if(this.name&&!this.self){this.tag=tag(this.name);g.add(this.tag)}scene.add(g);this.dress(this.wear);this.layer()}
  layer(){if(this.self)this.g.traverse(o=>o.layers.set(L_SELF))}
  look(fur,hat){this.fur=fur;this.wear=hat;if(this.g){this.furM.color.copy(furC(fur));this.dress(hat)}}
  dress(h){if(this.hatM)this.b.head.remove(this.hatM);this.hatM=null;this.hat=h;if(h&&HATS[h]){this.hatM=HATS[h].clone();this.b.head.add(this.hatM);this.layer()}}
  // a pose: [flags, head xyz, head quaternion, left hand xyz + quaternion, right hand the same, left index + middle + thumb, right the same]
  set(q,snap){this.T=q;this.fl=q[0]|0;const far=Math.hypot(q[1]-this.p.x,q[2]-this.p.y,q[3]-this.p.z)>6;if(far||snap)this.snap=true}
  tick(dt){if(!this.T)return;if(!this.g){if(!APE||!HAND)return;this.build()}const q=this.T,e=this.snap||this.self?1:Math.min(1,dt*14),B=this.b,ox=this.p.x,oz=this.p.z;this.p.lerp(t0.set(q[1],q[2],q[3]),e);this.q.slerp(yq.set(q[4],q[5],q[6],q[7]).normalize(),e);this.d.set(0,0,-1).applyQuaternion(this.q);for(const i of[0,1]){const k=8+i*7,h=this.h[i];h.p.lerp(t0.set(q[k],q[k+1],q[k+2]),e);h.q.slerp(yq.set(q[k+3],q[k+4],q[k+5],q[k+6]).normalize(),e)}
    const sp=this.snap?0:Math.hypot(this.p.x-ox,this.p.z-oz)/Math.max(dt,.004);this.sp+=(cl(sp,0,9)-this.sp)*Math.min(1,dt*8);const yw=Math.abs(this.d.y)>.97?this.by:Math.atan2(-this.d.x,-this.d.z);if(this.snap)this.by=yw;this.by+=wrap(yw-this.by)*Math.min(1,dt*6);
    if((this.ft-=dt)<0||this.snap){this.ft=.07;const h=ray(this.p,DOWN,2.2);const f=h?h.point.y:this.p.y-1.9;this.floor=this.snap||Math.abs(f-this.floor)>1.2?f:this.floor+(f-this.floor)*.8}this.snap=false;
    const vr=this.fl&1,up=this.p.y-this.floor,air=up>1.6,go=cl(this.sp/3,0,1);this.ph+=this.sp*dt*2.6;const lean=-Math.max(vr?.12:.2+.3*go,Math.acos(cl((up-.56)/.55,.04,1)))*(this.fl&64?.2:1),c=Math.cos(this.by),n=Math.sin(this.by),L=(x,y,z,o)=>o.set(x*c+z*n,y,-x*n+z*c);
    B.head.position.copy(this.p);B.head.quaternion.copy(this.q);if(this.wrong){B.head.quaternion.multiply(yq.setFromAxisAngle(t0.set(0,0,1),.5+.12*Math.sin(this.ph+performance.now()*.0013)));B.head.scale.set(.92,1.16,1)}B.torso.rotation.set(lean,this.by,.04*Math.sin(this.ph)*go,'YXZ');L(0,-.25,.14,B.torso.position).add(this.p);
    for(const i of[0,1]){const s=i?1:-1,hand=B['h'+i],w=Math.sin(this.ph+i*Math.PI),up_=Math.max(0,Math.cos(this.ph+i*Math.PI))*go,has=this.fl&(i?32:16);s0.set(s*.2,-.05,.03).applyEuler(B.torso.rotation).add(B.torso.position);
      if(vr||has){H.copy(this.h[i].p);hand.quaternion.copy(this.h[i].q);bend(hand,has?[.7,.85,.6]:q.length>27?[0,1,2].map(j=>cl(+q[22+i*3+j]||0,0,1)):[.3,.3,.1],.3)}
      else if(this.fl&64){L(s*.35,.4+.15*Math.sin(performance.now()*.02+i*2),-.1,H).add(this.p);hand.quaternion.copy(this.q)}
      else if(air){L(s*.26,-.05+.2*w*go,-.42,H).add(this.p);hand.rotation.set(.7,this.by,0,'YXZ');bend(hand,[.35,.45,.3],.2)}
      else{L(s*.3*this.arm,0,(-.3-w*.26*go)*this.arm,H).add(this.p);H.y=this.floor+.05+up_*.16;hand.rotation.set(-up_*.4,this.by,0,'YXZ');bend(hand,[.55+.3*up_,.6+.3*up_,.2],.2)}
      hand.position.copy(H);t0.set(0,0,.03).applyQuaternion(hand.quaternion);H.add(t0);
      const len=.42*this.arm,fl=.4*this.arm,dd=Math.min(H.distanceTo(s0),len+fl-.004),f=(len*len-fl*fl+dd*dd)/(2*dd),hh=Math.sqrt(Math.max(0,len*len-f*f));d0.copy(H).sub(s0).normalize();L(s*.7,-.15,.75,po);po.addScaledVector(d0,-po.dot(d0)).normalize();e0.copy(s0).addScaledVector(d0,f).addScaledVector(po,hh);const thin=this.wrong?.72:1;limb(B['u'+i],s0,e0,.42,this.by,thin);limb(B['f'+i],e0,H,.4,this.by,thin);
      s0.set(s*.11,-.55,.03).applyEuler(B.torso.rotation).add(B.torso.position);L(s*.15,0,.16+w*.2*go*(air?.4:1),t0).add(this.p);t0.y=Math.max(this.floor+.05,s0.y-.68,Math.min(s0.y-.12,this.floor+.05+up_*.1));if(air||this.fl&64)t0.y=s0.y-.6;limb(B['l'+i],s0,t0,.475,this.by)}
    this.bulb.visible=!!(this.fl&2)&&!(this.fl&8);this.bulb.position.copy(this.d).multiplyScalar(.2).add(this.p);this.bulb.position.y+=.1;if(this.tag){this.tag.position.copy(this.p);this.tag.position.y+=.48}}
  show(v){if(this.g)this.g.visible=v}
  gone(){if(this.g){scene.remove(this.g);this.mats.forEach(m=>m.dispose());if(this.tag){this.tag.material.map.dispose();this.tag.material.dispose()}this.g=null}}}

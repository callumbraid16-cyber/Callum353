// The things that make it feel like you are there: how rooms echo, air in the torch beam, breath, wind, and your own weight.
import {T,V,cl,lerp,rnd,pick,scene,camera,renderer,inVR,lite,quest,U,dot,glowDot} from './core.js';
import {world,ray,blocked,torch,mateTorch,floorAt,gust} from './world.js';import {A,play,room,hear,bedGain} from './audio.js';import {P,VR} from './player.js';import {G} from './state.js';
const _a=V(),_b=V(),_q=new T.Quaternion();

/* ---------- sound: how big the room is, and what is in the way ---------- */
A.wall=p=>{if(!world.bvh)return false;_a.copy(p);_a.y+=.4;const d=_a.distanceTo(P.head);return d>1.6&&blocked(P.head,_a.lerp(P.head,.5/d))};
const DIRS=[];for(let i=0;i<14;i++){const y=1-2*(i+.5)/14,r=Math.sqrt(1-y*y),a=i*2.39996;DIRS.push(V(Math.cos(a)*r,y,Math.sin(a)*r))}
const far=DIRS.map(()=>6);let di=0;
export const space={size:6,open:0};
function measure(){const h=ray(P.head,DIRS[di],30);far[di]=h?h.distance:30;di=(di+1)%DIRS.length;if(di)return;space.open=far.filter(d=>d>=30).length/far.length;space.size=far.reduce((a,d)=>a+Math.min(d,18),0)/far.length;room(space.size,world.map?.outside?Math.max(.55,space.open):space.open)}

/* ---------- a beam of light in the mist: for a torch in your hand, and for a friend's ---------- */
const beamMat=()=>new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{k:{value:0},t:U.time},vertexShader:'varying vec3 p,n,v;void main(){p=position;n=normalize(normalMatrix*normal);vec4 q=modelViewMatrix*vec4(position,1.);v=normalize(-q.xyz);gl_Position=projectionMatrix*q;}',
  fragmentShader:'varying vec3 p,n,v;uniform float k,t;void main(){float d=-p.z/9.,e=abs(dot(normalize(n),normalize(v)));float m=.75+.25*sin(p.x*3.+p.z*1.7+t*.8)*sin(p.y*4.-t*.5+p.z);gl_FragColor=vec4(vec3(1.,.9,.74)*k*m*pow(e,1.8)*pow(1.-d,2.)*smoothstep(0.,.03,d),1.);}'});
const beams=[torch,mateTorch].map(l=>{const g=new T.ConeGeometry(Math.tan(.36)*9,9,28,6,true);g.translate(0,-4.5,0);g.rotateX(Math.PI/2);const m=new T.Mesh(g,beamMat());m.frustumCulled=false;m.renderOrder=5;scene.add(m);return{l,m}});
const Z=V(0,0,-1);

/* ---------- breath you can see in the cold ---------- */
const puffs=[...Array(14)].map(()=>{const s=new T.Sprite(new T.SpriteMaterial({map:dot,transparent:true,opacity:0,depthWrite:false,color:0x9fb0b8}));s.visible=false;scene.add(s);return{s,t:9,v:V()}});let pi=0;
function puff(p,d,k){for(let i=0;i<2;i++){const f=puffs[pi=(pi+1)%puffs.length];f.t=-.12*i;f.k=k;f.s.position.copy(p).addScaledVector(d,.16);f.s.position.y-=.1;f.v.copy(d).multiplyScalar(rnd(.35,.6));f.v.y+=.08;f.s.material.rotation=rnd(6)}}

/* ---------- a soft shadow where feet are, so nobody floats ---------- */
const shadeMat=new T.MeshBasicMaterial({map:dot,color:0,transparent:true,opacity:.75,depthWrite:false,fog:false,polygonOffset:true,polygonOffsetFactor:-2}),shades=[...Array(12)].map(()=>{const m=new T.Mesh(new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),shadeMat);m.visible=false;scene.add(m);return m});

/* ---------- a place is never silent ---------- */
const OUT=[['owl',.8,18],['rustle',.9,9],['crack',.8,15],['rustle',.7,14],['creak',.45,13]],IN=[['groan',.8,16],['drip',.7,6],['drip',.6,9],['clang',.6,20],['drip',.7,7],['door',.35,20]],TOWN=[['clang',.4,20],['door',.35,20],['drip',.6,8],['creak',.5,11],['rustle',.7,11],['groan',.45,20],['owl',.4,30]];let quietT=6;
function ambience(dt){if((quietT-=dt)>0||G.stage==='hub'||!world.map)return;const o=world.map.outside;quietT=o?rnd(5,14):rnd(2.5,9);const[n,g,d]=pick(world.map.hard?TOWN:o?OUT:IN),a=rnd(6.28);play(n,{p:V(P.head.x+Math.cos(a)*d,P.head.y+(n==='owl'||n==='creak'?7:n==='drip'?1.5:0),P.head.z+Math.sin(a)*d),g,r:rnd(.85,1.15),ref:4})}

const bp=V();let near_=5;let hush=0,tired=0,airT=2,expo=1.9;const mateT=new Map(),aim=V(0,0,-1);
export function tick(dt,mates=new Map(),foes=[],stalked=false){if(!world.bvh)return;const on=G.stage!=='hub',out=!!world.map?.outside;
  measure();hear(dt);hush=cl(hush+(stalked?dt*.4:-dt*.12),0,1);if(hush<.5)ambience(dt);   // everything goes quiet when you are being followed
  bedGain('wind',(out?.55+gust.k*1.1:1)*(1-.65*hush));
  // out of breath after a sprint. Only you hear it: monsters do not
  const hard=!P.ghost&&(inVR()?P.speed>3.6:P.run&&P.speed>3)?1:0;tired=cl(tired+(hard?dt*.17:-dt*.13),0,1);
  if((airT-=dt)<0&&!P.ghost){airT=lerp(3.6,.95,tired);if(on&&out)puff(P.head,P.dir,.45+tired*.5);if(tired>.35)play('pant',{g:.1+.32*tired,r:.92+.25*tired})}
  if(out)for(const[u,m]of mates)if(!m.ghost&&m.g?.visible!==false&&m.p.distanceTo(P.head)<14){const t=(mateT.get(u)??1)-dt;mateT.set(u,t<0?rnd(2,3.4):t);if(t<0)puff(m.p,_a.copy(Z).applyQuaternion(m.q),1)}
  for(const f of puffs){f.t+=dt;const k=f.t/1.7;f.s.visible=f.t>0&&k<1;if(!f.s.visible)continue;f.s.position.addScaledVector(f.v,dt);f.v.multiplyScalar(Math.exp(-dt*1.6));f.s.scale.setScalar(.1+k*.5);f.s.material.opacity=f.k*.16*Math.sin(Math.min(1,k*4)*1.57)*(1-k)}
  // the torch is held, not bolted on: it follows your head a moment late
  if(!inVR()){aim.lerp(P.dir,1-Math.exp(-dt*15)).normalize();const w=U.time.value,s=.004+.012*Math.min(1,P.speed/5);torch.target.position.copy(aim).multiplyScalar(6).add(torch.position);torch.target.position.x+=Math.sin(w*(P.run?11:5))*s*6;torch.target.position.y+=Math.cos(w*(P.run?22:7))*s*4}
  for(const{l,m}of beams){const mine=l===torch,k=l.intensity>1&&on&&(!mine||inVR()&&VR.of(0)&&!P.hands[0].held)?1:0;m.visible=!!k;if(!k)continue;m.position.copy(l.position);m.quaternion.setFromUnitVectors(Z,_a.copy(l.target.position).sub(l.position).normalize());m.material.uniforms.k.value=(out?.17:.11)*Math.min(1,l.intensity/25)}
  // where the beam lands: close walls are not burnt white, and some of that light comes back off them
  if(torch.intensity>1){const b=_b.copy(torch.target.position).sub(torch.position).normalize(),h=ray(torch.position,b,14),d=h?h.distance:14;near_+=(d-near_)*Math.min(1,dt*9);torch.intensity*=.3+.7*cl((near_-.4)/4.5,0,1);if(h){bp.copy(h.point).addScaledVector(b,-.35);U.bncP.value.lerp(bp,U.bncP.value.distanceTo(bp)>4?1:Math.min(1,dt*14))}const k=h?torch.intensity*.011/(1+near_*near_*.05):0;U.bncK.value.setRGB(k,k*.88,k*.7)}else U.bncK.value.setRGB(0,0,0);
  U.beamP.value.copy(torch.position);U.beamD.value.copy(torch.target.position).sub(torch.position).normalize();U.beamK.value=torch.intensity/30;
  // eyes get used to the dark slowly, and to light quickly
  const want=on&&torch.intensity<2&&!P.ghost?2.7:1.9;expo+=(want-expo)*(1-Math.exp(-dt*(want>expo?.45:4)));renderer.toneMappingExposure=expo;
  let n=0;const shade=(p,r,h)=>{if(n>=shades.length||p.distanceTo(P.head)>18)return;const y=floorAt(p.x,p.y+.3,p.z,h+.3);if(y===null)return;const s=shades[n++];s.visible=true;s.position.set(p.x,y+.015,p.z);s.scale.setScalar(r*(1-.55*cl((p.y-y)/h,0,1)))};
  for(const m of mates.values())if(!m.ghost)shade(m.p,1.5,2.6);for(const m of foes)if(m.on&&!m.hidden&&!['wait','fed','hang'].includes(m.st))shade(m.p,1.9,2.6);for(;n<shades.length;n++)shades[n].visible=false}

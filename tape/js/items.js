// The gear: picking it up, stowing it, throwing it, and what each thing does. Everyone in a room sees the same items:
// whoever touched one last owns it and tells the others when it changes.
import {T,V,cl,load,lit,scene,inVR,glowDot,rnd,camera,UP,U,screen} from './core.js';
import {world,cast,S,near,ray,flares,floorAt,blocked} from './world.js';
import {play} from './audio.js';import {P,VR} from './player.js';import {G,net,ui,both} from './state.js';import {HATS} from './apes.js';
export const TYPES={cam:{name:'Camcorder',heavy:1,r:.1},boom:{name:'Boom mic',heavy:.6,r:.06},flare:{name:'Flare',heavy:0,r:.03},flash:{name:'Flashbulb',heavy:0,r:.06},sensor:{name:'Motion sensor',heavy:0,r:.05},radio:{name:'Walkie-talkie',heavy:0,r:.05},tripod:{name:'Tripod',heavy:.5,r:.08},grapple:{name:'Grapple gun',heavy:0,r:.05},tracker:{name:'Motion tracker',heavy:0,r:.06},trap:{name:'Bear trap',heavy:.5,r:.03},decoy:{name:'Wind-up monkey',heavy:0,r:.03},glow:{name:'Glow stick',heavy:0,r:.02},medkit:{name:'Defibrillator',heavy:.3,r:.095},drink:{name:'Bananade',heavy:0,r:.068},lamp:{name:'Work light',heavy:.3,r:.085},
  bangers:{name:'Firecrackers',heavy:0,r:.045},rocket:{name:'Sky rocket',heavy:0,r:.035},peel:{name:'Banana peel',heavy:0,r:.02},salt:{name:'Salt',heavy:0,r:.02},spring:{name:'Spring pad',heavy:.3,r:.02},umbrella:{name:'Umbrella',heavy:0,r:.05},horn:{name:'Air horn',heavy:0,r:.05},box:{name:'Cardboard box',heavy:.2,r:.3}};
/* the free table fills up to this many every night, whatever you lost */
export const FREE={bangers:2,rocket:2,peel:2,salt:1,spring:1,umbrella:1,horn:1,box:1,glow:2,sensor:1,tripod:1};
const TIP={bangers:'Light them and throw them. Monsters come to look, then get blasted.',rocket:'Fire it outside. It lights up everything for 20 seconds.',peel:'Drop it behind you. Monsters slip on it.',salt:'Pour a circle and stand in it. Nothing can touch you for 30 seconds.',spring:'Put it down and step on it to fly up.',umbrella:'Open it to float down slowly. It also stops one Canopy Lurker.',horn:'Three blasts. Each one stuns monsters close by.',box:'Get in and keep still. They cannot find you.'},told=new Set();
const tip=it=>{if(TIP[it.type]&&!told.has(it.type)){told.add(it.type);ui.say(TIP[it.type],4.5)}};
const LAYS=['trap','peel','spring','salt'];
export const items=new Map(),models={},belt=[null,null,null,null];export let sel=0;const _a=V(),_b=V(),_q=new T.Quaternion(),_e=new T.Euler();let n=0;
const LOOSE=0,LEFT=1,RIGHT=2,STOWED=3,STUCK=4,MOUNT=5;export const ST={LOOSE,LEFT,RIGHT,STOWED,STUCK,MOUNT};
// a television with nothing on
const snow=new T.ShaderMaterial({uniforms:{uT:U.time},vertexShader:'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float uT;varying vec3 vP;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}void main(){vec2 q=floor(vP.xy*140.);float n=h(q+fract(floor(uT*18.)*.137)*91.),b=smoothstep(.8,1.,sin(vP.y*7.-uT*2.));gl_FragColor=vec4(vec3(.34,.4,.45)*(n*.9+.12+b*.35),1.);}'});
/* the models, all in one file made by tools/gear.py */
export async function loadGear(){const g=await load('./gear.glb');for(const o of[...g.scene.children]){const k=o.name.split('-')[0];const m=o.material;if(!m.userData.lit){m.side=T.FrontSide;if(k==='boxin'){o.material=new T.MeshBasicMaterial({color:0x120b05,fog:false})}else if(k==='odd_tvs'&&m.name.startsWith('glow')){o.material=snow}else if(m.name.startsWith('glow')){m.emissive.copy(m.color).multiplyScalar(2);m.userData.lit=true}else{const c=m.color,l=Math.max(c.r,c.g,c.b);if(l<.05&&!m.map)c.addScalar(.05-l);lit(m,{glow:.05})}}(models[k]??=new T.Group()).add(o)}for(const k in models)if(k.startsWith('hat_'))HATS[k.slice(4)]=models[k]}
export const newId=()=>net.id().slice(0,4)+(++n).toString(36)+Math.floor(Math.random()*1296).toString(36);
export function make(type,p,q,id=newId(),st=LOOSE){if(items.has(id))drop_(items.get(id));const m=models[type].clone(),it={id,type,m,p:V().copy(p),q:new T.Quaternion(),v:V(),st,own:'',heavy:TYPES[type].heavy,r:TYPES[type].r,rest:st===LOOSE?1:0,d:type==='cam'?{bat:1,tape:0,rec:false}:type==='flare'?{left:40,lit:false}:type==='radio'?{tx:false}:type==='trap'?{set:false}:type==='decoy'?{left:0}:type==='glow'?{left:300,lit:false}:type==='lamp'?{on:false,bat:1}:type==='bangers'?{lit:false,left:4}:type==='salt'?{set:false,left:30}:type==='peel'||type==='spring'?{set:false}:type==='umbrella'||type==='box'?{on:false}:type==='horn'?{cd:0,n:3}:{cd:0}};if(q)it.q.copy(q);
  if(type==='cam'){it.lens=models.lens.clone();it.lens.visible=false;m.add(it.lens)}if(type==='trap'){it.jaws=[0,1].map(i=>{const j=models.trapjaw.clone(),h=new T.Group();h.add(j);h.rotation.y=i*Math.PI;h.position.y=.02;m.add(h);return j})}
  if(type==='umbrella'){it.open=models.umbopen.clone();it.shut=models.umbshut.clone();m.add(it.open,it.shut)}if(type==='salt'){it.ring=models.saltring.clone();it.ring.visible=false;m.add(it.ring)}if(type==='box'){it.out=m.children.slice();it.in_=models.boxin.clone();it.in_.visible=false;m.add(it.in_)}
  if(type==='tracker'){it.scr=screen(.1,.1,128,{bright:1.3});it.scr.m.geometry=new T.CircleGeometry(.05,24);it.scr.m.position.set(0,.004,.0275);m.add(it.scr.m)}scene.add(m);items.set(id,it);return it}
export function drop_(it){scene.remove(it.m);items.delete(it.id);for(const h of P.hands)if(h.held===it)h.held=null;const b=belt.indexOf(it);if(b>=0)belt[b]=null;it.glow&&scene.remove(it.glow);it.gone=true}
export function clear(){for(const it of[...items.values()])drop_(it)}
/* telling friends */
const R=v=>Math.round(v*1000)/1000;export const pack=it=>[it.id,it.type,it.st,R(it.p.x),R(it.p.y),R(it.p.z),R(it.q.x),R(it.q.y),R(it.q.z),R(it.q.w),R(it.v.x),R(it.v.y),R(it.v.z),it.own,it.d,it.on||''];
export const tell=it=>net.send({t:'it',l:[pack(it)]});
const okNum=a=>a.every(Number.isFinite);
export function unpack(a){if(!Array.isArray(a)||typeof a[0]!=='string'||!TYPES[a[1]]||!okNum(a.slice(2,13)))return;let it=items.get(a[0]);if(!it){if(items.size>95)return;it=make(a[1],V(),null,a[0])}
  for(const h of P.hands)if(h.held===it)h.held=null;const b=belt.indexOf(it);if(b>=0)belt[b]=null;               // somebody took it out of your hands
  it.st=a[2];it.p.set(a[3],a[4],a[5]);it.q.set(a[6],a[7],a[8],a[9]).normalize();it.v.set(a[10],a[11],a[12]);it.own=String(a[13]||'');it.on=String(a[15]||'');it.rest=0;const d=a[14]||{};for(const k in it.d)if(typeof d[k]===typeof it.d[k])it.d[k]=d[k]}
net.on.it=d=>{if(Array.isArray(d.l))d.l.slice(0,95).forEach(unpack)};net.on.gone=d=>{const it=items.get(d.id);if(it)drop_(it)};
export const vanish=it=>{net.send({t:'gone',id:it.id});drop_(it)};

/* ---------- hands and belt ---------- */
export const held=t=>P.hands.map(h=>h.held).find(i=>i&&(!t||i.type===t))||null;
export const carried=()=>[...new Set([...P.hands.map(h=>h.held),...belt].filter(Boolean))];
function into(it,hand){if((it.st===LEFT||it.st===RIGHT)&&it.own!==net.id())return false;it.st=1+hand;it.own=net.id();it.on='';it.rest=0;P.hands[hand].held=it;play('grab',{g:.5});tell(it);if(inVR())tip(it);return true}
export function take(it){ // keys and thumbs: into the first free slot
  let s=belt[sel]?belt.indexOf(null):sel;if(s<0){ui.say('Your hands are full. Q throws what you hold.',2);play('no',{g:.3});return false}belt[s]=it;it.st=STOWED;it.own=net.id();it.on='';if(it.type==='cam'||s===sel)choose(s,true);else{play('grab',{g:.4});tell(it)}tip(it);return true}
export function choose(s,now){if(inVR())return;const o=P.hands[1].held;if(s===sel&&!now&&o)return;if(o&&o!==belt[s]){o.st=STOWED;if(o.d.rec)record(o,false);tell(o)}sel=s;P.hands[1].held=null;if(belt[s])into(belt[s],1)}
export function release(hand,v){const it=P.hands[hand].held;if(!it)return;P.hands[hand].held=null;const b=belt.indexOf(it);if(b>=0)belt[b]=null;it.st=LOOSE;it.rest=0;it.v.copy(v);it.own=net.id();
  // a camera let go of beside a tripod sits down on it
  if(it.type==='cam'){const t=nearTripod(it.p,.4);if(t&&v.length()<2.5)return mount(it,t,it.q)}
  play(v.length()>4?'drop':'grab',{p:it.p,g:.5});tell(it)}
export const toss=()=>{const it=P.hands[1].held;if(!it)return;it.p.copy(P.hands[1].p);release(1,_b.copy(P.dir).multiplyScalar(it.type==='tripod'?2.5:9.5).add(P.vel).add(V(0,2.2,0)))};
export const dropAll=()=>{for(const it of carried()){for(const h of P.hands)if(h.held===it)h.held=null;const b=belt.indexOf(it);if(b>=0)belt[b]=null;it.p.copy(P.head).add(V(rnd(-.3,.3),-.2,rnd(-.3,.3)));it.st=LOOSE;it.rest=0;it.v.set(rnd(-1,1),1,rnd(-1,1));tell(it)}};
export const nearTripod=(p,r)=>[...items.values()].find(t=>t.type==='tripod'&&t.st===STUCK&&t.p.distanceTo(p)<r&&![...items.values()].some(c=>c.st===MOUNT&&c.on===t.id));
export function mount(cam,t,q){for(const h of P.hands)if(h.held===cam)h.held=null;const b=belt.indexOf(cam);if(b>=0)belt[b]=null;cam.st=MOUNT;cam.on=t.id;cam.own=net.id();_e.setFromQuaternion(q,'YXZ');_e.z=0;_e.x=cl(_e.x,-.5,.5);cam.q.setFromEuler(_e);cam.p.copy(t.p).add(_a.set(0,.075,0));play('click',{p:cam.p});tell(cam);ui.say(cam.d.rec?'It is filming on its own.':'Press record, then leave it to film on its own.',3)}
// nearest thing you could pick up. In VR by your hand; otherwise what you look at
export function reachable(p,dir,r=2.4){let best=null,bd=1e9;for(const it of items.values()){if(it.st===LEFT||it.st===RIGHT||it.st===STOWED)continue;_a.copy(it.p).sub(p);const d=_a.length();if(d>r)continue;let s=d;if(dir){const c=_a.normalize().dot(dir);if(d>.5&&c<.86)continue;s=d*(1.6-c)}if(s<bd&&!(d>.6&&blocked(p,_b.copy(it.p).setY(it.p.y+.06)))){bd=s;best=it}}return best}
/* VR: squeeze to take, let go to drop. The belt is at your hips and shoulders */
const beltAt=(i,o)=>{const y=Math.atan2(-P.dir.x,-P.dir.z),s=i%2?1:-1,c=Math.cos(y),z=Math.sin(y),x=s*(i<2?.24:.2),f=i<2?-.02:.1;return o.set(P.head.x+x*c+f*z,P.head.y-(i<2?.52:.12),P.head.z-x*z+f*c)};
export function vrGrip(hand,down,was){const h=P.hands[hand],other=P.hands[1-hand];
  if(down&&!was){if(other.held?.type==='cam'&&h.p.distanceTo(_a.copy(other.held.p))<.34){P.two=true;P.lead=1-hand;VR.buzz(hand,.3,20);return}
    for(let i=0;i<4;i++)if(belt[i]&&h.p.distanceTo(beltAt(i,_a))<.2){const it=belt[i];belt[i]=null;into(it,hand);VR.buzz(hand);return}
    const it=reachable(h.p,null,.32);if(it&&into(it,hand))VR.buzz(hand)}
  if(!down&&was){if(P.two&&P.lead!==hand){P.two=false;return}if(P.two&&P.lead===hand&&h.held){const it=h.held;P.two=false;h.held=null;into(it,1-hand);return}   // hand it over
    if(h.held){for(let i=0;i<4;i++)if(!belt[i]&&h.held.type!=='boom'&&h.p.distanceTo(beltAt(i,_a))<.2){const it=h.held;h.held=null;if(it.d.rec)record(it,false);belt[i]=it;it.st=STOWED;it.own=net.id();tell(it);VR.buzz(hand,.6,40);return}release(hand,_b.copy(h.v).multiplyScalar(1.35))}}}

/* ---------- using them ---------- */
export let record=(it,on)=>{if(!it||it.d.rec===on)return;if(on&&(it.d.bat<=0||it.d.tape>=1)){play('no',{g:.4});ui.say(it.d.bat<=0?'The battery is flat. Upload it at the van to swap in a fresh one.':'The tape is full. Upload it at the van.',3);return}it.d.rec=on;play(on?'rec':'stop',{g:.45});tell(it)};
/* what main.js does for us, because it knows about friends */
export const on={medkit(){}};
export function use(hand){const it=P.hands[hand].held;if(!it)return false;if(G.stage==='hub'&&['flare','glow','drink','medkit','decoy','bangers','rocket','salt'].includes(it.type)){ui.say('Save it for tonight.',2);play('no',{g:.3});return true}if(it.type==='cam')record(it,!it.d.rec);
  else if(it.type==='flare'){if(!it.d.lit){it.d.lit=true;tell(it);both({t:'burn',k:'flare',p:it.p.toArray(),d:P.dir.toArray()});if(!inVR())ui.say('Q throws it.',2)}}
  else if(it.type==='flash'){if(it.d.cd>0){play('no',{g:.3});return true}it.d.cd=7;play('charge',{g:.25});_a.set(0,0,-1).applyQuaternion(it.q);both({t:'burn',k:'flash',p:it.p.toArray(),d:_a.toArray()})}
  else if(it.type==='sensor'||it.type==='tripod'||LAYS.includes(it.type)){if(!inVR()){release(hand,_b.copy(P.dir).multiplyScalar(2.2))}}
  else if(it.type==='radio')talk(true);
  else if(it.type==='grapple'){if(it.d.cd>0){play('no',{g:.3});return true}const d=inVR()?_a.set(0,0,-1).applyQuaternion(it.q).clone():P.dir.clone(),h=ray(inVR()?it.p:P.head,d,24);it.d.cd=1.2;play('ignite',{p:it.p,g:.5,r:2});if(!h||P.grab){ui.say('Nothing to hook. It reaches 24 metres.',2);return true}it.d.cd=3;P.hook={p:h.point.clone(),t:0,n:(h.face?.normal||UP).clone()};both({t:'rope',p:h.point.toArray(),h:hand})}
  else if(it.type==='glow'){if(!it.d.lit){it.d.lit=true;play('crunch',{p:it.p,g:.25,r:1.8});tell(it);if(!inVR())ui.say('Q throws it.',2)}}
  else if(it.type==='decoy'){if(it.d.left<=0){it.d.left=30;play('click',{p:it.p,g:.8});tell(it);ui.say(inVR()?'It is wound up. Throw it!':'It is wound up. Q throws it!',2.5)}}
  else if(it.type==='lamp'){if(it.d.bat<=0){ui.say('The work light is flat. It charges back at the garage.',2.5);play('no',{g:.3})}else{it.d.on=!it.d.on;play('click',{p:it.p,g:.6});tell(it)}}
  else if(it.type==='drink'){P.boost=25;play('gurgle',{g:.7,r:1.7});vanish(it);ui.say('You are very fast for 25 seconds.',3)}
  else if(it.type==='bangers'){if(!it.d.lit){it.d.lit=true;play('ignite',{p:it.p,g:.5,r:1.8});tell(it);ui.say(inVR()?'Throw them!':'Q throws them!',2)}}
  else if(it.type==='rocket'){both({t:'sky',p:it.p.toArray()});vanish(it)}
  else if(it.type==='umbrella'||it.type==='box'){it.d.on=!it.d.on;play(it.type==='box'?'wood':'grab',{p:it.p,g:.7,r:it.type==='box'?.7:1.5});tell(it)}
  else if(it.type==='horn'){if(it.d.cd>0||it.d.n<1){play('no',{g:.3});if(it.d.n<1)ui.say('The air horn is empty. There is a full one at the garage tomorrow.',2.5);return true}it.d.cd=1.6;if(G.stage!=='hub'){it.d.n--;P.noise(1)}tell(it);both({t:'horn',p:it.p.toArray()})}
  else if(it.type==='medkit')on.medkit(it);
  return true}
/* what the free things do to the world. Monsters ask these questions, on the leader's machine */
const holds=(u,t)=>[...items.values()].find(i=>i.type===t&&i.d.on&&i.own===u&&(i.st===LEFT||i.st===RIGHT));
export const cover=u=>holds(u,'umbrella'),hid=u=>(holds(u,'box')?.still||0)>.8;
export const salted=p=>{for(const s of items.values())if(s.type==='salt'&&s.d.set&&s.st===STUCK&&Math.hypot(p.x-s.p.x,p.z-s.p.z)<1.65&&Math.abs(p.y-s.p.y)<2.6)return true;return false};
const skies=[];export const skyLit=p=>skies.some(s=>s.t>1&&s.p.distanceTo(p)<34&&!blocked(s.p,p));
net.on.sky=d=>{if(!Array.isArray(d.p)||d.p.length<3||!okNum(d.p)||skies.length>4)return;const p=V().fromArray(d.p),h=ray(p,UP,20),g=glowDot(0xffe0b0,.6);scene.add(g);skies.push({p,y:p.y,top:p.y+Math.max(.2,(h?h.distance:20)-.8),t:0,g,s:play('hiss',{p,g:1.2,r:1.5,ref:8,loop:true})})};
function sky(dt,shine){for(const s of[...skies]){s.t+=dt;if(s.t<1){s.p.y=s.y+(s.top-s.y)*(1-(1-s.t)**2);s.s?.at(s.p)}else{if(!s.b){s.b=true;s.s?.stop();play('bang',{p:s.p.clone(),g:2,r:.6,ref:14})}s.p.y-=dt*.28}const k=s.t<1?.25:Math.min(1,(21-s.t)/3)*(.92+.08*Math.sin(s.t*31)),high=s.top-s.y>7;s.g.position.copy(s.p);s.g.scale.setScalar(s.t<1?.7:3.2*k);shine(-1,s.p,0xffd9a8,k*(high?620:40),high?80:26);if(s.t>21||s.at&&s.at!==G.stage){s.s?.stop();scene.remove(s.g);skies.splice(skies.indexOf(s),1)}s.at??=G.stage}}
net.on.boing=d=>{const it=items.get(d.id);if(it){it.hop=1;play('spring',{p:it.p,g:1})}};
/* walkie-talkies: hold the button on one you carry */
let cant=()=>false;export const setCant=f=>cant=f;export const radio=()=>held('radio')||belt.find(i=>i?.type==='radio')||null;
export function talk(on){const it=radio();if(!it||!!it.d.tx===on||on&&cant())return;it.d.tx=on;play(on?'key':'roger',{g:.35});tell(it)}
/* ropes you and your friends are hanging from */
const ropes=new Map(),ropeM=new T.MeshStandardMaterial({color:0x8a7a5a,roughness:.9}),ropeG=new T.CylinderGeometry(.008,.008,1,5).translate(0,.5,0);
net.on.rope=(d,f)=>{if(!Array.isArray(d.p)||d.p.length<3||!okNum(d.p))return;let r=ropes.get(f);if(!r){r={g:new T.Mesh(ropeG,ropeM),k:models.hook.clone()};scene.add(r.g,r.k);ropes.set(f,r)}r.p=V().fromArray(d.p);r.h=d.h?1:0;r.t=2.6;r.g.visible=r.k.visible=true;play('drop',{p:r.p,g:.9,r:1.5})};
function rope(dt,mates){for(const[u,r]of ropes){if(!(r.t>0))continue;r.t-=dt;const a=u===net.id()?(P.hook?P:null):mates.get(u);if(!a||r.t<=0||a.ghost){r.t=0;r.g.visible=r.k.visible=false;continue}const p=u===net.id()?P.hands[r.h].p:a.h[r.h].p;_a.copy(r.p).sub(p);const l=_a.length();if(u!==net.id()&&l<1.7)r.t=0;_a.divideScalar(l||1);r.g.position.copy(p);r.g.quaternion.setFromUnitVectors(UP,_a);r.g.scale.set(1,l,1);r.k.position.copy(r.p).addScaledVector(_a,-.1);r.k.quaternion.copy(r.g.quaternion)}}
/* the tracker: anything that hunts, seen from above, with you in the middle */
function sweep(it,foes,mates){const me=_a.set(0,0,-1).applyQuaternion(it.q),y=Math.atan2(-me.x,-me.z),c=Math.cos(y),s=Math.sin(y),dots=[];let near=99;for(const f of foes){if(!f.on||f.st==='wait'||f.st==='fed')continue;const x=f.p.x-it.p.x,z=f.p.z-it.p.z,d=Math.hypot(x,z);if(d<24){near=Math.min(near,d);dots.push([(x*c-z*s)/24,(x*s+z*c)/24])}}
  const k=U.time.value*1.1%1;it.scr.draw((g,w,h)=>{g.fillStyle='#03160c';g.fillRect(0,0,w,h);g.strokeStyle='#1d7a48';g.lineWidth=2;for(const r of[.33,.66,.97]){g.beginPath();g.arc(w/2,h/2,r*w/2,0,7);g.stroke()}g.strokeStyle='#6dffb0';g.globalAlpha=1-k;g.beginPath();g.arc(w/2,h/2,k*w/2,0,7);g.stroke();g.globalAlpha=1;g.fillStyle='#8dffb8';g.beginPath();g.moveTo(w/2,h/2-6);g.lineTo(w/2+4,h/2+5);g.lineTo(w/2-4,h/2+5);g.fill();for(const[x,z]of dots){g.fillStyle='#ff4a30';g.beginPath();g.arc(w/2+x*w/2,h/2+z*h/2,6.5,0,7);g.fill()}if(near<99){g.font='400 26px VT323,monospace';g.textAlign='center';g.fillStyle='#ffd0c0';g.fillText(Math.round(near)+'m',w/2,h-14)}});return near}
export const pop={t:0,p:V(),k:''};
net.on.burn=d=>{if(!Array.isArray(d.p)||!Array.isArray(d.d)||!okNum([...d.p,...d.d]))return;pop.p.fromArray(d.p);pop.k=d.k;pop.t=d.k==='flash'?.28:.35;play(d.k==='flash'?'flash':d.k==='bang'?'bang':'ignite',{p:pop.p,g:d.k==='bang'?2.2:1.3,r:d.k==='bang'?.6:1,ref:6});onBurn(d.k,pop.p.clone(),V().fromArray(d.d).normalize())};
export let onBurn=()=>{};export const setBurn=f=>onBurn=f;
/* lights that are not what they look like (the Angler) */
export const bait=[];
export const lit_=()=>[...items.values()].filter(i=>i.type==='flare'&&i.d.lit),lamps=()=>[...items.values()].filter(i=>i.type==='lamp'&&i.d.on&&i.st!==STOWED),toys=()=>[...items.values()].filter(i=>(i.type==='decoy'&&i.d.left>0||i.type==='bangers'&&i.d.lit)&&i.st===LOOSE);
net.on.smash=d=>{const it=items.get(d.id);if(it){play('crunch',{p:it.p,g:1.5});play('tear',{p:it.p,g:.8,r:1.5});drop_(it)}};

/* ---------- every frame ---------- */
const off=V(),GRAV=9.8;let beepT=0;
export function tick(dt,mates,foes){let L=0;const me=net.id(),want=[],shine=(pr,p,c,i,d,y=0)=>want.push({pr:pr*1000+p.distanceTo(P.head),p,c,i,d,y});rope(dt,mates);sky(dt,shine);P.glide=false;
  for(const it of[...items.values()]){const mine=it.own===me;if(!mine&&(it.st===LEFT||it.st===RIGHT||it.st===STOWED)&&!mates.has(it.own)){it.st=LOOSE;it.rest=0;it.v.set(0,0,0);it.d.rec=false}const h=it.st===LEFT?0:it.st===RIGHT?1:-1;
    if(h>=0){const H=mine?P.hands[h]:mates.get(it.own)?.h[h];if(H){it.p.copy(H.p);if(mine){if(P.two&&P.lead===h){it.q.slerp(H.aim,Math.min(1,dt*7));const o=P.hands[1-h].p;_a.copy(o).sub(H.p)}else if(inVR())it.q.slerp(H.aim,Math.min(1,dt*30));else it.q.copy(H.aim)}else it.q.copy(H.q)}}
    else if(it.st===STOWED){const i=belt.indexOf(it);it.m.visible=mine&&inVR()&&i>=0;if(i>=0&&mine){beltAt(i,it.p);it.q.setFromAxisAngle(UP,Math.atan2(-P.dir.x,-P.dir.z))}else if(mates.get(it.own))it.p.copy(mates.get(it.own).p)}
    else if(it.st===MOUNT){const t=items.get(it.on);if(!t||t.st!==STUCK){it.st=LOOSE;it.rest=0;it.v.set(0,0,0)}}
    else if(it.st===LOOSE&&it.rest<1&&world.bvh){it.v.y-=GRAV*dt;_a.copy(it.v).multiplyScalar(dt);if(cast(it.p,_a,it.r)){const hit=S.n.clone(),v=it.v.dot(hit);it.p.copy(S.p);
          if(it.type==='sensor'&&v<0){it.st=STUCK;it.q.setFromUnitVectors(UP,hit);play('click',{p:it.p});if(mine)tell(it)}
          else{if(v<0){if(v<-1.5){play('stone',{p:it.p,g:cl(-v/8,.1,.9)});if(mine)P.noise(cl(-v/10,.1,.7),it.p)}it.v.addScaledVector(hit,-1.36*v)}it.v.multiplyScalar(hit.y>.5?.72:.9);if(it.v.length()<.5&&hit.y>.4){it.rest=1;it.v.set(0,0,0);
            if(it.type==='tripod'){it.st=STUCK;const f=floorAt(it.p.x,it.p.y+.1,it.p.z,3);it.p.y=(f??it.p.y)+1;it.q.identity()}else if(LAYS.includes(it.type)){it.st=STUCK;it.d.set=true;play('click',{p:it.p,g:1});it.q.setFromAxisAngle(UP,new T.Euler().setFromQuaternion(it.q,'YXZ').y)}else if(it.type!=='flare'&&it.type!=='glow'&&it.type!=='bangers')it.q.setFromAxisAngle(UP,new T.Euler().setFromQuaternion(it.q,'YXZ').y);if(mine)tell(it)}}}else{it.p.add(_a);if(it.v.length()>2&&it.type!=='tripod')it.q.multiply(_q.setFromAxisAngle(_b.set(1,0,0),-dt*6))}
        if(it.p.y<-30||world.map.outside&&it.p.y<-12){const s=world.spots.van;it.p.set(s.p[0],s.p[1]+1,s.p[2]);it.v.set(0,0,0)}}
    if(it.st!==STOWED)it.m.visible=true;it.m.position.copy(it.p);it.m.quaternion.copy(it.q);
    if(it.d.cd>0)it.d.cd-=dt;
    if(it.type==='radio'){if(it.d.tx&&(h<0&&it.st!==STOWED||mine&&P.ghost)){it.d.tx=false;if(mine)tell(it)}it.led??=it.m.add(glowDot(0xffffff,.05))&&it.m.children.at(-1);it.led.position.set(-.024,.055,.021);it.led.visible=it.d.tx||it.rx>0;it.led.material.color.setHex(it.d.tx?0xff3020:0x40ff70);if(it.rx>0)it.rx-=dt}
    if(it.type==='flare'&&it.d.lit){it.d.left-=dt;it.glow??=scene.add(glowDot(0xff7040,.9))&&scene.children.at(-1);it.glow.position.copy(it.p).add(_a.set(0,.12,0).applyQuaternion(_q.setFromAxisAngle(_b.set(1,0,0),-Math.PI/2).premultiply(it.q)));it.glow.scale.setScalar(.6+Math.random()*.35);if(!it.snd)it.snd=play('hiss',{p:it.p,g:.35,loop:true})||null;it.snd?.at(it.p);shine(0,it.p,0xff5a30,(22+Math.random()*9)*Math.min(1,it.d.left/4),22,.25);if(it.d.left<=0){it.snd?.stop();if(mine)vanish(it)}}
    if(it.type==='sensor'&&it.st===STUCK&&(it.d.cd<=0)){const m=foes.find(f=>f.on&&f.p.distanceTo(it.p)<9);if(m){it.d.cd=cl(m.p.distanceTo(it.p)*.11,.18,1);play('beep',{p:it.p,g:.9,ref:7});it.blink??=it.m.add(glowDot(0xff3020,.4))&&it.m.children.at(-1);it.blink.position.set(0,.08,0);it.blinkT=.12}else it.d.cd=.3}if(it.blink){it.blinkT-=dt;it.blink.visible=it.blinkT>0}
    if(it.type!=='trap'&&it.d.set&&it.st!==STUCK)it.d.set=false;
    if(it.ring){it.ring.visible=it.d.set&&G.stage!=='hub';if(it.ring.visible){it.d.left-=dt;if(it.d.left<4)it.ring.visible=it.d.left%.4>.15;if(it.d.left<=0&&mine){ui.say('The salt has blown away!',2.5);vanish(it)}}}
    if(it.type==='spring'){it.hop=Math.max(0,(it.hop||0)-dt*2.5);it.m.scale.set(1,1+.9*it.hop*Math.abs(Math.sin(it.hop*9)),1);if(it.d.set&&!P.ghost&&!P.grab&&!(it.hop>.4)&&P.vel.y<1&&Math.hypot(P.head.x-it.p.x,P.head.z-it.p.z)<.42&&P.head.y-it.p.y<1.5&&P.head.y>it.p.y){P.vel.y=11;P.vel.x*=1.25;P.vel.z*=1.25;P.grounded=false;both({t:'boing',id:it.id});P.noise(.5,it.p)}}
    if(it.open){if(h<0)it.d.on=false;it.open.visible=it.d.on;it.shut.visible=!it.d.on;if(mine&&it.d.on)P.glide=true}
    if(it.in_){if(h<0)it.d.on=false;const me=mine&&it.d.on,H=it.d.on?mine?P.head:mates.get(it.own)?.p:null;for(const o of it.out)o.visible=!me;it.in_.visible=me;it.m.scale.setScalar(it.d.on?1:h<0?.6:.45);if(H){const s=it.at?it.at.distanceTo(H)/Math.max(dt,.001):9;(it.at??=V()).copy(H);it.spd=(it.spd??2)+(s-(it.spd??2))*Math.min(1,dt*6);it.still=it.spd<.35?(it.still||0)+dt:0;it.p.copy(H);const f=mine?P.dir:_a.set(0,0,-1).applyQuaternion(mates.get(it.own).q);if(Math.hypot(f.x,f.z)>.05)it.q.setFromAxisAngle(UP,Math.atan2(-f.x,-f.z));it.m.position.copy(it.p);it.m.quaternion.copy(it.q);if(mine&&it.still>.8&&!it.hush){it.hush=true;ui.say('Hidden. Do not move.',1.6)}if(it.still===0)it.hush=false}else{it.still=0;it.at=null}}
    if(it.type==='bangers'&&it.d.lit){it.d.left-=dt;it.spark??=it.m.add(glowDot(0xffb040,.16))&&it.m.children.at(-1);it.spark.position.set(.015,.06,-.15);it.spark.scale.setScalar(.1+Math.random()*.14);if(it.d.left<2.4&&(it.bT=(it.bT||0)-dt)<0){it.bT=rnd(.07,.2);play('bang',{p:it.p,g:1,r:rnd(1,1.6),ref:7});it.fl=.05;if(mine)P.noise(.95,it.p);if(it.st===LOOSE){it.rest=0;it.v.set(rnd(-1.2,1.2),rnd(1,2.2),rnd(-1.2,1.2))}}if((it.fl=(it.fl||0)-dt)>0)shine(0,it.p,0xffc070,40,14,.2);if(it.d.left<=0&&mine){both({t:'burn',k:'bang',p:it.p.toArray(),d:[0,1,0]});vanish(it)}}
    if(it.jaws){if(it.st!==STUCK)it.d.set=false;it.jaw=(it.jaw??1.25)+((it.d.set?0:1.25)-(it.jaw??1.25))*Math.min(1,dt*(it.d.set?8:30));for(const j of it.jaws)j.rotation.x=it.jaw}
    if(it.scr&&(it.st===LOOSE||h>=0)&&(it.scT=(it.scT||0)-dt)<0){it.scT=.1;const n=it.p.distanceTo(P.head)<4?sweep(it,foes,mates):99;if(h>=0&&n<24&&(it.pg=(it.pg||0)-.1)<0){it.pg=cl(n*.075,.16,1.7);play('beep',{p:it.p,g:.35,r:n<7?1.5:1.1,ref:2});if(mine&&n<14)P.noise(.32,it.p)}}
    if(it.type==='glow'&&it.d.lit){it.d.left-=dt;it.glow??=scene.add(glowDot(0x40ff90,.5))&&scene.children.at(-1);it.glow.position.copy(it.p);it.glow.visible=it.st!==STOWED;it.glow.scale.setScalar(.55*Math.min(1,it.d.left/20));if(it.st!==STOWED)shine(2,it.p,0x3dff8c,3.6*Math.min(1,it.d.left/20),11,.2);if(it.d.left<=0&&mine)vanish(it)}
    if(it.type==='lamp'&&it.d.on){it.d.bat=Math.max(0,it.d.bat-dt/110);if(!it.d.bat){it.d.on=false;play('stop',{p:it.p});if(mine)tell(it)}else if(it.st!==STOWED){it.glow??=scene.add(glowDot(0xffd9a0,1.1))&&scene.children.at(-1);const k=it.d.bat<.12&&Math.sin(U.time.value*37)>.3?.3:1;_a.set(0,.02,-.35).applyQuaternion(it.q).add(it.p);it.glow.position.copy(it.p).lerp(_a,.25);it.glow.material.opacity=k;shine(1,_a.clone(),0xffdfb0,15*k,17,.12)}}if(it.type==='lamp'&&it.glow)it.glow.visible=it.d.on&&it.st!==STOWED;
    if(it.type==='decoy'&&it.d.left>0){it.d.left-=dt;const w=Math.sin(U.time.value*19);it.m.rotateZ(w*.1);if((it.clT=(it.clT||0)-dt)<0){it.clT=.17;it.cn=(it.cn||0)+1;if(it.cn%14<9)play('drop',{p:it.p,g:.8,r:2.1,ref:6});if(it.cn%14===10)play('call'+Math.floor(rnd(3)),{p:it.p,g:.7,r:1.9,ref:6})}if(mine&&(it.nzT=(it.nzT||0)-dt)<0){it.nzT=1.6;P.noise(.75,it.p)}}
    if(it.gone)it.snd?.stop()}
  for(const b of bait)if(b.i>.1)want.push({pr:3,p:b.p,y:0,c:0xffb45a,i:b.i,d:11});want.sort((a,b)=>a.pr-b.pr);for(const q of want){if(L>1)break;const f=flares[L++];f.position.copy(q.p);f.position.y+=q.y;f.color.setHex(q.c);f.intensity=q.i;f.distance=q.d}
  if(pop.t>0){pop.t-=dt;const f=flares[1];f.position.copy(pop.p);f.color.setHex(pop.k==='flash'?0xeaf2ff:0xff6a38);f.intensity=pop.k==='flash'?160*pop.t/.28:60*pop.t/.35;f.distance=34;L=2}
  if(G.stage==='hub'&&!L){const a=world.spots.gear2.p,b=world.spots.mirror.p;flares[0].position.set(cl(P.head.x,-6.4,1.9),2.3,a[2]+1.9);   // it follows you along the shelves
    flares[1].position.set(b[0]-.6,2.5,b[2]-2.6);for(const f of flares){f.color.setHex(0xffe2bd);f.intensity=f===flares[0]?6:9;f.distance=f===flares[0]?8:6}L=2}
  for(;L<2;L++)flares[L].intensity=0}

// your name on the wire changes when you join or leave a room; what you carry stays yours
export const reown=()=>{for(const it of carried())it.own=net.id()};

// The two things that live down here. The first player in a room moves them and everyone else follows.
// Longneck sees you or hears you run, and runs you down. Smiley only moves when nobody is looking at it.
import {T,V,cl,lerp,scene,camera,load,lit,lite,wrap,rnd,pick,U} from './core.js';import {world,blocked,lightAt,roomAt,far} from './world.js';
import {play} from './audio.js';import {net,both} from './state.js';import {P,buzz} from './player.js';import {players} from './party.js';
const _c=new T.Color(),_q=new T.Quaternion(),_e=new T.Euler(),_v=V(),_w=V();
export const tune={rage:0,smiley:false,calm:0,level:1};       // set by main.js
class Rig{
  constructor(root,tag){this.g=new T.Group();this.g.add(root);this.b={};this.mats=[];root.updateMatrixWorld(true);root.traverse(o=>{if(o.isBone&&o.name.startsWith(tag+'_')){const pw=o.parent.getWorldQuaternion(new T.Quaternion());this.b[o.name.slice(2)]={o,pw,pi:pw.clone().invert(),r:o.quaternion.clone(),p:o.position.clone()}}
      if(o.isMesh){o.frustumCulled=false;const m=o.material;if(lite)m.normalMap=null;if(!/^eye/.test(m.name)){m.metalness=0;lit(m);this.mats.push(m)}else m.toneMapped=false}});scene.add(this.g)}
  // turn a bone by angles in the monster's own space: x nods forward, y turns, z leans
  rot(n,x,y=0,z=0){const b=this.b[n];if(b)b.o.quaternion.copy(b.pi).multiply(_q.setFromEuler(_e.set(x,y,z))).multiply(b.pw).multiply(b.r)}
  light(p){for(const m of this.mats)lightAt(p,m.userData.amb.value)}}
class Monster{
  constructor(k,rig,at){this.k=k;this.rig=rig;this.home=V(...at);this.p=this.home.clone();this.show=this.p.clone();this.yaw=this.syaw=0;this.st='wait';this.sp=0;this.path=[];this.re=0;this.ph=0;this.t=0;this.lost=0;this.lt=0;this.step=0;this.seenT=0;this.watch=false;this.rest=0;this.goal=null;this.target='';this.face=0;this.snd=0}
  reset(){this.p.copy(this.home.set(...world.homes[this.k]));this.show.copy(this.p);this.st='wait';this.path=[];this.target='';this.rest=0;this.seenT=0}
  go(to,sp,dt){const N=world.nav;if((this.re-=dt)<0||!this.path.length){this.re=.35;this.path=N.path(this.p,to);this.end=to.clone()}
    while(this.path.length>1&&N.clear(this.p,this.path[1]))this.path.shift();const n=this.path[0];if(!n)return true;_v.copy(this.path.length===1&&N.clear(this.p,to)?to:n).sub(this.p).setY(0);const d=_v.length();if(d<.18){if(this.path.length===1)return true;this.path.shift();return false}
    this.sp+=(sp-this.sp)*Math.min(1,dt*4);const st=Math.min(d,this.sp*dt);this.p.addScaledVector(_v,st/d);const want=Math.atan2(_v.x,_v.z);this.yaw+=wrap(want-this.yaw)*Math.min(1,dt*7);return false}
  roam(sp,dt){if(!this.goal||this.go(this.goal,sp,dt)){if((this.idle=(this.idle||0)-dt)<0){this.idle=rnd(.6,2.4);const L=players().filter(q=>!safe(q.p)),near=L.length&&Math.random()<.45?pick(L).p:null,F=world.nav.free;let best=null,bd=1e9;for(let i=0;i<(near?14:1);i++){const c=world.nav.at(pick(F)),d=near?Math.abs(c.distanceTo(near)-9):0;if(d<bd){bd=d;best=c}}this.goal=best;this.path=[]}else this.sp*=.9}}
  eye(o){return o.copy(this.p).setY(this.k?1.6:2.3)}
}
// the lab, the lobby, the shop, the lift, the vault and the vents are safe
export const safe=p=>!far(p)&&/[SXKvMG.]/.test(roomAt(p));
export let M=[],busy=0;
export async function build(){const g=await load('./monsters.glb?v=1'),R=g.scene,by=n=>{let r=null;R.traverse(o=>{if(o.name===n+'_rig')r=o});r.position.set(0,0,0);return r},a=by('Longneck'),b=by('Smiley');M=[new Monster(0,new Rig(a,'L'),world.spots.m0),new Monster(1,new Rig(b,'S'),world.spots.m1)]}
export const reset=()=>M.forEach(m=>m.reset());
/* ---------- thinking (only on the leader's device) ---------- */
function sees(m,q,far,cos){m.eye(_w);const d=_w.distanceTo(q.p);if(d>far)return false;_v.copy(q.p).sub(_w).setY(0).normalize();if(d>2.5&&_v.x*Math.sin(m.yaw)+_v.z*Math.cos(m.yaw)<cos)return false;return!blocked(_w,q.p)}
function grab(m,L){for(const q of L)if(Math.hypot(q.p.x-m.p.x,q.p.z-m.p.z)<(m.k?1:1.12)&&q.p.y<(m.k?2.5:3.5)&&!blocked(m.eye(_w),q.p)){both({t:'got',u:q.u,k:m.k});m.st='wait';m.t=m.k?6:4;m.target='';m.goal=null;m.path=[];return true}return false}
function longneck(m,L,dt){const fast=1+.05*(tune.level-1)+tune.rage*.14;if(m.st==='wait'){m.sp*=.9;if((m.t-=dt)<0)m.st='roam';return}
  let best=null,bd=1e9;for(const q of L){const d=q.p.distanceTo(m.p),heard=q.s>4.7&&d<10||q.talk&&d<13;if((d<bd)&&(sees(m,q,m.st==='chase'?26:17,m.st==='chase'?-.4:.25)||(heard&&m.st!=='chase'&&world.nav.path(m.p,q.p).length<16)||tune.rage>=1&&d<40)){bd=d;best=q}}
  if(best){if(m.st!=='chase'){m.st='chase';m.path=[]}m.target=best.u;m.last=best.p.clone().setY(0);m.lost=0}
  if(m.st==='chase'){m.lost+=dt;const q=L.find(q=>q.u===m.target);if(q&&m.lost<1.4)m.last.copy(q.p).setY(0);const there=m.go(m.last,5.5*fast,dt);if(m.lost>1.4&&(there||m.lost>7)||!q){m.st='look';m.t=4;m.target=''}else grab(m,L)}
  else if(m.st==='look'){m.sp*=.9;m.yaw+=Math.sin(m.t*2.2)*dt*1.7;if((m.t-=dt)<0){m.st='roam';m.goal=null}}
  else m.roam(1.7*fast,dt)}
export const watched=(m,q)=>{_w.copy(m.p).setY(1.35);const d=_w.distanceTo(q.p);if(d>30)return false;_v.copy(_w).sub(q.p).divideScalar(d||1);return _v.dot(q.d)>(d<2.5?.35:.62)&&!blocked(q.p,_w)};
function smiley(m,L,all,dt){m.watch=all.some(q=>!q.held&&watched(m,q));if(!tune.smiley){m.st='sleep';m.sp=0;return}if(m.st==='sleep'||m.st==='wait'){m.sp=0;if((m.t-=dt)<0)m.st='roam';return}
  if(m.watch){m.sp=0;m.st='stare';m.seenT+=dt;return}if(m.seenT>14){m.seenT=0;m.rest=9;m.goal=null}
  if((m.rest-=dt)>0){m.st='roam';m.roam(4,dt);return}let best=null,bd=26;for(const q of L){const d=q.p.distanceTo(m.p);if(d<bd){bd=d;best=q}}
  if(best){m.st='chase';m.target=best.u;m.go(_v.copy(best.p).setY(0).clone(),(5.8+.25*tune.level+tune.rage*.6),dt);grab(m,L)}else{m.st='roam';m.seenT=0;m.roam(2,dt)}}
let sendT=0;const ST=['wait','roam','chase','look','stare','sleep'];
export function think(dt){const all=players(),L=tune.calm>0?[]:all.filter(q=>!q.held&&!safe(q.p));longneck(M[0],L,dt);smiley(M[1],L,all,dt);
  // they do not walk through each other
  const d=Math.hypot(M[0].p.x-M[1].p.x,M[0].p.z-M[1].p.z);if(d<.9&&M[1].st==='roam')M[1].goal=null;
  if((sendT-=dt)<0){sendT=.1;net.send({t:'ms',m:M.map(m=>[+m.p.x.toFixed(2),+m.p.z.toFixed(2),+m.yaw.toFixed(2),ST.indexOf(m.st),+m.sp.toFixed(1)])})}}
net.on.ms=d=>{if(net.lead()||!Array.isArray(d.m))return;d.m.slice(0,2).forEach((a,i)=>{if(!a.every(Number.isFinite)||!M[i])return;const m=M[i];m.p.set(a[0],0,a[1]);m.yaw=a[2];const was=m.st;m.st=ST[a[3]]||'roam';m.sp=a[4]})};
/* ---------- how they look and sound (on everybody's device) ---------- */
// off: nothing walks about. pup: a player is the monster, {k: which model, c: its colour, q: where they are, me: it is you}
export const mode={off:false,pup:null};let scare=null,drone=null,old=['',''];
export const caughtBy=k=>{scare={k,t:0};play('scream',{g:k?.75:1,r:k?.8:1});if(k)play('laugh',{g:.8});buzz(1,400)};
export function tick(dt){const U_=mode.pup;if(U_){const m=M[U_.k],q=U_.q;if(q){m.p.set(q.p.x,Math.max(0,q.p.y-1.25),q.p.z);const s=q.s??0;m.yaw=Math.atan2(q.d.x,q.d.z);m.st=s>3?'chase':'roam'}}else if(net.lead()&&!mode.off)think(dt);let near=99,hunt=false;
  M.forEach((m,i)=>{const R=m.rig,b=R.b,mv=scare?.k===i,shy=mode.off||U_&&(U_.k!==i||U_.me);R.g.visible=mv||!shy;for(const q of R.mats)q.color.copy(q.userData.own??=q.color.clone()).multiply(_c.set(U_&&U_.k===i?U_.c:0xffffff));if(shy&&!mv){m.show.copy(m.p);return}if(m.show.distanceTo(m.p)>5)m.show.copy(m.p);const ox=m.show.x,oz=m.show.z;m.show.lerp(m.p,net.lead()&&!U_?1:Math.min(1,dt*10));m.syaw+=wrap(m.yaw-m.syaw)*Math.min(1,dt*10);
    const sp=Math.hypot(m.show.x-ox,m.show.z-oz)/Math.max(dt,.004);m.vs=lerp(m.vs||0,Math.min(sp,8),Math.min(1,dt*8));
    if(mv){scare.t+=dt;const t=scare.t,yaw=Math.atan2(P.dir.x,P.dir.z),D=lerp(1.5,i?.62:.78,cl(t*7,0,1)),J=Math.sin(t*73)*.022;R.g.position.set(P.head.x+P.dir.x*D+J,P.head.y-(i?1.6:2.3)+Math.sin(t*61)*.015,P.head.z+P.dir.z*D);const l=Math.hypot(P.dir.x,P.dir.z)||1;R.g.position.x=P.head.x+P.dir.x/l*D+J;R.g.position.z=P.head.z+P.dir.z/l*D;R.g.rotation.y=yaw+Math.PI;for(const q of R.mats)q.userData.amb.value.setRGB(.95,.72,.66)}
    else{R.g.position.copy(m.show);R.g.rotation.y=m.syaw;if((m.lt-=dt)<0){m.lt=.12;R.light(_w.copy(m.show).setY(1))}}
    const d=m.show.distanceTo(P.head);if(m.st!=='sleep')near=Math.min(near,d);if(m.st==='chase')hunt||=d<(U_?12:22);
    const freeze=i&&(m.st==='stare'||m.st==='sleep'||m.st==='wait')&&!mv;if(!freeze){m.ph+=dt*(m.vs*(i?2.1:1.75)+.0);m.life=(m.life||0)+dt}
    const go=cl(m.vs/3.5,0,1),s=Math.sin(m.ph),c=Math.cos(m.ph),t=m.life||0,ch=m.st==='chase'||mv?1:0;m.ch=lerp(m.ch||0,ch,Math.min(1,dt*5));const A=m.ch;
    if(!i){ // Longneck: long stiff strides, arms that reach for you and a head that never settles
      b.hips.o.position.copy(b.hips.p);R.rot('hips',.08+.22*A*go,0,.05*s*go);b.hips.o.position.y+=0;R.rot('chest',.1*Math.sin(t*1.3)+.16*A,.16*s*go,0);const tw=Math.sin(t*.9)>.93?Math.sin(t*50)*.22:0;R.rot('neck',.18*Math.sin(t*.7)-.18*A,.3*Math.sin(t*.53)*(1-A)+tw,.1*Math.sin(t*1.1));R.rot('head',.1-.28*A,.35*Math.sin(t*.61)*(1-A)-tw*1.5,.38*Math.sin(t*.37)*(1-A*.4)+tw);R.rot('jaw',.12+.1*Math.sin(t*2)+A*(.42+.12*Math.sin(t*17)));
      for(const[S,k]of[['L',1],['R',-1]]){const w=k*s;R.rot('leg'+S,-.62*w*go-.12*A);R.rot('shin'+S,(.35+.6*Math.max(0,k*c))*go);R.rot('foot'+S,-.2*go*k*c);R.rot('arm'+S,lerp(.38*w*go-.05,-1.25+.18*Math.sin(t*9+k),A),0,k*(.06+.14*A));R.rot('fore'+S,lerp(-.25,-.5+.2*Math.sin(t*11+k*2),A));R.rot('hand'+S,lerp(.1*Math.sin(t*1.7+k),-.55+.35*Math.sin(t*13+k),A))}}
    else if(!freeze){ // Smiley: gallops on its knuckles; still as a statue when watched
      R.rot('hips',.1*s*go);R.rot('chest',.12*c*go-.1*A);R.rot('head',.1*Math.sin(t*2)-.05,0,.32*Math.sin(t*.8)+(mv?Math.sin(t*30)*.3:0));for(const[S,k]of[['L',1],['R',-1]]){const w=Math.sin(m.ph+k*.5);R.rot('arm'+S,mv?-1.5:-.7*w*go,0,k*.05);R.rot('fore'+S,-.35*Math.max(0,Math.cos(m.ph+k*.5))*go);R.rot('hand'+S,.2*w*go);R.rot('leg'+S,.65*w*go);R.rot('shin'+S,-.3*Math.max(0,w)*go);R.rot('foot'+S,-.1*w*go)}}
    // footsteps, growls and the scrape of something that stops when you look
    const f=Math.floor(m.ph/Math.PI);if(f!==m.step){m.step=f;if(m.vs>.4&&!mv)play(i?'scrape':'stomp',{p:m.show,g:i?.5:.35+.4*A,ref:3.5})}
    if(old[i]!==m.st){if(m.st==='chase'&&old[i]!=='stare'&&d<30)i?play('laugh',{p:m.show,g:.8,ref:5}):play('scream',{p:m.show,g:.9,ref:6});old[i]=m.st}if((m.snd-=dt)<0){m.snd=rnd(5,11);if(m.st==='roam'&&d<26)play(i?'laugh':'growl',{p:m.show,g:i?.35:.7,ref:4})}});
  if(scare&&scare.t>1.25)scare=null;tick.near=near;tick.hunt=hunt;drone??=play('drone',{g:.0001,loop:true});drone?.gain(hunt?.2:near<9?.07:.0001)}
export const scaring=()=>!!scare;

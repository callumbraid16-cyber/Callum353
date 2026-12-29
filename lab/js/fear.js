// What makes it frightening when nothing is happening. It watches one player and only that player sees and hears it,
// apart from power cuts, which the first player in the room starts for everyone.
import {T,V,cl,lerp,rnd,pick,scene,lit,wrap,U} from './core.js';import {world,ray,blocked,lightAt,roomAt,far} from './world.js';
import {play} from './audio.js';import {P,buzz} from './player.js';import {mine,net,both,ui} from './state.js';import {zoo,shine,KIND,safe,scaring,tick as mon,M,active,mode} from './monsters.js';
export const fear={level:0,cut:0,ghost:null,wall:null,stop:false,near:false};       // level: how scared you should be, 0 to 1. cut: seconds of power cut left
const _v=V(),_w=V(),UP=V(0,1,0),ahead=V(),wait=(k,a,b)=>next[k]=rnd(a,b),next={ghost:30,noise:8,wall:20,steps:22,cut:75};
let G=()=>({}),out=0,chase=null,dread=null,told=false,spot=null;
export const wire=f=>G=f;
/* ---------- the dark ---------- */
const POOL=[{m:null,k:0},{m:null,k:0}];
function dark(dt){const g=G(),hunter=P.big,calm=g.m===1||hunter,deep=calm?1:g.m===2?.62:Math.max(.26,.5-.07*(g.lv-1));U.hall.value=lerp(U.hall.value,deep,Math.min(1,dt*2));
  // lamps die around the two nearest monsters
  const L=calm||mode.off?[]:M.filter(m=>m.rig&&m.rig.g.visible&&m.st!=='sleep').sort((a,b)=>a.show.distanceTo(P.head)-b.show.distanceTo(P.head));POOL.forEach((p,i)=>{const m=L[i],v=U.pool.value[i];if(p.m!==m){p.k-=dt*3;if(p.k<=0){p.m=m;p.k=0}}else if(m)p.k=Math.min(1,p.k+dt*1.6);if(p.m){v.x=p.m.show.x;v.y=p.m.show.z}v.z=p.m?.k===4?10:7.5;v.w=Math.max(0,p.k)*.93});
  if(!world.out)scene.fog.density=lerp(scene.fog.density,calm||safe(P.head)?.017:.034,Math.min(1,dt))}
/* ---------- power cuts ---------- */
net.on.cut=d=>{fear.cut=cl(+d.s||0,0,14);if(!fear.cut||world.out)return;play('down',{g:.9});if(!P.big&&!safe(P.head))setTimeout(()=>{play('breath',{p:behind(1.2),g:.9,ref:2})},2600);ui.say(P.torch?'The power is out.':'The power is out. Turn your flashlight on.',3)};
export const power=dt=>{if(fear.cut<=0)return 1;fear.cut-=dt;if(fear.cut<=0){play('plug',{g:.6});return 1}return .05};
/* ---------- things that are not really there ---------- */
const flat=()=>ahead.copy(P.dir).setY(0).normalize(),behind=d=>flat().clone().multiplyScalar(-d).add(P.head);
const inView=(p,c=.55)=>{_w.copy(p).sub(P.head);const d=_w.length()||1;return _w.dot(P.dir)/d>c};
const made=[];function figure(k){if(made[k])return made[k];if(!zoo[k].children.length)return null;const g=new T.Group(),amb={value:new T.Color(.1,.1,.1)};for(const c of zoo[k].children[0].children){const m=c.material.clone();if(!/_eyes$/.test(m.name)){m.userData={amb};lit(m)}const o=new T.Mesh(c.geometry,m);o.frustumCulled=false;g.add(o)}for(const e of zoo[k].children[0].eyes||[]){const s=shine(k);s.position.copy(e);g.add(s)}g.amb=amb;g.visible=false;scene.add(g);return made[k]=g}
// far: at the other end of a corridor, watching. close: right behind you, waiting for you to turn round
function appear(close){const k=pick(close?[1,1,3]:[1,3,0,4]),g=figure(k);if(!g)return false;let at=null;
  if(close){const p=behind(1.5);if(blocked(P.head,_v.copy(p))||blocked(P.head,_v.copy(behind(2.3))))return false;at=p.setY(0)}
  else for(let i=0;i<40&&!at;i++){const c=world.nav.at(pick(world.nav.free)),d=c.distanceTo(P.head);if(d<13||d>27||safe(c)||!inView(c.setY(1.6),.6)||blocked(P.head,c))continue;at=c.setY(0)}
  if(!at||M.some(m=>active(m)&&m.show.distanceTo(at)<4))return false;
  g.position.copy(at);g.rotation.y=Math.atan2(P.head.x-at.x,P.head.z-at.z);g.scale.setScalar(k===4?.95:1);for(let i=0;i<14;i++)lightAt(_v.copy(at).setY(1),g.amb.value);if(!close)g.amb.value.multiplyScalar(.45);g.visible=true;if(close)g.position.y=P.head.y-(k===1?2.28:2.3);fear.near=false;fear.ghost={g,k,close,t:0,seen:0,flat:0};if(close)play('breath',{p:_v.copy(at).setY(P.head.y),g:1,ref:1.6});return true}
function ghost(dt){const q=fear.ghost;if(!q)return;q.t+=dt;const p=_v.copy(q.g.position).setY(q.close?P.head.y:1.6),d=Math.hypot(p.x-P.head.x,p.z-P.head.z),see=inView(p,q.close?.5:.82);
  if(q.close){if(see&&!q.seen){fear.near=true;play('sting',{g:.95});buzz(1,250);q.g.position.addScaledVector(_w.copy(P.head).sub(q.g.position).setY(0).normalize(),Math.max(0,d-.95));q.g.amb.value.setRGB(.55,.42,.38)}if(see||q.seen)q.seen+=dt;if(q.seen>.42)return vanish(.35);if(q.t>9||d>4.5)return vanish(0);if(!q.seen){const b=behind(1.5);if(!blocked(P.head,b)){q.g.position.lerp(b.setY(q.g.position.y),Math.min(1,dt*3));q.g.rotation.y=Math.atan2(P.head.x-q.g.position.x,P.head.z-q.g.position.z)}}return}
  if(see){q.seen+=dt;if(q.seen>.25&&!q.flat){q.flat=1;play('low',{g:.6})}}
  if(q.seen>1.5||d<9||q.t>16)vanish(see?.5:0)}
let blink=0;const vanish=b=>{const q=fear.ghost;if(!q)return;fear.ghost=null;fear.near=false;blink=b;q.g.visible=false;if(b)play('whisper',{p:behind(1),g:.8,ref:1.5})};
/* ---------- writing on the wall, behind you ---------- */
const WORDS=()=>['DONT LOOK BACK','IT HEARS YOU','NO ONE LEFT','IT IS WEARING THEM','STOP RUNNING',mine.name+' RUN','I SEE YOU '+mine.name,mine.name+' IS NEXT','HELLO '+mine.name,'BEHIND YOU'];let last='';
function write(){let q=fear.wall;if(!q){const c=document.createElement('canvas');c.width=1024;c.height=512;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;const m=new T.Mesh(new T.PlaneGeometry(3,1.5),lit(new T.MeshStandardMaterial({map:t,transparent:true,depthWrite:false,roughness:.35,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3})));m.visible=false;scene.add(m);q=fear.wall={m,t,c}}
  if(q.m.visible&&inView(q.m.position,.1)&&q.m.position.distanceTo(P.head)<30)return false;
  for(let i=0;i<14;i++){const a=rnd(-1.2,1.2),d=flat().clone().negate().applyAxisAngle(UP,a),h=ray(P.head,d,9);if(!h||h.distance<1.6)continue;const n=(h.normal||h.face?.normal)?.clone();if(!n||Math.abs(n.y)>.05)continue;if(n.dot(d)>0)n.negate();if(n.dot(d)>-.4)continue;const s=_w.crossVectors(UP,n).normalize().clone(),at=h.point.clone().setY(1.75);let ok=!safe(h.point);
    for(const[x,y]of[[-1.4,-.65],[1.4,-.65],[-1.4,.65],[1.4,.65],[0,0],[-.7,0],[.7,0]]){if(!ok)break;const o=at.clone().addScaledVector(s,x).addScaledVector(n,.9);o.y+=y;const r=ray(o,n.clone().negate(),2);ok=!!r&&Math.abs(r.distance-.9)<.07}if(!ok)continue;
    const g=q.c.getContext('2d');let w=pick(WORDS().filter(w=>w!==last));last=w;g.clearRect(0,0,1024,512);g.fillStyle='#6d0504';g.textAlign='center';g.textBaseline='middle';const L=w.length>11?[w.slice(0,w.lastIndexOf(' ',Math.ceil(w.length*.62))),w.slice(w.lastIndexOf(' ',Math.ceil(w.length*.62))+1)]:[w];L.forEach((l,j)=>{let x=512-l.length*41,y=L.length>1?130+j*170:200;for(const ch of l){g.save();g.translate(x+41+rnd(-5,5),y+rnd(-12,12));g.rotate(rnd(-.13,.13));g.font=`900 ${rnd(135,165)}px "Saira Stencil One",Impact,sans-serif`;g.scale(.78,1);for(let k=0;k<5;k++){g.globalAlpha=.45;g.fillText(ch,rnd(-5,5),rnd(-5,5))}g.restore();if(ch!==' ')for(let k=0;k<2;k++){const X=x+41+rnd(-24,24),H=rnd(20,150);g.globalAlpha=.85;g.fillRect(X,y+20,rnd(3,7),H);g.beginPath();g.arc(X+2.5,y+20+H,rnd(4,7),0,7);g.fill()}x+=82}});g.globalAlpha=1;q.t.needsUpdate=true;
    q.m.position.copy(at).addScaledVector(n,.012);q.m.rotation.y=Math.atan2(n.x,n.z);q.m.visible=true;q.lt=0;play('scrape',{p:at,g:.7,r:.7,ref:2.5});return true}return false}
/* ---------- noises ---------- */
const beside=d=>{const a=Math.random()*6.283;return V(P.head.x+Math.cos(a)*d,P.head.y,P.head.z+Math.sin(a)*d)};
const NOISE=[()=>play('whisper',{p:behind(1.1),g:.75,ref:1.6}),()=>play('breath',{p:behind(1.4),g:.7,ref:1.8}),()=>play('metal',{p:beside(11),g:1,r:.45,ref:6}),()=>play('creak',{p:beside(8),g:.8,ref:5}),()=>play('scream',{p:beside(24),g:.7,r:.7,ref:7}),()=>play('box',{p:beside(12),g:.6,ref:5}),()=>play('wail',{p:beside(22),g:.5,r:.8,ref:7}),()=>{for(let i=0;i<5;i++)setTimeout(()=>play('step',{p:beside(6).setY(world.height?.[roomAt(P.head)]||4),g:.9,r:.7,ref:4}),i*170)}];let lastN=-1,close=false;
// steps that keep pace with yours, a little behind. When you stop they take one more
function steps(dt){if(!spot)return;const s=spot;s.t+=dt;const moving=P.speed>1.6;if(moving)s.stop=0;else s.stop+=dt;if((s.n-=dt)<0&&(moving||s.stop<.75)){s.n=moving?cl(2/P.speed,.24,.6):.55;play('step',{p:behind(cl(5-s.t*.32,2,5)).setY(.1),g:.95,r:.72,ref:3});if(!moving)s.stop=9}if(s.t>11||s.stop>9.9)spot=null}
/* ---------- the director ---------- */
export function tick(dt){const g=G(),near=mon.near??99,hunt=mon.hunt,on=!g.m&&!P.held&&!world.out&&!far(P.head),here=on&&!safe(P.head);dark(dt);blink=Math.max(0,blink-dt);
  out=here?out+dt:Math.max(0,out-dt*4);const want=here?cl(.15+out/150+(g.lv-1)*.1+(near<16?(16-near)/22:0)+(fear.cut>0?.3:0)+(g.open?.2:0),0,1):0;fear.level=lerp(fear.level,want,Math.min(1,dt*.8));
  chase??=play('chase',{g:.0001,loop:true});dread??=play('dread',{g:.0001,loop:true});chase?.gain(hunt&&!P.held&&!P.big?.5:.0001);dread?.gain(P.held||P.big||hunt?.0001:fear.level*.22+.0001);
  if(fear.wall?.m.visible&&(fear.wall.lt-=dt)<0){fear.wall.lt=.15;lightAt(_v.copy(fear.wall.m.position).addScaledVector(_w.set(Math.sin(fear.wall.m.rotation.y),0,Math.cos(fear.wall.m.rotation.y)),.6),fear.wall.m.material.userData.amb.value)}
  if(!here){if(fear.ghost)vanish(0);spot=null}
  if(here&&!told&&out>1){told=true;if(!P.torch)ui.say('It is dark out here. '+(document.body.classList.contains('touch')?'Tap Light':'Press F, or X in VR,')+' for your flashlight.',5)}
  if(on&&net.lead()&&(here||g.l?.some(q=>q[2]))&&(next.cut-=dt)<0){wait('cut',70,130);both({t:'cut',s:rnd(7,11)})}
  if(!here||scaring()||fear.stop)return;ghost(dt);steps(dt);
  // when a real monster has seen you there is no need for anything else
  if(hunt)return;const f=dt*(.55+fear.level*1.3);
  if((next.noise-=f)<0){wait('noise',6,15);let i;do i=Math.random()*NOISE.length|0;while(i===lastN);lastN=i;NOISE[i]()}
  if((next.steps-=f)<0&&P.speed>1.6){wait('steps',28,60);spot={t:0,n:.3,stop:0}}
  if((next.wall-=f)<0)wait('wall',...(write()?[55,100]:[1.5,3]));
  if((next.ghost-=f)<0&&!fear.ghost)wait('ghost',...((near>9||!close)&&appear(close)?(close=Math.random()<.4,[45,90]):[.6,1.5]))}
// how bright everything is for a moment after something vanishes
export const flick=()=>blink>0?.06:1;
export const test={appear,write,steps:()=>spot={t:0,n:.1,stop:0},next,vanish,noises:NOISE,following:()=>!!spot};

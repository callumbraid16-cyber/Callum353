// The four things out there, and the strange things that never move. The leader's game thinks for them; everyone else follows.
import {T,V,cl,lerp,load,lit,lite,scene,U,rnd,pick,seeded,wrap,glowDot,L_NIGHT,inVR,screen} from './core.js';
import {world,blocked,ray,flicker,floorAt} from './world.js';import {play,A,mimicVoice} from './audio.js';import {models,items,ST,lit_,setBurn,tell} from './items.js';
import {Ape} from './apes.js';import {P} from './player.js';import {G,net,lead,both,ui} from './state.js';import {setSubjects} from './film.js';
export const foes=[],odd=[];const _a=V(),_b=V(),_c=V(),_d=V(),DOWN=V(0,-1,0),yq=new T.Quaternion(),X=V(1,0,0);
let everyone=()=>[];export const setPlayers=f=>everyone=f;
const inVan=p=>{const s=world.spots.van;return!!s&&Math.hypot(p.x-s.p[0],p.z-s.p[2])<2.5&&Math.abs(p.y-s.p[1])<2.6};export const safe=inVan;
const prey=()=>everyone().filter(q=>!q.ghost&&!q.grab&&!inVan(q.p));
const cone=(q,p,ang,far)=>{_a.copy(p).sub(q.p);const d=_a.length();return d<far&&_a.divideScalar(d||1).dot(q.d)>Math.cos(ang)&&!blocked(q.p,p)};
// is light on this spot? Flashlights and the lamps of cameras that are filming
const lightOn=p=>{for(const q of everyone())if(!q.ghost&&(q.torch||q.rec)&&cone(q,p,.46,q.torch?22:17))return true;for(const c of items.values())if(c.type==='cam'&&c.d.rec&&c.st===ST.MOUNT){_b.set(0,0,-1).applyQuaternion(c.q);if(cone({p:c.p,d:_b.clone()},p,.42,17))return true}return lit_().some(f=>f.p.distanceTo(p)<5)};
const seenBy=(p,ang=.75)=>everyone().some(q=>!q.ghost&&cone(q,p,ang,45));
const cry=(m,n,g=1,r=1)=>both({t:'cry',i:foes.indexOf(m),n,g,r});net.on.cry=d=>{const m=foes[d.i];if(m&&typeof d.n==='string')play(d.n,{p:m.p.clone(),g:cl(+d.g||1,0,3),r:cl(+d.r||1,.4,2),ref:5})};

class Foe{constructor(kind,name,base,h){Object.assign(this,{kind,name,base,h,p:V(),yaw:0,st:'wait',t:0,on:false,who:null,path:null,pt:0,to:V(),mix:0,heard:null,freedT:-99,stun:0})}
  set(s){this.st=s;this.t=0}
  // along the walkable squares towards a point
  walk(to,sp,dt){if(!this.path||(this.pt-=dt)<0||this.to.distanceTo(to)>2.5){this.pt=.8;this.to.copy(to);this.path=world.nav.path(this.p,to)||[];this.i=1}const L=this.path;let q=L[this.i];while(q&&Math.hypot(q.x-this.p.x,q.z-this.p.z)<.45){this.i++;q=L[this.i]}const g=q||(Math.hypot(to.x-this.p.x,to.z-this.p.z)<1.6?to:null);if(!g)return false;const dx=g.x-this.p.x,dz=g.z-this.p.z,l=Math.hypot(dx,dz)||1,s=Math.min(l,sp*dt);this.p.x+=dx/l*s;this.p.z+=dz/l*s;const y=world.nav.y(this.p.x,this.p.z);if(y!==null)this.p.y+=(y-this.p.y)*Math.min(1,dt*10);this.yaw+=wrap(Math.atan2(-dx,-dz)-this.yaw)*Math.min(1,dt*7);return true}
  face(p,k=1){this.yaw+=wrap(Math.atan2(-(p.x-this.p.x),-(p.z-this.p.z))-this.yaw)*k}
  nearest(L=prey()){let b=null,d=1e9;for(const q of L){const e=q.p.distanceTo(this.p);if(e<d){d=e;b=q}}return[b,d]}
  grab(q){if(!q||q.grab)return;this.who=q.u;this.set('drag');this.path=null;cry(this,'scream',1.8);both({t:'grab',u:q.u,i:foes.indexOf(this)})}
  free(){const u=this.who;this.who=null;this.freedT=U.time.value;both({t:'free',u,i:foes.indexOf(this)})}
  drag(dt){if(this.t<.1||!this.goal){const c=world.nav.cells;let b=null;for(let i=0;i<30;i++){const q=world.nav.at(...pick(c)),d=q.distanceTo(this.p);if(d>16&&d<40&&(!b||d<b.distanceTo(this.p)))b=q}this.goal=b||this.p.clone()}this.walk(this.goal,2.1,dt);if(this.t>8){const u=this.who;this.who=null;this.goal=null;both({t:'take',u});this.set('fed')}}
  hear(p,v){}
  burn(k,p,d){}
  centre(o){return o.copy(this.p).setY(this.p.y+this.h*.55)}}

/* ---------- the Shutter-Stalker: light holds it still. The moment nothing lights it, it is closer ---------- */
class Stalker extends Foe{constructor(){super('stalker','Shutter-Stalker',62,2.4);this.pose=0;this.held=0;this.jump=0;this.root=new T.Group();this.b={};scene.add(this.root);this.root.visible=false;this.cur={};
    load('../ravine/'+(lite?'monster_lite.glb':'monster.glb')).then(g=>{g.scene.traverse(o=>{if(o.isMesh){o.frustumCulled=false;if(!lite)o.castShadow=true;skin(o.material)}if(o.isBone||!o.isMesh&&o.name)this.b[o.name]=o});const e=[1,-1].map(s=>{const d=glowDot(0xe4ecff,.045);d.position.set(s*.046,.13,.2);this.b.head.add(d);return d});this.rest=Object.fromEntries(Object.entries(this.b).map(([k,o])=>[k,o.position.clone()]));this.root.add(g.scene);g.scene.rotation.y=Math.PI;g.scene.scale.set(.92,.94,.92);this.ready=true})}
  think(dt){const[q,d]=this.nearest(),head=_c.copy(this.p).setY(this.p.y+1.7);
    if(this.st==='drag')return this.drag(dt);
    if(this.st==='fed'){if(this.t>14)this.away(24);return}
    if(this.st==='stun'){if(this.t>this.stun)this.away(26);return}
    if(this.st==='wait'){if(this.t>this.delay)this.away(22);return}
    if(!q){this.t=0;return}
    if(lightOn(head)||lightOn(_d.copy(this.p).setY(this.p.y+.9))){this.lit=true;this.dark=0;this.held+=dt;if(!this.told&&d<14){this.told=true;cry(this,'sting',.8)}return}
    this.dark=(this.dark||0)+dt;
    if(d<2.6&&!blocked(q.p,head)){if(this.dark>(this.lit?.55:.9))this.grab(q);return}
    if(this.dark>14){this.away(12);return}
    if(this.dark>(this.lit?.7:rnd(3,4.6))){this.lit=false;this.dark=0;if(d>4.5||!inVan(q.p))this.closer(q,d)}}
  closer(q,d){const want=Math.max(1.7,d*(d>18?.62:.52)),N=world.nav,[ci,cj]=N.cell(q.p.x,q.p.z);let best=null,bs=1e9;for(let k=0;k<50;k++){const a=rnd(0,6.28),i=Math.round(ci+Math.cos(a)*want),j=Math.round(cj+Math.sin(a)*want);if(!N.ok(i,j))continue;const p=N.at(i,j);if(Math.abs(p.y-q.p.y)>5||inVan(p))continue;_a.copy(p).setY(p.y+1.6);if(lightOn(_a))continue;let s=p.distanceTo(this.p)*.12+(seenBy(_a)?3:0)+(blocked(q.p,_a)?1.4:0);if(s<bs){bs=s;best=p}}if(best){this.p.copy(best);this.face(q.p);this.pose=(this.pose+1+Math.floor(rnd(4)))%6;cry(this,'snap',cl(1.5-d*.03,.4,1.3),rnd(.8,1.1));if(d<9)both({t:'flick',s:.5})}}
  away(min){const[q]=this.nearest();let b=null;for(let i=0;i<60;i++){const p=world.nav.at(...pick(world.nav.cells));if((!q||p.distanceTo(q.p)>min)&&!seenBy(_a.copy(p).setY(p.y+1.6))){b=p;if(!q||p.distanceTo(q.p)<min+16)break}}if(b)this.p.copy(b);this.lit=false;this.dark=0;this.told=false;this.goal=null;this.set('hunt')}
  hear(p,v){if(v>.6&&this.st==='hunt')this.dark=(this.dark||0)+.6}
  burn(k,p,d){const e=this.p.distanceTo(p);if(e>(k==='flash'?16:9))return;if(k==='flash'){_a.copy(this.p).setY(this.p.y+1.5).sub(p).normalize();if(_a.dot(d)<.75)return}if(this.who)this.free();cry(this,'scream',1.6,1.25);this.stun=k==='flash'?5:7;this.set('stun')}
  draw(dt){const r=this.root;r.visible=this.on&&this.st!=='wait'&&!!this.ready;if(!r.visible)return;r.position.copy(this.p);r.rotation.y=this.yaw;const b=this.b,d=this.dist||9,close=d<4.5||this.st==='drag',stun=this.st==='stun',s=this.pose,t=U.time.value;
    const P_=[[0,0,-.1,-.15,-.1,-.2,.25,0],[.18,0,-1.3,-.6,-.1,-.2,-.3,0],[.55,0,-.7,-1.2,-.9,-1.0,.1,.5],[-.05,0,-2.8,-.2,-2.6,-.3,.45,0],[.3,.4,-.3,-1.7,-1.6,-.2,-.5,.2],[.12,-.5,-.15,-.1,-2.2,-1.1,.6,.1]][s],q=stun?[.7,0,-2.4,-1.9,-2.4,-1.9,.3,.5]:close?[.35,0,-1.75,-.35,-1.55,-.5,.3*(s%2?1:-1),.25]:P_,k=Math.min(1,dt*(stun||this.st==='drag'?12:40)),j=stun?.06*Math.sin(t*47):0,S=(n,ax,v)=>{const o=b[n].rotation;o[ax]+=(v+j-o[ax])*k};
    S('spine','x',q[0]);S('chest','x',q[0]*.6);S('spine','y',q[1]);S('armL','x',q[2]-q[0]*1.5);S('foreL','x',q[3]);S('armR','x',q[4]-q[0]*1.5);S('foreR','x',q[5]);S('armL','z',.12);S('armR','z',-.12);S('handL','x',close?-.5:.1);S('handR','x',close?-.4:.1);S('neck','x',-q[0]*1.1+.1);S('head','z',q[6]);S('jaw','x',close||stun?.75:.06);S('thighL','x',-q[7]*1.4);S('thighR','x',-q[7]*1.1);S('shinL','x',q[7]*2.4);S('shinR','x',q[7]*2);b.hips.position.y=lerp(b.hips.position.y,this.rest.hips.y-q[7]*.42,k);
    if(this.st==='drag'){const w=t*5;b.thighL.rotation.x=Math.sin(w)*.6;b.thighR.rotation.x=-Math.sin(w)*.6;b.shinL.rotation.x=.5;b.shinR.rotation.x=.5}}}
function skin(m){const tex=m.map;m.map=m.normalMap=null;m.vertexColors=true;m.color.setRGB(.95,.96,.98);m.roughness=.5;lit(m,{glow:.02});const f=m.onBeforeCompile;m.onBeforeCompile=s=>{f(s);s.uniforms.tF={value:tex};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vBP,vBN;').replace('#include <begin_vertex>','#include <begin_vertex>\nvBP=position;vBN=normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D tF;varying vec3 vBP,vBN;').replace('#include <color_fragment>','vec3 w3=pow(abs(normalize(vBN)),vec3(4.));w3/=w3.x+w3.y+w3.z;vec3 sq=vBP*1.45;vec3 sc=texture2D(tF,sq.zy).rgb*w3.x+texture2D(tF,sq.xz).rgb*w3.y+texture2D(tF,sq.xy).rgb*w3.z;diffuseColor.rgb*=vColor.rgb*mix(vec3(1.),sc*2.1,smoothstep(.55,.95,vColor.a));')};m.customProgramCacheKey=()=>'stalk';m.needsUpdate=true}

/* ---------- the Mimic: stands in dark corners as one of you and calls in your voices ---------- */
const NAMES=['Dave','Cameraman','Big Tone','Kev'];
class Mimic extends Foe{constructor(seed){super('mimic','The Mimic',55,1.4);const L=net.mates().map(m=>m.name).filter(Boolean);this.ape=new Ape({name:L.length?L[seed%L.length]:NAMES[seed%4],fur:seed%8,wrong:true});this.sayT=6;this.ph=0;this.speed=0;this.look=0}
  think(dt){if(this.st==='drag')return this.drag(dt);if(this.st==='wait'){if(this.t>this.delay)this.hide();return}if(this.st==='fed'){if(this.t>9)this.hide();return}if(this.st==='stun'){this.speed=0;if(this.t>5)this.hide();return}
    const[q,d]=this.nearest();if(!q){this.speed=0;return}_c.copy(this.p).setY(this.p.y+1.1);
    if(this.st==='lure'){this.speed=0;this.face(q.p,Math.min(1,dt*2));if((this.sayT-=dt)<0&&d>6){this.sayT=rnd(7,14);both({t:'say',i:foes.indexOf(this)})}if(this.t>70&&d>14&&!seenBy(_c))this.hide();
      if(d<5.2&&!blocked(q.p,_c)||d<11&&lightOn(_c)&&(this.look+=dt)>2.4){this.look=0;this.set('stare');cry(this,'growl',1.2,1.3)}return}
    if(this.st==='stare'){this.face(q.p,.3);if(this.t>1){this.set('chase');cry(this,'scream',1.7,1.35)}return}
    if(this.st==='chase'){const sp=4.5+Math.min(.7,G.crew.day*.12);this.speed=sp;this.who=q.u;if(d<1.5&&!blocked(q.p,_c)){this.grab(q);return}if(!this.walk(q.p,sp,dt)&&this.t>3||this.t>17||inVan(q.p)){this.who=null;this.hide()}}}
  hide(){this.who=null;this.goal=null;this.look=0;const D=world.all.filter(s=>s.n.startsWith('dark')).map(s=>V(...s.p)),[q]=this.nearest(),at=this.heard||q?.p||this.p;let b=null,bs=1e9;for(const p of D){if(seenBy(_a.copy(p).setY(p.y+1.1),.9)||q&&p.distanceTo(q.p)<9)continue;const s=p.distanceTo(at)+rnd(14);if(s<bs){bs=s;b=p}}if(b){const c=world.nav.near(b.x,b.z,4);this.p.copy(c?world.nav.at(...c):b)}this.heard=null;this.speed=0;this.set('lure')}
  hear(p,v){if(v>.45)this.heard=p.clone()}
  burn(k,p,d){const e=this.p.distanceTo(p);if(e>(k==='flash'?13:8))return;if(k==='flash'&&_a.copy(this.p).setY(this.p.y+1).sub(p).normalize().dot(d)<.75)return;if(this.st==='drag')this.free();this.who=null;cry(this,'scream',1.6,1.6);this.set('stun')}
  draw(dt){const on=this.on&&this.st!=='wait'&&this.st!=='fed',a=this.ape;if(on){const y=this.p.y+(this.st==='chase'?.95:1.22),j=this.st==='stun'?.15*Math.sin(U.time.value*40):0;yq.setFromEuler(new T.Euler(this.st==='stun'?.5:this.st==='chase'?-.1:.05,this.yaw+j,0,'YXZ'));const f=this.st==='lure'?2:0;a.set([f,this.p.x,y,this.p.z,yq.x,yq.y,yq.z,yq.w,0,0,0,0,0,0,1,0,0,0,0,0,0,1]);a.tick(dt)}a.show(on);if(a.tag&&on)a.tag.visible=this.st==='lure'}
  end(){this.ape.gone()}}
net.on.say=d=>{const m=foes[d.i];if(!m)return;const b=mimicVoice();play('call'+Math.floor(rnd(3)),{p:m.p.clone().setY(m.p.y+1),buf:b,g:b?1.7:.8,r:b?.94:1,ref:6})};

/* ---------- the Canopy Lurker: hangs above and waits for somebody to look down at their screen ---------- */
class Lurker extends Foe{constructor(){super('lurker','Canopy Lurker',70,1.5);const g=this.root=new T.Group();this.body=new T.Group();this.body.add(models.lurk_body.clone());this.jaw=new T.Group();const j=models.lurk_jaw.clone();j.position.set(0,1.0,.12);this.jaw.position.set(0,-1.0,-.12);this.jaw.add(j);this.body.add(this.jaw);g.add(this.body);this.arms=[0,1,2,3].map(i=>{const u=models.lurk_arm.clone(),f=models.lurk_fore.clone();g.add(u,f);return{u,f,s:i%2?1:-1,hind:i>1,foot:V(),to:V(),k:1}});g.traverse(o=>{if(o.isMesh){o.frustumCulled=false;if(!lite)o.castShadow=true}});scene.add(g);g.visible=false;this.perch=null;this.gaze=0;this.up=0;this.dripT=2}
  spots(){return world.all.filter(s=>s.n.startsWith('perch')).map(s=>V(...s.p))}
  think(dt){if(this.st==='drag'){this.p.y=Math.min(this.p.y+dt*1.5,(this.perch?.y??this.p.y+4)-.2);if(this.perch){this.p.x=lerp(this.p.x,this.perch.x,dt*.35);this.p.z=lerp(this.p.z,this.perch.z,dt*.35)}if(this.t>8){const u=this.who;this.who=null;both({t:'take',u});this.set('fed')}return}
    if(this.st==='wait'){if(this.t>this.delay)this.move();return}if(this.st==='fed'){if(this.t>12)this.move();return}if(this.st==='stun'){if(this.t>4)this.move();return}
    const L=prey();
    if(this.st==='hang'){let near=null,nd=1e9;for(const q of L){const h=Math.hypot(q.p.x-this.p.x,q.p.z-this.p.z),dy=this.p.y-q.p.y;if(dy>-1&&dy<16&&h<nd){nd=h;near=q}}_c.copy(this.p).setY(this.p.y-1.2);
      if(near&&nd<5.5){if((this.dripT-=dt)<0){this.dripT=rnd(1.4,3);cry(this,pick(['drip','creak']),.9)}if(near.down)this.gaze+=dt*(1.4-nd*.12);else this.gaze=Math.max(0,this.gaze-dt*.35);
        if(near.d.y>.35&&near.torch&&cone(near,_c,.4,16)){if((this.up+=dt)>1.3){cry(this,'hiss2',1.3);this.move()}}else this.up=0;
        if(this.gaze>3.2){this.drop=this.p.clone();this.land=near.p.clone();this.mark=near.u;cry(this,'creak',1.4,1.6);this.set('drop')}}
      else{this.gaze=0;if(this.t>22&&!lightOn(_c))this.move()}return}
    if(this.st==='drop'){const q=L.find(q=>q.u===this.mark);if(this.t<.45){if(q)this.land.lerp(q.p,.06);return}const k=Math.min(1,(this.t-.45)/.38);this.p.lerpVectors(this.drop,_a.copy(this.land).setY(this.land.y+.35),k*k);if(k>=1){if(q&&Math.hypot(q.p.x-this.p.x,q.p.z-this.p.z)<1.5&&Math.abs(q.p.y-this.land.y)<1.6){this.grab(q);return}const c=world.nav.near(this.p.x,this.p.z,3);if(c&&Math.abs(world.nav.at(...c).y-this.p.y)<2.5){this.p.copy(world.nav.at(...c));this.set('scuttle');cry(this,'scream',1.5,1.1)}else this.move()}return}
    if(this.st==='scuttle'){const[q,d]=this.nearest(L);if(!q||this.t>9||!this.walk(q.p,3.9,dt)&&this.t>2){this.move();return}this.who=q.u;if(d<1.7&&!blocked(q.p,_c.copy(this.p).setY(this.p.y+.8))){this.grab(q);return}if(Math.random()<dt*2.2)cry(this,'skitter',1)}}
  move(){const[q]=this.nearest(everyone().filter(q=>!q.ghost)),L=this.spots(),at=this.heard||q?.p||this.p;let b=null,bs=1e9;for(const p of L){if(this.perch&&p.distanceTo(this.perch)<1||seenBy(p,.6)||q&&p.distanceTo(q.p)<4)continue;const s=p.distanceTo(at)+rnd(12);if(s<bs){bs=s;b=p}}b??=pick(L);this.perch=b;this.p.copy(b);this.who=null;this.heard=null;this.gaze=this.up=0;this.yaw=rnd(6.28);this.set('hang')}
  hear(p,v){if(v>.5)this.heard=p.clone()}
  burn(k,p,d){if(_a.copy(this.p).setY(this.p.y-(this.st==='hang'?1:-.7)).distanceTo(p)>(k==='flash'?14:9))return;if(this.st==='drag')this.free();this.who=null;cry(this,'scream',1.6,1.3);if(this.st!=='hang')this.set('stun');else this.move()}
  centre(o){return o.copy(this.p).setY(this.p.y+(this.st==='hang'||this.st==='drop'||this.st==='drag'?-1.3:.6))}
  draw(dt){const g=this.root;g.visible=this.on&&this.st!=='wait'&&this.st!=='fed';if(!g.visible)return;const t=U.time.value,hang=this.st==='hang'||this.st==='drop'||this.st==='drag',air=this.st==='drop'&&this.t>.45;this.mix+=((hang?0:1)-this.mix)*Math.min(1,dt*9);const y=lerp(-1.35,1.28,this.mix),sw=hang?.05*Math.sin(t*.8+this.p.x):0;
    this.body.position.set(this.p.x+sw,this.p.y+y+(hang?0:.04*Math.sin(t*14)),this.p.z);this.body.rotation.set(this.st==='stun'?.5*Math.sin(t*30)*.3:.06*Math.sin(t*.7),this.yaw,sw*2,'YXZ');this.jaw.rotation.x=(this.st==='hang'?.12+.06*Math.sin(t*2):.75);this.body.updateMatrixWorld(true);
    const c=Math.cos(this.yaw),n=Math.sin(this.yaw);for(const[i,a]of this.arms.entries()){const sh=_a.set(a.s*(a.hind?.12:.19),a.hind?.1:-.6,0).applyMatrix4(this.body.matrixWorld);let fx,fy,fz;if(hang&&!air){fx=a.s*(a.hind?.16:.5);fy=1.3;fz=a.hind?.28:-.2;a.foot.set(this.p.x+fx*c+fz*n,this.p.y+(a.hind?0:.02),this.p.z-fx*n+fz*c);if(this.st==='drag'&&!a.hind){a.foot.set(this.p.x-n*.35,this.p.y-2.1,this.p.z-c*.35)}}
      else if(air){a.foot.set(sh.x+(a.s*.7*c-(a.hind?-.5:.9)*n),sh.y-(a.hind?-.9:1.1),sh.z+(-a.s*.7*n-(a.hind?-.5:.9)*c))}
      else{const X_=a.s*(a.hind?.95:.8),Z_=a.hind?.75:-.85;_b.set(this.p.x+X_*c+Z_*n,this.p.y+.04,this.p.z-X_*n+Z_*c);if(a.k>=1&&_b.distanceTo(a.foot)>.7&&this.arms.filter(q=>q.k<1).length<2){a.from=a.foot.clone();a.to.copy(_b).addScaledVector(_d.set(-n,0,-c),.35);a.k=0}if(a.k<1&&a.from){a.k=Math.min(1,a.k+dt*8);a.foot.lerpVectors(a.from,a.to,a.k);a.foot.y+=Math.sin(a.k*3.14)*.35}else if(a.foot.distanceTo(_b)>2.5)a.foot.copy(_b)}
      const L1=.78,L2=1.22,D=_d.copy(a.foot).sub(sh),dd=cl(D.length(),.3,L1+L2-.01);D.normalize();const f=(L1*L1-L2*L2+dd*dd)/(2*dd),hh=Math.sqrt(Math.max(0,L1*L1-f*f)),pole=_b.set(a.s*c*.8+(a.hind?.5:-.5)*n,hang?-.1:1.2,-a.s*n*.8+(a.hind?.5:-.5)*c);pole.addScaledVector(D,-pole.dot(D)).normalize();const el=_c.copy(sh).addScaledVector(D,f).addScaledVector(pole,hh);
      a.u.position.copy(sh);a.u.quaternion.setFromUnitVectors(DOWN,yv.copy(el).sub(sh).normalize());a.f.position.copy(el);a.f.quaternion.setFromUnitVectors(DOWN,yv.copy(a.foot).sub(el).normalize());a.f.scale.set(1,cl(el.distanceTo(a.foot)/1.27,.5,1.3),1)}}
  end(){scene.remove(this.root)}}
const yv=V();

/* ---------- the Cold One: nobody sees it without night vision. It means no harm, but batteries die around it ---------- */
class Cold extends Foe{constructor(){super('cold','The Cold One',95,1.8);this.hidden=true;this.ape=new Ape({fur:3,wrong:true});this.sayT=5}
  think(dt){if(this.st==='wait'){if(this.t>this.delay){this.p.copy(world.nav.at(...pick(world.nav.cells)));this.set('walk')}return}if(!this.goal||this.p.distanceTo(this.goal)<2||this.t>40){this.t=0;const[q]=this.nearest();let g=null;for(let i=0;i<12;i++){const p=world.nav.at(...pick(world.nav.cells));if(!g||q&&Math.abs(p.distanceTo(q.p)-9)<Math.abs(g.distanceTo(q.p)-9))g=p}this.goal=g}this.walk(this.goal,.9,dt)}
  draw(dt){const on=this.on&&this.st!=='wait',a=this.ape;if(on){yq.setFromEuler(new T.Euler(.2,this.yaw,0,'YXZ'));const s=.6*Math.sin(U.time.value*.9);a.set([32|16,this.p.x,this.p.y+1.75,this.p.z,yq.x,yq.y,yq.z,yq.w,...[-1,1].flatMap(k=>[this.p.x+Math.cos(this.yaw)*k*.5,this.p.y+1.0+.1*k*s,this.p.z-Math.sin(this.yaw)*k*.5,yq.x,yq.y,yq.z,yq.w])]);a.tick(dt);if(a.g&&!this.dressed){this.dressed=true;a.g.traverse(o=>o.layers.set(L_NIGHT));a.furM.userData.glow.value=1.2}
      const d=this.p.distanceTo(P.head);if(d<13&&(this.sayT-=dt)<0){this.sayT=rnd(5,9);play('cold',{p:this.p.clone().setY(this.p.y+1.5),g:.5});if(!this.told){this.told=true;ui.say(G.crew.lens?'Something cold is close. Try the night vision lens.':'It feels colder here. Something is close, and you cannot see it.',5)}}}
    a.show(on)}
  end(){this.ape.gone()}}

/* ---------- strange things. They hang where they should not ---------- */
const ODD=[['odd_effigy','Hanging effigy',30],['odd_chair','Floating chair',26],['odd_tvs','Dead channel',28],['odd_ring','Stone halo',26],['odd_mask','The mask',34]];
function place(seed){const r=seeded(seed),S=world.all.filter(s=>s.n.startsWith('anom')).sort(()=>r()-.5),k=[...ODD].sort(()=>r()-.5);for(let i=0;i<Math.min(4,S.length);i++){const[m,name,base]=k[i],g=models[m].clone();g.position.set(...S[i].p);g.rotation.y=r()*6.28;scene.add(g);odd.push({id:m,m,name,base,g,p:V(...S[i].p),y0:S[i].p[1],h:.5,ph:r()*6})}}

export function begin(seed){end();if(!world.nav)return;const r=seeded(seed^0x55),day=(G.crew.week-1)*3+G.crew.day,K=[new Stalker(),world.name==='forest'?new Lurker():new Mimic(seed%997),day>1?(world.name==='forest'?new Mimic(seed%997):new Lurker()):null,day>1||G.crew.lens?new Cold():null].filter(Boolean);K.forEach((m,i)=>{m.on=true;m.delay=[24,38,60,10][i]*(1-.06*Math.min(5,day));const s=world.all.filter(s=>s.n.startsWith('mon'));m.p.set(...s[Math.floor(r()*s.length)].p);foes.push(m)});place(seed)}
export function end(){for(const m of foes){m.end?.();if(m.root)scene.remove(m.root)}foes.length=0;for(const o of odd)scene.remove(o.g);odd.length=0}
export const noise=(p,v)=>{if(!lead()){net.send({t:'nz',p:p.toArray(),v});return}for(const m of foes)if(m.on&&m.p.distanceTo(p)<8+v*40)m.hear(p,v)};net.on.nz=d=>{if(lead()&&Array.isArray(d.p)&&d.p.every(Number.isFinite))noise(V(...d.p),cl(+d.v||0,0,1))};
setBurn((k,p,d)=>{if(lead())for(const m of foes)if(m.on&&m.st!=='wait')m.burn(k,p,d)});
net.on.flick=d=>{flicker.t=cl(+d.s||.4,0,2)};
const STS=['wait','hunt','drag','fed','stun','lure','stare','chase','hang','drop','scuttle','walk'];let sendT=0;
export function tick(dt){if(!foes.length&&!odd.length)return;const L=lead();
  for(const m of foes){m.t+=dt;if(L){m.think(dt)}else if(m.net){m.p.lerp(m.net.p,Math.min(1,m.p.distanceTo(m.net.p)>4||m.kind==='stalker'?1:dt*10));m.yaw+=wrap(m.net.yaw-m.yaw)*Math.min(1,dt*10)}
    m.dist=m.p.distanceTo(P.head);m.draw(dt)}
  if(L&&(sendT-=dt)<0){sendT=.12;net.send({t:'mon',l:foes.map(m=>[STS.indexOf(m.st),+m.p.x.toFixed(2),+m.p.y.toFixed(2),+m.p.z.toFixed(2),+m.yaw.toFixed(2),m.who||'',m.pose||0])})}
  for(const o of odd){const t=U.time.value+o.ph;o.g.position.y=o.y0+.07*Math.sin(t*.8);if(o.m!=='odd_tvs'&&o.m!=='odd_effigy')o.g.rotation.y+=dt*.35;if(o.m==='odd_effigy')o.g.rotation.z=.06*Math.sin(t);if(o.m==='odd_tvs'&&o.g.position.distanceTo(P.head)<10&&!(o.snd>t)){o.snd=t+2.4;play('static',{p:o.p,g:.25})}}
  // cameras go wrong near them
  for(const c of items.values())if(c.type==='cam'){let s=0,dr=1;for(const m of foes)if(m.on&&m.st!=='wait'){const d=m.p.distanceTo(c.p);s=Math.max(s,cl(.5-d/(m.kind==='cold'?16:9),0,.5));if(m.kind==='cold'&&d<8)dr=2.4}c.static=s;c.drain=dr}}
net.on.mon=(d,f)=>{if(lead()||!Array.isArray(d.l))return;d.l.forEach((a,i)=>{const m=foes[i];if(!m||!Array.isArray(a)||!a.slice(0,5).every(Number.isFinite))return;const s=STS[a[0]]||'wait';if(s!==m.st)m.set(s);m.net={p:V(a[1],a[2],a[3]),yaw:a[4]};m.who=a[5]||null;m.pose=a[6]|0})};
export const restless=()=>foes.some(m=>m.on&&m.dist<11&&!['wait','fed','walk'].includes(m.st));
/* what a camera can film */
const box_={};setSubjects(()=>{const L=[];for(const m of foes){if(!m.on||m.st==='wait'||m.st==='fed')continue;L.push({id:m.kind,name:m.name,p:m.centre(V()),h:m.h,base:m.base,hidden:m.hidden,chasing:(m.st==='chase'||m.st==='scuttle')&&m.who,dragging:m.st==='drag'&&m.who,freed:U.time.value-m.freedT<4&&'f'+Math.round(m.freedT)})}for(const o of odd)L.push(o);for(const q of net.mates())if(!q.ghost)L.push({id:q.u,name:q.name,p:q.p,h:.4,base:5});return L},p=>{let b=null,d=1e9;for(const m of foes)if(m.on&&!['wait','fed'].includes(m.st)&&m.p.distanceTo(p)<d){d=m.p.distanceTo(p);b=m}return b});

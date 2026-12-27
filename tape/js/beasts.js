// The Listener, the Butcher, the Weeper and the Angler: how each one hunts, and how its parts move. Models from tools/beasts.py.
import {T,V,cl,lerp,lite,scene,U,rnd,pick,glowDot} from './core.js';import {world,blocked} from './world.js';import {play} from './audio.js';import {bait} from './items.js';import {part} from './bodies.js';import * as Gore from './gore.js';import {G,both} from './state.js';
const _a=V(),_c=V(),_d=V();
/* jointed parts: what hangs off what, and where its joint is */
function rig(pre,J){const b={};b.root=new T.Group();for(const[n,mesh,up,x,y,z,flip]of J){const o=new T.Group();if(mesh){const m=part(pre+mesh);if(flip)m.scale.x=-1;o.add(m)}o.position.set(x,y,z);(b[up]||b.root).add(o);b[n]=o}b.root.traverse(o=>{if(o.isMesh){o.frustumCulled=false;if(!lite)o.castShadow=true}});scene.add(b.root);b.root.visible=false;return b}
const body=(hip,sx,sy,neck,arm,leg,lx)=>[['hips',0,'root',0,hip,0],['torso','torso','hips',0,0,0],['head','head','torso',0,...neck],['armL','arm','torso',-sx,sy,.03,1],['foreL','fore','armL',0,-arm,0,1],['armR','arm','torso',sx,sy,.03],['foreR','fore','armR',0,-arm,0],...(leg?[['thighL','thigh','hips',-lx,-.04,0,1],['shinL','shin','thighL',0,-leg,0,1],['thighR','thigh','hips',lx,-.04,0],['shinR','shin','thighR',0,-leg,0]]:[])];

export function breed({Foe,cry,cone,prey,everyone,seenBy,inVan,paceOf,step_,hid}){
  /* somewhere dark that nobody is looking at */
  const den=(m,min=9,to)=>{const[q]=m.nearest(),at=to||q?.p||m.p,N=world.nav;let b=null,bs=1e9;for(const s of world.all){if(!s.n.startsWith('dark'))continue;const p=V(...s.p);if(q&&p.distanceTo(q.p)<min||seenBy(_a.copy(p).setY(p.y+1),.9)||m.pals().some(o=>o.p.distanceTo(p)<4))continue;const v=p.distanceTo(at)+rnd(16);if(v<bs){bs=v;b=p}}if(b){const c=N.near(b.x,b.z,4);return c?N.at(...c):b}
    for(let i=0;i<60;i++){const p=N.at(...pick(N.cells));if(!inVan(p)&&!seenBy(_a.copy(p).setY(p.y+1))&&(!q||p.distanceTo(q.p)>min))return p}return m.p.clone()};
  const near=(m,min,max)=>{const N=world.nav,[q]=m.nearest(everyone().filter(q=>!q.ghost));let b=null,bs=1e9;for(let i=0;i<24;i++){const p=N.at(...pick(N.cells)),d=q?p.distanceTo(q.p):min,s=Math.max(0,min-d)+Math.max(0,d-max)+rnd(3);if(!inVan(p)&&s<bs){bs=s;b=p}}return b||m.p.clone()};
  class Beast extends Foe{constructor(...a){super(...a);this.amp=0;this.gait=0;this.jw=0}
    pals(){return this.all.filter(o=>o!==this&&o.on)}
    mug(o){return this.snout.getWorldPosition(o)}
    look(z,y){this.snout=new T.Object3D();this.snout.position.set(0,y,z);this.b.head.add(this.snout)}
    out(){return this.on&&this.st!=='wait'&&this.st!=='fed'}
    // how fast it is really going, for its legs. Returns the angle of the stride
    stride(dt,len){const e=this.wp??=this.p.clone(),v=Math.hypot(this.p.x-e.x,this.p.z-e.z);e.copy(this.p);if(v<1.5)this.gait+=v/len*Math.PI*2;this.amp+=((v/dt>.25&&v<1.5?1:0)-this.amp)*Math.min(1,dt*8);const n=Math.floor(this.gait/Math.PI);if(n!==this.stepN){this.stepN=n;if(v>0&&this.dist<28)this.foot?.()}return this.gait}
    ease(o,ax,v,dt,k=10){o.rotation[ax]+=(v-o.rotation[ax])*Math.min(1,dt*k)}
    legs(w,g,dt,crouch=0){const b=this.b;for(const[s,t,h]of[[1,b.thighL,b.shinL],[-1,b.thighR,b.shinR]]){t.rotation.x=lerp(t.rotation.x,Math.sin(w)*s*.62*g+crouch,Math.min(1,dt*18));h.rotation.x=lerp(h.rotation.x,-Math.max(0,Math.cos(w)*s)*.95*g-crouch*1.9,Math.min(1,dt*18))}}
    gone(){this.who=null;this.path=null;this.goal=null}
    end(){scene.remove(this.b.root)}}

  /* ---------- the Listener: it has no eyes. Noise and running feet bring it. Stand still and it walks right past ---------- */
  class Listener extends Beast{constructor(){super('listener','The Listener',74,2.4);this.b=rig('lis_',[...body(1.16,.21,.70,[.80,.05],.62,.6,.09),['earL','ear','head',-.075,.17,0,1],['earR','ear','head',.075,.17,0]]);this.root=this.b.root;this.look(-.24,.13);this.reach=.72;this.foot=()=>play(step_(),{p:this.p.clone(),g:this.st==='chase'?1:.55,r:.85})}
    think(dt){if(this.st==='drag')return this.drag(dt);if(this.st==='wait'){if(this.t>this.delay){this.p.copy(near(this,20,40));this.set('roam')}return}if(this.st==='fed'){if(this.t>13){this.gone();this.p.copy(den(this,16));this.set('roam')}return}if(this.st==='stun'){if(this.t>(this.stun||5)){this.stun=0;this.gone();this.set('roam')}return}
      const L=prey();for(const q of L){const d=q.p.distanceTo(this.p),v=q.toy?0:paceOf(q,dt);
        if(d<2.1&&(v>.9||q.toy)&&!blocked(q.p,_c.copy(this.p).setY(this.p.y+1.5))||d<.95){this.grab(q);return}      // you moved, or it walked into you
        if(v>3.6&&d<15||v>1.3&&d<5.5)this.hear(q.p,v>3.6?.8:.4)}
      if(this.st==='roam'){this.goal??=near(this,5,20);const at=this.p.distanceTo(this.goal);if(at<1.6||this.t>30||!this.walk(this.goal,1.35,dt)&&this.t>1){this.goal=null;this.set('listen')}return}
      if(this.st==='listen'){if((this.ckT=(this.ckT||0)-dt)<0){this.ckT=rnd(.8,1.7);cry(this,'chitter',1.3,.62)}if(this.t>(this.long??=rnd(2.5,5))){this.long=null;this.goal=null;this.set('roam')}return}
      if(this.st==='chase'){this.lost=(this.lost||0)+dt;if(!this.goal||this.p.distanceTo(this.goal)<1.3||this.t>14||!this.walk(this.goal,this.lost<4?4.7:3.6,dt)&&this.t>1){this.goal=null;this.long=rnd(4,6);this.set('listen')}}}
    hear(p,v){if(v<.3||!['roam','listen','chase'].includes(this.st)||inVan(p))return;const fresh=this.st!=='chase';this.goal=p.clone().setY(p.y);const c=world.nav.near(p.x,p.z,4);if(c)this.goal=world.nav.at(...c);this.lost=0;if(fresh){cry(this,'shriek',1.6,.72);this.set('chase')}}
    // light means nothing to it. Loud things hurt
    burn(k,p,d){const e=this.p.distanceTo(p);if(this.st==='drag'){if(e>9)return;this.free()}else if(k==='flash'||k==='flare'){if(e<14)this.hear(p,.5);return}else if(e>9)return;this.gone();cry(this,'scream',1.7,1.45);this.stun=k==='horn'?7:5.5;this.set('stun')}
    draw(dt){const b=this.b,r=b.root;r.visible=this.out();if(!r.visible)return;const t=U.time.value,run=this.st==='chase',lis=this.st==='listen',held=this.st==='drag',stun=this.st==='stun',w=this.stride(dt,run?2.5:1.5),g=this.amp,E=(o,ax,v,k)=>this.ease(b[o],ax,v,dt,k);r.position.copy(this.p);r.rotation.y=this.yaw;
      b.hips.position.y=1.16-(run?.2:lis?.1:.03)*1-.03*Math.abs(Math.sin(w))*g-(stun?.35:0);E('torso','x',run?-.75:held?-.2:stun?-.9:lis?-.38:-.28);b.torso.rotation.z=.05*Math.sin(w)*g+(stun?.08*Math.sin(t*37):0);this.legs(w,g*(run?1.25:.8),dt,run?.45:lis?.28:stun?.8:.1);
      // it turns its head in little jumps, to hear where you are
      if((this.tk=(this.tk||0)-dt)<0){this.tk=rnd(.25,.9);this.hy=lis||!g?rnd(-1,1):rnd(-.35,.35);this.hz=rnd(-.5,.5)}E('head','y',held||run?0:this.hy||0,22);E('head','z',held?0:stun?.4*Math.sin(t*41):(this.hz||0)*(run?.3:1),22);E('head','x',run?.7:held?.12:stun?.3:.3);
      const f=stun?1.15:.16*Math.sin(t*9)*(lis?1:.4);b.earL.rotation.set(0,(run?-.5:-.1)-f,-(stun?.9:.06*Math.sin(t*2.3)));b.earR.rotation.set(0,(run?.5:.1)+f,stun?.9:.06*Math.sin(t*2.1));
      const s=Math.sin(w)*.5*g;E('armL','x',held?1.45:stun?2.6:run?.9-s*1.6:.45-s);E('armR','x',held?1.45:stun?2.6:run?.9+s*1.6:.45+s);E('foreL','x',held?.5:stun?1.7:run?.6:.35);E('foreR','x',held?.5:stun?1.7:run?.6:.35);E('armL','z',held?.12:-.14);E('armR','z',held?-.12:.14);
      if(this.dist<16&&(this.brT=(this.brT||0)-dt)<0){this.brT=rnd(3,5);play('breath',{p:this.p.clone().setY(this.p.y+1.7),g:.9,r:1.3})}}}

  /* ---------- the Butcher: he always knows where you are, and light does nothing. But he runs in straight lines ---------- */
  class Butcher extends Beast{constructor(){super('butcher','The Butcher',80,2.5);const J=body(1.0,.42,.74,[.88,-.10],.52,.46,.17);J.find(j=>j[0]==='foreR')[1]='forer';this.b=rig('but_',J);this.root=this.b.root;this.look(-.24,.14);this.reach=.82;this.sp=1;this.cool=4;this.foot=()=>{play('stone',{p:this.p.clone(),g:1.5,r:.5,ref:7});play('drop',{p:this.p.clone(),g:.7,r:.45})}}
    think(dt){if(this.st==='drag')return this.drag(dt);if(this.st==='wait'){if(this.t>this.delay){this.p.copy(near(this,24,45));this.set('walk');cry(this,'growl',2,.55)}return}if(this.st==='fed'){if(this.t>12){this.gone();this.p.copy(den(this,20));this.set('walk')}return}if(this.st==='stun'){if(this.t>(this.stun||5)){this.stun=0;this.gone();this.cool=3;this.set('walk')}return}
      const[q,d]=this.nearest();_c.copy(this.p).setY(this.p.y+1.4);this.cool-=dt;
      if(this.st==='charge'){const s=dt*8.6*Math.min(1,.35+this.t*2),x=this.p.x+this.way.x*s,z=this.p.z+this.way.z*s,y=world.nav.y(x,z);
        for(const h of prey())if(h.p.distanceTo(_c)<1.5){this.grab(h);return}
        if(y===null||Math.abs(y-this.p.y)>.8){cry(this,'stone',2.4,.45);cry(this,'crunch',1.6,.6);cry(this,'growl',1.6,.8);both({t:'flick',s:.8});this.stun=5.5;this.who=null;this.set('stun');return}
        this.p.set(x,y,z);if(this.t>2.3){this.who=null;this.cool=5;this.set('walk')}return}
      if(this.st==='stare'){if(q&&this.t<.95){this.face(q.p,Math.min(1,dt*7));this.way.set(-Math.sin(this.yaw),0,-Math.cos(this.yaw))}if(this.t>1.35){this.set('charge');cry(this,'scream',1.8,.5)}return}
      if(!q){this.goal??=near(this,8,24);if(!this.walk(this.goal,1.3,dt)||this.p.distanceTo(this.goal)<2)this.goal=null;return}this.goal=null;
      if(d<1.6&&!blocked(q.p,_c)){this.grab(q);return}
      if(this.cool<0&&d>3&&d<15&&!blocked(q.p,_c)&&this.clear(q.p,d)){this.who=q.u;this.way=_d.copy(q.p).sub(this.p).setY(0).normalize().clone();this.set('stare');cry(this,'growl',2.2,.75);return}
      this.walk(q.p,d>26?2.6:1.7,dt)}
    clear(p,d){const N=world.nav;let y=this.p.y;for(let s=.5;s<d-.5;s+=.4){const h=N.y(lerp(this.p.x,p.x,s/d),lerp(this.p.z,p.z,s/d));if(h===null||Math.abs(h-y)>.8)return false;y=h}return true}
    burn(k,p,d){const e=this.p.distanceTo(p);if(k==='flash'&&this.st!=='drag'){if(e<14&&this.st==='walk')this.cool=0;return}if(e>9)return;if(this.st==='drag')this.free();else if(k==='flare')return;this.gone();cry(this,'scream',1.7,.6);this.stun=5;this.set('stun')}
    draw(dt){const b=this.b,r=b.root;r.visible=this.out();if(!r.visible)return;const t=U.time.value,run=this.st==='charge',wind=this.st==='stare',held=this.st==='drag',stun=this.st==='stun',w=this.stride(dt,run?2.6:1.5),g=this.amp,E=(o,ax,v,k)=>this.ease(b[o],ax,v,dt,k);if(stun&&this.wasRun)this.crashT=t;this.wasRun=run;r.position.copy(this.p);r.rotation.y=this.yaw;
      b.hips.position.y=1.0-.05*Math.abs(Math.sin(w))*g-(stun?.38:wind?.12:0);E('torso','x',run?-.62:wind?.16:stun?-.75:held?-.1:-.14);b.torso.rotation.z=.10*Math.sin(w)*g;b.torso.rotation.y=.12*Math.sin(w)*g;this.legs(w,g*(run?1.2:.75),dt,run?.2:stun?.95:.06);
      E('head','x',run?.5:stun?-.3+.1*Math.sin(t*9):.1);E('head','z',wind?.35*Math.sin(t*23):.12*Math.sin(t*.9));const s=Math.sin(w)*.42*g;E('armL','x',held?1.4:run?1.25:stun?.2:.1-s);E('foreL','x',held?.55:run?.5:.35);E('armR','x',held?2.5:wind?2.9:run?2.3+.3*Math.sin(w):stun?.3:.12+s,wind?6:12);E('foreR','x',held?.7:wind?.6:run?.5:.3);E('armL','z',-.24);E('armR','z',.24);b.foreR.rotation.y=.75;
      if(this.dist<22&&(this.brT=(this.brT||0)-dt)<0){this.brT=rnd(2.6,4);play('breath',{p:this.p.clone().setY(this.p.y+1.8),g:1.6,r:.5})}if(this.dist<18&&(this.drT=(this.drT||0)-dt)<0){this.drT=rnd(.5,1.2);Gore.drip(b.foreR.getWorldPosition(V()).setY(this.p.y+.6))}}}

  /* ---------- the Weeper: she only wants to be left in the dark. Put a light on her and she gets up ---------- */
  class Weeper extends Beast{constructor(){super('weeper','The Weeper',72,1.8);this.b=rig('wee_',[...body(1.02,.155,.39,[.49,.03],.33),['gown','gown','hips',0,0,0],['jaw','jaw','head',0,.035,-.02]]);this.root=this.b.root;this.look(-.14,.09);this.reach=.55;this.hot=0}
    think(dt){if(this.st==='drag')return this.drag(dt);if(this.st==='wait'){if(this.t>this.delay)this.sit();return}if(this.st==='fed'){if(this.t>10)this.sit();return}if(this.st==='stun'){if(this.t>(this.stun||5)){this.stun=0;this.sit()}return}
      const e=_c.copy(this.p).setY(this.p.y+(this.st==='weep'?.7:1.4)),lit=everyone().find(q=>!q.ghost&&q.torch&&!hid(q.u)&&cone(q,e,.36,15)),[q,d]=this.nearest();
      if(this.st==='weep'){if((this.sbT=(this.sbT||0)-dt)<0){this.sbT=rnd(2.6,4.4);cry(this,'sob',.8+this.hot*.4,rnd(.92,1.08))}
        this.hot=cl(this.hot+(lit?dt/(lit.p.distanceTo(this.p)<6?1.3:2.2):-dt*.3),0,1);const by=this.hot>=1?lit:q&&d<1.7&&!blocked(q.p,e)?q:null;
        if(by){this.who=by.u;this.hot=0;this.dim=0;cry(this,'sting',1);this.set('stare');return}if(this.t>70&&!seenBy(e,.9)&&(!q||d>12))this.sit();return}
      const v=prey().find(o=>o.u===this.who);if(this.st==='stare'){if(v)this.face(v.p,Math.min(1,dt*3));if(this.t>1.7){this.set('chase');cry(this,'scream',2,1.25)}return}
      if(!v){this.sit();return}const dv=v.p.distanceTo(this.p);if(dv<1.4&&!blocked(v.p,e)){this.grab(v);return}
      // light is all she can follow. Turn it off and she loses you
      this.dim=v.torch?0:(this.dim||0)+dt;if(this.dim>1.6&&dv>2.6||this.t>16||inVan(v.p)||!this.walk(v.p,v.torch?5.1:3.4,dt)&&this.t>2){cry(this,'sob',1.4,.8);this.gone();this.set('stun');this.stun=2.5}}
    sit(){this.gone();this.hot=0;this.p.copy(den(this,10));this.yaw=rnd(6.28);this.set('weep')}
    burn(k,p,d){const e=this.p.distanceTo(p);if(e>(k==='flash'?13:9))return;if(this.st==='weep'&&k!=='horn'&&k!=='bang'){this.hot=1.2;return}if(this.st==='drag')this.free();this.gone();cry(this,'scream',1.6,1.7);this.stun=5;this.set('stun')}
    draw(dt){const b=this.b,r=b.root;r.visible=this.out();if(!r.visible)return;const t=U.time.value,sit=this.st==='weep',run=this.st==='chase',held=this.st==='drag',stun=this.st==='stun',up=this.st==='stare',w=this.stride(dt,1.7),g=this.amp,E=(o,ax,v,k)=>this.ease(b[o],ax,v,dt,k);r.position.copy(this.p);r.rotation.y=this.yaw;
      const y=sit||stun?.52:1.02;b.hips.position.y+=(y-b.hips.position.y)*Math.min(1,dt*(sit?6:2.2));const h=sit?.035*Math.sin(t*7)*Math.max(0,Math.sin(t*1.1)):0;E('torso','x',(sit?-.55:run?-.55:stun?-.6:held?-.15:.06)+h,sit?8:5);E('gown','x',run?.42+.1*Math.sin(w):0,6);b.gown.rotation.z=.07*Math.sin(w)*g;E('head','x',sit?-.5:run?.45:up?.1:.05,6);
      // her head shakes too fast to see
      b.head.rotation.y=(run||up&&this.t>1||stun)?.35*Math.sin(t*67)*Math.sin(t*23):0;b.head.rotation.z=up?.55*cl(this.t/1.5,0,1):run?.2*Math.sin(t*43):0;this.jw+=((run||held?1:up&&this.t>1.1?.8:.05)-this.jw)*Math.min(1,dt*9);b.jaw.rotation.x=-this.jw*.55;b.jaw.position.y=.035-this.jw*.05;b.jaw.scale.y=1+this.jw*.7;
      const s=run?.22*Math.sin(t*31):0;E('armL','x',sit?.8:run||held?1.5+s:up?.15:.1);E('armR','x',sit?.8:run||held?1.5-s:up?.15:.1);E('foreL','x',sit?2.15:run||held?.25:.12);E('foreR','x',sit?2.15:run||held?.25:.12);E('armL','z',sit?.2:-.12);E('armR','z',sit?-.2:.12);E('foreL','z',sit?.32:0);E('foreR','z',sit?-.32:0)}}

  /* ---------- the Angler: a warm light in the dark, like a lamp a friend put down. Do not go and get it ---------- */
  class Angler extends Beast{constructor(){super('angler','The Angler',76,1.3);const L=[];for(let i=0;i<6;i++){const s=i%2?1:-1,z=[-.12,.28,.62][i>>1];L.push(['l'+i,'leg','head',s*.36,.52,z],['c'+i,'claw','l'+i,0,-.52,0])}this.b=rig('ang_',[['hips',0,'root',0,0,0],['head','body','hips',0,0,0],['jaw','jaw','head',0,.34,0],['rod','rod','head',0,.92,-.05],...L]);this.root=this.b.root;this.look(-.42,.66);this.reach=.72;this.dot=glowDot(0xffb45a,.8);scene.add(this.dot);this.bulb=V();this.on_=1;this.shy=0;this.beam={p:this.bulb,i:0};bait.push(this.beam);this.foot=()=>play('skitter',{p:this.p.clone(),g:.6,r:.6});this.b.root.traverse(o=>{if(o.isMesh&&o.material.name.startsWith('glow')){o.material=o.material.clone();this.wire=o.material}})}
    think(dt){if(this.st==='drag')return this.drag(dt);if(this.st==='wait'){if(this.t>this.delay)this.settle();return}if(this.st==='fed'){if(this.t>12)this.settle();return}if(this.st==='stun'){if(this.t>(this.stun||5)){this.stun=0;this.settle()}return}
      const[q,d]=this.nearest(),e=_c.copy(this.p).setY(this.p.y+.75);if(this.st==='flee'){if(this.t>1.2)this.settle();return}
      if(this.st==='lure'){if(q&&d<9)this.face(q.p,Math.min(1,dt*.5));if(q&&d<2.7&&!blocked(q.p,e)){this.who=q.u;this.set('stare');cry(this,'gurgle',1.6,.6);return}
        // it does not like being looked at with a light. The lamp goes out, and it is somewhere else
        const lit=everyone().some(o=>!o.ghost&&o.torch&&o.p.distanceTo(this.p)>3.2&&cone(o,e,.22,14));this.shy=cl(this.shy+(lit?dt:-dt*.4),0,3);if(this.shy>2.4){this.shy=0;cry(this,'hiss2',1.4,.7);both({t:'flick',s:.5});this.set('flee');return}
        if((this.brT=(this.brT||4)-dt)<0){this.brT=rnd(5,9);cry(this,'gurgle',.5,.55)}if(this.t>(this.stay??=rnd(35,55))&&!seenBy(e,.9)&&(!q||d>8)){this.stay=null;this.settle()}return}
      if(this.st==='stare'){if(q)this.face(q.p,Math.min(1,dt*9));if(this.t>.5){if(q&&d<2.9&&!blocked(q.p,e)){this.grab(q);return}cry(this,'crunch',1.8,.6);this.set('chase')}return}
      if(this.st==='chase'){if(q&&d<1.5&&!blocked(q.p,e)){this.grab(q);return}if(!q||this.t>7||inVan(q.p)||!this.walk(q.p,3.3,dt)&&this.t>1.5){this.who=null;this.set('flee')}}}
    settle(){this.gone();this.shy=0;this.p.copy(den(this,11));const[q]=this.nearest(everyone().filter(q=>!q.ghost));if(q)this.face(q.p);this.set('lure')}
    burn(k,p,d){const e=this.p.distanceTo(p);if(e>(k==='flash'?13:9))return;if(this.st==='drag')this.free();this.gone();cry(this,'scream',1.6,.7);this.stun=5;this.set('stun')}
    draw(dt){const b=this.b,r=b.root,vis=this.out()&&this.st!=='flee';r.visible=vis;const t=U.time.value,lure=this.st==='lure',held=this.st==='drag',run=this.st==='chase',bite=this.st==='stare',k=lure?1-.25*(Math.sin(t*1.9)>.93)-.5*(Math.sin(t*.61)>.985):held?.7:0;this.on_+=((vis?k:0)-this.on_)*Math.min(1,dt*(lure?3:14));this.dot.visible=vis&&this.on_>.03;this.beam.i=vis?this.on_*2.2:0;if(!vis)return;
      const w=this.stride(dt,1.1),E=(o,ax,v,q)=>this.ease(b[o],ax,v,dt,q);r.position.copy(this.p);r.rotation.y=this.yaw;b.hips.position.y=(lure?-.2:.08)+.02*Math.sin(t*1.3)+(run?.05*Math.sin(w*2):0);b.hips.position.z=bite?-.5*cl((this.t-.3)/.2,0,1):0;this.jw+=((lure?.10+.05*Math.sin(t*1.1):bite?1:held?.55+.35*Math.sin(t*11):run?.5+.4*Math.sin(t*15):.6)-this.jw)*Math.min(1,dt*13);b.jaw.rotation.x=-this.jw*.55;E('head','x',bite||held?.3*this.jw:0);b.head.rotation.z=.03*Math.sin(t*.9)+(run?.07*Math.sin(w):0);
      b.rod.rotation.x=.08*Math.sin(t*.8)+(lure?0:1.1);b.rod.rotation.z=.10*Math.sin(t*.63);for(let i=0;i<6;i++){const s=i%2?1:-1,q=b['l'+i],c=b['c'+i],ph=w*1+i*2.1,m=this.amp;q.rotation.set(.35*Math.sin(ph)*m,0,s*(1.15+.05*Math.sin(t*1.7+i)+.25*Math.max(0,Math.cos(ph))*m));c.rotation.z=-s*(1.05+.2*Math.max(0,Math.cos(ph))*m)}
      this.bulb.set(0,.27,-.8);b.rod.updateWorldMatrix(true,false);this.bulb.applyMatrix4(b.rod.matrixWorld);this.dot.position.copy(this.bulb);this.dot.scale.setScalar(.35+.55*this.on_);this.dot.material.opacity=this.on_;this.wire?.emissive.setRGB(2*this.on_+.02,1.4*this.on_,.75*this.on_);if(held&&(this.drT=(this.drT||0)-dt)<0){this.drT=.2;Gore.drip(this.mug(V()))}}
    end(){super.end();scene.remove(this.dot);const i=bait.indexOf(this.beam);if(i>=0)bait.splice(i,1)}}
  return{listener:Listener,butcher:Butcher,weeper:Weeper,angler:Angler}}

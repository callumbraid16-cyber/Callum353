// You: moving with your hands in VR, or with keys or a thumb. The hands follow the open-source GorillaLocomotion rules by
// Another Axiom (MIT licence): a hand that touches something stays put and your body moves around it.
import {T,V,cl,camera,rig,scene,renderer,inVR,UP,lite,wrap,L_SELF,lerp} from './core.js';
import {world,near,pushOut,cast,ray,blocked,C,S,kindOf} from './world.js';
import {play} from './audio.js';import {air as soaking} from './sky.js';import {makeHand,bend} from './apes.js';import {G,mine} from './state.js';
const EYE=1.15,HAND_R=.055,ARM=1.45,HIST=8,GRAV=9.8;
export const keys={},joy={x:0,y:0};
export const P={head:V(),dir:V(0,0,-1),vel:V(),yaw:0,pitch:0,grounded:false,speed:0,jump:false,ghost:false,glide:false,grab:null,two:false,down:0,heavy:0,torch:true,finder:0,picks:false,noise:()=>{},
  hands:[0,1].map(i=>({p:V(),q:new T.Quaternion(),aim:new T.Quaternion(),held:null,v:V(),old:V()}))};      // 0 left, 1 right. aim is where the thing in your hand points
const last=V(),_a=V(),_b=V(),_m=V(),_o=V(),_p=V(),_q=new T.Quaternion(),_e=new T.Euler();
const pace=()=>(1-.14*P.heavy*(P.picks?.35:1))*(P.boost>0?1.38:1);
/* the grapple gun reels you in, and lets go with a hop at the top */
function reel(dt){const h=P.hook;if(!h)return;h.t+=dt;_a.copy(h.p).addScaledVector(h.n,.45).sub(P.head);const d=_a.length();if(P.grab||P.ghost||d<.75||h.t>2.6||h.t>.35&&h.old-d<dt*1.2&&(h.slow=(h.slow||0)+dt)>.25){P.hook=null;if(!P.ghost){P.vel.multiplyScalar(.35);P.vel.y=Math.max(P.vel.y,h.n.y>.5?1:3.6)}return}h.old=d;P.vel.copy(_a.multiplyScalar(Math.min(14,4+h.t*30)/d));P.grounded=false}
const SOUND=[[/ground|cloth|canvas|paper/,'ground'],[/wood|boards|bark|pine|log|heart|plank|rope/,'wood'],[/steel|metal|rust|clad|van|yellow|teal|dark|green|stripe/,'metal']],kind=f=>{const k=kindOf(f);for(const[r,n]of SOUND)if(r.test(k))return n;return'stone'};
const thud=(f,v,p)=>{play(kind(f),{p,g:.25+v*.8,r:1.15-v*.3,echo:true});P.noise(v)};

export function spawn(s,off=0){P.vel.set(0,0,0);P.grab=null;const x=s.p[0]+Math.cos(s.a)*off,z=s.p[2]-Math.sin(s.a)*off,y=s.p[1];
  if(inVR()){rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);rig.position.add(_a.set(x,y+1.1,z).sub(P.head));camera.getWorldDirection(_a);turn(s.a-Math.atan2(-_a.x,-_a.z))}else{rig.rotation.y=0;rig.position.set(x,y+EYE+.05,z);camera.position.set(0,0,0);P.yaw=s.a;P.pitch=0;camera.rotation.set(0,s.a,0,'YXZ')}
  rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);last.copy(P.head);for(const h of vr)h.on=false}
// never through a wall, never out of the map
function guard(){camera.getWorldPosition(P.head);if(!P.ghost&&last.distanceTo(P.head)<4&&blocked(last,P.head)){rig.position.add(_b.copy(last).sub(P.head));P.vel.multiplyScalar(.2);rig.updateMatrixWorld(true);camera.getWorldPosition(P.head)}
  const m=world.map;if(P.head.y>m.top){rig.position.y-=P.head.y-m.top;if(P.vel.y>0)P.vel.y=0}
  if(m.outside){const r=Math.hypot(P.head.x,P.head.z);const R=m.reach||57;if(r>R){rig.position.x-=P.head.x*(1-R/r);rig.position.z-=P.head.z*(1-R/r)}}
  if(P.head.y<-14||m.outside!==true&&Math.max(Math.abs(P.head.x),Math.abs(P.head.z))>60)spawn(world.spots.spawn);
  rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);last.copy(P.head)}

/* ---------- keys and thumbs ---------- */
let stepD=0,bob=0,lag=0,lean=0,still=0,dip=0,dipV=0;
function walk(dt){const f=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)-joy.y,s=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+joy.x,l=Math.max(1,Math.hypot(f,s)),run=keys.ShiftLeft||keys.ShiftRight||Math.hypot(joy.x,joy.y)>.95,vel=P.vel,yaw=P.yaw;P.run=!!run&&(f||s)!==0&&!P.finder;
  lean+=((P.ghost?0:-s/l*.014*Math.min(1,P.speed/3))-lean)*Math.min(1,dt*7);camera.rotation.set(P.pitch,yaw,lean,'YXZ');
  if(P.ghost){_a.set(s,0,-f).applyQuaternion(camera.quaternion);_a.y+=(keys.Space||P.jump?1:0);vel.lerp(_a.multiplyScalar(run?9:5),Math.min(1,dt*5));rig.position.addScaledVector(vel,dt);rig.updateMatrixWorld(true);guard();return}
  const sp=(P.finder>.5?1.9:P.run?5.6:3.3)*pace()/l,wx=(-Math.sin(yaw)*f+Math.cos(yaw)*s)*sp,wz=(-Math.cos(yaw)*f-Math.sin(yaw)*s)*sp,k=Math.min(1,dt*(P.grounded?11:3)),want=P.jump||keys.Space,y0=rig.position.y,g0=P.grounded;
  vel.x+=(wx-vel.x)*k;vel.z+=(wz-vel.z)*k;vel.y-=11*dt;if(P.glide&&vel.y<-1.5)vel.y=-1.5;if(want&&P.grounded){vel.y=4.9;P.grounded=false}
  const n=Math.max(1,Math.ceil(vel.length()*dt/.1)),h=dt/n,push=_o,q=_p;let g=false,wall=null;const fall=-vel.y;
  for(let i=0;i<n;i++){rig.position.addScaledVector(vel,h);for(const[o,r]of[[-EYE+.27,.27],[-.5,.25],[0,.2]]){pushOut(q.copy(rig.position).setY(rig.position.y+o),r,push);if(push.lengthSq()<1e-12)continue;rig.position.add(push);push.normalize();const v=vel.dot(push);if(v<0&&!(push.y>.6&&vel.y>0))vel.addScaledVector(push,-v);if(push.y>.55)g=true;else if(push.y>-.4)wall=push.clone()}}
  if(!wall&&near(q.copy(rig.position).setY(rig.position.y-.4),.42)&&C.n.y<.55&&C.n.y>-.4)wall=C.n.clone();
  if(wall&&g&&(f||s)&&wx*wall.x+wz*wall.z<0&&!near(q.copy(rig.position).setY(rig.position.y-EYE+.72).addScaledVector(_b.set(wx,0,wz).normalize(),.24),.25))vel.y=Math.max(vel.y,2.3);   // step over low things
  if(want&&wall&&(f||s)&&wx*wall.x+wz*wall.z<.3){vel.y=(P.picks?4.1:2.7)*(P.finder>.5?.5:1);stepD+=dt*3}   // climb
  if(!g&&g0&&vel.y<=0&&near(q.copy(rig.position).setY(rig.position.y-EYE+.15),.27)&&C.n.y>.55)g=true;
  const hv=Math.hypot(vel.x,vel.z);P.speed=hv;if(g){if(!g0&&fall>2.2){stepD=9;dipV-=Math.min(2.6,(fall-1.6)*.34);if(fall>4.5)play('land',{g:cl(fall/9,.3,1),echo:true})}stepD+=hv*dt;if(!f&&!s){vel.x*=.8;vel.z*=.8;if(vel.y<0)vel.y=0}}P.grounded=g;
  if(stepD>1.5){stepD=0;if(near(q.copy(rig.position).setY(rig.position.y-EYE+.2),.5))thud(C.f,P.run?.5:P.finder>.5?.08:.2,null);if(soaking.wet>.3)play('wetstep',{g:(P.run?.3:.16)*soaking.wet})}
  rig.updateMatrixWorld(true);guard();const dy=rig.position.y-y0;if(g&&g0&&Math.abs(dy)<.6)lag=cl(lag+dy,-.3,.3);lag*=Math.exp(-dt*13);bob+=((g?(1-Math.cos(cl(stepD/1.5,0,1)*6.2832))*.014*Math.min(1,hv/3):0)-bob)*Math.min(1,dt*16);dipV+=(-dip*150-dipV*15)*dt;dip=cl(dip+dipV*dt,-.32,.1);still+=dt;const br=(1-Math.min(1,hv))*(P.finder>.5?.4:1);camera.position.y=bob-lag+dip+Math.sin(still*1.5)*.006*br;camera.rotation.x+=Math.sin(still*1.5+.6)*.0016*br;camera.rotation.z+=Math.sin(still*.61)*.0022*br;rig.updateMatrixWorld(true);camera.getWorldPosition(P.head)}
/* where your two hands are when there are no controllers: things you hold sit in front of you */
let sway=0,ly=0,lp=0,hy=0,hp=0;
function fakeHands(dt){sway+=dt*(P.run?11:P.speed>.5?6:1.2);const run=P.run?1:0;
  // things in your hands have weight: they trail behind when you turn, and sink when you land
  const k=(1-P.finder*.8)/Math.max(dt,.008);hy+=(cl(wrap(P.yaw-ly)*k*.012,-.09,.09)-hy)*Math.min(1,dt*9);hp+=(cl((P.pitch-lp)*k*.012,-.07,.07)-hp)*Math.min(1,dt*9);ly=P.yaw;lp=P.pitch;for(const i of[0,1]){const h=P.hands[i],s=i?1:-1,it=h.held;_a.set(s*.24,-.24,-.46);_e.set(0,0,0);
    if(it&&it.type==='cam'){const f=P.finder;_a.set(lerp(.27,.155,f),lerp(-.25,-.085,f),lerp(-.52,-.2,f));if(run){_a.x+=.05;_a.y-=.1+.05*Math.sin(sway);_e.set(.35*Math.sin(sway*.5)-.25,-.5+.3*Math.sin(sway),.3)}else{_a.y+=.004*Math.sin(sway);_e.set(.006*Math.sin(sway*.7)*(1-f*.5),.006*Math.cos(sway*.5),0)}}
    else if(it?.type==='boom'){_a.set(.2,-.2,-.3);_e.set(.16+run*.4,.1,0)}else if(it?.type==='radio'){const k=it.lift=(it.lift||0)+((it.d.tx?1:0)-(it.lift||0))*Math.min(1,dt*12);_a.set(lerp(.24,.11,k),lerp(-.2,-.15,k)+.006*Math.sin(sway),lerp(-.42,-.3,k));_e.set(.1+.15*k,.25,.12*k)}else if(it?.type==='umbrella'){_a.set(.2,-.3,-.34);_e.set(-P.pitch,0,0)}else if(it?.type==='tracker'){_a.set(.12,-.17+.006*Math.sin(sway),-.34);_e.set(-.25,.12,0)}else if(it?.type==='grapple'){_a.set(.2,-.18+.006*Math.sin(sway),-.4);_e.set(.05+run*.3,.04,0)}else if(it){_a.y+=.01*Math.sin(sway);_e.set(it.type==='flare'?.9:0,0,0)}
    const w=1+(it?.heavy||0);_a.x+=hy*w;_a.y+=-hp*w+dip*.35;_e.y-=hy*1.6*w;_e.x-=hp*1.6*w;h.p.copy(_a).applyQuaternion(camera.quaternion).add(P.head);h.aim.copy(camera.quaternion).multiply(_q.setFromEuler(_e));h.q.copy(h.aim)}}

/* ---------- VR ---------- */
export const GRIPQ=[1,-1].map(s=>{const a=1.19,f=V(0,-Math.sin(a),-Math.cos(a)),t=V(0,Math.cos(a),-Math.sin(a)).multiplyScalar(-s),z=f.clone().negate();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(t,V().crossVectors(z,t),z))});
const vr=[0,1].map(i=>{const h={g:renderer.xr.getControllerGrip(i),ray:renderer.xr.getController(i),q:new T.Quaternion(),cur:V(),last:V(),mv:V(),on:false,touch:false,src:null,m:null,lost:0,tip:V()};h.g.addEventListener('connected',e=>{h.src=e.data;h.on=false});h.g.addEventListener('disconnected',()=>{h.src=null;if(h.m)h.m.visible=false});rig.add(h.g,h.ray);return h});
export const VR={hands:vr,side:h=>h.src?.handedness==='left'?0:1,of:s=>vr.find(h=>h.src&&(h.src.handedness==='left'?0:1)===s),buzz(s,k=.5,ms=30){try{VR.of(s).src.gamepad.hapticActuators[0].pulse(k,ms)}catch(e){}},tip(s){return VR.of(s)?.tip}};
const hist=[...Array(HIST)].map(()=>V()),avg=V();let hi=0;
const reach=h=>{h.g.getWorldPosition(h.cur);h.cur.sub(P.head);if(h.cur.length()>ARM)h.cur.setLength(ARM);h.cur.add(P.head)};
const bring=h=>{_m.copy(h.cur).sub(P.head);if(cast(P.head,_m,HAND_R))h.last.copy(S.p);else h.last.copy(h.cur);h.touch=false;h.lost=0};
export function turn(a){camera.getWorldPosition(_a);rig.rotation.y+=a;rig.updateMatrixWorld(true);camera.getWorldPosition(_b);rig.position.add(_a.sub(_b));rig.updateMatrixWorld(true);const c=camera.getWorldPosition(V());for(const h of vr){_m.copy(h.last).sub(c).applyAxisAngle(UP,a).add(c).sub(h.last);h.last.add(_m);h.touch=false}P.vel.applyAxisAngle(UP,a);hist.forEach(v=>v.applyAxisAngle(UP,a));avg.applyAxisAngle(UP,a);last.copy(c)}
const BODY=.53,DOWN=V(0,-1,0);function lift(){const h=ray(P.head,DOWN,BODY);if(!h)return false;const up=BODY-h.distance;if(up<=0)return false;rig.position.y+=up;P.head.y+=up;if(P.vel.y<0)P.vel.y=0;return true}
let turned=false;
function swing(dt){dt=cl(dt,1/240,1/30);const vel=P.vel,before=rig.position.clone();
  for(const h of vr)if(h.src?.handedness==='right'){const x=h.src.gamepad?.axes[2]||0;if(mine.smooth){if(Math.abs(x)>.2)turn(-Math.sign(x)*(Math.abs(x)-.2)*2.6*dt)}else if(Math.abs(x)>.7&&!turned){turn(-Math.sign(x)*Math.PI/6);turned=true}else if(Math.abs(x)<.35)turned=false}
  rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);
  if(P.ghost||P.grab){if(P.ghost){const r=VR.of(1);const y=-(VR.of(0)?.src.gamepad?.axes[3]||0);camera.getWorldDirection(_a);rig.position.addScaledVector(_a,y*5*dt)}rig.updateMatrixWorld(true);guard();for(const h of vr)if(h.src){reach(h);h.last.copy(h.cur)}drawHands(dt);return}
  vel.y-=GRAV*dt;if(P.glide&&vel.y<-1.5)vel.y=-1.5;let ground=false;const N=Math.max(1,Math.min(8,Math.ceil(vel.length()*dt/.09)));
  for(let k=0;k<N;k++){_o.copy(vel).multiplyScalar(dt/N);rig.position.add(_o);P.head.add(_o);for(const[y,r]of[[0,.16],[-.2,.15],[-.38,.15]]){pushOut(_p.copy(P.head).setY(P.head.y+y),r,_o);if(_o.lengthSq()<1e-12)continue;rig.position.add(_o);P.head.add(_o);_o.normalize();const v=vel.dot(_o);if(v<0)vel.addScaledVector(_o,-v);if(_o.y>.6)ground=true}if(lift())ground=true}
  if(ground){const k=Math.exp(-dt*5);vel.x*=k;vel.z*=k}P.grounded=ground;rig.updateMatrixWorld(true);
  const now=[false,false],was=vr.map(h=>h.touch);
  vr.forEach((h,i)=>{h.mv.set(0,0,0);if(!h.src)return;reach(h);if(!h.on){bring(h);h.on=true}else if((h.lost=h.cur.distanceTo(h.last)>.35&&blocked(P.head,h.last)?h.lost+dt:0)>.6)bring(h);
    if(P.two){h.last.copy(h.cur);h.touch=false;return}                                       // both hands are on the camera: no pushing
    // climbing picks: an empty hand that squeezes against a wall stays there
    const s=VR.side(h),pick_=P.picks&&!P.hands[s].held&&h.src.gamepad?.buttons[1]?.pressed;if(pick_&&(h.stuck||h.touch||near(h.last,.12))){h.stuck=true;h.mv.copy(h.last).sub(h.cur);now[i]=true;vel.set(0,0,0);return}h.stuck=false;
    _m.copy(h.cur).sub(h.last);_m.y-=2*GRAV*dt*dt;if(cast(h.last,_m,HAND_R)){h.mv.copy(h.touch?h.last:S.p).sub(h.cur);now[i]=true;vel.set(0,0,0);if(!h.touch){thud(S.f,cl(_m.length()/dt/8,.08,1),h.last);VR.buzz(s,.45,28)}}});
  const mv=_o.copy(vr[0].mv).add(vr[1].mv);if((now[0]||was[0])&&(now[1]||was[1]))mv.multiplyScalar(.5);if(mv.lengthSq()>0){if(cast(P.head,mv,.15))mv.copy(S.p).sub(P.head);rig.position.add(mv);rig.updateMatrixWorld(true)}
  camera.getWorldPosition(P.head);
  vr.forEach((h,i)=>{if(!h.src||P.two)return;reach(h);if(h.stuck){h.touch=true;return}_m.copy(h.cur).sub(h.last);if(cast(h.last,_m,HAND_R)){_p.copy(S.p);const n=S.n.clone(),rest=h.cur.clone().sub(_p);rest.addScaledVector(n,-rest.dot(n)).multiplyScalar(now[0]&&now[1]?.03:.001);h.last.copy(_p).add(rest);now[i]=true}else h.last.copy(h.cur);if(now[i]&&h.cur.distanceTo(h.last)>1&&!blocked(P.head,h.cur)){h.last.copy(h.cur);now[i]=false}h.touch=now[i]});
  guard();const v=rig.position.clone().sub(before).divideScalar(dt);avg.addScaledVector(hist[hi],-1/HIST);avg.addScaledVector(v,1/HIST);hist[hi].copy(v);hi=(hi+1)%HIST;
  if((now[0]||now[1])&&avg.length()>.4)vel.copy(avg).multiplyScalar(1.15*pace()).clampLength(0,6.8*pace());P.speed=Math.hypot(vel.x,vel.z);drawHands(dt)}
function drawHands(dt){for(const h of vr){if(!h.src)continue;const s=VR.side(h),H=P.hands[s],b=h.src.gamepad?.buttons||[],v=i=>b[i]?Math.max(b[i].value||0,b[i].pressed?1:0):0;h.g.getWorldQuaternion(h.q).multiply(GRIPQ[1-s]);H.old.copy(H.p);H.p.copy(h.last);H.q.copy(h.q);h.ray.getWorldQuaternion(H.aim);H.v.lerp(_a.copy(H.p).sub(H.old).divideScalar(Math.max(dt,.005)),.4);
    if(!h.m||h.m.side!==s){if(h.m)scene.remove(h.m);h.m=makeHand(s===0,true);if(!h.m)continue;h.m.side=s;scene.add(h.m)}h.m.visible=!P.ghost;h.m.position.copy(h.last);h.m.quaternion.copy(h.q);H.fingers=[H.held?.45+.5*v(0):.05+.95*v(0),H.held?.8:.1+.85*v(1),H.held?.6:0];bend(h.m,H.fingers,Math.min(1,dt*22));h.m.updateMatrixWorld(true);h.tip.set(-.034*(s?1:-1),.003,-.144).applyQuaternion(h.q).add(h.last)}}

export function hold(p,shake,k=.25){rig.position.add(_a.copy(p).sub(P.head).multiplyScalar(k));rig.position.x+=(Math.random()-.5)*shake;rig.position.z+=(Math.random()-.5)*shake;rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);last.copy(P.head);P.vel.set(0,0,0)}
export function tick(dt){if(P.boost>0)P.boost-=dt;reel(dt);P.heavy=(P.hands[0].held?.heavy||0)+(P.hands[1].held?.heavy||0);if(inVR())swing(dt);else{for(const h of vr)if(h.m)h.m.visible=false;if(!P.grab)walk(dt);else{camera.rotation.set(P.pitch,P.yaw,0,'YXZ');rig.updateMatrixWorld(true);camera.getWorldPosition(P.head)}fakeHands(dt)}camera.getWorldDirection(P.dir);P.down=P.dir.y<-.5?P.down+dt:0}

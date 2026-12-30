// You: moving with your hands in VR, or with keys or a thumb. The hands follow the open-source GorillaLocomotion rules by
// Another Axiom (MIT licence): a hand that touches something stays put and your body moves around it.
import {T,V,cl,camera,rig,scene,renderer,inVR,UP,wrap,lerp,lit} from './core.js';
import {near,pushOut,cast,ray,blocked,roomAt,C,S,world,far,SX} from './world.js';
import {play} from './audio.js';import {makeHand,bend,fingertip} from './apes.js';import {mine} from './state.js';
const EYE=1.15,HAND_R=.055,ARM=1.7,GRAV=9.8;
export const keys={},joy={x:0,y:0};
export const P={head:V(),dir:V(0,0,-1),vel:V(),yaw:0,pitch:0,grounded:false,speed:0,jump:false,held:false,frozen:false,fly:false,low:false,fast:false,big:0,
  hands:[0,1].map(()=>({p:V(),q:new T.Quaternion(),aim:new T.Quaternion(),f:[.05,.1,0]}))};      // 0 left, 1 right
const has=k=>(mine.own||'').includes(k),pace=()=>(P.fast?1.9:1)*(P.big?1.16:1)*(has('S')?1.1:1);
const last=V(),_a=V(),_b=V(),_m=V(),_o=V(),_p=V(),_q=new T.Quaternion(),_e=new T.Euler();
const thud=(v,p)=>play('step',{p,g:.2+v*.7,r:1.15-v*.3});

export function spawn(at,yaw=0,off=0){P.vel.set(0,0,0);const x=at[0]+off,z=at[2],y=at[1];
  if(inVR()){rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);rig.position.add(_a.set(x,y+1.1,z).sub(P.head));camera.getWorldDirection(_a);turn(yaw-Math.atan2(-_a.x,-_a.z))}else{rig.rotation.y=0;rig.position.set(x,y+EYE+.05,z);camera.position.set(0,0,0);P.yaw=yaw;P.pitch=-.12;camera.rotation.set(P.pitch,yaw,0,'YXZ')}
  rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);last.copy(P.head);for(const h of vr)h.on=false}
// never through a wall, never out of the map
function guard(){const out=far(P.head);camera.getWorldPosition(P.head);if(last.distanceTo(P.head)<4&&blocked(last,P.head)){rig.position.add(_b.copy(last).sub(P.head));P.vel.multiplyScalar(.2);rig.updateMatrixWorld(true);camera.getWorldPosition(P.head)}
  if(P.head.y<-3||P.head.y>(out?75:9)||out&&Math.hypot(P.head.x-SX,P.head.z)>61)spawn(world.start);rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);last.copy(P.head)}

/* ---------- keys and thumbs ---------- */
let stepD=0,bob=0,lag=0,lean=0,dip=0,dipV=0;
let E=EYE;   // eye height: C ducks, and vents make you duck by themselves
function walk(dt){{const low=!P.fly&&(keys.KeyC||keys.ControlLeft)||roomAt(rig.position)==='v'||roomAt(_a.set(-Math.sin(P.yaw),0,-Math.cos(P.yaw)).multiplyScalar(.8*(keys.KeyS?-1:1)).add(rig.position))==='v',to=low?.72:EYE,o=E;E+=(to-E)*Math.min(1,dt*9);if(E>o&&near(_a.copy(rig.position).setY(rig.position.y+E-o+.02),.2))E=o;rig.position.y+=E-o}
  const z0=P.frozen?0:1,f=z0*((keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)-joy.y),s=z0*((keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+joy.x),l=Math.max(1,Math.hypot(f,s)),run=keys.ShiftLeft||keys.ShiftRight||Math.hypot(joy.x,joy.y)>.8,vel=P.vel,yaw=P.yaw;P.run=!!run&&(f||s)!==0;
  lean+=(-s/l*.014*Math.min(1,P.speed/3)-lean)*Math.min(1,dt*7);camera.rotation.set(P.pitch,yaw,lean,'YXZ');
  const sp=(P.run?8.6:5)*pace()/l,wx=(-Math.sin(yaw)*f+Math.cos(yaw)*s)*sp,wz=(-Math.cos(yaw)*f-Math.sin(yaw)*s)*sp,k=Math.min(1,dt*(P.grounded?18:8)),want=!P.frozen&&(P.jump||keys.Space),y0=rig.position.y,g0=P.grounded;
  vel.x+=(wx-vel.x)*k;vel.z+=(wz-vel.z)*k;if(P.fly){const c=Math.cos(P.pitch);vel.x+=(wx*c-wx)*k;vel.z+=(wz*c-wz)*k;vel.y+=((want?4.5:0)-(keys.KeyC||keys.ControlLeft?4.5:0)+f*Math.sin(P.pitch)*sp-vel.y)*Math.min(1,dt*6)}else vel.y-=(P.low?3.4:11)*dt;if(want&&P.grounded&&!P.fly){vel.y=has('J')?6.9:5.7;P.grounded=false}
  const n=Math.max(1,Math.ceil(vel.length()*dt/.1)),h=dt/n,push=_o,q=_p;let g=false,wall=null;const fall=-vel.y;
  for(let i=0;i<n;i++){rig.position.addScaledVector(vel,h);for(const[o,r]of[[-E+.27,.27],[-.5*E,.25],[0,.2]]){pushOut(q.copy(rig.position).setY(rig.position.y+o),r,push);if(push.lengthSq()<1e-12)continue;rig.position.add(push);push.normalize();const v=vel.dot(push);if(v<0&&!(push.y>.6&&vel.y>0))vel.addScaledVector(push,-v);if(push.y>.55)g=true;else if(push.y>-.4)wall=push.clone()}}
  if(!wall&&near(q.copy(rig.position).setY(rig.position.y-.4),.42)&&C.n.y<.55&&C.n.y>-.4)wall=C.n.clone();
  if(wall&&g&&(f||s)&&wx*wall.x+wz*wall.z<0&&!near(q.copy(rig.position).setY(rig.position.y-E+.72).addScaledVector(_b.set(wx,0,wz).normalize(),.24),.25))vel.y=Math.max(vel.y,2.6);   // step over low things
  if(want&&wall&&!P.fly&&(f||s)&&wx*wall.x+wz*wall.z<.3){vel.y=5;stepD+=dt*3}   // climb
  if(!g&&g0&&vel.y<=0&&near(q.copy(rig.position).setY(rig.position.y-E+.15),.27)&&C.n.y>.55)g=true;
  const hv=Math.hypot(vel.x,vel.z);P.speed=hv;if(g){if(!g0&&fall>2.2){stepD=9;dipV-=Math.min(2.6,(fall-1.6)*.34);if(fall>4.5)play('stomp',{g:cl(fall/9,.3,1)})}stepD+=hv*dt;if(!f&&!s){vel.x*=.8;vel.z*=.8;if(vel.y<0)vel.y=0}}P.grounded=g;
  if(stepD>1.5){stepD=0;if(near(q.copy(rig.position).setY(rig.position.y-E+.2),.5))thud(P.run?.5:.2,null)}
  rig.updateMatrixWorld(true);guard();const dy=rig.position.y-y0;if(g&&g0&&Math.abs(dy)<.6)lag=cl(lag+dy,-.3,.3);lag*=Math.exp(-dt*13);bob+=((g?(1-Math.cos(cl(stepD/1.5,0,1)*6.2832))*.014*Math.min(1,hv/3):0)-bob)*Math.min(1,dt*16);dipV+=(-dip*150-dipV*15)*dt;dip=cl(dip+dipV*dt,-.32,.1);rig.updateMatrixWorld(true);camera.getWorldPosition(P.head)}
/* no controllers: your hands sit in front of you, swing as you run and reach up when you climb */
let sw=0;const own=[null,null];
function fakeHands(dt){sw+=dt*(P.speed>.5?P.speed*2.1:1.1);const go=cl(P.speed/4,0,1),air=P.grounded?0:1;for(const i of[0,1]){const h=P.hands[i],s=i?1:-1,w=Math.sin(sw+i*Math.PI);
    _a.set(s*(.25-.03*air),-.24+w*(.01+.05*go)+air*.07,-.46-Math.cos(sw+i*Math.PI)*.08*go);_e.set(.35+w*.2*go+air*.35,s*.12,s*-.1);
    h.p.copy(_a).applyQuaternion(camera.quaternion).add(P.head);h.q.copy(camera.quaternion).multiply(_q.setFromEuler(_e));h.aim.copy(camera.quaternion);
    const m=own[i]??=(()=>{const m=makeHand(!i,true);if(m){scene.add(m)}return m})();if(!m)continue;m.visible=!P.held;m.position.copy(h.p);m.quaternion.copy(h.q);bend(m,[.3+.25*go,.35+.25*go,.2],.2)}}

/* ---------- VR ---------- */
export const GRIPQ=[1,-1].map(s=>{const a=1.19,f=V(0,-Math.sin(a),-Math.cos(a)),t=V(0,Math.cos(a),-Math.sin(a)).multiplyScalar(-s),z=f.clone().negate();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(t,V().crossVectors(z,t),z))});
const vr=[0,1].map(i=>{const h={g:renderer.xr.getControllerGrip(i),ray:renderer.xr.getController(i),q:new T.Quaternion(),cur:V(),last:V(),mv:V(),on:false,touch:false,src:null,m:null,lost:0,tip:V(),f:[.05,.1,0]};h.g.addEventListener('connected',e=>{h.src=e.data;h.on=false});h.g.addEventListener('disconnected',()=>{h.src=null;if(h.m)h.m.visible=false});rig.add(h.g,h.ray);return h});
export const VR={hands:vr,side:h=>h.src?.handedness==='left'?0:1,of:s=>vr.find(h=>h.src&&(h.src.handedness==='left'?0:1)===s),buzz(s,k=.5,ms=30){try{VR.of(s).src.gamepad.hapticActuators[0].pulse(k,ms)}catch(e){}},tip(s){return VR.of(s)?.tip}};
// mom: the speed you had when a hand came down. A quick tap on the floor keeps it, instead of stopping you dead. Hands held on the floor, or a squeezed grip, brake
const mom=V(),slide=V(),MAXV=11,LONG=1.12;let onFloor=false,planted=0;
const avg=V();
/* how bent the index finger, the other fingers and the thumb are, 0 to 1.
   Controllers feel a finger resting on a button as well as a press. With the controllers put down, the headset sees your real fingers */
const GRIPI=GRIPQ.map(q=>q.clone().invert()),ONE=V(1,1,1),J={},FING=['index-finger','middle-finger','ring-finger','pinky-finger'];
function curl(n){const a=J[n+'-metacarpal'],b=J[n+'-phalanx-proximal'],c=J[n+'-phalanx-intermediate'],d=J[n+'-phalanx-distal'];_a.copy(b).sub(a);_b.copy(c).sub(b);const k=_a.angleTo(_b);return cl((k+_b.angleTo(_a.copy(d).sub(c))-.25)/2.3,0,1)}
function track(h){const xr=renderer.xr,F=xr.getFrame(),ref=xr.getReferenceSpace(),H=h.src.hand;if(!F?.getJointPose||!ref)return;let w=null;
  for(const[n,sp]of H){const p=F.getJointPose(sp,ref)?.transform;if(!p)return;(J[n]??=V()).copy(p.position);if(n==='wrist')w=p.orientation}if(!w)return;
  // the ape's hand sits where the middle of your hand starts, turned like your wrist
  const s=VR.side(h);h.g.matrix.compose(J['middle-finger-metacarpal'],_q.copy(w).multiply(GRIPI[1-s]),ONE);h.g.matrixWorldNeedsUpdate=true;
  const m=J['middle-finger-phalanx-proximal'],size=J.wrist.distanceTo(m)||.09;
  h.f=[curl(FING[0]),(curl(FING[1])+curl(FING[2])+curl(FING[3]))/3,cl(1.25-J['thumb-tip'].distanceTo(m)/size,0,1)]}
function fingers(h){if(h.src.hand)return h.f;const b=h.src.gamepad?.buttons||[],v=i=>b[i]?Math.max(b[i].value||0,b[i].pressed?1:0):0,on=i=>!!(b[i]?.touched||b[i]?.pressed),t=v(0);
  return h.f=[t>.02?.32+.68*t:on(0)?.32:.04,v(1)>.02?.15+.85*v(1):.1,on(3)||on(4)||on(5)||on(6)?1:0]}
const fist=h=>h.src.hand?h.f[1]>.8:(h.src.gamepad?.buttons[1]?.value||0)>.6;
const reach=h=>{h.g.getWorldPosition(h.cur);h.cur.sub(P.head).multiplyScalar(LONG);if(h.cur.length()>ARM)h.cur.setLength(ARM);h.cur.add(P.head)};
const bring=h=>{_m.copy(h.cur).sub(P.head);if(cast(P.head,_m,HAND_R))h.last.copy(S.p);else h.last.copy(h.cur);h.touch=false;h.lost=0};
export function turn(a){camera.getWorldPosition(_a);rig.rotation.y+=a;rig.updateMatrixWorld(true);camera.getWorldPosition(_b);rig.position.add(_a.sub(_b));rig.updateMatrixWorld(true);const c=camera.getWorldPosition(V());for(const h of vr){_m.copy(h.last).sub(c).applyAxisAngle(UP,a).add(c).sub(h.last);h.last.add(_m);h.touch=false}P.vel.applyAxisAngle(UP,a);mom.applyAxisAngle(UP,a);avg.applyAxisAngle(UP,a);last.copy(c)}
const BODY=.53;let hop=false;const DOWN=V(0,-1,0);function lift(){if(P.vel.y>.5)return false;const h=ray(P.head,DOWN,BODY);if(!h)return false;const up=Math.min(BODY-h.distance,.12);if(up<=0)return false;rig.position.y+=up;P.head.y+=up;if(P.vel.y<0)P.vel.y=0;return true}
let turned=false,jumpT=0;
function swing(dt){dt=cl(dt,1/240,1/30);const vel=P.vel,before=rig.position.clone();for(const h of vr)if(h.src?.hand)track(h);
  for(const h of vr)if(h.src?.handedness==='right'){const x=h.src.gamepad?.axes[2]||0;if(mine.smooth){if(Math.abs(x)>.2)turn(-Math.sign(x)*(Math.abs(x)-.2)*2.6*dt)}else if(Math.abs(x)>.7&&!turned){turn(-Math.sign(x)*Math.PI/6);turned=true}else if(Math.abs(x)<.35)turned=false}
  rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);
  if(P.held||P.frozen){vel.set(0,0,0);mom.set(0,0,0);rig.updateMatrixWorld(true);guard();for(const h of vr)if(h.src){reach(h);h.last.copy(h.cur)}drawHands(dt);return}
  const press=!!vr.find(h=>h.src?.handedness==='right')?.src.gamepad?.buttons[4]?.pressed;if(press&&!hop&&!P.fly&&(P.grounded||vr.some(h=>h.touch))){vel.y=has('J')?6.6:5.4;P.grounded=false;for(const h of vr){h.touch=false}jumpT=.18;VR.buzz(1,.4,25)}hop=press;jumpT-=dt;
  if(P.fly){let n=0;_m.set(0,0,0);if(press){n++;_m.y+=1}for(const h of vr)if(h.src&&fist(h)){n++;_m.add(_a.set(0,0,-1).applyQuaternion(h.ray.getWorldQuaternion(_q)))}if(n)vel.lerp(_m.multiplyScalar(6.5/n),Math.min(1,dt*6));else vel.multiplyScalar(Math.exp(-dt*3))}else vel.y-=GRAV*(P.low?.35:1)*dt;let ground=false;const N=Math.max(1,Math.min(8,Math.ceil(vel.length()*dt/.09)));
  for(let k=0;k<N;k++){_o.copy(vel).multiplyScalar(dt/N);rig.position.add(_o);P.head.add(_o);for(const[y,r]of[[0,.16],[-.2,.15],[-.38,.15]]){pushOut(_p.copy(P.head).setY(P.head.y+y),r,_o);if(_o.lengthSq()<1e-12)continue;rig.position.add(_o);P.head.add(_o);_o.normalize();const v=vel.dot(_o);if(v<0)vel.addScaledVector(_o,-v);if(_o.y>.6)ground=true}if(lift())ground=true}
  if(ground){const k=Math.exp(-dt*2.2);vel.x*=k;vel.z*=k}P.grounded=ground;rig.updateMatrixWorld(true);
  const free=jumpT>0,now=[false,false],was=vr.map(h=>h.touch);if(!was[0]&&!was[1]){mom.copy(vel).setY(0);planted=Math.max(0,planted-dt*1.5)}slide.set(0,0,0);onFloor=false;let brake=false;
  vr.forEach((h,i)=>{h.mv.set(0,0,0);if(!h.src)return;reach(h);if(!h.on){bring(h);h.on=true}else if((h.lost=h.cur.distanceTo(h.last)>.35&&blocked(P.head,h.last)?h.lost+dt:0)>.6)bring(h);
    _m.copy(h.cur).sub(h.last);_m.y-=P.fly?0:2*GRAV*dt*dt;if(!free&&cast(h.last,_m,HAND_R)){h.mv.copy(h.touch?h.last:S.p).sub(h.cur);now[i]=true;if(S.n.y>.6)onFloor=true;if(fist(h))brake=true;vel.set(0,0,0);if(!h.touch){thud(cl(_m.length()/dt/8,.08,1),h.last);VR.buzz(VR.side(h),.45,28)}}});
  const mv=_o.copy(vr[0].mv).add(vr[1].mv);if((now[0]||was[0])&&(now[1]||was[1]))mv.multiplyScalar(.5);
  if(now[0]||now[1]){if(!onFloor||brake)mom.multiplyScalar(Math.exp(-dt*25));else{planted=Math.min(.4,planted+dt);mom.multiplyScalar(Math.exp(-dt*(planted<.24?1.5:12)));const L=mom.length();if(L>.3){const need=L*dt-(mv.x*mom.x+mv.z*mom.z)/L;if(need>0){slide.copy(mom).multiplyScalar(need/L);mv.add(slide)}}}}
  if(mv.lengthSq()>0){if(cast(P.head,mv,.15)){mv.copy(S.p).sub(P.head);slide.set(0,0,0);mom.multiplyScalar(.3)}rig.position.add(mv);if(slide.lengthSq())vr.forEach((h,i)=>{if(now[i])h.last.add(slide)});rig.updateMatrixWorld(true)}
  camera.getWorldPosition(P.head);
  vr.forEach((h,i)=>{if(!h.src)return;reach(h);_m.copy(h.cur).sub(h.last);if(cast(h.last,_m,HAND_R)){_p.copy(S.p);const n=S.n.clone(),rest=h.cur.clone().sub(_p);rest.addScaledVector(n,-rest.dot(n)).multiplyScalar(now[0]&&now[1]?.03:.001);h.last.copy(_p).add(rest);now[i]=true}else h.last.copy(h.cur);if(now[i]&&h.cur.distanceTo(h.last)>1&&!blocked(P.head,h.cur)){h.last.copy(h.cur);now[i]=false}h.touch=now[i]&&!free});
  guard();const v=rig.position.clone().sub(before).sub(slide).divideScalar(dt);avg.lerp(v,1-Math.exp(-dt/.075));
  if(!free&&(now[0]||now[1])){const q=pace(),L=mom.length();if(avg.length()>.4)vel.copy(avg).multiplyScalar(1.4*(1+(q-1)*.8)*(has('J')?1.08:1)),vel.y*=.9;
    if(L>.3){const a=(vel.x*mom.x+vel.z*mom.z)/L,to=L+Math.max(0,a)*.3;if(a<to)vel.addScaledVector(mom,(to-a)/L)}vel.clampLength(0,MAXV*q);vel.y=Math.min(vel.y,has('J')?6.8:6)}P.speed=Math.hypot(vel.x,vel.z);drawHands(dt)}
function drawHands(dt){for(const h of vr){if(!h.src)continue;const s=VR.side(h),H=P.hands[s];H.f=fingers(h);h.g.getWorldQuaternion(h.q).multiply(GRIPQ[1-s]);H.p.copy(h.last);H.q.copy(h.q);h.ray.getWorldQuaternion(H.aim);
    if(!h.m||h.m.side!==s){if(h.m)scene.remove(h.m);h.m=makeHand(s===0,true);if(!h.m)continue;h.m.side=s;scene.add(h.m)}h.m.visible=!P.held;h.m.position.copy(h.last);h.m.quaternion.copy(h.q);bend(h.m,H.f,Math.min(1,dt*22));h.m.updateMatrixWorld(true);fingertip(h.m,h.tip)}}

export const buzz=(k=.5,ms=30)=>{for(const s of[0,1])VR.buzz(s,k,ms)};
export function tick(dt){if(inVR()){for(const m of own)if(m)m.visible=false;swing(dt)}else{for(const h of vr)if(h.m)h.m.visible=false;if(P.held){camera.rotation.set(P.pitch,P.yaw,0,'YXZ');rig.updateMatrixWorld(true);camera.getWorldPosition(P.head)}else walk(dt);fakeHands(dt)}camera.getWorldDirection(P.dir)}

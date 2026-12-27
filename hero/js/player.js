// You: joystick movement, the heroes and their powers. Hands work the same in VR, with a mouse and on a phone.
import {T,V,cl,rnd,wrap,ease,camera,rig,body,scene,renderer,inVR,UP,quest,touch,lite,part,block,pill,cyl,ball,hoop,paintM,mergeGeometries,glowM,time} from './core.js';
import {ray,push,floorAt,solid,HQ,EDGE,WATER,MAP,cars} from './city.js';import * as fx from './fx.js';import {play,hum} from './audio.js';
export const HERO={
  sol:{name:'Solstice',color:0xff7a4d,glow:[1,.55,.3],hp:150,suit:0xf3eee6,trim:0xe8613c},
  tet:{name:'Tether',color:0x2fe0c8,glow:[.2,.95,.8],hp:100,suit:0x23303a,trim:0x2bbfae},
  rub:{name:'Rubato',color:0xf6b429,glow:[1,.72,.2],hp:125,suit:0x5b2a63,trim:0xf0a92a},
  plu:{name:'Plumb',color:0x7f9bff,glow:[.45,.6,1],hp:125,suit:0x2c4596,trim:0xe9dfb8},
  kla:{name:'Klaxon',color:0xff5c93,glow:[1,.35,.6],hp:115,suit:0xa8243f,trim:0xf3dcc0}};
export const keys={},joy={x:0,y:0},press={};
export const P={kind:'sol',hp:150,max:150,light:100,nova:0,snare:0,vel:V(),head:V(),feet:V(),dir:V(0,0,-1),fly:false,ground:true,wall:null,yaw:0,pitch:0,dead:0,shake:0,slow:1,ping:0,pingCd:0,pingAt:V(),beam:false,smooth:false,vign:0,frozen:true,size:2.2,scale:1,flip:null,flips:0,look:V(0,0,-1),
  targets:()=>[],grabs:()=>[],shots:()=>[],hit:()=>{},on:()=>{},
  hands:[0,1].map(i=>({i,p:V(),v:V(),aim:V(0,0,-1),old:V(),q:new T.Quaternion(),fingers:[0,0,0,0,0],fist:false,fly:false,show:0,bo:V(),bd:V(0,0,-1),fire:false,grip:false,was:{},line:null,held:null,stick:null,cd:0,jab:0,rel:V(),arm:null}))};
const a=V(),b=V(),c=V(),d=V(),hitv={n:V(),p:V()},q1=new T.Quaternion(),e1=new T.Euler(),L=P.hands[0],Rr=P.hands[1];

/* ---------- gloves ---------- */
const suitM=paintM({roughness:.5,metalness:.1}),glowMs=[glowM(0xffffff),glowM(0xffffff)];
function glove(i){const g=new T.Group(),s=i?1:-1,fingers=[],W=0xffffff,D=0x777777;       // -z is where the fingers point, +y the back of the hand
  const palm=new T.Mesh(mergeGeometries([part(block(.085,.036,.09,.013),W,{p:[0,0,-.005]}),part(block(.062,.012,.05,.005),D,{p:[0,.021,.002]}),part(cyl(.036,.047,.13,18),W,{p:[0,0,.1],r:[Math.PI/2,0,0],s:[1.12,1,.88]}),part(hoop(.038,.005,22),D,{p:[0,0,.05],s:[1.12,.8,1]})]),suitM);g.add(palm);
  const fore=g.fore=new T.Mesh(mergeGeometries([part(cyl(.045,.056,.24,18),W,{p:[0,0,.27],r:[Math.PI/2,0,0],s:[1.1,1,.9]}),part(cyl(.053,.055,.05,18),D,{p:[0,0,.185],r:[Math.PI/2,0,0],s:[1.1,1,.9]}),part(block(.05,.014,.13,.006),D,{p:[0,.05,.29]})]),suitM);g.add(fore);
  const gem=new T.Mesh(cyl(.013,.013,.006,20),glowMs[i]);gem.position.set(0,.029,.002);g.add(gem);
  for(let k=0;k<4;k++){const x=(k-1.5)*.0205*s,z=[-.05,-.054,-.052,-.045][k],l=[.036,.04,.037,.029][k],J=[];let o=g,p=[x,.004,z];for(let j=0;j<3;j++){const n=new T.Group();n.position.set(...p);o.add(n);const w=.0098-j*.0008,len=l*[1,.72,.58][j];n.add(new T.Mesh(part(pill(w,len,8),W,{p:[0,0,-len/2-.002],r:[Math.PI/2,0,0]}),suitM));J.push(n);o=n;p=[0,0,-len-.006]}fingers.push(J)}
  const th=new T.Group();th.position.set(-s*.042,-.004,.012);g.add(th);const t2=new T.Group();t2.position.set(0,0,-.04);th.add(new T.Mesh(part(pill(.0118,.034,8),W,{p:[0,0,-.02],r:[Math.PI/2,0,0]}),suitM),t2);t2.add(new T.Mesh(part(pill(.0105,.024,8),W,{p:[0,0,-.014],r:[Math.PI/2,0,0]}),suitM));
  // curl: thumb, first, middle, ring and little finger. 0 is straight, 1 is shut
  g.curl=[.2,.2,.2,.2,.2];g.bend=(k,dt)=>{const c=g.curl,e=ease(26,dt);for(let i=0;i<5;i++)c[i]+=((k.length?k[i]:k)-c[i])*e;
    fingers.forEach((J,n)=>{const f=c[n+1];J[0].rotation.set(-1.4*f,(1.5-n)*s*.07*(1-f),0);J[1].rotation.x=-1.65*f;J[2].rotation.x=-1.05*f});
    const f=c[0];th.rotation.set(-.62*f,s*(.75-1.0*f),0);t2.rotation.y=-s*1.05*f};
  g.traverse(o=>{o.frustumCulled=false});g.scale.setScalar(1.12);scene.add(g);return g}
const gloves=[glove(0),glove(1)];
const beams=[0,1].map(()=>new fx.Rod(0xff8a4a,quest?.022:.05)),lines=[0,1].map(()=>new fx.Cord(quest?.009:.006));
// where each hand's line would catch: a small teal kite, one for each hand
const marks=[0,1].map(i=>{const s=i?1:-1,g=new T.BufferGeometry();const tri=(a,b,c)=>[...a,0,...b,0,...c,0];g.setAttribute('position',new T.Float32BufferAttribute([...tri([s*.12,.6],[s*.6,0],[s*.38,0]),...tri([s*.12,.6],[s*.38,0],[s*.12,.34]),...tri([s*.12,-.6],[s*.38,0],[s*.6,0]),...tri([s*.12,-.6],[s*.12,-.34],[s*.38,0]),...tri([0,.13],[.13,0],[-.13,0]),...tri([0,-.13],[-.13,0],[.13,0])],3));const m=new T.Mesh(g,new T.MeshBasicMaterial({color:0x7ffbe6,side:T.DoubleSide,transparent:true,opacity:.95,depthTest:false,fog:false,toneMapped:false}));m.renderOrder=88;m.visible=false;m.frustumCulled=false;scene.add(m);return m});
// and where each of Solstice's palms points, in VR
const dots=[0,1].map(()=>{const m=new T.Mesh(new T.RingGeometry(.3,.5,24),new T.MeshBasicMaterial({color:0xffb27a,side:T.DoubleSide,transparent:true,opacity:.9,depthTest:false,fog:false,toneMapped:false}));m.renderOrder=88;m.visible=false;m.frustumCulled=false;scene.add(m);return m});
function palmMarks(){for(const h of P.hands){const m=dots[h.i];m.visible=false;if(!inVR()||!sol()||h.held||h.fly||spinning())continue;if(!h.fire&&h.bd.dot(P.look)<.6)continue;const l=ray(h.bo,h.bd,160,hitv)?hitv.t:160,t=assist(h.bo,h.bd,.13,l);m.visible=true;if(t)m.position.copy(t.p);else m.position.copy(h.bd).multiplyScalar(l-.1).add(h.bo);m.quaternion.copy(CQ);m.scale.setScalar(Math.max(.25,m.position.distanceTo(P.head)*(t?.045:.025)))}}
const shade=new T.Mesh(new T.CircleGeometry(.55,24),new T.MeshBasicMaterial({color:0,transparent:true,opacity:.35,depthWrite:false}));shade.rotation.x=-Math.PI/2;scene.add(shade);
// a dark edge at high speed, which helps people who get motion sick
const vig=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{k:{value:0},c:{value:new T.Color(0)}},vertexShader:'varying vec2 u;void main(){u=position.xy;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform float k;uniform vec3 c;void main(){gl_FragColor=vec4(c,smoothstep(1.5-k,1.9-k*.7,length(u))*min(1.,k*1.4));}',transparent:true,depthTest:false,depthWrite:false}));vig.frustumCulled=false;vig.renderOrder=99;scene.add(vig);
export const red=v=>{hurtK=Math.max(hurtK,v)};let hurtK=0;

export function setHero(k){P.kind=k;const h=HERO[k];P.max=h.hp;P.hp=h.hp;P.light=100;P.nova=0;P.fly=false;suitM.color.set(h.suit);for(const m of glowMs)m.color.set(h.color).multiplyScalar(1.6);for(const h of P.hands){drop(h);cut(h);letGo(h)}P.big=0;P.snare=0;P.zero=0;P.dropT=0;P.falling=false;for(const h of P.hands)h.used=false;armM.color.set(h.suit);for(const m of marks)m.material.color.set(k==='rub'?0xffd36b:0x7ffbe6)}
export const sol=()=>P.kind==='sol',tet=()=>P.kind==='tet',rub=()=>P.kind==='rub',plu=()=>P.kind==='plu',kla=()=>P.kind==='kla';
/* how big you are: P.size is how high your eyes are, in metres. In VR your arms and hands grow too */
const BIG=1.3,seat=V(),base=new T.Matrix4(),spin=new T.Matrix4(),mid=new T.Matrix4();
export function resize(){if(inVR()){const h=camera.position.y;P.scale=BIG*Math.max(1,P.size/2.2);seat.set(0,h>.3?P.size-h*P.scale:0,0)}else{P.scale=1;seat.set(0,0,0)}for(const g of gloves)g.scale.setScalar(1.12*P.scale);for(const h of P.hands)h.on=false}
/* flips: your whole view turns around your head. Each touch of the stick turns you a bit more and you stay where you stop.
   Holding it part way keeps you turning, further is faster, the other way turns you back, and all the way is a full flip */
const TAU=Math.PI*2,SPIN=9.5,flipIn={v:0};
export const spinning=()=>!!P.flip&&Math.abs(P.flip.w)>.8;
export function flip(kind,full=true,s=1){if(P.flip||P.ground||P.frozen||P.dead||P.wall||P.head.y-floorAt(P.head,hitv)<4)return false;P.flip={ang:0,w:0,t:0,to:.12,on:false,tap:true,kind,full,s,yaw:inVR()?Math.atan2(-P.dir.x,-P.dir.z)-rig.rotation.y:P.yaw};if(full)whoosh();return true}
const whoosh=()=>{play('swish',null,.9);play('leap',null,.35)};
const STEP=TAU/8,keyWay=f=>f.kind==='left'?(mv.x>.3?-1:1):f.kind==='right'?(mv.x<-.3?-1:1):mv.z>.5===(f.kind==='back')?1:-1;
function spinBy(f,dt){f.t+=dt;let v=inVR()?flipIn.v*f.s:keys.KeyR||press.flip||f.tap?.62*keyWay(f):0;f.tap=false;
  const m=Math.abs(v),h=P.head.y-floorAt(P.head,hitv),low=P.wall||P.vel.y<0&&h<6-P.vel.y*.35&&!P.hands.some(h=>h.line&&!h.line.miss);
  if(low)f.to=f.full||f.ang>Math.PI?TAU:0;                                                 // about to land: feet down
  else if(m>.25){const way=Math.sign(v);if(!f.on){f.on=true;f.to=cl((Math.round(f.ang/STEP)+way)*STEP,0,TAU);if(!f.full)play('swish',null,.4);buzz(1,.25,20)}
    if(m>=.9){if(way>0&&!f.full){f.full=true;whoosh()}else if(way<0){f.full=false;f.to=0}}
    else if(!f.full&&(f.to-f.ang)*way<.12)f.to=cl(f.ang+way*(.12+cl((m-.25)/.65,0,1)*.45),0,TAU)}     // still held: keep turning
  else if(m<.15)f.on=false;
  if(f.full)f.to=TAU;
  const go=f.full?Math.min(SPIN,(TAU-f.ang)*9+1.5):cl((f.to-f.ang)*11,low?-16:-SPIN,low?16:SPIN);f.w+=(go-f.w)*ease(16,dt);f.ang+=f.w*dt;
  if(f.to===TAU&&f.ang>=TAU-.02){P.flips++;P.on('flip',f.kind);if(!low&&v>.25){f.ang=Math.max(0,f.ang-TAU);f.to=.12;f.full=v>=.9;if(f.full)whoosh()}else return true}
  if(f.to===0&&f.ang<=.02)return true;if(f.ang<0)f.ang=0;
  if(P.ground){if(f.ang>TAU*.8){P.flips++;P.on('flip',f.kind)}return true}}
function pose(dt){const f=P.flip;base.compose(seat,q1.identity(),c.setScalar(P.scale));let k=0;if(f){if(spinBy(f,dt)){P.flip=null;for(const h of P.hands)h.on=false}else k=f.ang}
  if(k&&(P.flipView||!inVR())){d.copy(camera.position).applyMatrix4(base);const yaw=f.yaw;b.set(Math.cos(yaw),0,-Math.sin(yaw));if(f.kind==='left'||f.kind==='right')b.set(-Math.sin(yaw),0,-Math.cos(yaw));mid.makeTranslation(d.x,d.y,d.z);spin.makeRotationAxis(b,f.kind==='front'||f.kind==='left'?-k:k);mid.multiply(spin).multiply(spin.makeTranslation(-d.x,-d.y,-d.z));base.premultiply(mid)}
  base.decompose(body.position,body.quaternion,body.scale)}
export function place(p,yaw=0){P.vel.set(0,0,0);rig.updateMatrixWorld(true);camera.getWorldPosition(a);if(inVR()){camera.getWorldDirection(b);turn(yaw-Math.atan2(-b.x,-b.z));camera.getWorldPosition(a);rig.position.x+=p.x-a.x;rig.position.z+=p.z-a.z}else{rig.rotation.y=0;rig.position.x=p.x;rig.position.z=p.z;P.yaw=yaw;P.pitch=0}rig.position.y=p.y;for(const h of P.hands){cut(h);h.stick=null;h.on=false}P.wall=null;P.fly=false;look()}
export function turn(k){camera.getWorldPosition(a);rig.rotation.y+=k;rig.updateMatrixWorld(true);camera.getWorldPosition(b);rig.position.add(a.sub(b));rig.updateMatrixWorld(true);for(const h of P.hands)h.on=false}
const CQ=new T.Quaternion(),look=()=>{rig.updateMatrixWorld(true);camera.getWorldPosition(P.head);camera.getWorldQuaternion(CQ);camera.getWorldDirection(P.look);if(P.flip)P.dir.set(0,0,-1).applyQuaternion(camera.quaternion).applyQuaternion(rig.quaternion);else P.dir.copy(P.look);P.feet.set(P.head.x,rig.position.y,P.head.z)};

/* ---------- VR controllers ---------- */
const GRIPQ=[1,-1].map(s=>{const k=1.19,f=V(0,-Math.sin(k),-Math.cos(k)),t=V(0,Math.cos(k),-Math.sin(k)).multiplyScalar(-s),z=f.clone().negate();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(t,V().crossVectors(z,t),z))});
const vr=[0,1].map(i=>{const h={g:renderer.xr.getControllerGrip(i),r:renderer.xr.getController(i),src:null};h.g.addEventListener('connected',e=>h.src=e.data);h.g.addEventListener('disconnected',()=>h.src=null);body.add(h.g,h.r);return h});
export const pad=s=>vr.find(h=>h.src&&(h.src.handedness==='left'?0:1)===s);
export const buzz=(s,k=.5,ms=30)=>{try{pad(s)?.src.gamepad.hapticActuators[0].pulse(k,ms)}catch(e){}};
let turned=false,flicked=false,btn={};
export const trick=up=>P.flip?(P.flip.tap=true,P.flip.on=false):flip(Math.abs(mv.x)>.6&&Math.abs(mv.x)>Math.abs(mv.z)?mv.x<0?'left':'right':up>=0?'front':'back',false,up>=0?1:-1);const mv={x:0,z:0,up:0};
const edge=(n,v)=>{const w=v&&!btn[n];btn[n]=v;return w};
function input(dt){const I={up:false,upNow:false,special:false,boost:false};mv.up=0;
  if(inVR()){const l=pad(0)?.src.gamepad,r=pad(1)?.src.gamepad;mv.x=l?.axes[2]||0;mv.z=l?.axes[3]||0;if(Math.hypot(mv.x,mv.z)<.14)mv.x=mv.z=0;const x=r?.axes[2]||0,y=r?.axes[3]||0;
    if(P.smooth){if(Math.abs(x)>.2)turn(-x*2.3*dt)}else if(Math.abs(x)>.7&&!turned){turn(-Math.sign(x)*Math.PI/6);turned=true}else if(Math.abs(x)<.4)turned=false;flipIn.v=Math.abs(y)>Math.abs(x)*1.2?-y:0;if(Math.abs(flipIn.v)>.25){if(!flicked&&!P.flip){flicked=true;trick(-y)}}else if(Math.abs(y)<.15)flicked=false;if(edge('rs',!!r?.buttons[3]?.pressed))P.on('swap');if(r?.buttons[4]?.pressed)mv.up=1;
    I.up=!!r?.buttons[4]?.pressed;I.special=edge('b',!!r?.buttons[5]?.pressed);if(edge('x',!!l?.buttons[4]?.pressed))P.on('x');if(edge('y',!!l?.buttons[5]?.pressed))P.on('y');if(edge('ls',!!l?.buttons[3]?.pressed))btn.run=!btn.run;I.boost=!!btn.run&&(mv.x||mv.z);if(!mv.x&&!mv.z)btn.run=false}
  else{mv.x=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+joy.x;mv.z=(keys.KeyS||keys.ArrowDown?1:0)-(keys.KeyW||keys.ArrowUp?1:0)+joy.y;const l=Math.hypot(mv.x,mv.z);if(l>1){mv.x/=l;mv.z/=l}I.up=!!(keys.Space||press.up);mv.up=(I.up?1:0)-(keys.KeyC||keys.ControlLeft||press.down?1:0);I.special=edge('b',!!(keys.KeyQ||press.special));I.boost=!!(keys.ShiftLeft||keys.ShiftRight||press.boost||Math.hypot(joy.x,joy.y)>.95)}
  I.upNow=edge('a',I.up);return I}

// Solstice's beams start at the palm and go the way the palm faces, tipped a little towards the fingers
const palmOf=h=>{b.set(0,-1,0).applyQuaternion(h.q);h.bd.copy(b).multiplyScalar(.95).addScaledVector(c.set(0,0,-1).applyQuaternion(h.q),.31).normalize();h.bo.copy(h.p).addScaledVector(b,.03*P.scale).addScaledVector(c,.012*P.scale)};
function hands(dt){for(const h of P.hands){h.old.copy(h.p);h.was.fire=h.fire;h.was.grip=h.grip;const g=gloves[h.i];
    if(inVR()){const p=pad(h.i);g.visible=!!p&&!P.cut;if(!p){h.fire=h.grip=false;h.on=false;continue}p.g.getWorldPosition(h.p);p.g.getWorldQuaternion(h.q).multiply(GRIPQ[1-h.i]);p.r.getWorldDirection(h.aim).negate();const B=p.src.gamepad?.buttons||[];const tr=B[0]?.value||0,gr=B[1]?.value||0,th=[2,3,4,5,6].some(n=>B[n]?.touched||B[n]?.pressed);h.grip=gr>.5;
      // squeeze grip first and then the trigger while standing, and it is only a fist: nothing fires
      if(tr<=.5)h.fist=false;else if(!h.was.fire&&h.was.grip&&h.grip&&P.ground&&!h.held&&!h.stick)h.fist=true;h.fire=tr>.5&&!h.fist;h.fly=false;
      const f=h.fingers;f[0]=th?(tr>.6&&gr>.6?1:.6):.02;f[1]=Math.max(B[0]?.touched?.24:.02,tr);f[2]=Math.max(.1,gr);f[3]=Math.max(.13,gr);f[4]=Math.max(.16,gr);
      // Solstice: the trigger is a fist that flies, grip is an open palm that fires
      if(sol()){h.fly=tr>.5;h.fire=h.grip&&!h.held&&!(h.near&&!h.was.grip);for(let i=0;i<5;i++)f[i]=h.fire?.02:Math.max(i?[0,.06,.1,.13,.16][i]:th?.5:.02,tr)}
      if(h.held||h.stick)for(let i=0;i<5;i++)f[i]=Math.min(f[i],h.held?.55:.4);
      a.copy(h.p).sub(rig.position);if(!h.on||spinning()){h.rel.copy(a);h.v.set(0,0,0);h.on=true}h.v.lerp(b.copy(a).sub(h.rel).divideScalar(Math.max(dt,.004)),.6);h.rel.copy(a)}
    else{const s=h.i?1:-1;g.visible=!P.cut;h.jab=Math.max(0,h.jab-dt*4);const j=Math.sin(h.jab*Math.PI),mo=Math.min(1,P.vel.length()/40)*(P.fly?1:0),out=h.fire||h.line?1:0;
      a.set(s*(.27-.16*j-.04*out),-.25+.1*j+.07*out+Math.sin(time.value*1.7+h.i)*.004,-.5-.32*j-.1*mo*h.i-.1*out);a.y+=Math.sin(time.value*9+h.i*3.1)*.012*Math.min(1,P.ground?Math.hypot(P.vel.x,P.vel.z)/6:0);h.p.copy(a).applyQuaternion(CQ).add(P.head);h.q.copy(CQ).multiply(q1.setFromEuler(e1.set(.15,s*-.12,-s*.35*(1-j))));
      ray(P.head,P.look,140,hitv)?b.copy(hitv.p):b.copy(P.look).multiplyScalar(140).add(P.head);const f=assist(P.head,P.look,.05,140);if(f)b.copy(f.p);h.aim.copy(b).sub(h.p).normalize();h.v.set(0,0,0);
      h.show+=((h.fire&&!tet()&&!rub()?1:0)-h.show)*ease(16,dt);if(h.show>.01)h.q.multiply(q1.setFromEuler(e1.set(1.2*h.show,0,0)))}      // hold the palm up to fire
    palmOf(h);if(!inVR())h.bd.copy(b.copy(h.aim).multiplyScalar(60).add(h.p)).sub(h.bo).normalize();
    g.position.copy(h.p);g.quaternion.copy(h.q);h.curl=g.curl;g.bend(inVR()?h.fingers:h.held?.55:keys.KeyH||h.jab>0||h.line?1:h.fire&&!tet()?.02:P.fly?1:.16,dt)}
  if(!inVR()){const f=!!(press.fire||keys.fire);if(sol()){Rr.fire=L.fire=f}else{if(f&&!lastF)turnH^=1;P.hands[turnH].fire=f;P.hands[turnH^1].fire=false}lastF=f;Rr.grip=L.grip=false}}
// the thing nearest to where you point, inside a cone
let lastF=false,turnH=0;
export function assist(o,dir,cone,max,list=P.targets()){let best=null,bk=cone;for(const t of list){if(t.gone)continue;c.copy(t.p).sub(o);const l=c.length();if(l>max+t.r||l<.01)continue;const ang=Math.acos(cl(c.dot(dir)/l,-1,1))-Math.atan(t.r/l);if(ang<bk){bk=ang;best=t}}return best}

// hands are read before you move, so afterwards they (and what comes out of them) are brought along. Without this they trail behind your head
const was=V();function bring(){a.copy(P.head).sub(was);for(const h of P.hands){h.p.add(a);h.bo.add(a);gloves[h.i].position.copy(h.p);if(beams[h.i].a.visible)beams[h.i].from(h.bo);if(lines[h.i].a.visible)lines[h.i].from(h.p)}}
/* ---------- picking things up ---------- */
const reach=()=>sol()?5.5:rub()?32:plu()?26:3.2;
const sizeOK=t=>t.mass<=(sol()||plu()?20:4);
export function canGrab(h){let best=null,bs=1e9;const bd=reach();for(const t of P.grabs()){if(t.held||t.gone||!sizeOK(t))continue;const k=t.p.distanceTo(h.p)-t.r;c.copy(t.p).sub(h.p).normalize();if(k<bd&&(k<.8||c.dot(h.aim)>(k>5.5?.965:.6))){const s=(k>5.5?8+Math.acos(cl(c.copy(t.p).setY(t.p.y+(t.type==='person'?.9:t.half||0)).sub(h.p).normalize().dot(h.aim),-1,1))*100:k)+(t.type==='car'?40:0);if(s<bs){bs=s;best=t}}}return best}      // people and bombs before cars, and from afar the one you point at
function take(h,t){h.held=t;t.held=h;t.rest=false;t.drive=null;t.onGrab?.();h.line&&cut(h);play('land',null,.4);buzz(h.i,.6,60);P.on('grab',t)}
export function drop(h,toss=false){const t=h.held;if(!t)return;h.held=null;t.held=null;t.v.copy(P.vel);if(toss){if(inVR())t.v.addScaledVector(h.v,sol()||plu()?6:rub()?5.5:4);else t.v.addScaledVector(P.dir,sol()||plu()?48:rub()?40:26)}t.w.set(rnd(-1,1),rnd(-1,1),rnd(-1,1)).multiplyScalar(t.type==='car'&&toss?1.5:.2);t.thrown=toss&&t.v.length()>12?3:0;t.onDrop?.();P.on('drop',t)}
function carry(dt){for(const h of P.hands){const t=h.held;if(!t)continue;const r=t.r*.8+.35;if(inVR())a.copy(h.aim).multiplyScalar(r).add(h.p);else a.set(.35,-.35,0).applyQuaternion(CQ).addScaledVector(P.dir,r+1).add(P.head);a.y-=t.type==='person'?.9:t.half??0;t.p.lerp(a,ease(t.mass>8?9:16,dt));t.v.copy(P.vel);
      if(t.type==='person')t.o.rotation.set(0,Math.atan2(P.head.x-t.p.x,P.head.z-t.p.z),0);t.sync?.()}}

/* ---------- punches ---------- */
function punches(dt){for(const h of P.hands){h.cd-=dt;const sp=P.vel.length(),hv=h.v.length();if(inVR()){if(h.held||h.cd>0||h.line)continue;const ram=sp>16&&(sol()?h.fly:h.grip);if(hv<1.9&&!ram)continue;for(const t of P.targets()){if(t.gone||t.p.distanceTo(h.p)>t.r+.45)continue;c.copy(P.vel).addScaledVector(h.v,3);strike(h,t,c,cl(hv/3,.6,2.2)+sp/22);break}}}}
function strike(h,t,v,k){h.cd=.22;const dmg=k*(sol()?2.6:1.7)*(P.big>0?2.4:1);b.copy(t.p).sub(h.p).normalize().addScaledVector(v.clone().normalize(),1.2).normalize();P.hit(t,dmg,b.multiplyScalar(10+k*13*(sol()?1.4:1)),'punch');a.copy(h.p).lerp(t.p,.4);fx.flash(a,HERO[P.kind].color,2.2+k,.16);fx.sparks(a,12,HERO[P.kind].glow,10);play('punch',null,.9,rnd(.9,1.1));buzz(h.i,1,90);P.shake=Math.max(P.shake,.12*k);if(P.vel.length()>14)P.vel.multiplyScalar(.45)}
let side=0;export function jab(){const h=P.hands[side^=1];if(h.held)return drop(h,true);if(h.cd>0||h.arm)return;if(rub())return jabFar(h);h.jab=1;h.cd=.26;play('swish',null,.7);const t=assist(P.head,P.dir,.5,sol()?13:11);if(!t)return;
  // the punch carries you in
  const l=t.p.distanceTo(P.head)-t.r;a.copy(t.p).sub(P.head).normalize();if(l>2.2)P.vel.copy(a).multiplyScalar(Math.min(46,l*7));setTimeout(()=>{if(!t.gone&&t.p.distanceTo(P.head)<t.r+6)strike(h,t,a.copy(P.dir).multiplyScalar(18),1.15)},l>2.2?130:50)}
export function grabKey(){for(const h of P.hands)if(h.held)return drop(h,true);if(P.hands.some(h=>h.line&&!h.line.foe&&!h.line.miss&&!h.line.pull)){P.tug=time.value;return}h_.p.copy(P.head);h_.aim.copy(P.dir);const t=canGrab(h_);if(t)rub()?fetch(P.hands.find(h=>!h.arm)||Rr,t):take(Rr,t);else if(tet()){const f=P.hands.find(h=>h.line?.foe);f?yank(f):snag(Rr)}}const h_={p:V(),aim:V()};

/* ---------- Solstice ---------- */
function flyMove(dt,I){ // the joystick flies where you look; a fist held out flies where it points
  a.set(0,0,0);if(mv.x||mv.z){b.copy(P.dir);c.crossVectors(P.dir,UP).normalize();a.addScaledVector(b,-mv.z).addScaledVector(c,mv.x);if(a.length()>1)a.normalize();P.rev=Math.min(1,(P.rev||0)+dt/2.4);a.multiplyScalar(I.boost?74:26+26*P.rev*P.rev)}else P.rev=0;
  let fists=0;if(inVR())for(const h of P.hands)if(h.fly){b.copy(P.head);b.y-=.28;c.copy(h.p).sub(b);const l=c.length()/P.scale;c.normalize().lerp(h.aim,.5).normalize();a.addScaledVector(c,46*cl((l-.2)/.22,0,1));fists++}
  if(fists>1)a.multiplyScalar(.85);a.y+=mv.up*20;const load=P.hands.reduce((s,h)=>s+(h.held?.mass||0),0);a.multiplyScalar(1-Math.min(.45,load*.03));
  // about to hit a wall: bend along it, and up and over when it is dead ahead
  const w=a.length();if(w>14&&ray(P.head,b.copy(a).divideScalar(w),Math.max(9,w*.75),hitv)&&hitv.box!=='ground'&&Math.abs(hitv.n.y)<.5){const k=1-hitv.t/Math.max(9,w*.75),into=-a.dot(hitv.n);if(into>0&&!P.targets().some(t=>t.p.distanceTo(P.head)<hitv.t)){a.addScaledVector(hitv.n,into*k*1.05);a.y+=into*k*(into>w*.8?.9:.15);if(a.length()>.1)a.setLength(w*(1-.35*k))}}
  if(P.space)a.multiplyScalar(P.space.k);P.vel.lerp(a,ease(a.lengthSq()>P.vel.lengthSq()?P.space?2.2:4.2:P.space?2.6:5,dt));if(!a.lengthSq())P.vel.y+=Math.sin(time.value*1.3)*.1*dt;
  const s=P.vel.length();if(s>45){for(const h of P.hands)if(Math.random()<dt*50)fx.trail(h.p,HERO.sol.glow,.35,.5);if(!P.sonic){P.sonic=true;fx.ring(P.head,0xffe6cc,9,.5,b.copy(P.vel).normalize());play('leap',null,1)}}else if(s<35)P.sonic=false}
function beam(dt){let on=0;for(const h of P.hands){const r=beams[h.i];if(!h.fire||h.held||P.light<=0||P.tired){r.hide();continue}on++;const R_=P.space?.reach||160;let end=ray(h.bo,h.bd,R_,hitv)?hitv.t:R_;const t=assist(h.bo,h.bd,inVR()?.13:.045,end);a.copy(h.bd);if(t){a.copy(t.p).sub(h.bo);const l=a.length();a.divideScalar(l);end=Math.max(.3,l-t.r*.8)}
    b.copy(a).multiplyScalar(end).add(h.bo);c.copy(h.bo);r.set(c.clone(),b,.8+.3*Math.random());if(Math.random()<dt*26)fx.sparks(b,3,[1,.6,.25],7,.2);if(t)P.hit(t,dt*(inVR()?3.6:2.6),d.copy(a).multiplyScalar(.6),'beam');else if(end<R_&&Math.random()<dt*6)fx.smoke(b,1,.6,.7,[.15,.14,.13,.4],1.1);if(Math.random()<dt*20)buzz(h.i,.2,20)}
  P.beam=on>0;P.light=cl(P.light+(on?-15*Math.sqrt(on):P.ground?16:22)*dt,0,100);if(P.light<=0){P.tired=true}if(P.light>30)P.tired=false}
// an open hand in front of a shot drinks it
function soak(){for(const s of P.shots()){if(s.gone||s.mine)continue;for(const h of P.hands)if(s.p.distanceTo(h.p)<.6){s.gone=true;P.nova=Math.min(100,P.nova+14);P.light=100;P.hp=Math.min(P.max,P.hp+4);fx.flash(s.p,0xffb070,2,.2);play('soak');buzz(h.i,.8,60);break}}}
function nova(){if(P.nova<100)return play('tick',null,.5);P.nova=0;play('nova');P.shake=.8;setTimeout(()=>{const p=P.head.clone();fx.flash(p,0xffc080,90,.6);for(const s of[18,34,52])fx.ring(p,0xff9a5a,s,.4+s/60);fx.sparks(p,90,[1,.6,.3],50,.5);for(const t of[...P.targets()]){const l=t.p.distanceTo(p);if(l<55)P.hit(t,t.boss?9:12*(1-l/80),t.p.clone().sub(p).normalize().multiplyScalar(45),'nova')}for(const s of P.shots())s.gone=true},300)}

/* ---------- Tether ---------- */
function seek(h,far=95){const easy=P.easy&&tet();let got=ray(h.p,h.aim,far,hitv)&&hitv.box!=='ground'?hitv.p.clone():null;if(got){got.n=hitv.n.clone();if(!easy||got.y>P.head.y+12)return got;
    // easy swinging: a spot that is too low is no good for a swing, so slide up the same wall
    for(const u of[24,16,10]){a.copy(got).setY(P.head.y+u).addScaledVector(got.n,-.3).sub(h.p).normalize();if(ray(h.p,a,far,hitv)&&hitv.box!=='ground'&&hitv.p.y>P.head.y+7){const g=hitv.p.clone();g.n=hitv.n.clone();return g}}if(P.ground)return got}
  if(easy){const g=ahead(h);if(g)return g}
  // near misses still catch: look a little to each side, and up. The left hand prefers the left, the right hand the right
  let bs=1e9;const s_=h.i?1:-1;for(let i=0;i<64;i++){const an=i*2.4,rr=.06+i*.012,x=Math.cos(an)*rr;b.crossVectors(h.aim,UP).normalize();c.crossVectors(b,h.aim);a.copy(h.aim).addScaledVector(b,x).addScaledVector(c,Math.sin(an)*rr+.03).normalize();if(ray(h.p,a,far,hitv)&&hitv.box!=='ground'&&hitv.p.y>P.head.y+3){const s=rr*50+Math.abs(hitv.t-48)*.4-x*s_*16-Math.max(0,hitv.p.y-P.head.y-12)*.1;if(s<bs){bs=s;got=hitv.p.clone();got.n=hitv.n.clone()}}}return got}
// easy swinging: the way you want to go is where you look, but along a wall when one is in the way
const go=V(0,0,-1),gv=V(),gn=V(),gh={n:V(),p:V()};let goS=0;
function heading(){gv.copy(P.dir).setY(0).normalize();if(!P.easy||!tet())return go.copy(gv);const L=30;
  if(!ray(P.head,gv,L,gh)||gh.box==='ground'||Math.abs(gh.n.y)>.5){goS=0;return go.copy(gv)}
  gn.copy(gh.n).setY(0).normalize();const near=cl((L-gh.t)/16,0,1),x=-gn.z,z=gn.x,along=gv.x*x+gv.z*z;   // (x,z) runs along the wall
  if(!goS||Math.abs(along)>.35)goS=Math.abs(along)>.12?Math.sign(along):(()=>{const f=s=>ray(P.head,b.set(x*s,0,z*s),90,gh)?gh.t:90,l=f(1),r=f(-1);return Math.abs(l-r)<8?Math.sign(P.vel.x*x+P.vel.z*z)||1:l>r?1:-1})();
  gv.multiplyScalar(1-near).add(b.set(x*goS,0,z*goS).multiplyScalar(near)).addScaledVector(gn,near*.12);return go.copy(gv.normalize())}
// easy swinging: the best wall up ahead, wherever your hand is pointing
function ahead(h){const s=h.i?1:-1,yaw=Math.atan2(-go.x,-go.z);let best=null,bs=1e9;for(const up of[.5,.75,1])for(const o of[.3,.55,.85,-.3,-.55,-.85]){const y=yaw-o*s;a.set(-Math.sin(y)*Math.cos(up),Math.sin(up),-Math.cos(y)*Math.cos(up));if(!ray(P.head,a,110,hitv)||hitv.box==='ground'||hitv.p.y<P.head.y+7)continue;const k=Math.abs(hitv.t-45)+(o<0?9:0);if(k<bs){bs=k;best=hitv.p.clone();best.n=hitv.n.clone()}}return best}
// easy swinging: keep holding and it lets go at the top of each swing and throws the next line for you
function rhythm(dt){if(!P.easy)return;const v=P.vel;let on=false;
  // landed and still holding: hop off and swing on
  P.hopT=P.ground&&!P.wall&&P.hands.some(h=>h.fire&&!h.held&&(!h.line||h.line.miss))?(P.hopT||0)+dt:0;if(P.hopT>.22){P.hopT=0;v.y=11.5;v.addScaledVector(go,Math.max(0,13-v.dot(go)));P.ground=false;play('leap',null,.5);for(const h of P.hands)if(h.fire&&!h.held){if(h.line)cut(h);h.again=.22;break}}
for(const h of P.hands){const l=h.line;if(h.again>0&&(!h.fire||P.ground||P.wall||h.held))h.again=0;
    if(l&&!l.miss&&!l.foe&&!l.pull){on=true;c.copy(l.p).sub(P.head);const s=Math.hypot(v.x,v.z)||1,past=-(c.x*v.x+c.z*v.z)/s;
      if(!P.ground&&l.age>.55&&past>3&&(v.y>6||past>c.y*.6)||l.age>4.5&&!P.ground){cut(h);h.again=.3}}
    else if(l?.miss&&h.fire)h.again=.25;
    else if(h.again>0&&(h.again-=dt)<=0&&!l){h.again=0;if(P.hands.some(o=>o.line))continue;if(inVR())shoot(h,true);else{turnH^=1;h.fire=false;const o=P.hands[turnH];o.fire=true;shoot(o,true)}}}
  if(P.ground||P.wall)return;const s=Math.hypot(v.x,v.z);if(s<4||!on&&!P.hands.some(h=>h.again>0))return;
  // you drift round to where you look, and along a wall instead of into it
  const y0=Math.atan2(-v.x,-v.z),want=Math.atan2(-go.x,-go.z),t=y0+cl(wrap(want-y0),-1,1)*Math.min(1,2.6*dt);v.x=-Math.sin(t)*s;v.z=-Math.cos(t)*s;
  b.set(v.x/s,0,v.z/s);const far=Math.max(9,s*.8);if(ray(P.head,b,far,hitv)&&hitv.box!=='ground'&&Math.abs(hitv.n.y)<.5){const o=-(v.x*hitv.n.x+v.z*hitv.n.z);if(o>0){const k=(1-hitv.t/far)*Math.min(1,7*dt);v.addScaledVector(hitv.n,o*k*1.2);if(o>s*.8)v.y+=o*k*.8}}}
let look_=0;function aimMarks(){look_++;for(const h of P.hands){const m=marks[h.i],next=inVR()||h.i===(turnH^1);if(!tet()&&!rub()||h.line||h.arm||h.held||P.frozen||P.dead||spinning()||!next){m.visible=false;continue}if(look_%6===h.i*3){const t=assist(h.p,h.aim,.07,70),g=t?null:seek(h,rub()?62:95);h.spot=t?t.p:g;h.spotN=g?.n}if(!(m.visible=!!h.spot))continue;m.position.copy(h.spot);if(h.spotN){m.position.addScaledVector(h.spotN,.08);m.quaternion.setFromUnitVectors(a.set(0,0,1),h.spotN)}else m.quaternion.copy(CQ);m.scale.setScalar(Math.max(.7,m.position.distanceTo(P.head)*.05)*(1+.06*Math.sin(time.value*7)))}}
function shoot(h,auto=false){play('line');buzz(h.i,.5,30);const t=auto?null:assist(h.p,h.aim,.07,70);if(t&&(!ray(h.p,a.copy(t.p).sub(h.p).normalize(),t.p.distanceTo(h.p),hitv)||hitv.t>t.p.distanceTo(h.p)-t.r)){h.line={t,p:t.p,len:0,age:0,foe:true};t.tied=3.5;P.hit(t,.3,V(),'line');return}
  const got=seek(h);
  if(!got){h.line={miss:.18,p:h.p.clone().addScaledVector(h.aim,40),age:0};return}c.copy(heading()).multiplyScalar(P.easy?26:14).add(b.copy(P.vel).setY(0)).normalize();b.crossVectors(c,UP);const away=got.clone().sub(P.head),pull=got.clone().addScaledVector(b,-away.dot(b)*.82),l=pull.distanceTo(P.head);const low=got.y-floorAt(a.copy(P.head).lerp(got,.6).setY(P.head.y),hitv)-4;h.line={p:got,c:pull,len:l,want:Math.min(l*.9,Math.max(low-1,8,l*.45)),age:0};P.wall=null;for(const k of P.hands)k.stick=null;if(P.ground&&got.y>P.head.y+6){P.vel.y=Math.max(P.vel.y,8);P.ground=false}fx.sparks(got,8,HERO.tet.glow,5);P.on('line')}
export function cut(h){const l=h.line;h.line=null;const r=lines[h.i];if(l&&!l.miss&&!l.pull&&r.a.visible)r.drop(P.vel);else r.hide();if(l&&!l.miss&&!l.foe&&!P.ground&&P.vel.length()>8){if(P.vel.y>-4)P.vel.y=Math.min(P.vel.y+5.5,21);play('twang',null,.5)}}
function yank(h){const l=h.line;if(!l?.foe||l.t.gone)return false;const t=l.t;a.copy(P.head).sub(t.p);const k=a.length();P.hit(t,t.boss?2.2:1,a.normalize().multiplyScalar(t.boss?0:Math.min(44,k*2)),'yank');if(t.boss)P.vel.addScaledVector(a,-26);cut(h);play('twang');h.cd=0;return true}
// with nothing tied, pull the nearest thing you point at into your hand
function snag(h){const t=assist(P.head,P.dir,.12,45,P.grabs().filter(t=>!t.held&&!t.gone&&sizeOK(t)));if(!t)return false;h.line={p:t.p,pull:t,age:0,foe:false};play('line');return true}
function swing(dt){for(const h of P.hands){const l=h.line,r=lines[h.i];if(!l)continue;l.age+=dt;a.copy(h.p);if(l.miss){r.set(a,b.copy(h.p).lerp(l.p,Math.min(1,l.age/.08)),.6);if(l.age>l.miss)cut(h);continue}
    if(l.pull){const t=l.pull;r.set(a,t.p);if(t.gone||t.held||l.age>2.2){cut(h);continue}t.rest=false;t.drive=null;t.v.copy(P.head).sub(t.p);const k=t.v.length();t.v.setLength(Math.min(38,8+k*2));if(k<t.r+3){cut(h);take(h,t)}continue}
    if(l.foe){if(l.t.gone||l.age>5){cut(h);continue}l.t.tied=Math.max(l.t.tied||0,.6);r.set(a,l.t.p);b.copy(h.p).sub(l.t.p).normalize();if(inVR()&&(h.v.dot(b)>1.7||h.grip&&!h.was.grip))yank(h);continue}
    const kk=P.head.distanceTo(l.c);r.set(a,b.copy(h.p).lerp(l.p,Math.min(1,l.age/.09)),1,l.len-kk,Math.max(0,.45-l.age));const reel=inVR()?h.grip:keys.ShiftLeft||press.boost;if(reel)l.want=Math.max(3,l.want-13*dt);if(l.len>l.want)l.len=Math.max(l.want,l.len-(reel?15:9)*dt);b.copy(l.c).sub(P.head);const k=b.length();b.divideScalar(k);
    if(inVR()){const pull=-h.v.dot(b)/P.scale;if(pull>1.2)P.vel.addScaledVector(b,pull*dt*6);if(pull>2.1&&l.age>.12&&!l.tug)launch(h,l,b)}       // tug the line and it throws you
    else if(time.value-(P.tug??-9)<.1&&l.age>.12&&!l.tug)launch(h,l,b)
    if(k>l.len){const o=-P.vel.dot(b);if(o>0)P.vel.addScaledVector(b,o);P.vel.addScaledVector(b,Math.min(60,(k-l.len)*26)*dt)}
    // keep the swing lively, the way you want it to go
    const s=P.vel.length();if(!P.ground){const f=P.feet.y-floorAt(P.head,hitv);if(f<5&&P.vel.y<0&&l.age>.2)P.vel.y+=(5-f)*(-P.vel.y)*1.5*dt+22*dt;if(s<23){c.copy(go);P.vel.addScaledVector(c,(-mv.z>.2||P.easy?13:3)*dt)}else if(s>25)P.vel.multiplyScalar(Math.exp(-(s-25)*.09*dt))}l.len=Math.min(l.len,Math.max(k,3))}}
// a hard tug throws you along the line, once for each line. Both hands at the same moment is a slingshot
function launch(h,l,d){l.tug=true;const o=P.hands[h.i^1].line,two=!inVR()?false:o&&!o.miss&&!o.foe&&!o.pull&&(P.hands[h.i^1].v.length()/P.scale>1.6||o.tug);const up=P.ground;P.vel.addScaledVector(d,two?15:10);P.vel.addScaledVector(b2.copy(P.dir).setY(0).normalize(),two?7:4);if(P.vel.y<4)P.vel.y+=up?8:4;P.vel.clampLength(0,36);P.ground=false;l.want=Math.max(3,l.want*.7);play('leap',null,.7);play('twang');buzz(h.i,1,70);fx.ring(P.head,HERO.tet.color,two?7:4,.35,d.clone());P.on('launch',two)}const b2=V();
function sense(dt){P.pingCd-=dt;P.ping=Math.max(0,P.ping-dt);if(P.ping<=0&&P.pingCd<=0)for(const s of P.shots()){if(s.gone||s.mine)continue;a.copy(P.head).sub(s.p);const l=a.length();if(l>16)continue;const k=a.dot(s.v)/s.v.lengthSq();if(k>0&&k<.8&&b.copy(s.p).addScaledVector(s.v,k).distanceTo(P.head)<1.6){P.ping=1.3;P.pingCd=3.5;P.pingAt.copy(s.p);play('ping');buzz(0,.8,120);buzz(1,.8,120);break}}
  P.slow+=((P.ping>0?.22:1)-P.slow)*ease(14,dt)}
function snare(){if(P.snare>0)return play('tick',null,.5);P.snare=7;play('line');play('leap',null,.6);let n=0;for(const t of P.targets()){if(t.gone||t.boss)continue;a.copy(t.p).sub(P.head);const l=a.length();if(l<26&&(l<6||a.dot(P.dir)/l>.55)){t.tied=6;t.wrapped=true;P.hit(t,1,V(0,0,0),'snare');n++}}for(let i=0;i<40;i++){a.copy(P.dir).add(V(rnd(-.45,.45),rnd(-.4,.4),rnd(-.45,.45))).multiplyScalar(rnd(12,34));fx.trail(P.head.clone().addScaledVector(a,rnd(.05,.6)),HERO.tet.glow,.45,.45)}P.on('snare',n)}
function cling(dt,I){ // walls: grip in VR, or just run into one with the keys
  for(const h of P.hands){if(!inVR())break;if(!h.grip||h.held||h.line||h.arm||h.near&&!rub()&&!plu()){h.stick=null;continue}if(!h.stick){for(const s of[h.aim,P.dir,c.copy(h.p).sub(P.head).normalize()])if(ray(P.head,s,1.5,hitv)&&Math.abs(hitv.n.y)<.5&&hitv.box!=='ground'&&hitv.t<1.2){h.stick=h.p.clone();P.wall=hitv.n.clone();buzz(h.i,.5,40);play('step');break}}}
  {P.wallCd=(P.wallCd||0)-dt;const go=-mv.z>.3&&!P.ground&&P.wallCd<0;if(!P.wall&&go&&ray(P.head,b.copy(P.dir).setY(0).normalize(),1.1,hitv)&&hitv.box!=='ground'&&!P.hands.some(h=>h.line)){P.wall=hitv.n.clone();P.rest_=0;play('step')}}
  if(!P.wall)return false;if(inVR()&&!plu()&&!P.hands.some(h=>h.stick)){P.rest_=mv.x||mv.z?0:(P.rest_||0)+dt;if(P.rest_>.7){P.wall=null;return false}}
  if(!ray(P.head,b.copy(P.wall).negate(),1.9,hitv)){if(!ray(c.copy(P.head).setY(P.head.y-1.3),b,1.9,hitv)){P.vel.set(0,5,0).addScaledVector(P.wall,-5);P.wall=null;return false}}   // over the top
  if(I.upNow){const o=P.dir.dot(P.wall);P.vel.copy(P.dir);if(o<0)P.vel.addScaledVector(P.wall,-1.7*o);P.vel.multiplyScalar(15).addScaledVector(P.wall,7).addScaledVector(UP,9);P.wall=null;P.wallCd=.45;for(const h of P.hands)h.stick=null;play('leap',null,.8);return false}
  c.crossVectors(UP,P.wall);P.runT=Math.hypot(mv.x,mv.z)>.6?Math.min(1,(P.runT||0)+dt*.9):0;const rs=7+7*P.runT;a.set(0,-mv.z*rs,0).addScaledVector(c,mv.x*rs);if(P.runT&&(stepW+=dt*rs)>2.4){stepW=0;play('step',null,.8);buzz(stepS^=1,.25,20)}if(!inVR()&&(keys.KeyC||press.down))a.y=-8;const st=P.hands.filter(h=>h.stick);if(inVR()&&st.length){b.set(0,0,0);for(const h of st)b.sub(h.v);a.addScaledVector(b.divideScalar(st.length),1)}
  P.vel.lerp(a,ease(16,dt));P.vel.addScaledVector(P.wall,-1.2);return true}

let stepW=0,stepS=0;
/* ---------- Rubato: stretches. An arm (h.arm) goes out to something, does its job there and springs back:
   punch hits a robot, pull holds a wall and drags you to it, fetch brings a thing back to your hand ---------- */
const armM=new T.MeshStandardMaterial({color:0x5b2a63,roughness:.55,metalness:.05}),arms=[0,1].map(()=>new fx.Cord(.05,armM)),OUT=135,sail=(()=>{const g=new T.PlaneGeometry(6.4,2.6,16,6),p=g.attributes.position,n=p.count,col=new Float32Array(n*3),A=new T.Color(0x6d3377),B=new T.Color(0xf0a92a);
  for(let i=0;i<n;i++){const x=p.getX(i)/3.2,z=-p.getY(i);p.setXYZ(i,x*3.2,-x*x*1.15-Math.abs(z)*.12,z*(1-.35*x*x));const c=Math.abs(z)>1.1||Math.abs(x)>.93?B:A;col.set([c.r,c.g,c.b],i*3)}g.setAttribute('color',new T.BufferAttribute(col,3));g.computeVertexNormals();const m=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:.8,side:T.DoubleSide}));m.visible=false;m.frustumCulled=false;scene.add(m);return m})();
P.big=0;P.sail=0;P.glide=false;
function letGo(h){const A=h.arm;gloves[h.i].fore.visible=true;if(A){if(A.got&&A.t.held===h){A.t.held=null;A.t.v?.copy(P.vel)}h.arm=null}arms[h.i].hide()}
const send=(h,o)=>{h.arm={age:0,out:true,tip:h.p.clone(),wob:0,...o};play('swish',null,.8);play('line',null,.35);buzz(h.i,.4,30)};
function fetch(h,t){send(h,{kind:'fetch',t})}
function clearTo(h,t){const l=t.p.distanceTo(h.p);return!ray(h.p,a.copy(t.p).sub(h.p).normalize(),l,hitv)||hitv.t>l-t.r-.5}
// a punch that goes as far as it needs to
function jabFar(h,dir=null){h.cd=.3;const t=assist(dir?h.p:P.head,dir||P.dir,dir?.42:.3,34);if(t&&clearTo(h,t))send(h,{kind:'punch',t});else send(h,{kind:'punch',p:h.p.clone().addScaledVector(dir||h.aim,ray(h.p,dir||h.aim,15,hitv)?Math.max(.5,hitv.t-.3):15)})}
function reachOutTo(h){const t=assist(h.p,h.aim,.08,60);if(t&&clearTo(h,t))return send(h,{kind:'punch',t});const p=seek(h,62);if(!p)return send(h,{kind:'punch',p:h.p.clone().addScaledVector(h.aim,30)});
  // you are pulled along the street, past the wall your hand is on, and not into it
  c.copy(P.dir).setY(0).normalize().multiplyScalar(14).add(b.copy(P.vel).setY(0)).normalize();b.crossVectors(c,UP);const away=p.clone().sub(P.head),side=Math.abs(away.dot(b))>Math.abs(away.dot(c))*.12?.85:0;send(h,{kind:'pull',p,to:p.clone().addScaledVector(b,-away.dot(b)*side)});P.on('line')}
function stretchy(dt,I,flat){const v=P.vel;P.light=100;
  if(I.special){if(P.snare>0)play('tick',null,.5);else{P.big=9;P.snare=16;play('leap',null,1);play('twang');fx.ring(P.head,HERO.rub.color,5,.4);buzz(0,.8,120);buzz(1,.8,120);P.on('big')}}
  for(const h of P.hands){if(!h.arm&&!h.held){if(h.fire&&!h.was.fire)reachOutTo(h);
      // swing a fist at the air in VR and it keeps going
      else if(inVR()&&h.cd<=0&&!h.fire&&!h.stick&&!spinning()&&h.v.length()/P.scale>2.3&&h.v.dot(a.copy(h.p).sub(P.head))>0){const dir=h.v.clone().normalize().lerp(h.aim,.35).normalize();if(!P.targets().some(t=>!t.gone&&t.p.distanceTo(h.p)<t.r+.6))jabFar(h,dir)}}
    const A=h.arm;if(!A)continue;A.age+=dt;A.tip.addScaledVector(v,A.stuck?0:dt);
    if(A.t&&A.t.gone){A.out=false;A.got=false}
    if(A.stuck){A.tip.copy(A.p);b.copy(A.to).sub(P.head);const k=b.length();b.divideScalar(k||1);const past=v.dot(b)<-2&&k<18;
      if(!h.fire||h.held||k>95){A.stuck=false;A.out=false;A.wob=1;play('twang',null,.6);if(!P.ground&&v.length()>8&&v.y>-6)v.y=Math.min(v.y+6,22);continue}
      if(P.ground&&A.p.y>P.head.y+3){v.y=Math.max(v.y,8);P.ground=false}P.wall=null;
      if(k>4.5&&!past){v.addScaledVector(b,(P.hands[h.i^1].arm?.stuck?34:46)*dt);v.y+=9*dt;const o=v.dot(b);c.copy(v).addScaledVector(b,-o);v.addScaledVector(c,-Math.min(1,1.6*dt));if(o>34)v.addScaledVector(b,-(o-34)*ease(6,dt))}
      else if(k<=4.5||v.length()<6){v.multiplyScalar(Math.exp(-3*dt));v.y+=17*dt}
      const f=P.feet.y-floorAt(P.head,hitv);if(f<4&&v.y<0&&A.p.y>P.head.y)v.y+=(4-f)*-v.y*1.6*dt+24*dt;if(Math.random()<dt*14)buzz(h.i,cl(k/70,.1,.5),25);continue}
    const to=A.out?A.t?A.t.p:A.p:h.p;b.copy(to).sub(A.tip);const l=b.length(),s=(A.out?OUT:OUT*1.15)*dt,stop=A.out&&A.t?A.t.r*.7:0;
    if(l-stop>s){A.tip.addScaledVector(b.divideScalar(l),s);if(A.age>3)A.out=false}
    else if(A.out){A.tip.addScaledVector(b.divideScalar(l||1),Math.max(0,l-stop));A.out=false;A.wob=1;
      if(A.kind==='punch'&&A.t){const k=P.big>0?2.6:1,dir=b.clone();P.hit(A.t,2.9*k,dir.multiplyScalar(26+8*k).add(V(0,4,0)),'punch');if(k>1)for(const o of[...P.targets()])if(o!==A.t&&!o.gone&&o.p.distanceTo(A.tip)<5)P.hit(o,3,o.p.clone().sub(A.tip).setLength(28),'punch');fx.flash(A.tip,HERO.rub.color,2.5*k,.18);fx.sparks(A.tip,14,HERO.rub.glow,12);play('punch',null,k>1?1.2:.95,rnd(.85,1.05));buzz(h.i,1,90);P.shake=Math.max(P.shake,.12*k)}
      else if(A.kind==='pull'){A.stuck=true;play('land',null,.5);buzz(h.i,.8,50);fx.sparks(A.p,6,HERO.rub.glow,4)}
      else if(A.kind==='fetch'){if(A.t.held||A.t.gone)continue;A.got=true;A.t.held=h;A.t.rest=false;A.t.drive=null;play('land',null,.4)}}
    else{const t=A.got&&A.t;if(t){t.held=null}h.arm=null;arms[h.i].hide();h.cd=Math.max(h.cd,.12);if(t&&!t.gone){if(!inVR()||h.grip)take(h,t);else t.v.copy(v)}continue}
    if(A.got){A.t.p.copy(A.tip);A.t.p.y-=A.t.type==='person'?.9:A.t.half||0;A.t.v.copy(v);A.t.sync?.()}
    A.wob=Math.max(0,A.wob-dt*2.4)}
  if(cling(dt,I)){P.glide=false;return true}
  if(I.upNow&&P.ground){v.y=21;P.ground=false;v.addScaledVector(flat,-mv.z*6);play('leap',null,.8);play('twang',null,.6);P.on('leap')}     // springy legs
  // hold jump in the air: flat as a sheet
  const G=P.glide=I.up&&!P.ground&&v.y<3&&!P.hands.some(h=>h.arm?.stuck);if(!G)return false;const down=cl(-P.dir.y,0,.8),sp=19+down*30+(I.boost?5:0);v.y+=(-2.6-down*20-v.y)*ease(3.2,dt);a.copy(flat).multiplyScalar(Math.max(sp,Math.hypot(v.x,v.z)*.985));const k=ease(1.7,dt);v.x+=(a.x-v.x)*k;v.z+=(a.z-v.z)*k;return true}
const aq=new T.Quaternion(),am=new T.Matrix4(),O=V();
function drawArms(dt){P.bigK=(P.bigK||0)+((P.big>0?1:0)-(P.bigK||0))*ease(7,dt);
  for(const h of P.hands){const g=gloves[h.i],A=h.arm,l=A?A.tip.distanceTo(h.p):0,out=cl(l/5,0,1),s=1.12*P.scale*(1+P.bigK*(.7+out*5)+out*.5+l*.13);g.scale.setScalar(s);g.fore.visible=!A||l<.05;if(!A||l<.05){arms[h.i].hide();continue}
    b.copy(A.stuck||A.out?A.tip:A.tip).sub(h.p).normalize();aq.setFromRotationMatrix(am.lookAt(O,b,UP));g.quaternion.copy(h.q).slerp(aq,out);g.position.copy(A.tip).addScaledVector(b,-.07*s);
    // the arm runs from your elbow to the back of the flying glove
    a.set(0,inVR()?0:-.12,inVR()?.45*P.scale:.75).applyQuaternion(h.q).add(h.p);c.copy(g.position).addScaledVector(b,-Math.min(l*.8,.3*s));arms[h.i].w=.05*P.scale*(1+P.bigK*.8);arms[h.i].set(a.clone(),c.clone(),1,0,A.stuck?Math.max(0,.22-A.age*.2):A.out?.12:.18*A.wob+.05);g.bend(A.kind==='fetch'&&A.out?.1:A.kind==='pull'?.55:1,dt)}
  P.sail+=((P.glide?1:0)-P.sail)*ease(P.glide?9:14,dt);sail.visible=P.sail>.03;if(sail.visible){sail.position.copy(P.head);sail.position.y+=1.16*P.scale;sail.position.addScaledVector(a.copy(P.dir).setY(0).normalize(),.5*P.scale);sail.rotation.set(P.dir.y*.3+Math.sin(time.value*9)*.02,Math.atan2(-P.dir.x,-P.dir.z),cl(-mv.x,-1,1)*.25,'YXZ');sail.scale.set(P.sail*P.scale*.8,P.sail*P.scale*(.8+.05*Math.sin(time.value*13)),P.scale*.8)}}
/* ---------- Plumb: picks which way is down. Hold the button and you fall the way you point, onto walls too ---------- */
const clear_=(o,t)=>{const l=t.p.distanceTo(o);return!ray(o,a.copy(t.p).sub(o).normalize(),l,hitv)||hitv.t>l-t.r-.5},fd=V(),fv=V();
function plumb(dt,I,flat){const v=P.vel;P.light=100;
  if(I.special)zeroG();
  if(P.zero>0&&(P.zero-=dt)<=0){play('drop');P.shake=.5;for(const t of P.lifted){if(t.gone)continue;P.hit(t,t.boss?5:5,V(0,t.boss?0:-46,0),'punch');fx.ring(t.p,HERO.plu.color,5,.35)}P.lifted=[]}
  for(const h of P.hands){if(!h.fire||h.held){h.used=false;h.pull=false;continue}
    if(!h.was.fire){const o=inVR()?h.p:P.head,t=assist(o,inVR()?h.aim:P.dir,inVR()?.1:.07,62);
      if(t&&clear_(o,t)){h.used=true;crush(h,t)}else{h.pull=true;P.wall=null;P.wallCd=.35;for(const k of P.hands)k.stick=null;play('sink',null,.8);buzz(h.i,.7,50);fx.ring(P.head,HERO.plu.color,3.5,.35,(inVR()?h.aim:P.dir).clone())}}}
  fd.set(0,0,0);let n=0;for(const h of P.hands)if(h.pull&&h.fire){fd.add(inVR()?h.aim:P.dir);n++}P.falling=n>0&&fd.lengthSq()>.05;
  if(P.falling&&!P.wall){fd.normalize();if(P.ground&&fd.y>-.45){v.y=Math.max(v.y,6);P.ground=false}
    const s=v.dot(fd);fv.copy(v).addScaledVector(fd,-s);v.addScaledVector(fv,-ease(2.4,dt));v.addScaledVector(fd,cl(46-s,0,1)*(n>1?46:36)*dt);v.addScaledVector(flat,-mv.z*7*dt);
    if(Math.random()<dt*40)fx.trail(a.copy(P.head).addScaledVector(fd,rnd(1,4)).add(c.set(rnd(-2,2),rnd(-2,2),rnd(-2,2))),HERO.plu.glow,.3,.4);if(Math.random()<dt*12)buzz(P.hands[0].pull?0:1,cl(s/60,.1,.5),25);
    // a wall in the way is a floor now
    if(!P.ground&&ray(P.head,fd,Math.max(1.3,s*dt+1.2),hitv)&&hitv.box!=='ground'&&Math.abs(hitv.n.y)<.5&&!(P.wallCd>0&&s<6)){P.wall=hitv.n.clone();P.wallCd=0;if(s>12){play('land',null,.7);fx.ring(hitv.p,HERO.plu.color,4+s*.12,.4,hitv.n);for(const t of [...P.targets()])if(!t.boss&&t.p.distanceTo(hitv.p)<8)P.hit(t,3,c.copy(hitv.n).multiplyScalar(20),'nova')}v.set(0,0,0);for(const h of P.hands)h.pull=false}
    else return true}
  if(cling(dt,I))return true;
  if(!P.ground&&!mv.x&&!mv.z){const k=Math.exp(-.9*dt);v.x*=k;v.z*=k}      // let go and you slow down as you float
  if(I.upNow&&P.ground){v.y=12;P.ground=false;v.addScaledVector(flat,-mv.z*4);play('leap',null,.6)}
  return false}
// one robot suddenly weighs as much as a lorry
function crush(h,t){play('sink');play('punch',t.p,.8);buzz(h.i,1,80);P.hit(t,t.boss?2.2:2.7,V(0,t.boss?0:-40,0),'punch');fx.ring(t.p,HERO.plu.color,t.r*3.4,.35);for(let i=0;i<10;i++)fx.trail(a.copy(t.p).add(c.set(rnd(-1.5,1.5),rnd(1,7),rnd(-1.5,1.5))),HERO.plu.glow,.4,.4);P.on('crush',t)}
function zeroG(){if(P.snare>0)return play('tick',null,.5);P.snare=12;P.zero=1.7;P.lifted=[];play('sink');play('leap',null,.8);fx.ring(P.head,HERO.plu.color,44,.9);buzz(0,.8,120);buzz(1,.8,120);
  for(const t of[...P.targets()]){if(t.gone||t.p.distanceTo(P.head)>44)continue;P.lifted.push(t);if(!t.boss){P.hit(t,.4,V(rnd(-1,1),7.5,rnd(-1,1)),'zero');t.tied=2.4;t.wrapped=true}}for(const s of P.shots())if(!s.mine&&s.p.distanceTo(P.head)<44)s.gone=true;P.on('zero',P.lifted.length)}
P.lifted=[];P.zero=0;P.dropT=0;

/* ---------- Klaxon: sound. Every blast from a hand hits what is in front of it and kicks you the other way ---------- */
function boomer(h){const dir=fd.copy(inVR()?h.aim:P.dir).normalize(),o=fv.copy(h.p),v=P.vel;h.cd=.4;h.jab=inVR()?0:.6;let n=0;
  for(const t of[...P.targets()]){if(t.gone)continue;c.copy(t.p).sub(o);const l=c.length();if(l>46+t.r||Math.acos(cl(c.dot(dir)/l,-1,1))-Math.atan(t.r/l)>.3||!clear_(o,t))continue;n++;P.hit(t,t.boss?1.7:3.3*(1-l/130),a.copy(t.p).sub(o).normalize().multiplyScalar(t.boss?0:15-l*.1).add(d.set(0,3,0)),'punch')}
  for(const s of P.shots()){if(s.gone||s.mine)continue;c.copy(s.p).sub(o);const l=c.length();if(l<20&&c.dot(dir)/l>.8){s.mine=true;s.t=4;s.v.copy(dir).multiplyScalar(46)}}
  for(const t of cars){if(t.held||t.gone||t.drive||t.mass>20)continue;c.copy(t.p).sub(o);const l=c.length();if(l<13&&c.dot(dir)/l>.75){t.rest=false;t.v.copy(dir).multiplyScalar(17-l*.6);t.v.y=Math.max(5,t.v.y);t.w.set(rnd(-1,1),rnd(-1,1),rnd(-1,1));t.thrown=2}}
  for(let i=0;i<3;i++)fx.ring(a.copy(o).addScaledVector(dir,1.2+i*2.6),HERO.kla.color,1.5+i*1.7,.22+i*.09,dir);
  play('blast',null,.9,rnd(.92,1.08));buzz(h.i,1,70);
  // the kick. Hitting something, or standing with your hand level, holds you steadier
  let k=P.ground&&dir.y>-.35?0:n?5:15;if(!inVR()&&dir.y>-.5)k=0;if(k){c.copy(dir).negate();const s=v.dot(c);if(s<0)v.addScaledVector(c,-s*.8);v.addScaledVector(c,k*cl(1.15-Math.max(0,s)/42,0,1));if(v.y>1)P.ground=false;P.wall=null;P.wallCd=.3}P.on('blast',n)}
function klaxon(dt,I,flat,rt){const v=P.vel;P.light=100;P.hopCd=(P.hopCd||0)-dt;
  if(I.special){if(P.snare>0)play('tick',null,.5);else{P.snare=14;P.dropT=.55;play('sink',null,1);buzz(0,.6,400);buzz(1,.6,400)}}
  if(P.dropT>0){if(Math.random()<dt*60)fx.trail(a.copy(P.head).add(c.set(rnd(-4,4),rnd(-3,3),rnd(-4,4))),HERO.kla.glow,.5,.3);if((P.dropT-=dt)<=0)bassDrop()}
  if(!inVR())for(const h of P.hands)if(!h.fire)h.used=false;
  for(const h of P.hands){if(inVR())h.jab=0;if(h.fire&&!h.held&&h.cd<=0&&!spinning())boomer(h)}
  if(cling(dt,I)){P.hopCd=.25;return true}
  if(I.up&&P.hopCd<=0&&(P.ground||!P.wall)){const g=P.ground;P.hopCd=.44;P.ground=false;v.y=Math.min(23,Math.max(v.y,-3)+(g?15:13));a.copy(flat).multiplyScalar(-mv.z).addScaledVector(rt,mv.x);const s=Math.max(0,a.dot(c.copy(v).setY(0)));v.addScaledVector(a,11*cl(1.1-s/36,0,1));fx.ring(P.feet,HERO.kla.color,5,.35);play('blast',null,.6,.75);buzz(0,.5,40);buzz(1,.5,40);
    for(const t of[...P.targets()])if(!t.gone&&!t.boss&&t.p.y<P.feet.y+1&&t.p.distanceTo(P.feet)<8)P.hit(t,1.5,a.copy(t.p).sub(P.feet).setLength(18),'punch');P.on('hop')}
  return false}
function bassDrop(){const p=P.head.clone();play('drop');P.shake=.8;for(const s of[16,32,50])fx.ring(p,HERO.kla.color,s,.35+s/70);fx.flash(p,HERO.kla.color,50,.4);buzz(0,1,200);buzz(1,1,200);P.vel.y=Math.max(P.vel.y,17);P.ground=false;
  for(const t of[...P.targets()]){const l=t.p.distanceTo(p);if(t.gone||l>50)continue;P.hit(t,t.boss?7:8*(1-l/95),t.p.clone().sub(p).setLength(38),'nova');if(!t.gone)t.tied=4}for(const s of P.shots())if(!s.mine&&s.p.distanceTo(p)<50)s.gone=true;P.on('drop_')}
/* ---------- every moment ---------- */
const reachOut=h=>h.p.distanceTo(d.copy(P.head).setY(P.head.y-.28))/P.scale;      // how far from your chest a fist is
let stepD=0,fallV=0,jumpT=0;
export function tick(dt){look();
  if(!inVR()){rig.rotation.y=0;P.shake=Math.max(0,P.shake-dt*1.6);const s=P.shake*P.shake*.12;camera.position.set(0,P.size,0);camera.rotation.set(P.pitch+rnd(-s,s),P.yaw+rnd(-s,s),0,'YXZ')}pose(dt);look();
  const I=input(dt);hands(dt);was.copy(P.head);P.big=Math.max(0,P.big-dt);const v=P.vel;P.snare=Math.max(0,P.snare-dt);
  if(P.frozen||P.dead){v.set(0,0,0);for(const b of beams)b.hide();for(const l of lines)l.hide();for(const m of[...marks,...dots])m.visible=false;P.beam=false;for(const h of P.hands)letGo(h);sail.visible=false;hum(0,false);paint(dt);return}
  for(const h of P.hands){if(inVR()){const t=!h.held&&!h.line&&!h.arm?canGrab(h):null;h.near=t;if(h.grip&&!h.was.grip&&t){if(!rub())take(h,t);else if(t.p.distanceTo(h.p)<t.r+3||!ray(h.p,h.aim,2,hitv))fetch(h,t)}else if(!h.grip&&h.held)drop(h,h.v.length()>1.3||v.length()>14)}
    if(tet()){if(h.fire&&!h.was.fire&&!h.held)shoot(h);else if(!h.fire&&h.line&&!h.line.pull&&!h.line.miss)cut(h)}}
  let g=true;const flat=b.copy(P.dir).setY(0).normalize().clone(),rt=c.crossVectors(flat,UP).clone();
  if(sol()){if(I.upNow&&!P.fly){P.fly=true;v.y=Math.max(v.y,P.ground?15:6);P.ground=false;play('leap',null,.7);fx.ring(P.feet,0xffe0c0,5,.5)}else if(I.upNow&&P.fly){if(time.value-(P.tapT||-9)<.32){P.fly=false;v.multiplyScalar(.4)}P.tapT=time.value}
    if(!P.fly&&P.ground&&-mv.z>.5&&P.dir.y>.42){P.fly=true;P.ground=false;v.y=9;play('leap',null,.6)}    // look up and push: off you go
    if(!P.fly&&inVR()&&P.hands.some(h=>h.fly)&&!P.ground)P.fly=true;
    if(!P.fly&&inVR()&&P.ground&&P.hands.some(h=>h.fly&&reachOut(h)>.44&&h.aim.y>-.35)){P.fly=true;P.ground=false;v.y=10;play('leap',null,.7)}
    if(P.fly){flyMove(dt,I);g=false}beam(dt);soak();if(I.special)P.full?P.full():nova()}
  else if(rub()){if(stretchy(dt,I,flat))g=false}
  else if(plu()){if(plumb(dt,I,flat))g=false}
  else if(kla()){if(klaxon(dt,I,flat,rt))g=false}
  else{sense(dt);if(I.special)snare();if(cling(dt,I))g=false;else if(I.upNow&&P.ground){v.y=12;jumpT=.32;P.ground=false;v.addScaledVector(flat,-mv.z*4);play('leap',null,.6)}else if(I.up&&jumpT>0){jumpT-=dt;v.y+=30*dt}else jumpT=0;heading();swing(dt);rhythm(dt);P.light=100}
  if(!tet())P.slow=1;
  if(g){v.y-=(sol()?20:plu()?9:P.hands.some(h=>h.line&&!h.line.miss&&!h.line.foe)?21:P.easy&&tet()?14:17)*dt;const run=(I.boost?1.7:1)*(sol()?7:8.5);a.copy(flat).multiplyScalar(-mv.z*run).addScaledVector(rt,mv.x*run);
    if(P.ground){const k=ease(12,dt);v.x+=(a.x-v.x)*k;v.z+=(a.z-v.z)*k}else{const s=Math.hypot(v.x,v.z);v.x+=a.x*dt*1.4;v.z+=a.z*dt*1.4;const n=Math.hypot(v.x,v.z),m=Math.max(s,13);if(n>m){v.x*=m/n;v.z*=m/n}if(!P.hands.some(h=>h.line)){const k=Math.exp(-.22*dt);v.x*=k;v.z*=k}}}
  v.clampLength(0,P.space?.max||96);fallV=-v.y;
  // move in small steps so nothing is ever flown through
  const l=v.length()*dt,n=Math.max(1,Math.ceil(l/(P.space?3:.35))),hgt=Math.max(.6,P.head.y-rig.position.y),wasG=P.ground;let on=false,crash=0;
  for(let i=0;i<n;i++){a.copy(v).multiplyScalar(dt/n);rig.position.add(a);P.head.add(a);for(const[y,r]of[[P.head.y,.34],[rig.position.y+.42,.4],[(P.head.y+rig.position.y)/2,.36]]){d.set(P.head.x,y,P.head.z);const x=d.x,yy=d.y,z=d.z,k=push(d,r);if(!k)continue;const N=k.clone();a.set(d.x-x,d.y-yy,d.z-z);rig.position.add(a);P.head.add(a);const s=v.dot(N);if(s<0){if(N.y<.5)crash=Math.max(crash,-s);v.addScaledVector(N,-s)}if(N.y>.6)on=true}
    const f=floorAt(b.set(P.head.x,rig.position.y+.9,P.head.z),hitv);if(rig.position.y<f+(wasG&&v.y<=0&&!P.fly?.25:.01)){const u=f-rig.position.y;rig.position.y+=u;P.head.y+=u;if(v.y<0)v.y=0;on=true}}
  if(on&&!wasG){const f=fallV;if(P.fly&&v.length()<34&&mv.up<=0){P.fly=false}if(rub()&&f>20&&!I.up){v.y=Math.min(24,f*.55);rig.position.y+=.05;play('twang');play('land',null,.6);P.sq=1;P.on('bounce',f)}else if(f>16){play('boom',null,.35);fx.ring(P.feet,HERO[P.kind].color,9,.5);fx.smoke(P.feet,8,7,1.2,[.55,.52,.48,.5],1.2);P.shake=.4;P.on('slam',f)}else if(f>4)play('land',null,cl(f/14,.2,.8))}
  if(crash>38){P.shake=.4;play('land',null,.8);fx.smoke(P.head,6,4,1,[.6,.57,.52,.5],1)}
  P.ground=on&&!P.fly&&v.y<.5;if(P.ground){stepD+=Math.hypot(v.x,v.z)*dt;if(stepD>2){stepD=0;play('step',null,.5)}}
  // never off the edge of the world
  P.up=v.y;if(P.space)P.space.bound();else{const m=EDGE+554,x=cl(rig.position.x,-m,m)-rig.position.x,z=cl(rig.position.z,-m,m)-rig.position.z;rig.position.x+=x;rig.position.z+=z;if(rig.position.y>MAP.top){rig.position.y=MAP.top;v.y=Math.min(0,v.y)}}if(rig.position.y<=WATER+.02&&!sol()&&P.ground)P.on('sea');
  look();bring();if(rub())drawArms(dt);else sail.visible=false;aimMarks();palmMarks();if(!spinning())punches(dt);carry(dt);P.hurtT=(P.hurtT||0)+dt;if(P.hurtT>4)P.hp=Math.min(P.max,P.hp+(sol()?14:10)*dt);
  shade.position.set(P.head.x,floorAt(a.set(P.head.x,rig.position.y+.5,P.head.z),hitv)+.03,P.head.z);shade.material.opacity=cl(.4-(rig.position.y-shade.position.y)*.03,0,.4);shade.scale.setScalar(1+(rig.position.y-shade.position.y)*.05);
  hum(P.space?0:v.length(),P.beam);paint(dt)}
function paint(dt){const u=vig.material.uniforms;hurtK=Math.max(0,hurtK-dt*1.6);const speed=inVR()&&P.vign?Math.max(cl((P.vel.length()-14)/50,0,.62),P.flip&&P.flipView?.8*Math.min(1,Math.abs(P.flip.w)/5):0):0,p=P.ping>0?.5:0,k=Math.max(speed,hurtK*.8,p);u.k.value+=(k-u.k.value)*ease(9,dt);u.c.value.setRGB(...(hurtK*.8>=Math.max(speed,p)&&hurtK>.02?[.5,.03,.01]:p>speed?[.03,.42,.38]:[.01,.015,.03]));vig.visible=u.k.value>.01}
export function hurt(n,from){if(P.dead||P.frozen)return;P.hp-=n;P.hurtT=0;red(1);P.shake=Math.max(P.shake,.35);play('hurt');buzz(0,.8,80);buzz(1,.8,80);if(P.hp<=0){P.hp=0;for(const h of P.hands){drop(h);cut(h);letGo(h)}P.on('down')}}

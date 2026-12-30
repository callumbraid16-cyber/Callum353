// The flow of the game: loot, the lift, getting caught, the menu and the main loop.
import {T,V,cl,lerp,$,scene,camera,renderer,rig,inVR,touch,lite,quest,screen,lit,glowDot,U,rnd} from './core.js';
import {world,enter,door,vault,roomAt,far,lightAt,tick as worldTick} from './world.js';import {P,VR,keys,joy,spawn,tick as walk,buzz} from './player.js';
import {loadApes,paint} from './apes.js';import {mates,party,players,tick as partyTick,newMic} from './party.js';import {mine,save,net,both,ui} from './state.js';
import * as snd from './audio.js';import * as mon from './monsters.js';import * as pc from './pc.js';import * as shop from './shop.js';import * as modes from './modes.js';import * as fear from './fear.js';
/* ---------- the round. Only the leader changes it; everyone gets the same copy ---------- */
// l: one entry per piece of loot, [spot, who carries it or '', 1 when it is recycled]. Recycled loot powers the lift.
// k: the keycard, [spot, who carries it, 1 when it is used], which opens the vault
let G={n:0,lv:1,l:[],k:[0,'',0],open:false,ride:0,m:0,s:{mon:0}},gauge=null,lift=[],loot=[],card=null,board=null,alarm=null,flick=1,ft=0;
const lead=()=>net.lead(),goal=()=>Math.min(180,60+20*G.lv),banked=()=>G.l.reduce((n,q)=>n+(q[2]?worth(q[0]):0),0);
const LOOT=14,worth=i=>i>=world.inVault?(i%2?25:10):i%4===3?25:10,held=(u,L=G.l)=>L.filter(q=>q[1]===u&&!q[2]),maxL=()=>pc.owns('P')?6:3;
function freshLoot(){const A=world.loot.map((_,i)=>i),V=A.splice(world.inVault);for(let i=A.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[A[i],A[j]]=[A[j],A[i]]}return[...A.slice(0,LOOT),...V].map(i=>[i,'',0])}
function fresh(lv=1){G={n:G.n+1,lv,l:freshLoot(),k:[Math.random()*world.cards.length|0,'',0],open:false,ride:0,m:0,s:{mon:0}};mon.reset();mon.tune.calm=lv>1?14:22}
const tell=()=>{net.send({t:'st',g:G});apply()};
net.on.st=d=>{const g=d.g;if(lead()||!g||!Array.isArray(g.l))return;G={n:g.n|0,lv:cl(g.lv|0,1,99),open:!!g.open,ride:+g.ride||0,l:(Array.isArray(g.l)?g.l:[]).slice(0,40).filter(q=>Array.isArray(q)&&world.loot[q[0]]).map(q=>[q[0]|0,String(q[1]).slice(0,12),q[2]?1:0]),k:Array.isArray(g.k)&&world.cards[g.k[0]]?[g.k[0]|0,String(g.k[1]).slice(0,12),g.k[2]?1:0]:[0,'',0],...modes.clean(g)};apply()};
net.on.want=()=>{if(lead()){tell();modes.late()}};
fear.wire(()=>G);modes.wire({G:()=>G,tell:()=>tell(),fresh:lv=>fresh(lv),home:()=>home(),caught:k=>die(k)});
net.on.lt=(d,u)=>{if(!lead())return;const q=G.l[d.i|0];if(q&&!q[1]&&!q[2]){q[1]=u;tell()}};
net.on.lp=(d,u)=>{if(!lead())return;const L=held(u);if(!L.length)return;let c=0;for(const q of L){q[2]=1;c+=worth(q[0])}if(banked()>=goal())G.open=true;both({t:'pay',u,c});tell()};
net.on.pay=d=>{snd.play('coins',{p:V(...world.spots.recycler),g:.8,ref:4});if(d.u===net.id()){const c=cl(d.c|0,0,600);mine.coins=(mine.coins||0)+c;save();ui.say('+'+c+' coins. You have '+mine.coins+'.',4);pc.redraw()}};
net.on.kt=(d,u)=>{if(lead()&&!G.k[1]&&!G.k[2]){G.k[1]=u;tell()}};
net.on.kv=(d,u)=>{if(lead()&&G.k[1]===u&&!G.k[2]){G.k[1]='';G.k[2]=1;tell()}};
const drop=u=>{for(const q of[...G.l,G.k])if(q[1]===u&&!q[2])q[1]=''};
net.on.got=(d,f)=>{if(net.lead()){drop(d.u);tell()}if(d.u===net.id()){if(G.m!==2)die(cl(d.k|0,0,mon.M.length-1))}else{mon.strike(d.k|0);const a=mates.get(d.u);if(a){snd.play('scream',{p:a.p,g:.7,ref:5});ui.say(a.name+' was caught')}}};
net.on.win=d=>{if(!Array.isArray(d.who))return;if(d.who.includes(net.id())){mine.wins++;save();home();ui.say('You escaped. Floor '+(G.lv)+' is harder. '+(NEW[G.lv]||''),7);snd.play('plug',{g:.8})}else{if(!mon.safe(P.head)||roomAt(P.head)!=='S')home();ui.say('The lift left. New night, floor '+G.lv+'.',5)}};
const NEW={2:'Ribmaw is here.',3:'The Choir is here.'};
let seenN=0,seenF=0,seenOpen=false;
function apply(){const me=net.id(),p=banked();if(G.n!==seenN){seenN=G.n;seenF=0;seenOpen=false}
  if(p>seenF){snd.play('plug',{p:V(...world.spots.panel),g:.9,ref:5});if(!seenF&&p<goal())ui.say('Something else just woke up.',4)}seenF=p;
  if(G.open&&!seenOpen){seenOpen=true;ui.say('The lift is open. RUN!',6);alarm??=snd.play('siren',{p:V(...world.spots.liftdoor),g:.5,ref:7,loop:true})}if(!G.open&&alarm){alarm.stop();alarm=null}
  mon.tune.awake=p>0||G.m===1;mon.mode.off=G.m===1&&!G.s.mon;mon.tune.rage=G.open?1:Math.min(1,p/goal())*.5;mon.tune.level=G.lv;mon.tune.all=G.m===1;door.shut=!G.open;if(!G.m&&G.k[2]&&vault.shut&&vault.x1){ui.say('The vault is open.');snd.play('plug',{p:V(...world.spots.vaultdoor),g:.8,ref:5})}vault.shut=!G.k[2];if(started)modes.changed();$('leave').hidden=!G.m;hud()}
party.joined=first=>{if(first)tell();else net.send({t:'want'})};
party.left=()=>{for(const q of[...G.l,G.k])if(q[1]&&q[1]!=='me')q[1]='';apply()};party.gone=u=>{if(lead()){drop(u);tell()}};
/* ---------- caught ---------- */
let dead=0;function die(k){if(P.held)return;P.held=true;dead=2.1;mon.caughtBy(k);snd.play('beat',{g:.9})}
function home(){P.held=false;dead=0;spawn(world.start,0,(party.list.findIndex(q=>q.u===net.id())%4+1||1)*.7*(Math.random()<.5?-1:1)*(party.on?1:0))}
/* ---------- things the game adds to the map: loot, the power gauge, the lift door, the notice board ---------- */
function things(){
  {const[x,y,z]=world.spots.panel;gauge=screen(1.3,.86,650);gauge.m.position.set(x-.005,y,z);gauge.m.rotation.y=Math.PI/2;scene.add(gauge.m)}
  const[lx,,lz]=world.spots.liftdoor;Object.assign(door,{x0:lx-1.2,x1:lx+1.2,z:lz});const m=lit(new T.MeshStandardMaterial({color:0x7d858c,roughness:.38,metalness:.5}));for(const s of[-1,1]){const d=new T.Mesh(new T.BoxGeometry(1.2,2.6,.07),m);d.position.set(lx+s*.6,1.3,lz);d.s=s;scene.add(d);lift.push(d)}lift.x=lx;lift.m=m;lightAt(V(lx,1,lz-1.2),m.userData.amb.value);
  // the vault: one heavy door that slides aside, and a card reader that is red until it opens
  {const[x,,z]=world.spots.vaultdoor;Object.assign(vault,{x0:x-1.3,x1:x+1.3,z,shut:true});const g=new T.Group(),m=lit(new T.MeshStandardMaterial({color:0x8b959c,roughness:.42,metalness:.5})),y=lit(new T.MeshStandardMaterial({color:0xb07a18,roughness:.55})),k=lit(new T.MeshStandardMaterial({color:0x14161a,roughness:.6})),B=(w,h,d,M,X,Y,Z)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),M);o.position.set(X,Y,Z);g.add(o);return o};B(2.6,2.7,.09,m,0,1.35,0);
    for(const s of[-1,1]){B(2.6,.2,.02,y,0,.16,s*.055);for(let i=0;i<7;i++){const o=B(.13,.27,.022,k,-1.1+i*.37,.16,s*.056);o.rotation.z=-.6;o.scale.y=.68}for(const Y of[.7,1.35,2,2.5])B(2.5,.07,.03,k,0,Y,s*.05);const w=new T.Mesh(new T.TorusGeometry(.27,.028,8,28),y);w.position.set(0,1.35,s*.13);g.add(w);for(let i=0;i<3;i++){const o=B(.52,.035,.03,y,0,1.35,s*.12);o.rotation.z=i*Math.PI/3}}
    g.position.set(x,0,z);scene.add(g);things.vault=g;g.x=x;lightAt(V(x,1,z-1),m.userData.amb.value);y.userData.amb.value=k.userData.amb.value=m.userData.amb.value;
    const r=things.reader=new T.Mesh(new T.BoxGeometry(.2,.3,.07),lit(new T.MeshStandardMaterial({color:0x22262b,roughness:.5})));r.position.set(x+1.62,1.25,z-.2);scene.add(r);const l=things.lamp=new T.Mesh(new T.BoxGeometry(.13,.05,.02),new T.MeshBasicMaterial({color:0xff2a18}));l.position.set(0,.08,-.04);r.add(l)}
  // loot: gold bars and gems. They share two shapes and two materials
  {const bar=new T.CylinderGeometry(.062,.09,.07,4,1);bar.rotateY(Math.PI/4);bar.scale(1.9,1,.85);const gold=lit(new T.MeshStandardMaterial({color:0xffc04a,emissive:0x8a4c00,emissiveIntensity:.55,roughness:.28,metalness:.4}),{glow:.12}),gem=new T.OctahedronGeometry(.085),blue=lit(new T.MeshStandardMaterial({color:0x9fe8ff,emissive:0x1c8fd0,emissiveIntensity:.8,roughness:.08,flatShading:true}),{glow:.15});
    for(let i=0;i<LOOT+world.loot.length-world.inVault;i++){const o=new T.Group(),a=new T.Mesh(bar,gold),b=new T.Mesh(gem,blue);a.name='bar';b.name='gem';const h=glowDot(0xffd27a,.42,.3);o.add(a,b,h);o.halo=h;scene.add(o);loot.push(o)}
    card=new T.Group();const c=new T.Mesh(new T.BoxGeometry(.15,.006,.095),new T.MeshStandardMaterial({color:0xe8463a,emissive:0xb01c12,emissiveIntensity:.9,roughness:.4})),s=new T.Mesh(new T.BoxGeometry(.15,.007,.02),new T.MeshBasicMaterial({color:0x0c0c0c}));s.position.z=-.025;card.add(c,s,card.halo=glowDot(0xff5040,.7,.4));scene.add(card)}
  const[bx,by,bz]=world.spots.board;board=screen(2.1,1.26,840);board.m.position.set(bx,by,bz+.022);board.m.material=new T.MeshBasicMaterial({map:board.t,color:0x8f938f});scene.add(board.m)}
function notice(){board.draw((g,W,H)=>{g.fillStyle='#e9e5d8';g.fillRect(0,0,W,H);g.fillStyle='#8e1b16';g.fillRect(0,0,W,76);g.fillStyle='#fff';g.font='54px "Saira Stencil One","Share Tech Mono",sans-serif';g.textBaseline='middle';g.fillText('HOW TO GET OUT',28,41);g.fillStyle='#1c1b18';g.font='600 30px "Share Tech Mono",monospace';
  ['1. Find gold and gems.','2. Feed them to the recycler in here.','3. At '+goal()+' the lift opens. Get in!','Coins buy things in the SHOP behind you.','The red keycard opens the vault.','RAWBACK hears you run and talk.','HUSH moves when you look away.','GUTCRAWLER is blind. Stand still!',...(G.lv>1?['RIBMAW waits in a room. Keep back.']:[]),...(G.lv>2?['THE CHOIR always knows where you are.']:[])].forEach((s,i)=>g.fillText(s,28,102+i*34,W-56));g.fillStyle='#8e1b16';g.fillText('FLOOR '+G.lv+'   POWER '+banked()+'/'+goal()+'   ESCAPES '+mine.wins,28,H-40,W-56)})}
function meter(){gauge.draw((g,W,H)=>{const n=banked(),t=goal(),k=cl(n/t,0,1),c=G.open?'#58ff9a':'#ffb347';g.fillStyle='#0b0a07';g.fillRect(0,0,W,H);g.fillStyle=c;g.textBaseline='middle';g.textAlign='left';g.font='46px "Share Tech Mono",monospace';g.fillText('LIFT POWER',40,56);g.textAlign='right';g.fillText('FLOOR '+G.lv,W-40,56);for(let i=0;i<16;i++){g.globalAlpha=i<Math.floor(k*16+.001)?1:.14;g.fillRect(40+i*36,104,28,120)}g.globalAlpha=1;g.textAlign='center';g.font='108px "Share Tech Mono",monospace';g.fillText(G.open?'GO!':n+' / '+t,W/2,304);g.font='32px "Share Tech Mono",monospace';g.fillText(G.open?'THE LIFT IS OPEN':'FEED THE RECYCLER IN THE LAB',W/2,H-38,W-60)})}
let hudK='';function hud(){const H=modes.hud();if(H){const k=H.join('|');if(k===hudK)return;hudK=k;$('lbl').textContent=H[0];$('fz').textContent=H[1];$('cy').textContent=H[2];wristDraw(H[1]);return}const l=held(net.id()).length,kc=G.k[1]===net.id(),k=[G.lv,banked(),G.open,mine.wins,l,kc].join();if(k===hudK)return;hudK=k;notice();meter();$('lbl').textContent='Lift power';$('fz').textContent=banked()+' / '+goal();$('cy').textContent=[l?l+' loot':'',kc?'keycard':''].filter(Boolean).join(', ');wristDraw()}
/* ---------- messages: on the screen, and on a small panel that floats in front of you in VR ---------- */
const note=screen(.9,.16,900);note.m.material.transparent=true;note.m.material.depthTest=false;note.m.renderOrder=9;note.m.position.set(0,-.22,-1);note.m.visible=false;camera.add(note.m);let sayT=0;
ui.say=(s,t=3.4)=>{sayT=t;$('msg').textContent=s;$('msg').className='on';note.draw((g,W,H)=>{g.clearRect(0,0,W,H);g.font='600 50px "Share Tech Mono",monospace';g.textAlign='center';g.textBaseline='middle';g.lineWidth=12;g.lineJoin='round';g.strokeStyle='#000c';g.strokeText(s,W/2,H/2,W-30);g.fillStyle='#fff';g.fillText(s,W/2,H/2,W-30)})};
// your left wrist shows how much power the lift has
const wrist=screen(.09,.045,256);wrist.m.visible=false;scene.add(wrist.m);function wristDraw(s=banked()+'/'+goal()){wrist.draw((g,W,H)=>{g.fillStyle='#120d06';g.fillRect(0,0,W,H);g.fillStyle='#ffb347';g.font='700 62px "Share Tech Mono",monospace';g.textAlign='center';g.textBaseline='middle';g.fillText(s,W/2,H/2+4,W-16)})}
/* a black ball round your head: fades when you are caught and stops you looking through walls */
const veil=new T.Mesh(new T.SphereGeometry(.3,12,8),new T.MeshBasicMaterial({color:0,side:T.BackSide,transparent:true,opacity:1,depthTest:false,fog:false}));veil.renderOrder=20;camera.add(veil);let dark=1,wantDark=0;
const torch=new T.SpotLight(0xfff0d6,0,22,.5,.65,1.3);scene.add(torch,torch.target);P.torch=false;
const flip=()=>{P.torch=!P.torch;snd.play('key',{g:.5})};
/* ---------- picking up loot, the lift ---------- */
let sent=0,told=false;const _v=V();
function rules(dt){const me=net.id();sent-=dt;if(G.m){for(const o of loot)o.visible=false;card.visible=false;const v=things.vault;v.position.x+=(v.x+(G.k[2]?-2.45:0)-v.position.x)*Math.min(1,dt*1.8);for(const d of lift)d.position.x+=(lift.x+d.s*.6-d.position.x)*Math.min(1,dt*2.4);return}
  // loot, the recycler, the keycard and the vault
  const near=(p,far=1.2,hand=.24)=>P.head.distanceTo(p)<far||P.hands.some(h=>h.p.distanceTo(p)<hand),T0=performance.now(),mineL=held(me);
  G.l.forEach((q,i)=>{const o=loot[i];if(!o)return;const big=worth(q[0])>20;o.children[0].visible=!big;o.children[1].visible=big;o.visible=!q[2]&&(!q[1]||q[1]===me);if(!o.visible)return;if(q[1]){const n=mineL.indexOf(q);const h=P.hands[n%2];o.position.set((h===P.hands[0]?-1:1)*.05,.05+Math.floor(n/2)*.07,.02).applyQuaternion(h.q).add(h.p);o.quaternion.copy(h.q);o.scale.setScalar(.6);o.halo.visible=false;return}
    const s=world.loot[q[0]];o.halo.visible=true;o.scale.setScalar(1);o.position.set(s[0],s[1]+Math.sin(T0*.002+i)*.025,s[2]);o.rotation.set(0,T0*.0009+i,0);o.halo.material.opacity=.2+.1*Math.sin(T0*.005+i);
    if(sent<0&&!P.held&&playing&&mineL.length<maxL()&&near(o.position,pc.owns('M')?3:1.3,pc.owns('M')?.9:.24)&&(q[0]<world.inVault||!vault.shut)){sent=.25;snd.play('pick',{g:.45,r:1.3});buzz(.5,40);both({t:'lt',i});if(mineL.length+1>=maxL())ui.say('Your pockets are full. Find the recycler in the lab.');else if(!told){told=true;ui.say('Loot. Feed it to the recycler in the lab to power the lift.')}}});
  if(sent<0&&mineL.length&&near(_v.set(...world.spots.recycler),1.5,.5)){sent=.6;buzz(1,120);both({t:'lp'})}
  {const k=G.k;card.visible=!k[2]&&(!k[1]||k[1]===me);if(k[1]===me){const h=P.hands[1];card.position.set(0,.05,-.07).applyQuaternion(h.q).add(h.p);card.quaternion.copy(h.q);card.halo.material.opacity=.1;if(sent<0&&near(_v.set(...world.spots.vaultdoor).setY(1.2),2.1,.6)){sent=.6;buzz(1,120);both({t:'kv'})}}
    else if(card.visible){const s=world.cards[k[0]];card.position.set(s[0],s[1]+.05,s[2]);card.rotation.set(.3,T0*.001,0);card.halo.material.opacity=.3+.12*Math.sin(T0*.004);if(sent<0&&!P.held&&playing&&!k[1]&&near(card.position,1.3)){sent=.3;snd.play('pick',{g:.6,r:.8});buzz(.7,60);both({t:'kt'});ui.say('A keycard. It opens the vault by the east corridor.',5)}}
    const v=things.vault;v.position.x+=(v.x+(k[2]?-2.45:0)-v.position.x)*Math.min(1,dt*1.8);things.lamp.material.color.set(k[2]?0x35ff7a:0xff2a18)}
  const o=G.open?1.13:0;for(const d of lift)d.position.x+=(lift.x+d.s*(.6+o)-d.position.x)*Math.min(1,dt*2.4);
  if(lead()&&G.open){const L=players(),I=L.filter(q=>roomAt(q.p)==='X'&&!q.held);if(I.length){const k=Math.ceil(5-G.ride);G.ride+=dt;if(Math.ceil(5-G.ride)!==k)both({t:'rd',s:Math.max(0,k-1)});if(G.ride>=5||I.length===L.length&&G.ride>2.5){const who=I.map(q=>q.u);fresh(G.lv+1);tell();both({t:'win',who})}}else G.ride=0}}
net.on.rd=d=>roomAt(P.head)==='X'&&ui.say(d.s?'Lift leaves in '+(d.s|0):'Going up');
/* ---------- controls ---------- */
let playing=false,locked=false;const el=renderer.domElement,typing=()=>pc.pc.on;
const aim=()=>{camera.getWorldDirection(_v);return _v};
function use(o=P.head,d=aim()){const h=pc.click(o,d);if(h==='screen'&&!touch){pc.pc.on=true;pc.redraw();for(const k in keys)keys[k]=false}return h||shop.click(o,d)||!P.held&&modes.use(o,d)}
addEventListener('keydown',e=>{if(!playing)return;if(typing()){e.preventDefault();pc.key(e);pc.redraw();return}if(e.code==='Space'||e.code==='Tab'||e.code.startsWith('Arrow'))e.preventDefault();if(!e.repeat){if(e.code==='KeyF')flip();if(e.code==='KeyE')use();if(e.code==='KeyQ')modes.next(e.shiftKey?-1:1);if(e.code==='KeyM'&&snd.A.mic){snd.mute();ui.say(snd.A.muted?'Mic off':'Mic on')}}keys[e.code]=true});
addEventListener('keyup',e=>keys[e.code]=false);addEventListener('blur',()=>{for(const k in keys)keys[k]=false});
el.addEventListener('mousedown',()=>{if(!playing||touch||inVR())return;if(!locked){el.requestPointerLock?.()?.catch?.(()=>{});return}if(typing()){if(!use()){pc.pc.on=false;pc.redraw()}return}use()});
let wheel=0;addEventListener('wheel',e=>{if(playing&&locked&&performance.now()-wheel>70){wheel=performance.now();modes.next(Math.sign(e.deltaY)||1)}});
document.addEventListener('pointerlockchange',()=>{locked=document.pointerLockElement===el;if(!locked){if(typing()){pc.pc.on=false;pc.redraw()}if(playing&&!inVR()&&!touch)menu(true)}});
addEventListener('mousemove',e=>{if(!locked||!playing||P.held)return;P.yaw-=cl(e.movementX,-150,150)*.0022;P.pitch=cl(P.pitch-cl(e.movementY,-150,150)*.0022,-1.5,1.5)});
/* thumbs: left half moves, right half looks, a quick tap presses keys */
const T_=new Map();el.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'||!playing)return;const left=e.clientX<innerWidth*.42;T_.set(e.pointerId,{left,x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t:performance.now()});if(left){const s=$('stick');s.style.left=e.clientX+'px';s.style.top=e.clientY+'px';s.className='on'}});
addEventListener('pointermove',e=>{const q=T_.get(e.pointerId);if(!q)return;if(q.left){const x=(e.clientX-q.x0)/52,y=(e.clientY-q.y0)/52,l=Math.max(1,Math.hypot(x,y));joy.x=x/l;joy.y=y/l;$('nub').style.transform=`translate(${joy.x*36}px,${joy.y*36}px)`}else if(!P.held){P.yaw-=(e.clientX-q.x)*.0055;P.pitch=cl(P.pitch-(e.clientY-q.y)*.0055,-1.5,1.5)}q.x=e.clientX;q.y=e.clientY});
const up=e=>{const q=T_.get(e.pointerId);if(!q)return;T_.delete(e.pointerId);if(q.left){joy.x=joy.y=0;$('stick').className='';$('nub').style.transform=''}if(e.type==='pointerup'&&Math.hypot(e.clientX-q.x0,e.clientY-q.y0)<12&&performance.now()-q.t<400){const r=new T.Raycaster();r.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera);use(r.ray.origin,r.ray.direction)}};addEventListener('pointerup',up);addEventListener('pointercancel',up);
$('bJ').addEventListener('pointerdown',()=>P.jump=true);for(const n of['pointerup','pointercancel','pointerleave'])$('bJ').addEventListener(n,()=>P.jump=false);$('bL').onclick=flip;$('bM').onclick=()=>menu(true);$('bT').onclick=()=>modes.next();$('leave').onclick=()=>{both({t:'end'});$('leave').hidden=true};
let trig=[0,0];function vrButtons(){for(const s of[0,1]){const h=VR.of(s),b=h?.src.gamepad?.buttons;if(!b)continue;/* no controllers: a pinch of the left hand is the flashlight */const p=((h.src.hand?b[0]?.pressed&&h.f[1]<.6:b[4]?.pressed)?1:0)|(b[5]?.pressed?2:0);if(!s&&p&1&&!(trig[s]&1))flip();if(p&2&&!(trig[s]&2)){if(s){mine.smooth=!mine.smooth;save();ui.say(mine.smooth?'Smooth turning':'Snap turning')}else if(snd.A.mic){snd.mute();ui.say(snd.A.muted?'Mic off':'Mic on')}}trig[s]=p}}
/* ---------- the menu ---------- */
function menu(on){playing=!on;document.body.classList.toggle('play',!on);if(on){for(const k in keys)keys[k]=false;joy.x=joy.y=0;P.jump=false}}
const micOn=async()=>{if($('oM').checked){const ok=await snd.mic();if(ok)newMic();else{$('oM').checked=false;ui.say('Mic blocked. Friends cannot hear you.',5)}}};
$('go').onclick=async()=>{snd.start();menu(false);if(!touch)el.requestPointerLock?.()?.catch?.(()=>{});await micOn()};
$('vr').onclick=async()=>{snd.start();await micOn();try{const s=await navigator.xr.requestSession('immersive-vr',{optionalFeatures:['local-floor','bounded-floor','hand-tracking']});await renderer.xr.setSession(s);menu(false);s.addEventListener('end',()=>{menu(true);spawn([P.head.x,far(P.head)?P.head.y-.5:0,P.head.z],0)});setTimeout(home,350)}catch(e){$('novr').textContent='VR did not start: '+e.message}};
$('oF').checked=!!mine.calm;$('oF').onchange=()=>{mine.calm=$('oF').checked;save()};$('oM').checked=!!mine.mic;$('oM').onchange=()=>{mine.mic=$('oM').checked;save();if(snd.A.mic)snd.mute(!mine.mic)};$('oS').checked=mine.smooth;$('oS').onchange=()=>{mine.smooth=$('oS').checked;save()};
navigator.xr?.isSessionSupported('immersive-vr').then(ok=>{$('vr').hidden=!ok;$('novr').hidden=ok;if(ok&&quest)$('go').classList.add('second')}).catch(()=>{});
/* ---------- go ---------- */
let sputter=1,fov=78,prev=0,beat=0,slow=0,low=false;const fps=[];
export function step(dt){walk(dt);P.talk=playing&&snd.talk(dt)>.045;if(inVR())vrButtons();mon.tune.calm-=playing?dt:0;partyTick(dt);if(started)mon.tick(playing||party.on?dt:0);if(started&&playing)fear.tick(dt);if(started&&playing){modes.tick(dt);shop.tick(dt,P.dir);rules(dt);if(G.m)hud()}pc.tick(dt);snd.tick();
  // lamps flicker when something is close, and pulse red when the lift is open
  const near=mon.tick.near??99,h=mon.tick.hunt;if((ft-=dt)<0){ft=rnd(.08,.26);flick=!world.out&&near<13?mine.calm?.7:Math.random()<(h?.4:.25)?rnd(.2,.7):1:1;sputter=near<8&&!mine.calm&&Math.random()<.22?.12:1}const t=U.tint.value,want=flick*(world.out?1:fear.power(dt)*(mine.calm?1:fear.flick())),k=G.open?flick*(want<.1?.3:1):lerp(t.g,want,mine.calm?Math.min(1,dt*3):.5);if(G.open){const s=.5+.5*Math.sin(performance.now()*.0042);t.setRGB(lerp(.7,1.5,s),k*lerp(.55,.3,s),k*lerp(.55,.28,s))}else t.setRGB(k,k,k);
  if(near<11&&playing&&(beat-=dt)<0){beat=lerp(.5,1.1,near/11);snd.play('beat',{g:.5*(1-near/13)})}
  if(P.held&&(dead-=dt)<0){home();snd.play('ring',{g:.12});ui.say(G.m===2?'Caught! You are out until the hunt ends.':G.m?'Caught.':'Caught. Everything you carried went back.',4)}
  wantDark=P.held&&(dead<.24||dead>1.88)?1:0;if(P.held&&dead>1.88)dark=1;dark+=(wantDark-dark)*Math.min(1,dt*(wantDark?16:2.6));veil.material.opacity=dark;veil.visible=dark>.01;
  torch.intensity=P.torch&&!P.held?(pc.owns('L')?70:30)*(fear.fear.near?.06:sputter):0;if(!inVR()){const f=mon.scaring()&&dead<1.86?60:mon.tick.hunt&&!P.big?84:78;if(Math.abs(f-fov)>.05){fov=lerp(fov,f,Math.min(1,dt*(f<70?14:3)));camera.fov=fov;camera.updateProjectionMatrix()}}torch.position.copy(P.head);torch.position.y+=.06;torch.target.position.copy(P.dir).multiplyScalar(5).add(P.head);
  if((sayT-=dt)<0){$('msg').className='';note.m.visible=false}else note.m.visible=inVR();
  wrist.m.visible=inVR()&&!P.held;if(wrist.m.visible){const h=P.hands[0];wrist.m.position.set(0,.045,.05).applyQuaternion(h.q).add(h.p);wrist.m.quaternion.copy(h.q).multiply(tilt)}
  worldTick();$('aim').className=!touch&&playing&&!inVR()?pc.lookingAt(P.head,aim())||shop.inside()&&shop.aimed(P.head,aim())?'hit':'on':'';
  if((lt-=dt)<0){lt=.1;for(const h of P.hands.length?ownMats():[])lightAt(P.head,h.userData.amb.value)}}
let lt=0;const tilt=new T.Quaternion().setFromEuler(new T.Euler(-Math.PI/2,0,0));const ownMats=()=>{const L=new Set();scene.traverse(o=>{if(o.isSkinnedMesh&&o.parent===scene&&o.material.userData.amb){L.add(o.material);for(const c of o.children)if(c.isMesh&&c.material.userData.amb)L.add(c.material)}});return L};
let started=false;
(async()=>{try{await Promise.all([document.fonts?.load('40px "Share Tech Mono"').catch(()=>{}),document.fonts?.load('40px "Saira Stencil One"').catch(()=>{}),enter().then(()=>mon.build()),loadApes()]);
  things();pc.build();await shop.build();modes.build();fresh(1);home();started=true;apply();net.on.ready?.();
  renderer.compile(scene,camera);$('load').hidden=true;$('ready').hidden=false;document.body.classList.add('ok')}catch(e){console.error(e);$('load').textContent='The lab did not load. Check your connection and refresh the page.'}
  renderer.setAnimationLoop(now=>{const dt=cl((now-prev)/1000,.001,.05);if(!window.HOLD)step(dt);
    // if the picture stutters, draw fewer pixels
    if(prev&&playing&&!low&&!inVR()){fps.push(now-prev);if(fps.length>120){fps.sort((a,b)=>a-b);if(fps[60]>24&&++slow>1){low=true;renderer.setPixelRatio(Math.min(devicePixelRatio,1)*.8)}fps.length=0}}prev=now;renderer.render(scene,camera)});
  window.GAME={fear,shop,modes,get G(){return G},set G(v){G=v},P,mon,world,party,pc,net,both,spawn,step,menu,mates,players,mine,keys,fresh,tell,die,vault,worth,goal,banked,camera,rig,renderer,scene,VR,U,get dead(){return dead}}})();

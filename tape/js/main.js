// The night itself: garage, van, map, upload, home. Also the controls, the menu and what is written on your screen.
import {T,V,$,cl,rnd,pick,scene,camera,rig,renderer,inVR,touch,quest,lite,L_SELF,L_NIGHT,U,load,screen,resize,lerp,glowDot} from './core.js';
import * as W from './world.js';import * as Pl from './player.js';import {P,keys,joy,VR} from './player.js';import * as I from './items.js';import {items,ST} from './items.js';import * as Fi from './film.js';import * as Mo from './monsters.js';import * as Hub from './hub.js';import * as Pa from './party.js';import {party} from './party.js';
import {Ape,loadApes,paint} from './apes.js';import {G,net,mine,ui,save,restore,lead,both,fresh} from './state.js';import * as Chat from './chat.js';import * as Gore from './gore.js';import {loadGore,TEX} from './bodies.js';import * as S from './audio.js';import {play,A} from './audio.js';
import * as Feel from './feel.js';
const beds=()=>S.beds(G.stage==='hub'?[['hum',.05],['wind',.05,.6]]:world.map.outside?[['wind',.32],['hum',.02,.5]]:[['hum',.09],['wind',.13,.55]]);
const {world,torch}=W,_a=V(),num=n=>Math.round(n).toLocaleString('en-GB');
export const game={G,P,items,I,Fi,Mo,Hub,W,Pa,net,Pl,A,S,Gore,Chat};if(/localhost/.test(location.hostname))window.tape=game;       // for tests
/* ---------- words on the screen ---------- */
const sub=screen(1.1,.3,768);sub.m.position.set(0,-.34,-1.15);sub.m.material.transparent=true;sub.m.material.depthTest=false;sub.m.renderOrder=90;camera.add(sub.m);sub.m.visible=false;
const wrist=screen(.13,.085,256);wrist.m.visible=false;scene.add(wrist.m);let sayT=0,pops=[],lastSay='';
ui.say=(t,s=3)=>{if(!t)return;sayT=s;lastSay=t;$('say').textContent=t;$('say').className='on';paintSub()};
ui.pop=(v,l)=>{pops.push([v,l,1.8]);if(pops.length>3)pops.shift();const d=document.createElement('div'),b=document.createElement('b');b.textContent=v;d.append(b,' '+l);$('pops').append(d);setTimeout(()=>d.remove(),2200);play('beep',{g:.15});paintSub()};
ui.look=()=>{self_.look(mine.fur,mine.hat);paint();Pa.me()};
function paintSub(){if(!inVR())return;sub.draw((g,w,h)=>{g.clearRect(0,0,w,h);g.textAlign='center';g.textBaseline='middle';const p=pops.at(-1);if(p){g.font='700 46px "Barlow Condensed",sans-serif';g.fillStyle='#ffcf4a';g.fillText(p[0]+'  '+p[1],w/2,34)}if(sayT>0){g.font='500 38px "Barlow Condensed",sans-serif';const L=[];let l='';for(const q of lastSay.split(' ')){if(g.measureText(l+q).width>w-90){L.push(l);l=''}l+=q+' '}L.push(l);g.fillStyle='rgba(0,0,0,.6)';g.fillRect(10,72,w-20,L.length*44+18);g.fillStyle='#fff';L.forEach((t,i)=>g.fillText(t,w/2,104+i*44))}})}
const self_=new Ape({self:true});
const clock=()=>{const m=Math.floor(cl(G.t/G.limit,0,1)*180)+33;return`${(Math.floor(m/60)+11)%12+1}:${String(m%60).padStart(2,'0')} AM`},left=()=>{const s=Math.max(0,Math.ceil(G.limit-G.t));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};

/* ---------- going somewhere ---------- */
const fade=$('fade');let moving=false;const wait=ms=>new Promise(r=>setTimeout(r,ms));
const dark=V();let black=null;{black=new T.Mesh(new T.SphereGeometry(.3,12,8),new T.MeshBasicMaterial({color:0,side:T.BackSide,transparent:true,opacity:0,depthTest:false,fog:false}));black.renderOrder=99;black.visible=false;camera.add(black)}
async function curtain(on,ms=450){fade.style.transitionDuration=ms+'ms';fade.style.opacity=on?1:0;black.visible=true;const t0=performance.now(),a=black.material.opacity,b=on?1:0;while(performance.now()-t0<ms){black.material.opacity=lerp(a,b,(performance.now()-t0)/ms);await wait(16)}black.material.opacity=b;black.visible=on}
const order=()=>party.on?Math.max(0,party.list.findIndex(q=>q.u===net.id())):0,side=()=>[0,.6,-.6,1.2,-1.2,1.8,-1.8,2.3][order()]||0;
async function stage(name,seed,keep){Mo.end();Hub.clear();P.ghost=false;P.grab=null;P.two=false;G.struck=false;
  const vanWas=world.spots.van&&V(...world.spots.van.p),K=[];if(keep&&vanWas)for(const it of items.values()){if(it.st===ST.LOOSE||it.st===ST.STUCK||it.st===ST.MOUNT){if(Mo.safe(it.p))K.push(it);else I.drop_(it)}}else I.clear();
  await W.enter(name);G.stage=name;G.seed=seed;G.t=0;G.leaving=0;G.busy=false;up=null;warned=false;wiped=0;
  for(const u of[...fallen.keys()])forget(u);shock=null;P.hook=null;P.boost=0;
  K.sort((a,b)=>a.id<b.id?-1:1).forEach((it,i)=>{const s=world.spots['rack'+i%8];it.st=ST.LOOSE;it.on='';it.rest=1;it.p.set(s.p[0],s.p[1]+(it.type==='cam'?.09:.05),s.p[2]);it.q.setFromAxisAngle(V(0,1,0),s.a+Math.PI);if(it.type==='tripod'){it.q.setFromEuler(new T.Euler(Math.PI/2,0,0));it.p.y+=.05}});
  Pl.spawn(world.spots.spawn,side());if(name==='facility'&&!inVR())P.yaw+=Math.PI/4;Hub.vanSpots({lever,dock});P.picks=G.crew.picks;
  if(name==='hub'){Hub.garage();beds()}else{Mo.begin(seed);beds()}
  W.torch.intensity=0;for(const o of scene.children)if(o.isMesh)o.updateMatrixWorld()}
/* get the monsters ready for the graphics chip while the screen is still black, so nothing stutters when one shows up */
async function warm(){await Promise.race([Mo.loaded(),wait(4000)]);for(const t of Object.values(TEX))if(t.value.image)renderer.initTexture(t.value);await Promise.race([renderer.compileAsync(scene,camera).catch(()=>{}),wait(5000)])}
/* everything the crew owns goes up on the wall */
const dress=()=>{const s=G.crew.stock;if(!(s.cam>0)){s.cam=1;ui.say('No cameras left. The market lent you an old one.',5)}for(const k in I.FREE)s[k]=Math.max(s[k]||0,I.FREE[k]);for(let i=0;i<4;i++)for(const k of Object.keys(I.TYPES))if((s[k]||0)>i)Hub.shelve(k)};
async function lever(){if(moving)return;play('door',{p:V(...world.spots.lever.p),g:.8});
  if(!lead()){net.send({t:'lev'});return}
  if(G.stage==='hub'){if(![...items.values()].some(i=>i.type==='cam'&&(i.st===ST.LEFT||i.st===ST.RIGHT||i.st===ST.STOWED||Mo.safe(i.p)))){ui.say('You forgot the camera! Take one off the gear wall.',4);return}
    // what is left on the wall stays at home; the rest is out of the stock until it comes back
    const s=G.crew.stock;for(const it of items.values())if(it.st!==ST.LOOSE&&it.st!==ST.STUCK&&it.st!==ST.MOUNT||Mo.safe(it.p))s[it.type]=Math.max(0,(s[it.type]||0)-1);save();both({t:'go',m:Hub.choice,s:Math.floor(Math.random()*1e9),c:G.crew});return}
  if(G.leaving){both({t:'bye',s:0});return}
  const out=[{p:P.head,ghost:P.ghost},...net.mates()].filter(q=>!q.ghost&&!Mo.safe(q.p));if(out.length)both({t:'bye',s:15});else home(false)}
net.on.lev=()=>{if(lead())lever()};
net.on.bye=d=>{G.leaving=cl(+d.s||0,0,60);if(G.leaving){play('engine',{g:.5});ui.say('The van leaves in 15 seconds. Get in!',4)}else ui.say('Staying a little longer.',2)};
net.on.go=async d=>{if(!Hub.MAPN[d.m]||moving)return;moving=true;if(d.c)G.crew=d.c;G.uploaded=0;G.reels=[];play('engine',{g:.8});await curtain(true,700);await stage(d.m,d.s|0,true);await warm();await curtain(false,900);moving=false;ui.say(first()?'Take your gear off the rack in the van. Find something strange, and film it.':pick(['Film something. Bring it back.','The van leaves at 3:33. With or without you.','Keep your voice down out there.']),6)};
const first=()=>!mine.seen;
/* going home. The leader adds everything up */
function home(wipe){if(moving)return;both({t:'home',w:wipe})}
net.on.home=async d=>{if(moving||G.stage==='hub')return;moving=true;const w=!!d.w;play(w?'sting':'engine',{g:.7});
  // cameras that made it to the van still count, even if you did not
  for(const it of[...items.values()])if(it.type==='cam'&&Mo.safe(it.p))develop(it);
  if(!w&&!Mo.safe(P.head)&&!P.ghost)ui.say('The van left without you.',4);
  await curtain(true,w?1400:900);await wait(lead()?700:300);mine.seen=true;
  if(lead()){const s=G.crew.stock;for(const it of items.values())if(Mo.safe(it.p)&&!(['flare','glow','bangers'].includes(it.type)&&it.d.lit))s[it.type]=(s[it.type]||0)+1;const r=count();net.send({t:'res',r,c:G.crew});await arrive(r)}else setTimeout(()=>{if(moving&&G.stage!=='hub')arrive(null)},6000)};
net.on.res=d=>{if(d.c)G.crew=d.c;if(moving)arrive(Array.isArray(d.r)?d.r.slice(0,3).map(String):null)};
async function arrive(r){Fi.forgetAll();await stage('hub',0,false);if(lead()){dress();save()}else net.send({t:'want'});Hub.premiere(G.reels);if(r)Hub.verdict(r);Hub.redraw();await curtain(false,900);moving=false;if(r&&!G.reels.length)ui.say(r[0]+' '+r[1],5);else if(G.reels.length)ui.say('Movie night. Watch the TV.',4)}
function count(){const c=G.crew,v=G.uploaded,pay=Math.round(v/14);c.banked+=v;c.cash+=pay;c.best=Math.max(c.best,v);let r=[num(v)+' views',v?`You made $${num(pay)} tonight.`:'Nothing made it back to the van.',''];if(c.banked>=c.quota){const b=60+c.week*40;c.cash+=b;r[2]=`Target hit! $${b} bonus. Week ${c.week+1} starts now.`;c.week++;c.day=1;c.banked=0;c.quota=Math.round(c.quota*1.65/100)*100}else if(++c.day>3){r=['Cancelled',`You needed ${num(c.quota)} views and got ${num(c.banked)}.`,'The crew starts again from nothing.'];const b=c.best;Object.assign(c,fresh(),{best:b})}else r[2]=`${num(c.quota-c.banked)} more views in ${4-c.day} night${c.day===3?'':'s'}.`;return r}
/* ---------- uploading at the van ---------- */
/* what you filmed stays on your own machine, whoever carries the camera home. So everyone who filmed on it sends their part */
let up=null;const mark=it=>Fi.has(it)||it.d.tape>0,develop=it=>{const r=Fi.has(it)&&Fi.develop(it,party.list.length>5?2:party.list.length>3?3:4);if(r){r.by=(party.on&&party.list.find(q=>q.u===net.id())?.n)||mine.name||'You';both({t:'reel',r})}};
function send(it){it.d.rec=false;both({t:'dev',id:it.id});it.d.bat=1;it.d.tape=0;I.tell(it)}net.on.dev=d=>{const it=items.get(d.id);if(it)develop(it)};
net.on.reel=d=>{const r=d.r;if(!r||!Number.isFinite(r.all)||!Array.isArray(r.clips))return;const all=cl(Math.round(r.all),0,1e6);G.uploaded+=all;G.reels.push({by:String(r.by||'').slice(0,16),all,clips:r.clips.slice(0,4).map(c=>({v:+c.v||0,tags:(Array.isArray(c.tags)?c.tags:[]).slice(0,3).map(t=>[String(t[0]).slice(0,30),+t[1]||0]),f:typeof c.f==='string'&&c.f.length<1e6&&/^data:image\/jpeg;base64,[A-Za-z0-9+/=]*$/.test(c.f)?c.f:'',n:cl(c.n|0,1,48),fps:cl(+c.fps||12,2,30)}))});ui.say(`${num(all)} views uploaded.`,3);play('buy',{g:.5})};
function dock(){if(up)return;const it=I.held('cam')||I.carried().find(i=>i.type==='cam'&&mark(i));if(!it){ui.say('You need a camera with footage on it.',2.5);play('no',{g:.4});return}I.record(it,false);if(!mark(it)){ui.say('There is nothing worth uploading on this tape.',3);play('no',{g:.4});return}up={it,t:0};play('beep',{g:.4})}

/* ---------- caught ---------- */
let shake=0,warned=false,wiped=0;
net.on.grab=d=>{const m=Mo.foes[d.i];if(d.u===net.id()&&m&&!P.ghost){P.grab={i:d.i|0,t:0};shake=0;P.finder=0;aimHeld=false;play('sting',{g:1.1});play('crunch',{g:1});Gore.spray(P.head.clone().setY(P.head.y-.2),P.dir.clone().multiplyScalar(-.4),40,3);ui.say(I.held('flare')||I.held('flash')?'It has you! Use your light!':G.struck?'It has you! Shout for a flare!':inVR()?'It has you! Shake your hands to break free!':touch?'It has you! Tap Jump fast to break free!':'It has you! Mash Space to break free!',4);VR.buzz(0,1,400);VR.buzz(1,1,400)}};
net.on.free=d=>{if(d.u===net.id()&&P.grab){P.grab=null;P.vel.set(rnd(-2,2),3,rnd(-2,2));ui.say('You are free. Run!',2.5)}};
net.on.take=d=>{const v=d.u===net.id()?(P.ghost?null:{p:P.head,fur:mine.fur}):Pa.mates.get(d.u);if(v)Gore.burst(v.p.clone(),v.fur|0);if(d.u===net.id()&&!P.ghost){Gore.lens(1);fall();I.dropAll();P.grab=null;P.ghost=true;P.two=false;play('sting',{g:.6});ui.say(net.mates().some(m=>!m.ghost)?'You are gone. Drift after your crew and see how it ends.':'Everyone is gone.',5)}};
net.on.brk=d=>{const m=Mo.foes[d.i];if(lead()&&m?.who){m.burn('flare',m.p.clone(),V(0,0,1))}};
/* bringing somebody back. A dead friend leaves a small beating light where they fell */
const fallen=new Map(),forget=u=>{const f=fallen.get(u);if(f){scene.remove(f.m);fallen.delete(u)}};let shock=null;
net.on.fell=(d,f)=>{if(!Array.isArray(d.p)||!d.p.every(Number.isFinite))return;forget(f);const m=glowDot(0xff3040,.5);m.position.set(...d.p);m.position.y+=.35;scene.add(m);fallen.set(f,{p:V(...d.p),m})};
I.on.medkit=it=>{if(shock)return;let b=null,bd=3;for(const[u,f]of fallen){const d=f.p.distanceTo(P.head);if(d<bd){bd=d;b=u}}if(!b){ui.say(fallen.size?'Get closer to your friend. Look for the red light.':'Nobody here needs it. Use it next to a dead friend.',3);play('no',{g:.3});return}shock={u:b,it,t:0};play('charge',{p:P.head.clone(),g:.6});ui.say('Charging. Stay close.',3)};
function shocking(dt){for(const u of fallen.keys())if(u!==net.id()&&u!=='me'&&!Pa.mates.has(u))forget(u);for(const f of fallen.values())f.m.scale.setScalar(.3+.35*Math.max(0,Math.sin(U.time.value*5)));if(!shock)return;const f=fallen.get(shock.u);shock.t+=dt;if(!f||P.ghost||P.grab||f.p.distanceTo(P.head)>3.6||items.get(shock.it.id)!==shock.it){shock=null;ui.say('It stopped charging.',2);return}if(shock.t>3){const u=shock.u;I.vanish(shock.it);shock=null;P.noise(1);both({t:'revive',u})}}
net.on.revive=d=>{const f=fallen.get(d.u);if(!f)return;const p=f.p.clone();forget(d.u);play('flash',{p,g:1.5,ref:6});play('breath',{p,g:1.6});if(d.u!==net.id()){ui.say((Pa.mates.get(d.u)?.name||'Your friend')+' is back!',3);return}if(!P.ghost)return;P.ghost=false;P.night=false;Pl.spawn({p:p.toArray(),a:P.yaw});ui.say('You are alive again. Pick up your gear and run.',4)};
function fall(){const c=world.nav?.near(P.head.x,P.head.z,5),p=c?world.nav.at(...c):P.head.clone();both({t:'fell',p:p.toArray().map(v=>+v.toFixed(2))});const k=I.carried().find(i=>i.type==='medkit');if(k&&!net.mates().some(m=>!m.ghost)){I.vanish(k);setTimeout(()=>{if(P.ghost&&!moving)both({t:'revive',u:net.id()})},3000)}}
function struggle(dt){const g=P.grab,m=Mo.foes[g.i];if(!m){P.grab=null;return}g.t+=dt;if(!lead()&&g.t>12){P.grab=null;return}
  // held up in front of its face. Near the end it leans in
  const end=cl((m.t-6.5)/1.1,0,1),f=_a.set(-Math.sin(m.yaw),0,-Math.cos(m.yaw)),r=({lurker:.62,mimic:.78,stalker:.68}[m.kind]||.7)-.22*end,at=m.mug(V()).addScaledVector(f,r);at.y-=m.kind==='lurker'?.02:.1;
  if(!inVR()&&(g.t<2.4||end>0)){const e=m.mug(V()).sub(P.head),k=Math.min(1,dt*13);P.yaw+=Math.atan2(Math.sin(Math.atan2(-e.x,-e.z)-P.yaw),Math.cos(Math.atan2(-e.x,-e.z)-P.yaw))*k;P.pitch+=(cl(Math.atan2(e.y,Math.hypot(e.x,e.z)),-1.3,1.3)-P.pitch)*k}
  if(end>0&&!g.end){g.end=true;play('shriek',{g:1.2,r:.8});play('tear',{g:1})}if(end>0)Gore.lens(dt*.7);Pl.hold(at,.02+.04*end,inVR()?1-Math.exp(-dt*9):1-Math.exp(-dt*(g.t<.5?14:45)));if(inVR())shake+=(P.hands[0].v.length()+P.hands[1].v.length()>5?dt*1.1:-dt*.3);shake=Math.max(0,shake-dt*.12);if(shake>1.5&&!G.struck&&g.t>1.2){G.struck=true;net.on.brk({i:g.i});net.send({t:'brk',i:g.i})}}

/* ---------- friends ---------- */
const snapshot=()=>({t:'all',c:G.crew,st:G.stage,s:G.seed,n:G.t,u:G.uploaded,m:Hub.choice,l:[...items.values()].map(I.pack)});
net.on.want=(d,f)=>{if(lead()&&!moving)net.send({...snapshot(),to:f})};
net.on.crew=d=>{if(!lead()&&d.c){G.crew=d.c;P.picks=G.crew.picks;Hub.redraw()}};
net.on.tm=d=>{if(!lead()&&Number.isFinite(d.n)){if(Math.abs(G.t-d.n)>1)G.t=d.n;G.uploaded=Math.max(G.uploaded,+d.u||0)}};
net.on.all=async d=>{if(lead()||moving)return;G.crew={...fresh(),...d.c};net.on.pick({m:d.m});if(d.st!==G.stage||d.s!==G.seed){moving=true;await curtain(true,300);await stage(d.st,d.s|0,false);if(Array.isArray(d.l))d.l.slice(0,95).forEach(I.unpack);G.uploaded=+d.u||0;await curtain(false);moving=false}else{const L=new Set(d.l.map(a=>a[0]));for(const it of[...items.values()])if(!L.has(it.id)&&it.own!==net.id())I.drop_(it);d.l.slice(0,95).forEach(a=>{const it=items.get(a[0]);if(!it||it.own!==net.id())I.unpack(a)})}G.t=+d.n||0;P.picks=G.crew.picks;Hub.redraw()};
party.joined=host=>{I.reown();if(host&&Pa.isOpen()){   // an open room has its own crew. Yours waits at home
    G.crew=fresh();I.clear();if(G.stage==='hub'){dress();Hub.redraw()}else if(!moving){moving=true;stage('hub',0,false).then(()=>{dress();moving=false})}}if(!host){if(G.stage==='hub')Pl.spawn(world.spots.spawn,side());I.clear();setTimeout(()=>net.send({t:'want'}),600)}};
party.left=async was=>{I.reown();if(was&&!moving){moving=true;await curtain(true,300);await stage('hub',0,false);dress();await curtain(false);moving=false}};
const asked=(new URLSearchParams(location.search).get('room')||'').toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,12),hello=asked?`You are invited to room ${asked}. Pick a name and press Join.`:'Make a room and send friends the link, or type their code. Up to 8 apes.';
party.changed=()=>{const L=party.list;$('room').textContent=party.on?`${Pa.isOpen()?Pa.shownCode()+'. Everyone starts muted':'Room '+Pa.shownCode()}. ${L.length} of 8 here: ${L.map(q=>q.n).join(', ')}`:party.status?party.status.charAt(0)+party.status.slice(1).toLowerCase()+'.':hello;$('leave').hidden=!Pa.shownCode();for(const k of['solo','make','anyone'])$(k).hidden=!!Pa.shownCode();$('share').hidden=!Pa.invite()||!party.on;Chat.people()};
const everyone=()=>[{u:net.id(),p:P.head,d:P.dir,ghost:P.ghost,grab:!!P.grab,torch:P.torch&&!P.ghost,rec:!!Fi.shot.cam?.d.rec,down:P.down>.3||P.finder>.5},...net.mates()];Mo.setPlayers(everyone);
P.noise=(v,p=P.head)=>{if(G.stage!=='hub'&&!P.ghost&&v>.3)Mo.noise(p.clone?p.clone():p,v)};

/* ---------- controls ---------- */
let aimHeld=false,started=false,menu=true;const locked=()=>document.pointerLockElement===renderer.domElement,live=()=>started&&!menu&&!moving;
const act=()=>{if(!live())return;if(P.grab||P.ghost)return;const h=P.hands[1].held,t=Hub.pointAt();const cam=h?.type==='cam'?h:null,tri=cam&&I.nearTripod(_a.copy(P.head).addScaledVector(P.dir,1.1),1.1);if(tri&&!t){I.mount(cam,tri,cam.q);return}if(t){t.f();return}const it=I.reachable(P.head,P.dir);if(it)I.take(it);else play('no',{g:.15})};
const useIt=()=>{if(!live()||P.ghost)return;const t=G.stage==='hub'||!P.hands[1].held?Hub.pointAt():null;if(t&&!aimHeld){t.f();return}if(!I.use(1)){}};
const nv=()=>{if(!G.crew.lens){ui.say('You do not have a night vision lens yet.',2);return}P.night=!P.night;play('charge',{g:.12,r:1.6})},light=()=>{P.torch=!P.torch;play('click',{g:.4})},jumpTap=()=>{if(P.grab)shake+=.16};
addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(!e.repeat){keys[e.code]=true;if(live()){const k=e.code;if(k==='Enter'||k==='KeyT'){e.preventDefault();for(const q in keys)keys[q]=false;I.talk(false);Chat.open();return}if(k==='KeyC'){if(I.radio())I.talk(true);else ui.say('You are not carrying a walkie-talkie.',2);return}if(k==='KeyE')act();else if(k==='KeyF')light();else if(k==='KeyQ'||k==='KeyG')I.toss();else if(k==='KeyN')nv();else if(k==='KeyR')useIt();else if(k==='KeyV')A.mic?(S.mute(),ui.say(A.muted?'Mic muted.':'Mic on.',2)):micOn();else if(k==='Space')jumpTap();else if(/^Digit[1-4]$/.test(k)&&!P.ghost)I.choose(+k[5]-1)}}if(live()&&['Space','ArrowUp','ArrowDown'].includes(e.code))e.preventDefault()});
addEventListener('keyup',e=>{keys[e.code]=false;if(e.code==='KeyC')I.talk(false)});addEventListener('blur',()=>{I.talk(false);for(const k in keys)keys[k]=false;aimHeld=false});
addEventListener('mousemove',e=>{if(locked()&&live()){const k=.0021*(1-.45*P.finder);P.yaw-=e.movementX*k;P.pitch=cl(P.pitch-e.movementY*k,-1.5,1.5)}});
addEventListener('mousedown',e=>{if(touch||!locked()||!live())return;if(e.button===0)useIt();if(e.button===2)aimHeld=true});addEventListener('mouseup',e=>{if(e.button===0&&!keys.KeyC)I.talk(false);if(e.button===2)aimHeld=false});addEventListener('contextmenu',e=>e.preventDefault());
addEventListener('wheel',e=>{if(!live()||P.ghost)return;for(let i=1;i<=4;i++){const s=(I.sel+(e.deltaY>0?i:-i)+8)%4;if(I.belt[s]){I.choose(s);break}}},{passive:true});
document.addEventListener('pointerlockchange',()=>{if(locked()||touch||inVR()||!started)return;if(Chat.letGo()){relock();return}if(!Chat.typing())show(true)});
// the mouse is yours while you type, and goes back to looking around afterwards
const relock=()=>{if(!menu&&!touch&&!inVR()&&!locked()&&!Chat.typing())renderer.domElement.requestPointerLock?.()?.catch?.(()=>{})};Chat.onClose(relock);renderer.domElement.addEventListener('click',relock);
/* thumbs: the left side walks, the right side looks */
const T_=new Map();if(touch){document.body.classList.add('touch');const el=renderer.domElement;el.addEventListener('pointerdown',e=>{if(!live())return;const L=e.clientX<innerWidth*.42;T_.set(e.pointerId,{L,x:e.clientX,y:e.clientY,t:performance.now(),m:0});el.setPointerCapture(e.pointerId)});el.addEventListener('pointermove',e=>{const q=T_.get(e.pointerId);if(!q)return;if(q.L){joy.x=cl((e.clientX-q.x)/55,-1,1);joy.y=cl((e.clientY-q.y)/55,-1,1)}else{P.yaw-=(e.clientX-q.x)*.0052;P.pitch=cl(P.pitch-(e.clientY-q.y)*.0052,-1.5,1.5);q.m+=Math.abs(e.clientX-q.x)+Math.abs(e.clientY-q.y);q.x=e.clientX;q.y=e.clientY}});const off=e=>{const q=T_.get(e.pointerId);T_.delete(e.pointerId);if(!q)return;if(q.L)joy.x=joy.y=0;else if(q.m<8&&performance.now()-q.t<300)act()};el.addEventListener('pointerup',off);el.addEventListener('pointercancel',off);
  const B=(id,f,g)=>{$(id).addEventListener('pointerdown',e=>{e.preventDefault();f()});if(g)for(const n of['pointerup','pointercancel','pointerleave'])$(id).addEventListener(n,g)};B('bJump',()=>{P.jump=true;jumpTap()},()=>P.jump=false);B('bUse',()=>I.use(1),()=>I.talk(false));B('bChat',Chat.open);B('bRadio',()=>I.talk(true),()=>I.talk(false));B('bGrab',act);B('bThrow',I.toss);B('bAim',()=>aimHeld=!aimHeld);B('bLight',light);B('bNight',nv);B('bNext',()=>{for(let i=1;i<=4;i++){const s=(I.sel+i)%4;if(I.belt[s]){I.choose(s);break}}});B('bMenu',()=>show(true))}
/* VR buttons */
const was=[{},{}];function vrInput(dt){for(const s of[0,1]){const h=VR.of(s);if(!h)continue;const b=h.src.gamepad?.buttons||[],w=was[s],q={t:!!b[0]?.pressed,g:!!b[1]?.pressed,a:!!b[4]?.pressed,b:!!b[5]?.pressed};if(!moving&&q.b&&!w.b&&!s)Chat.togglePhone();if(P.ghost&&!moving)Hub.vrTouch(s,q.g,w.g);if(!moving&&!P.ghost){const used=!P.grab&&Hub.vrTouch(s,q.g,w.g);if(!used)I.vrGrip(s,q.g,w.g);if(q.t&&!w.t&&!P.grab||q.t&&!w.t&&P.hands[s].held?.type!=='cam'){if(P.hands[s].held)I.use(s);else if(P.two)I.use(P.lead);else if(s===1&&!Hub.panels.some(p=>p.over>=0))light()}if(q.a&&!w.a)s?nv():(A.mic?(S.mute(),ui.say(A.muted?'Mic muted.':'Mic on.',2)):0);if(!q.t&&w.t&&P.hands[s].held?.type==='radio')I.talk(false);if(q.b&&!w.b&&s){mine.smooth=!mine.smooth;ui.say(mine.smooth?'Smooth turning.':'Snap turning.',2);save()}}was[s]=q}
  const c=I.held('cam');if(c&&G.stage!=='hub'&&!up&&c.p.distanceTo(_a.set(...world.spots.dock.p))<.3&&Fi.has(c))dock();
  const h=VR.of(0);wrist.m.visible=!!h&&G.stage!=='hub'&&!P.ghost;if(h){wrist.m.position.set(.035,.05,.09).applyQuaternion(P.hands[0].q).add(P.hands[0].p);wrist.m.quaternion.copy(P.hands[0].q).multiply(tilt);if((wT-=dt)<0){wT=.5;wrist.draw((g,w,hh)=>{g.fillStyle='#04140c';g.fillRect(0,0,w,hh);g.fillStyle='#8dffb8';g.textAlign='center';g.textBaseline='middle';g.font='400 64px VT323,monospace';g.fillText(left(),w/2,46);g.font='400 32px VT323,monospace';g.fillText(num(G.uploaded)+' views',w/2,104);g.fillText('until the van goes',w/2,136,w-20)})}}}
const tilt=new T.Quaternion().setFromEuler(new T.Euler(-Math.PI/2,0,0));let wT=0;

/* ---------- the menu ---------- */
function show(v){menu=v;I.talk(false);if(v)Chat.people();$('menu').hidden=!v;document.body.classList.toggle('play',!v);if(v){$('play').textContent=started?'Keep playing':'Play';for(const k in keys)keys[k]=false}else if(!touch&&!inVR())renderer.domElement.requestPointerLock?.()?.catch?.(()=>{})}
async function begin(){S.start();if(!started){started=true;mine.name=$('name').value.trim()||mine.name||'Ape '+Math.floor(rnd(100,999));$('name').value=mine.name;save();beds();if(first())ui.say(inVR()?'Take the camcorder off the gear wall. Squeeze to hold it, and use both hands to keep it steady.':`Take the camcorder off the gear wall${touch?'. Look at it and tap Take.':' with E.'}`,8)}}
$('play').onclick=()=>{begin();show(false)};
const micOn=async()=>{const ok=await S.mic();A.keep=$('keep').checked;$('mic').textContent=ok?'Mic is on':'Mic is blocked';$('mic').disabled=ok;if(ok){Pa.newMic();beds()}return ok};$('mic').onclick=micOn;$('keep').onchange=()=>{A.keep=$('keep').checked;if(!A.keep)A.clips.length=0};
$('join').onclick=async()=>{if(!$('code').value.trim()){$('code').focus()}S.start();mine.name=$('name').value.trim()||mine.name||'Ape '+Math.floor(rnd(100,999));$('name').value=mine.name;save();const e=await Pa.join($('code').value,mine.name);if(e)$('room').textContent=e};$('leave').onclick=()=>Pa.leave();
const named=()=>{S.start();mine.name=$('name').value.trim()||mine.name||'Ape '+Math.floor(rnd(100,999));$('name').value=mine.name;save();return mine.name},told=e=>{if(e)$('room').textContent=e};
$('make').onclick=async()=>told(await Pa.join(Pa.newCode(),named()));$('anyone').onclick=async()=>told(await Pa.anyone(named()));$('code').onkeydown=e=>{if(e.key==='Enter')$('join').click()};
$('share').onclick=async()=>{const url=Pa.invite();try{if(touch&&navigator.share){await navigator.share({title:'Dead Tape',text:'Join my crew in Dead Tape',url})}else{await navigator.clipboard.writeText(url);$('share').textContent='Link copied';setTimeout(()=>$('share').textContent='Copy invite link',2000)}}catch(e){if(e.name!=='AbortError')$('room').textContent='Send your friends this link: '+url}};
if(asked){$('code').value=asked;$('join').classList.add('go')}
$('gore').onchange=()=>{mine.gore=$('gore').checked;save();if(!mine.gore)Gore.clear();else if(G.stage!=='hub')Gore.dress(G.seed)};
$('reset').onclick=()=>{if($('reset').dataset.sure){G.crew=fresh();save();location.reload()}else{$('reset').dataset.sure=1;$('reset').textContent='Press again to erase your crew'}};
if(navigator.xr)navigator.xr.isSessionSupported('immersive-vr').then(ok=>{$('vr').hidden=!ok;if(ok)$('vr').onclick=async()=>{S.start();try{const s=await navigator.xr.requestSession('immersive-vr',{optionalFeatures:['local-floor','bounded-floor']});renderer.xr.setReferenceSpaceType('local');await renderer.xr.setSession(s);begin();menu=false;$('menu').hidden=true;$('hud').hidden=true;camera.position.set(0,0,0);P.finder=0;const keep=I.belt.slice();I.choose(I.sel);for(const h of P.hands)if(h.held){h.held.st=ST.STOWED;h.held=null}setTimeout(()=>Pl.spawn(world.spots.spawn,side()),300);s.addEventListener('end',()=>{$('hud').hidden=false;sub.m.visible=wrist.m.visible=false;P.two=false;for(const h of P.hands)if(h.held)I.release(h===P.hands[0]?0:1,V());rig.rotation.set(0,0,0);Pl.spawn(world.spots.spawn);resize();show(true)})}catch(e){$('room').textContent='VR did not start: '+e.message}}}).catch(()=>{});

/* ---------- every frame ---------- */
let dreadT=0,last=0,hudT=0,beatT=0,tmT=0,oneT=0;
function frame(now){const dt=Math.min(game.cap||.05,(now-last)/1000||.016);last=now;if(!world.bvh)return;
  P.finder+=((aimHeld&&P.hands[1].held?.type==='cam'&&live()&&!P.grab?1:0)-P.finder)*Math.min(1,dt*11);if(!inVR()){const f=74-26*P.finder*(P.hands[1].held?.type==='cam'?.45:0);if(Math.abs(camera.fov-f)>.05){camera.fov=f;camera.updateProjectionMatrix()}}
  if(!menu||inVR()||party.on){if(menu&&!inVR()){for(const k in keys)keys[k]=false}Pl.tick(dt);if(inVR())vrInput(dt)}else{camera.updateMatrixWorld();}
  if(P.grab)struggle(dt);shocking(dt);
  if(!menu||party.on||inVR()){I.tick(dt,Pa.mates,Mo.foes);Gore.tick(dt);if(!moving){Mo.tick(dt);night(dt)}Pa.tick(dt)}
  S.ptt(!!I.radio()?.d.tx);Chat.tick(dt);S.tickMic();if(A.mic&&!A.muted&&(oneT-=dt)<0){oneT=.3;if(A.level>.42)P.noise(cl(A.level*1.1,0,1))}
  self_.set(Pa.myPose());self_.tick(dt);self_.show(!P.ghost);
  // flashlight: in your left hand in VR when it is empty, else on your head
  torch.intensity=P.torch&&!P.ghost&&G.stage!=='hub'?(torch.map?42:30)*W.flicker.k*(P.finder>.6||P.night&&G.crew.lens?.35:1):0;_a.set(inVR()?0:.12,-.06,0).applyQuaternion(camera.getWorldQuaternion(tq)).add(P.head);torch.position.copy(_a);const vl=inVR()&&VR.of(0)&&!P.hands[0].held;if(vl){torch.position.copy(P.hands[0].p);torch.target.position.set(0,0,-6).applyQuaternion(P.hands[0].aim).add(P.hands[0].p)}else torch.target.position.copy(P.dir).multiplyScalar(6).add(_a);
  Feel.tick(dt,Pa.mates,Mo.foes,Mo.stalked());W.tick(dt);Fi.tick(dt);Hub.tick(dt);S.ears();
  U.nv.value=P.ghost?.09:0;if(P.ghost)camera.layers.enable(L_NIGHT);else camera.layers.disable(L_NIGHT);
  if((sayT-=dt)<0&&lastSay){lastSay='';$('say').className='';paintSub()}pops.forEach(p=>p[2]-=dt);if(pops.length&&pops[0][2]<0){pops.shift();paintSub()}sub.m.visible=inVR()&&(sayT>0||pops.length>0);
  if((hudT-=dt)<0){hudT=.1;hud()}renderer.render(scene,camera)}
/* the browser stops drawing when this tab is hidden. If friends are here the night has to go on without you looking */
setInterval(()=>{if(!document.hidden||!party.on||inVR()||moving||!world.bvh)return;for(let i=0;i<20;i++){const dt=.05;I.tick(dt,Pa.mates,Mo.foes);if(P.grab)struggle(dt);Mo.tick(dt);night(dt);if(moving)break}Pa.tick(1);last=performance.now()},1000);
const tq=new T.Quaternion();
function night(dt){if(G.stage==='hub'){Hub.vanScreen({});return}G.t+=dt;if(up){up.t+=dt/3.2;if(!Mo.safe(P.head)||P.grab){up=null;ui.say('Upload stopped. Stay in the van.',3)}else if(up.t>=1){send(up.it);up=null}}
  Hub.vanScreen({busy:up?.t||0,up:G.uploaded,clock:clock()});const L=G.limit-G.t;if(L<60&&!warned){warned=true;play('engine',{p:V(...world.spots.van.p),g:1.6,ref:14});ui.say('One minute left. Get your cameras to the van!',5)}
  if(G.leaving)G.leaving-=dt;
  if(Mo.restless()){if((beatT-=dt)<0){beatT=.86;play('beat',{g:.6})}if((dreadT-=dt)<0){dreadT=5.2;play('dread',{g:.55})}}
  if(lead()){if((tmT-=dt)<0){tmT=2;net.send({t:'tm',n:G.t,u:G.uploaded})}if(L<=0||G.leaving&&G.leaving<.1){G.leaving=0;home(false)}else if(everyone().every(q=>q.ghost)){if((wiped+=dt)>6)home(true)}else wiped=0}}
let crewKey='';function crewList(){const L=party.on?net.mates().map(m=>[m.name,m.ghost?'dead':m.grab?'caught':on_(m)?'van':'']):[],k=JSON.stringify(L);if(k===crewKey)return;crewKey=k;$('crew').replaceChildren(...L.map(([n,s])=>{const d=document.createElement('div');d.className=s;d.textContent=n+({dead:', dead',caught:', caught!',van:', in the van'}[s]||'');return d}))}
const on_=m=>G.stage!=='hub'&&Mo.safe(m.p);
function hud(){if(inVR())return;const h=P.hands[1].held,on=G.stage!=='hub';$('clock').textContent=on?left():'$'+num(G.crew.cash);$('clock').className=on&&G.limit-G.t<60?'low':'';$('views').textContent=on?num(G.uploaded)+' uploaded':`${num(G.crew.banked)} of ${num(G.crew.quota)} views`;
  $('slots').replaceChildren(...I.belt.map((it,i)=>{const d=document.createElement('div');d.className=(i===I.sel?'sel ':'')+(it?'':'empty');d.textContent=it?I.TYPES[it.type].name:'';if(it?.d.rec)d.classList.add('rec');return d}));
  let t='';if(live()&&!P.ghost&&!P.grab){const q=Hub.pointAt(),k=touch?'':'E: ';if(q)t=k+q.label;else{const tri=h?.type==='cam'&&I.nearTripod(_a.copy(P.head).addScaledVector(P.dir,1.1),1.1),it=I.reachable(P.head,P.dir);t=tri?k+'Put the camera on the tripod':it?k+'Take the '+I.TYPES[it.type].name.toLowerCase():h&&!P.finder&&first()?({cam:touch?'Rec films. Aim looks through the camera.':h.d.rec?'Click to stop. Hold right click to look through the camera.':'Click to record. Hold right click to look through the camera.',grapple:touch?'Use fires it where you look.':'Click fires it where you look.',tracker:'Red dots are not your friends.',trap:touch?'Use sets it down.':'Click sets it down.',decoy:touch?'Use winds it up, then Throw.':'Click winds it up, Q throws it.',medkit:'Use it beside a dead friend.',lamp:touch?'Use switches it on. Throw puts it down.':'Click switches it on. Q puts it down.',drink:touch?'Use drinks it.':'Click drinks it.',radio:touch?'Hold Radio and talk.':'Hold click and talk. C works while it is on your belt.',flare:touch?'Rec lights it.':'Click to light it, Q to throw it'}[h.type]||''):''}}
  if(touch)$('bRadio').hidden=!I.radio();$('micon').textContent=!A.mic?'Mic off':A.muted?'Muted':'Mic on';$('micon').className=A.mic&&!A.muted?A.level>.15?'hot':'ok':'';
  crewList();$('hint').textContent=t;$('dot').className=t&&t.startsWith('E')?'on':'';document.body.classList.toggle('grabbed',!!P.grab);document.body.classList.toggle('ghost',P.ghost);$('fill').style.width=cl(shake/1.5,0,1)*100+'%';$('bar').hidden=!P.grab||G.struck;if(touch){$('bUse').textContent=h?.type==='cam'?(h.d.rec?'Stop':'Rec'):h?.type==='radio'?'Talk':'Use';$('bNight').hidden=!G.crew.lens}}

/* ---------- loading ---------- */
(async()=>{restore();G.busy=true;$('gore').checked=mine.gore!==false;$('name').value=mine.name;const step=(n,t)=>{$('bar0').style.width=n+'%';$('loading').firstChild.textContent=t};try{step(8,'Loading the gear');await Promise.all([I.loadGear(),loadGore()]);step(35,'Waking the gorillas');await loadApes();self_.look(mine.fur,mine.hat);step(60,'Opening the garage');await document.fonts?.load?.('700 20px "Barlow Condensed"').catch(()=>{});await document.fonts?.load?.('20px VT323').catch(()=>{});await stage('hub',0,false);dress();Hub.redraw();step(100,'Ready');$('loading').hidden=true;$('play').disabled=false;party.changed();renderer.setAnimationLoop(frame);
    // fetch the maps while you look round
    load(W.MAPS.forest.file).then(()=>load(W.MAPS.facility.file)).then(()=>load(W.MAPS.fort.file)).catch(()=>{})}catch(e){console.error(e);$('loading').firstChild.textContent='Something did not load. Check your connection and refresh the page.'}})();

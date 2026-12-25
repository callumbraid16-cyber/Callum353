// Talking to each other: typed messages, the phone you type on in VR, and what the walkie-talkies carry.
import {T,V,$,cl,scene,camera,inVR,touch} from './core.js';import {G,net,ui} from './state.js';import {P,VR} from './player.js';import {items,radio,ST,setCant,talk} from './items.js';
import {mates,party,isOpen} from './party.js';import {A,play,radioVoice,silenced,loud} from './audio.js';import {Panel,panels} from './hub.js';import {foes,noise} from './monsters.js';
export const log=[],clean=s=>String(s??'').replace(/[\u0000-\u001f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g,' ').replace(/\s+/g,' ').trim().slice(0,120);
let toldDead=false,draft='';const name=u=>u===net.id()?'You':mates.get(u)?.name||party.list.find(q=>q.u===u)?.n||'Someone',rate=new Map();
export function send(t){t=clean(t);if(!t)return;if(isOpen()&&!QUICK.includes(t)){note('Only quick messages work in an open room.');return}const d={t:'chat',m:t,g:P.ghost};net.send(d);show(net.id(),t,P.ghost);if(party.on&&P.ghost&&G.stage!=='hub'&&!toldDead){toldDead=true;note('You are dead. Only dead friends can read this until the night is over.')}if(!party.on)setTimeout(()=>note('Nobody else is here yet. Join a room from the menu.'),400)}
/* the dead can only be read by the dead, the same as with voices */
net.on.chat=(d,f)=>{const m=clean(d.m);if(!m||(isOpen()?!QUICK.includes(m):silenced.has(f))||d.g&&!P.ghost&&G.stage!=='hub')return;const now=performance.now(),r=(rate.get(f)||[]).filter(t=>now-t<6000);if(r.length>5)return;r.push(now);rate.set(f,r);show(f,m,!!d.g);play('ping',{g:.4});if(inVR()){VR.buzz(0,.6,60);if(!phone?.m.visible)ui.say(name(f)+': '+m,6)}};
function row(who,m,cls){const d=document.createElement('div'),b=document.createElement('b');if(who){b.textContent=who+' ';d.append(b)}d.append(m);d.className=cls;$('feed').append(d);while($('feed').children.length>8)$('feed').firstChild.remove();setTimeout(()=>d.classList.add('old'),12000)}
function show(u,m,dead){log.push([name(u),m]);if(log.length>30)log.shift();row(name(u),m,(u===net.id()?'mine':'')+(dead?' dead':''));if(phone?.m.visible)phone.redraw()}
const note=m=>{row('',m,'note');if(phone?.m.visible){log.push(['Note',m]);phone.redraw()}else if(inVR())ui.say(m,3)};
/* typing with real keys, or with your thumbs */
let after=()=>{},freed=false;export const letGo=()=>{const f=freed;freed=false;return f};export const onClose=f=>after=f;
export const typing=()=>!$('chat').hidden;
export function open(){if(typing())return;$('chat').hidden=false;document.body.classList.add('chatting');$('line').value=isOpen()?'':draft;$('line').readOnly=isOpen();$('line').placeholder=isOpen()?(touch?'Tap a message':'Press a number'):touch?'Message your crew':'Type here, then press Enter';$('chat').lastElementChild.hidden=isOpen();$('line').focus();if(document.pointerLockElement){freed=true;document.exitPointerLock()}}
export function close(){if(!typing())return;draft=$('line').value;$('chat').hidden=true;document.body.classList.remove('chatting');$('line').blur();after()}
$('chat').addEventListener('submit',e=>{e.preventDefault();const t=$('line').value.trim();draft=$('line').value='';close();send(!touch&&/^[1-8]$/.test(t)?QUICK[t-1]:t)});$('line').addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Escape')close();else if(isOpen()&&/^[1-8]$/.test(e.key)&&!touch){e.preventDefault();close();send(QUICK[e.key-1])}else if(isOpen()&&e.key.length===1)e.preventDefault()});$('line').addEventListener('blur',()=>setTimeout(close,120));

// pressing Send must not take the cursor away first, or the box shuts before the message goes
$('chat').addEventListener('mousedown',e=>{if(e.target!==$('line'))e.preventDefault()});
$('quick').onpointerdown=e=>{const b=e.target.closest('button');if(b){e.preventDefault();$('line').value='';close();send(b.dataset.m)}};
/* ---------- the phone: VR only. Y takes it out, a finger types ---------- */
let phone=null,text='';const F='"Barlow Condensed",sans-serif',KEYS=['1234567890','QWERTYUIOP','ASDFGHJKL?','ZXCVBNM,.!'],QUICK=['Run!','Look up','Behind you','Where are you?','I found something','Back to the van','Shh','Help me!'];
setTimeout(()=>$('quick').replaceChildren(...QUICK.map((q,i)=>{const b=document.createElement('button');b.type='button';b.dataset.m=q;b.textContent=(touch?'':i+1+'  ')+q;return b})));
function paint(g,w,h,p){g.fillStyle='#101418';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font=`700 34px ${F}`;g.fillText('Crew chat',26,32);p.button(w-122,10,100,46,'Close',()=>phone.m.visible=false,{col:'#3a2020'});
  log.slice(-4).forEach(([n,m],i)=>{const y=84+i*37;g.font=`700 27px ${F}`;g.fillStyle=n==='You'?'#7fd0ff':'#ffb27a';g.fillText(n,26,y,170);const x=34+Math.min(170,g.measureText(n).width);g.fillStyle='#e8ecef';g.font=`500 27px ${F}`;g.fillText(m,x,y,w-x-24)});if(!log.length){g.fillStyle='#98a2aa';g.font=`500 27px ${F}`;g.fillText('Type with your right finger, or press a quick message.',26,84)}
  QUICK.forEach((q,i)=>p.button(24+(i%4)*((w-48)/4),232+(i>>2)*50,(w-48)/4-8,44,q,()=>send(q),{col:'#27465c',big:1.15}));
  g.fillStyle='#000';g.fillRect(24,342,w-48,52);g.fillStyle='#fff';g.font=`500 32px ${F}`;g.fillText(text.slice(-46)+'|',38,369);const kw=(w-48)/10;KEYS.forEach((r,y)=>[...r].forEach((c,x)=>p.button(24+x*kw,404+y*62,kw-6,56,c,()=>{if(text.length<120)text+=text?c.toLowerCase():c},{col:'#2b3238',big:1.2})));
  p.button(24,652,170,56,'Delete',()=>text=text.slice(0,-1),{col:'#2b3238'});p.button(202,652,w-420,56,'Space',()=>text+=' ',{col:'#2b3238'});p.button(w-210,652,186,56,'Send',()=>{send(text);text=''})}
/* it sits in your left hand and goes where you go. Your right finger types */
const _p=V(),_w=V();function carry(k){const m=phone.m,h=P.hands[0];_w.copy(h.p);_w.y+=.15;if(_w.distanceTo(P.head)>.95)_w.sub(P.head).setLength(.95).add(P.head);_p.copy(P.head).sub(_w).normalize();_w.addScaledVector(_p,.05);if(m.position.distanceTo(_w)>.6)k=1;m.position.lerp(_w,k);m.rotation.set(-Math.asin(cl(_p.y,-1,1)),Math.atan2(_p.x,_p.z),0,'YXZ');m.updateMatrixWorld(true);phone.n.set(0,0,1).applyQuaternion(m.quaternion)}
export function togglePhone(){if(!phone){phone=new Panel({w:.52,h:.375,p:[0,0,0],a:0},1024,paint,1,true);phone.mine=0;phone.m.scale.setScalar(.8);phone.m.visible=false}const m=phone.m;if(m.visible){m.visible=false;return}m.visible=true;carry(1);phone.redraw();play('ping',{g:.3})}

/* ---------- walkie-talkies ---------- */
setCant(()=>{if(P.ghost)return true;if(!A.mic){ui.say(inVR()?'Your mic is off. Turn it on in the menu before you enter VR.':'Your mic is off. Turn it on in the menu first.',3);play('no',{g:.3});return true}return false});
let nT=0;const on=new Map();export const speaking=new Set();
const mess=p=>{let b=0;for(const m of foes)if(m.on&&!['wait','fed'].includes(m.st))b=Math.max(b,cl(1.1-m.p.distanceTo(p)/15,0,.9));return b};
export function tick(dt){const own=radio(),L=[...items.values()].filter(i=>i.type==='radio');
  // the one you hear: yours, or the closest one lying about
  let rx=own&&!own.d.tx?own:null;if(!own){let d=14;for(const r of L)if(!r.d.tx){const e=r.p.distanceTo(P.head);if(e<d){d=e;rx=r}}}speaking.clear();
  for(const[u,a]of mates){const tx=L.find(r=>r.own===u&&r.d.tx),go=!!tx&&!!rx&&!P.ghost;radioVoice(u,go,rx?.p,go?Math.max(mess(tx.p),mess(rx.p),cl((tx.p.distanceTo(rx.p)-70)/60,0,.6)):0);if(!!on.get(u)!==go){on.set(u,go);if(rx&&!silenced.has(u))play(go?'key':'roger',{p:rx.p,g:.6,ref:2})}
    const near=!silenced.has(u)&&loud(u)>.14&&(!a.ghost||P.ghost)&&a.p.distanceTo(P.head)<16;if(go&&!silenced.has(u))rx.rx=.2;if(go&&!silenced.has(u)||near)speaking.add(a.name+(go?' on the radio':''));if(a.tag)a.tag.material.color.setHex(near?0x8dffb8:0xffffff)}
  // a radio left on the ground still talks, and something may come to see who it is
  if(own?.d.tx&&A.level>.15&&(nT-=dt)<0){nT=.7;if(G.stage!=='hub')for(const r of L)if(r!==own&&(r.st===ST.LOOSE||r.st===ST.STUCK))noise(r.p.clone(),.55)}
  if(phone?.m.visible){if(!inVR())phone.m.visible=false;else carry(Math.min(1,dt*18))}
  const me=own?.d.tx?'You are on the radio':'',t=[me,...speaking].filter(Boolean).join(', ');if($('talk').textContent!==t)$('talk').textContent=t}
/* who is here, and a way to stop hearing them */
export function people(){const el=$('people');el.replaceChildren(...party.list.filter(q=>q.u!==net.id()).map(q=>{const d=document.createElement('div'),b=document.createElement('button');d.className='row';d.append(Object.assign(document.createElement('span'),{textContent:q.n}),b);const f=()=>b.textContent=silenced.has(q.u)?'Unmute':'Mute';f();b.setAttribute('aria-label','Mute '+q.n);b.onclick=()=>{silenced.has(q.u)?silenced.delete(q.u):silenced.add(q.u);f()};return d}))}

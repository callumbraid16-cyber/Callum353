// Friends: rooms of up to 8. The connection itself is The Ravine's net.js, with "tape:" in front of the code so the two games never mix.
import {T,V,cl,camera,inVR} from './core.js';import {makeNet} from '../../ravine/net.js';
import {Ape} from './apes.js';import {P} from './player.js';import {G,net,mine,ui,aside,back} from './state.js';import {A,voice,hush,voiceAt,loud,ac,silenced} from './audio.js';import {mateTorch,blocked,world} from './world.js';import {held,shot_} from './mix.js';
const M=new Map();let N=null,sendT=0,status='',silent=null,known=null;
export const party={get on(){return!!N?.code&&N.list.length>0},get code(){return N?.code||''},get list(){return N?.list||[]},get status(){return status},changed(){},joined(){},left(){}};
export const canJoin=/\.github\.io$|^localhost$|^127\.0\.0\.1$/.test(location.hostname);
/* open rooms: strangers. They start muted, get a made-up name, and chat only offers ready-made messages */
export const OPEN=6;let open=0,hunt=0;export const isOpen=()=>open>0;
const alias=u=>{let h=7;for(const c of u)h=(h*31+c.charCodeAt(0))>>>0;return['Quiet','Muddy','Brave','Sleepy','Lucky','Rusty','Jumpy','Mossy','Foggy','Sneaky'][h%10]+' '+['Ape','Chimp','Gibbon','Mandrill','Baboon','Marmoset','Howler','Tamarin'][(h>>>5)%8]};
const R=v=>Math.round(v*1000)/1000,nm=u=>N.list.find(q=>q.u===u)?.n||'Someone';
const load=()=>new Promise((ok,no)=>{if(window.Peer)return ok();const s=document.createElement('script');s.src='../ravine/lib/peerjs.min.js';s.onload=ok;s.onerror=no;document.head.append(s)});
let lost=false;   // the line dropped for a moment: wait, do not take over
function roster(L){if(!L.length)lost=!!known&&!!N.code;else if(lost){lost=false;if(L[0].u!==N.me)setTimeout(()=>net.send({t:'want'}),700)}if(open)for(const q of L)q.n=alias(q.u);if(L.length)hunt=0;const ids=new Set(L.map(q=>q.u));for(const[u,a]of M)if(!ids.has(u)&&L.length){a.gone();M.delete(u);hush(u);ui.say(a.name+' left.',2.5)}
  for(const q of L)if(q.u!==N.me&&!M.has(q.u)){const a=new Ape({name:q.n});a.u=q.u;M.set(q.u,a);if(open)silenced.add(q.u);if(known)ui.say(q.n+' joined the crew.',3)}
  if(L.length&&!known){known=true;if(L[0].u!==N.me||open)aside();party.joined(L[0].u===N.me)}if(L.length)me();party.changed()}
export const me=()=>net.send({t:'me',fur:mine.fur,hat:mine.hat});net.on.me=(d,f)=>{const a=M.get(f);if(a)a.look(d.fur|0,typeof d.hat==='string'?d.hat:'')};
function pose(u,q){const a=M.get(u);if(!a||q.length<22)return;a.set(q);a.at=performance.now()}
const mic=()=>{if(A.mic)return A.mic;if(!ac)return null;return(silent??=ac.createMediaStreamDestination()).stream};
/* a code nobody else is likely to have, without letters that look alike */
export const newCode=()=>[...crypto.getRandomValues(new Uint8Array(5))].map(b=>'ABCDEFGHJKMNPQRSTUVWXYZ'[b%23]).join('');
export const invite=()=>N?.code&&!open?location.origin+location.pathname+'?room='+N.shown:'';
export async function anyone(name,n=1){leave();const e=await join('~'+n,name);if(!e)hunt=n;return e}
export async function join(code,name){const pub=/^~[1-6]$/.test(code);code=pub?code:code.trim().toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,12);if(!code)return'Type a room code first.';if(!canJoin)return'Rooms only work on the published site.';try{await load()}catch(e){return'Could not load the room code. Check your connection.'}
  if(!N){N=makeNet({state(s,end){status=s;if(end&&s){const n=hunt;leave(s);if(n&&/FULL/.test(s)){if(n<OPEN)anyone(N.name,n+1);else status='EVERY OPEN ROOM IS FULL. MAKE YOUR OWN'}}party.changed()},roster,pose,event(d,f){if(d&&typeof d.t==='string'&&f!==N.me)net.on[d.t]?.(d,f)},voice:mic,stream:voice,unstream:hush},window.TAPE_PEER||{});net.id=()=>N.code?N.me:'me';net.send=d=>{if(party.on)N.send(d)};net.lead=()=>party.on?N.list[0].u===N.me:!(N.code&&known&&lost);net.mates=()=>[...M.values()].filter(a=>a.T&&performance.now()-a.at<6000)}
  known=null;hunt=0;open=pub?+code[1]:0;N.join('tape:'+code,name||'Ape');N.shown=pub?'Open room '+open:code;party.changed();return''}
export function leave(why=''){if(!N)return;const was=known&&(!net.lead()||open>0);N.leave();open=hunt=0;for(const[u,a]of M){a.gone();hush(u)}M.clear();known=null;status=why;back();party.left(was);party.changed()}
export const shownCode=()=>N?.code?N.shown:'',newMic=()=>{if(A.mic&&N?.code)N.swap(A.mic.getAudioTracks()[0])};
export const flags=()=>(inVR()?1:0)|(P.torch&&!P.ghost&&G.stage!=='hub'?2:0)|(shot_()?.d.rec?4:0)|(P.ghost?8:0)|(P.hands[0].held?16:0)|(P.hands[1].held?32:0)|(P.grab?64:0)|(P.finder>.5||P.down>.4?128:0);
const hq=new T.Quaternion();export function myPose(){camera.getWorldQuaternion(hq);const L=[flags(),P.head.x,P.head.y,P.head.z,hq.x,hq.y,hq.z,hq.w];for(const h of P.hands)L.push(h.p.x,h.p.y,h.p.z,h.q.x,h.q.y,h.q.z,h.q.w);return L.map((v,i)=>i?R(v):v)}
export const mates=M;
export function tick(dt){let best=null,bd=30;for(const[u,a]of M){a.tick(dt);a.ghost=!!(a.fl&8);a.grab=!!(a.fl&64);a.torch=!!(a.fl&2);a.rec=!!(a.fl&4);a.down=!!(a.fl&132);const ok=performance.now()-(a.at||0)<6000;a.show(ok&&(!a.ghost||P.ghost));voiceAt(u,a.p,ok&&(!a.ghost||P.ghost));const d=a.p.distanceTo(P.head);if(ok&&a.torch&&!a.ghost&&d<bd){bd=d;best=a}}
  mateTorch.intensity=best?16:0;if(best){mateTorch.position.copy(best.p);mateTorch.target.position.copy(best.d).multiplyScalar(5).add(best.p)}
  if(party.on&&(sendT-=dt)<0){sendT=.066;N.pose(myPose())}}

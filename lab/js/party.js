// Friends: rooms of up to 8. The connection is The Ravine's net.js, with "sub9:" in front of the code so the games never mix.
import {T,V,cl,camera,inVR} from './core.js';import {makeNet} from '../../ravine/net.js';
import {Ape,HATS} from './apes.js';import {P} from './player.js';import {net,mine,ui} from './state.js';import {voice,hush,voiceAt,stream,A} from './audio.js';import {lightAt} from './world.js';
export const mates=new Map();let N=null,sendT=0,known=false,lost=false,status='';
export const party={get on(){return!!N?.code&&N.list.length>0},get code(){return N?.code?N.shown:''},get list(){return N?.list||[]},get status(){return status},hide:'',changed(){},joined(){},left(){},gone(){}};
export const canJoin=/\.github\.io$|^localhost$|^127\.0\.0\.1$/.test(location.hostname);
const load=()=>new Promise((ok,no)=>{if(window.Peer)return ok();const s=document.createElement('script');s.src='../ravine/lib/peerjs.min.js';s.onload=ok;s.onerror=no;document.head.append(s)});
const R=v=>Math.round(v*1000)/1000;
function roster(L){if(!L.length)lost=known&&!!N.code;else if(lost){lost=false;setTimeout(()=>net.send({t:'want'}),700)}
  const ids=new Set(L.map(q=>q.u));if(L.length)for(const[u,a]of mates)if(!ids.has(u)){a.gone();mates.delete(u);hush(u);ui.say(a.name+' left');party.gone(u)}
  for(const q of L)if(q.u!==N.me){let a=mates.get(q.u);if(a&&a.name!==q.n){a.gone();mates.delete(q.u);a=null}if(!a){a=new Ape({name:q.n,fur:'555'});a.u=q.u;mates.set(q.u,a);if(known)ui.say(q.n+' joined')}}
  if(L.length){if(!known){known=true;party.joined(L[0].u===N.me)}me()}party.changed()}
export const me=()=>net.send({t:'me',fur:mine.fur,hat:mine.hat||''});
net.on.me=(d,f)=>{const a=mates.get(f);if(a&&/^\d{3}$/.test(d.fur))a.look(d.fur,HATS[d.hat]?String(d.hat):'')};
function pose(u,q){const a=mates.get(u);if(!a||q.length<22)return;a.set(q);a.at=performance.now()}
export async function join(code){code=code.toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,10);if(!code)return'TYPE A CODE FIRST';if(!canJoin)return'ROOMS ONLY WORK ON THE SITE';leave();
  try{await load()}catch(e){return'NO INTERNET'}
  if(!N){N=makeNet({state(s,end){status=s;if(end&&s){leave();status=s}party.changed()},roster,pose,event(d,f){if(d&&typeof d.t==='string'&&f!==N.me)net.on[d.t]?.(d,f)},voice:stream,stream:voice,unstream:hush},window.TEST_PEER||{});
    net.id=()=>N.code?N.me:'me';net.send=d=>{if(party.on)N.send(d)};net.lead=()=>party.on?N.list[0].u===N.me:!(N.code&&known&&lost)}
  known=false;lost=false;N.join('sub9:'+code,mine.name);N.shown=code;party.changed();return''}
export function leave(){if(!N?.code)return;N.leave();for(const[u,a]of mates){a.gone();hush(u)}mates.clear();const was=known;known=false;lost=false;status='';if(was)party.left();party.changed()}
export const rename=()=>N?.code&&N.rename(mine.name),newMic=()=>{if(A.mic&&N?.code)N.swap(A.mic.getAudioTracks()[0])};
const hq=new T.Quaternion();function myPose(){camera.getWorldQuaternion(hq);const L=[(inVR()?1:0)|(P.torch?2:0)|(P.held?64:0)|(P.talk?128:0),P.head.x,P.head.y,P.head.z,hq.x,hq.y,hq.z,hq.w];for(const h of P.hands)L.push(h.p.x,h.p.y,h.p.z,h.q.x,h.q.y,h.q.z,h.q.w);for(const h of P.hands)L.push(...h.f);return L.map((v,i)=>i?R(v):v)}
/* everyone who is playing, for the monsters to look at */
export function players(){const L=[{u:net.id(),p:P.head,d:P.dir,s:P.speed,held:P.held,talk:P.talk}];for(const[u,a]of mates)if(a.T&&performance.now()-a.at<6000)L.push({u,p:a.p,d:a.d,s:a.sp,held:!!(a.fl&64),talk:!!(a.fl&128)});return L}
let lt=0;export function tick(dt){lt-=dt;for(const[u,a]of mates){a.tick(dt);if(a.g){a.show(performance.now()-(a.at||0)<6000&&u!==party.hide);if(lt<0)a.mats.forEach(m=>lightAt(a.p,m.userData.amb.value))}voiceAt(u,a.p)}if(lt<0)lt=.1;
  if(party.on&&(sendT-=dt)<0){sendT=.066;N.pose(myPose())}}

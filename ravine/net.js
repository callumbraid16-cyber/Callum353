// Rooms for The Ravine. Everyone in a room connects to one player, the "host", who passes messages on.
// If the host leaves, whoever gets there first takes over. Players only find each other through PeerJS's free public server.
export const VERSION=10,MAX=8;
const now=()=>performance.now(),str=(s,n)=>String(s??'').replace(/[\u0000-\u001f\u202a-\u202e\u2066-\u2069]/g,'').slice(0,n);
const okId=u=>typeof u==='string'&&/^[a-z0-9]{10}$/.test(u);
export function makeNet(H,OPT={}){
  const N={me:[...crypto.getRandomValues(new Uint8Array(10))].map(b=>(b%36).toString(36)).join(''),host:false,code:'',list:[],name:'Ape'};
  let peer=null,up=null,hostId='',run=0,tries=0,heard=0,conns=new Map(),poses=new Map(),flushed=0,calls=new Map(),retry=0,beat=now(),lib=null;
  const load=()=>lib??=new Promise((ok,no)=>{if(window.Peer)return ok();const s=document.createElement('script');s.src='./lib/peerjs.min.js';s.onload=ok;s.onerror=()=>{lib=null;no(Error('peerjs'))};document.head.append(s)});
  function stop(){run++;clearTimeout(retry);for(const g of conns.values())g.c.close();conns.clear();poses.clear();up=null;N.host=false;for(const q of calls.values()){q.c.close();H.unstream(q.u)}calls.clear();if(peer){peer.destroy();peer=null}}
  function again(why){stop();N.list=[];H.roster([]);tries++;H.state(why||'RECONNECTING');retry=setTimeout(connect,Math.min(8000,400+tries*600+Math.random()*900))}
  N.join=async(code,name)=>{N.leave();N.code=code;N.name=str(name,16).trim()||'Ape';H.state('CONNECTING');const c=code;try{await load();const h=await crypto.subtle.digest('SHA-256',new TextEncoder().encode('the-ravine:'+code));if(N.code!==c)return;hostId='rvg-'+[...new Uint8Array(h)].slice(0,16).map(b=>b.toString(16).padStart(2,'0')).join('')}catch(e){if(N.code===c){N.code='';H.state('THIS BROWSER CANNOT CONNECT',true)}return}tries=0;beat=now();connect()};
  N.rename=n=>{N.name=str(n,16).trim()||'Ape';if(!N.code)return;if(N.host)roster();else if(up?.open)up.send({k:'nm',n:N.name})};
  N.leave=()=>{if(!N.code)return;N.code='';stop();N.list=[];H.roster([])};
  function connect(){stop();const r=run,ok=()=>r===run;H.state('CONNECTING');heard=now();peer=new Peer(OPT);
    peer.on('open',()=>{if(!ok())return;const c=peer.connect(hostId,{reliable:true});up=c;c.on('open',()=>{if(ok()){heard=now();c.send({k:'hi',v:VERSION,u:N.me,n:N.name})}});c.on('data',d=>ok()&&fromHost(d));c.on('close',()=>ok()&&again())});
    peer.on('call',onCall);peer.on('error',e=>{if(!ok())return;if(e.type==='peer-unavailable'){if(String(e.message).includes(hostId))beHost();return}if(e.type!=='webrtc')again(e.type==='browser-incompatible'?'THIS BROWSER CANNOT CONNECT':'NO SIGNAL. TRYING AGAIN')});
    setTimeout(()=>ok()&&!N.host&&!N.list.length&&again('STILL LOOKING FOR FRIENDS'),15000)}
  function beHost(){stop();const r=run,ok=()=>r===run;peer=new Peer(hostId,OPT);peer.on('open',()=>{if(!ok())return;N.host=true;tries=0;roster()});peer.on('call',onCall);
    peer.on('disconnected',()=>ok()&&setTimeout(()=>ok()&&peer.disconnected&&!peer.destroyed&&peer.reconnect(),1500));
    peer.on('error',e=>{if(ok()&&!['peer-unavailable','webrtc'].includes(e.type))again()});
    peer.on('connection',c=>{const g={c,u:'',n:'',hits:0,ht:now(),seen:now()};c.on('data',d=>ok()&&d&&typeof d==='object'&&fromGuest(g,d));c.on('close',()=>{if(ok()&&conns.get(c.peer)===g){conns.delete(c.peer);poses.delete(g.u);roster()}})})}
  const tell=(d,not)=>{for(const g of conns.values())if(g!==not&&g.c.open)g.c.send(d)};
  function route(d,from,g){if(d.to){if(d.to===N.me)H.event(d,from);else for(const q of conns.values())if(q.u===d.to&&q.c.open)q.c.send({k:'e',f:from,d})}else{tell({k:'e',f:from,d},g);if(from!==N.me)H.event(d,from)}}
  function flush(){const t=now();if(t-flushed<70||!poses.size)return;flushed=t;tell({k:'ps',l:[...poses]})}
  const goodPose=a=>Array.isArray(a)&&a.length<30&&a.every(Number.isFinite);
  function fromGuest(g,d){const t=now();g.seen=t;if(d.k==='ping')return;if(t-g.ht>1000){g.ht=t;g.hits=0}if(++g.hits>90)return;
    if(d.k==='hi'){if(!okId(d.u)||d.u===N.me||[...conns.values()].some(q=>q!==g&&q.u===d.u&&t-q.seen<8000))return g.c.close();const bad=d.v!==VERSION?'old':conns.size>=MAX-1&&!conns.has(g.c.peer)?'full':'';if(bad){g.c.send({k:bad});setTimeout(()=>g.c.close(),500);return}
      for(const[p,q]of conns)if(q.u===d.u&&q!==g){conns.delete(p);q.c.close()}g.u=d.u;g.n=str(d.n,16)||'Ape';conns.set(g.c.peer,g);roster();return}
    if(!conns.has(g.c.peer))return;if(d.k==='nm'){const v=str(d.n,16).trim()||'Ape';if(v!==g.n){g.n=v;roster()}}else if(d.k==='p'){if(goodPose(d.a)){poses.set(g.u,d.a);H.pose(g.u,d.a);flush()}}else if(d.k==='e'&&d.d&&typeof d.d==='object')route(d.d,g.u,g)}
  function roster(){N.list=[{u:N.me,n:N.name,p:hostId},...[...conns].map(([p,g])=>({u:g.u,n:g.n,p}))];tell({k:'who',l:N.list});H.state('');H.roster(N.list);ring()}
  function fromHost(d){heard=now();if(!d||typeof d!=='object')return;if(d.k==='ps'){for(const q of Array.isArray(d.l)?d.l:[])if(q[0]!==N.me&&goodPose(q[1]))H.pose(q[0],q[1])}
    else if(d.k==='e'){if(d.d&&typeof d.d==='object')H.event(d.d,d.f)}else if(d.k==='who'&&Array.isArray(d.l)){tries=0;N.list=d.l.slice(0,MAX).filter(q=>okId(q.u)).map(q=>({u:q.u,n:str(q.n,16)||'Ape',p:str(q.p,80)}));H.state('');H.roster(N.list);ring()}
    else if(d.k==='full'||d.k==='old'){N.leave();H.state(d.k==='full'?'THAT ROOM IS FULL':'REFRESH THE PAGE. THE GAME WAS UPDATED',true)}}
  // to everyone else, or to one player when d.to is set
  N.send=d=>{if(!N.code)return;if(N.host)route(d,N.me,null);else if(up?.open)up.send({k:'e',d})};
  N.pose=a=>{if(N.host){poses.set(N.me,a);flush()}else if(up?.open)up.send({k:'p',a})};
  setInterval(()=>{if(!N.code)return;const t=now(),slept=t-beat>15000;beat=t;if(slept)return again();if(N.host){tell({k:'ping'});for(const[p,g]of conns)if(t-g.seen>20000){conns.delete(p);poses.delete(g.u);g.c.close();roster()}}else if(up?.open){up.send({k:'ping'});if(t-heard>14000)again()}ring()},3000);
  addEventListener('pagehide',()=>peer?.destroy());
  /* voices go straight from player to player */
  function ring(){for(const[p,q]of calls)if(!N.list.some(w=>w.p===p)){calls.delete(p);q.c.close();H.unstream(q.u)}const s=H.voice();if(!s||!peer?.id)return;for(const w of N.list)if(w.p>peer.id&&!calls.has(w.p)){const c=peer.call(w.p,s);if(c)wire(c,w.u)}}
  function onCall(c){const w=N.list.find(w=>w.p===c.peer),s=H.voice();if(!w||!s)return c.close();calls.get(c.peer)?.c.close();c.answer(s);wire(c,w.u)}
  function wire(c,u){const q={c,u};calls.set(c.peer,q);c.on('stream',s=>{if(calls.get(c.peer)===q&&q.s!==s){q.s=s;H.stream(u,s)}});const end=()=>{if(calls.get(c.peer)===q){calls.delete(c.peer);H.unstream(u)}};c.on('close',end);c.on('error',end);setTimeout(()=>{if(calls.get(c.peer)===q&&!q.s){c.close();end()}},12000)}
  // the mic was turned on (or off) after the calls began
  N.swap=t=>{for(const q of calls.values())for(const s of q.c.peerConnection?.getSenders()||[])if(!s.track||s.track.kind==='audio')s.replaceTrack(t).catch(()=>{});ring()};
  N.ring=ring;return N}

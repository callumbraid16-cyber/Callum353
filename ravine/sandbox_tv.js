// The cinema screen in the Fort's Vue. It starts up saying "firestick v1", then plays YouTube.
// YouTube never lets a game draw its videos, so the real YouTube player sits behind the game's picture and the screen is a hole you see it through.
// That only works on a computer or phone: a headset shows nothing but the game's own drawing.
export function makeTV(X,S){
  const {T,V}=X,SW=10.7,SH=SW*9/16,BOOT=5.2,W={on:false,id:'',list:'',at:0,pl:false,stamp:0,by:'',vol:70,big:false,err:'',open:false},now=()=>performance.now()/1000,el=(t,a={},...k)=>{const e=document.createElement(t);Object.assign(e,a);e.append(...k);return e};
  let root,scr,hole,cv,ct,n=V(),c=V(),ready=false,bootT=-99,shown='',box,fr=null,cur='',live=false,sayT=0,seekT=0,st=-1,dur=0,ct0=0,here=false,vis=false,tones=0,title='',loadT=0,tried=false;
  let past=[];try{past=JSON.parse(localStorage.getItem('ravine-tv')||'[]').filter(q=>/^[\w-]{11}$/.test(q?.v)).slice(0,6)}catch(e){}try{const v=+localStorage.getItem('ravine-tv-vol');if(v>0&&v<=100)W.vol=v}catch(e){}
  const v0=V(),q0=new T.Matrix4();
  W.build=(group,info)=>{if(!info.tv)return;const[x,y,z,r]=info.tv;c.set(x,y,z);n.set(Math.sin(r),0,Math.cos(r));root=new T.Group();root.position.copy(c);root.rotation.y=r;
    const back=new T.Mesh(new T.PlaneGeometry(13.3,6.3),new T.MeshStandardMaterial({color:0x050505,roughness:.9}));cv=document.createElement('canvas');cv.width=1280;cv.height=720;ct=new T.CanvasTexture(cv);ct.colorSpace=T.SRGBColorSpace;ct.anisotropy=4;
    scr=new T.Mesh(new T.PlaneGeometry(SW,SH),new T.MeshBasicMaterial({map:ct,toneMapped:false,fog:false}));scr.position.z=.03;hole=new T.Mesh(scr.geometry,new T.MeshBasicMaterial({color:0,opacity:0,blending:T.NoBlending,toneMapped:false,fog:false}));hole.position.z=.05;hole.visible=false;root.add(back,scr,hole);group.add(root);ready=true;paint()};
  /* ---- what the screen says when YouTube is not on it ---- */
  function flame(g,x,y,s){g.save();g.translate(x,y);g.scale(s,s);for(const[k,col]of[[1,'#ff6a1a'],[.62,'#ffb52e'],[.32,'#fff0b0']]){g.fillStyle=col;g.beginPath();g.moveTo(0,50);g.bezierCurveTo(-46*k,50,-44*k,4,-14*k,50-78*k);g.bezierCurveTo(-10*k,50-52*k,4*k,50-60*k,2*k,50-112*k);g.bezierCurveTo(34*k,50-78*k,50*k,48,0,50);g.fill()}g.restore()}
  function paint(){if(!ready)return;const t=now()-bootT,vr=X.renderer.xr.isPresenting,boot=W.on&&t<BOOT,k=!W.on?'off':boot?'b'+(t*12|0):[W.id,W.list,vr,W.err,live,title].join();if(k===shown)return;shown=k;const g=cv.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,1280,720);g.textAlign='center';g.textBaseline='middle';const say=(s,y,z,col='#fff',w=600)=>{g.fillStyle=col;g.font=`${w} ${z}px Barlow,sans-serif`;g.fillText(s,640,y,1160)};
    if(!W.on)say('SCREEN 1',360,44,'#2c2f31');
    else if(boot){const a=Math.min(1,Math.max(0,t-.5)/.9)*Math.min(1,(BOOT-t)/.35),r=1+.04*Math.sin(t*9);g.globalAlpha=a;const h=g.createRadialGradient(640,330,20,640,330,620);h.addColorStop(0,'#4a1c06');h.addColorStop(1,'#000');g.fillStyle=h;g.fillRect(0,0,1280,720);flame(g,640,220,1.5*r);say('firestick',400,150,'#fff',700);if(t>1.6)say('v1',510,64,'#ff9a3c');if(t>2.4)for(let i=0;i<8;i++){const q=i/8*6.2832,o=((t*8|0)-i+800)%8/8;g.globalAlpha=a*(1-o*.85);g.fillStyle='#fff';g.beginPath();g.arc(640+Math.cos(q)*26,618+Math.sin(q)*26,5,0,6.2832);g.fill()}g.globalAlpha=1}
    else{g.fillStyle='#15191c';g.fillRect(0,0,1280,720);flame(g,86,74,.5);g.textAlign='left';g.fillStyle='#fff';g.font='700 44px Barlow,sans-serif';g.fillText('firestick v1',130,72);g.textAlign='center';
      if(vr){say('YouTube does not work inside VR',310,70);say('Press B or Y, then TV, then Leave VR to watch',410,44,'#b9c4c9')}
      else if(W.err){say(W.err,310,54);say('Pick another one',410,44,'#ffb84a')}
      else if(W.id||W.list){say('YouTube',310,96);say('Loading the video',420,44,'#b9c4c9')}
      else{say('YouTube',300,110);say(X.coarse?'Press TV, then paste a YouTube link':'Press E, then paste a YouTube link',430,50,'#ffb84a')}}ct.needsUpdate=true}
  /* ---- the YouTube player ---- */
  const HOST='https://www.youtube-nocookie.com',cmd=(f,...a)=>{try{fr?.contentWindow?.postMessage(JSON.stringify({event:'command',func:f,args:a,id:1}),HOST)}catch(e){}},pos=()=>Math.max(0,W.at+(W.pl?now()-W.stamp:0));
  const mine=()=>W.by===me();const me=()=>X.party.me||'me';
  function start(){stop();if(!W.id&&!W.list)return;if(!box){box=el('div',{id:'tvBox'});box.style.cssText='position:fixed;inset:0;overflow:hidden';document.body.insertBefore(box,X.renderer.domElement)}cur=W.id+'|'+W.list;const p=new URLSearchParams({autoplay:1,playsinline:1,rel:0,enablejsapi:1,origin:location.origin,start:String(Math.floor(pos()))});if(W.list){p.set('list',W.list);p.set('listType','playlist')}
    fr=el('iframe',{title:'YouTube on the cinema screen',allow:'autoplay; encrypted-media; picture-in-picture; fullscreen',src:HOST+'/embed/'+(W.id||'videoseries')+'?'+p});fr.referrerPolicy='strict-origin-when-cross-origin';fr.style.cssText='position:absolute;transform:translateX(-200vw);left:0;top:0;width:1280px;height:720px;border:0;background:#000;backface-visibility:hidden';fr.onload=()=>{sayT=0;if(!loadT)loadT=now();hello()};loadT=0;tried=false;box.append(fr);live=false;st=-1;dur=0;title='';seekT=now()+6}
  function stop(){fr?.remove();fr=null;cur='';live=false;st=-1;title='';if(hole)hole.visible=false;X.hole(false);W.big=false;if(box){box.style.zIndex='';box.style.background='none'}vis=false}
  const hello=()=>{try{fr?.contentWindow?.postMessage(JSON.stringify({event:'listening',id:1,channel:'widget'}),HOST)}catch(e){}};
  addEventListener('message',e=>{if(!fr||e.source!==fr.contentWindow||e.origin!==HOST)return;let d;try{d=typeof e.data==='string'?JSON.parse(e.data):e.data}catch(x){return}if(!d)return;if(!live){live=true;for(const k of['onError','onStateChange'])cmd('addEventListener',k);cmd('setVolume',W.vol);cmd('unMute');if(!W.pl)cmd('pauseVideo')}
    if(d.event==='onError'){const k=+d.info;W.err=k===101||k===150||k===153?'That video is not allowed in games':k===100?'That video is gone or private':'That video will not play';W.id=W.list='';stop();draw_();return}
    const i=d.info;if(d.event==='onStateChange'||i&&Number.isFinite(i.playerState)){const s=d.event==='onStateChange'?+i:i.playerState;if(s!==st){st=s;
      // someone used YouTube's own buttons in full screen
      if(W.big&&(s===1||s===2)&&W.pl!==(s===1)){own();W.at=Number.isFinite(i?.currentTime)?i.currentTime:ct0;W.pl=s===1;W.stamp=now();tell()}if(s===0&&!W.list&&mine()){W.id='';W.pl=false;W.at=0;tell();stop();draw_()}}}
    if(i&&typeof i==='object'){if(Number.isFinite(i.duration))dur=i.duration;if(Number.isFinite(i.currentTime)){ct0=i.currentTime;sync()}const t=i.videoData?.title;if(typeof t==='string'&&t&&t!==title){title=t.slice(0,90);if(W.id)keep(W.id,title);draw_()}}});
  // everyone keeps to the time of whoever put the video on
  function sync(){if(st!==1||!W.pl||W.list||!(dur>0)||now()<seekT)return;const off=ct0-pos();if(Math.abs(off)<3)return;seekT=now()+8;if(mine()){W.at=ct0;W.stamp=now();tell()}else if(pos()<dur-2)cmd('seekTo',pos(),true)}
  function keep(v,t){past=[{v,t},...past.filter(q=>q.v!==v)].slice(0,6);try{localStorage.setItem('ravine-tv',JSON.stringify(past))}catch(e){}}
  const tell=to=>X.send({t:'xv',...(to?{to}:{}),on:W.on?1:0,v:W.id,l:W.list,p:+pos().toFixed(1),g:W.pl?1:0,b:+Math.min(99,now()-bootT).toFixed(1)});
  W.tell=to=>{if(W.on)tell(to)};
  W.heard=(d,f)=>{if(!ready||typeof d.v!=='string'||typeof d.l!=='string'||d.v&&!/^[\w-]{11}$/.test(d.v)||d.l&&!/^[\w-]{10,64}$/.test(d.l)||!Number.isFinite(d.p)||!Number.isFinite(d.b))return;const was=W.on;W.on=!!d.on;W.by=f;W.err='';W.id=d.v;W.list=d.l;W.at=Math.min(4e5,Math.max(0,d.p));W.stamp=now();const g=!!d.g,ch=g!==W.pl;W.pl=g;if(W.on&&!was){bootT=now()-Math.min(99,Math.max(0,d.b));tones=0}if(!W.on)stop();else if(ch&&cur===W.id+'|'+W.list)cmd(g?'playVideo':'pauseVideo');draw_()};
  /* ---- the buttons ---- */
  const own=()=>{W.by=me();W.err=''};
  W.power=on=>{if(W.on===on)return;own();W.on=on;W.id=W.list='';W.pl=false;W.at=0;if(on){bootT=now();tones=0}else{stop();X.burst(300,2,.2,.8)}tell();draw_()};
  W.play=on=>{if(!W.on||!(W.id||W.list))return;own();W.at=pos();W.pl=on;W.stamp=now();cmd(on?'playVideo':'pauseVideo');tell();draw_()};
  W.skip=s=>{if(!W.id)return;own();W.at=Math.max(0,Math.min(dur?dur-3:4e5,pos()+s));W.stamp=now();cmd('seekTo',W.at,true);seekT=now()+4;tell()};
  W.volume=v=>{W.vol=Math.max(0,Math.min(100,v));cmd('setVolume',W.vol);if(W.vol)cmd('unMute');try{localStorage.setItem('ravine-tv-vol',W.vol)}catch(e){}draw_()};
  W.home=()=>{own();W.id=W.list='';W.pl=false;W.at=0;stop();tell();draw_()};
  // any kind of YouTube link, or just the 11 letters of a video
  W.parse=s=>{s=String(s||'').trim();if(/^[\w-]{11}$/.test(s))return{id:s,list:'',at:0};let u;try{u=new URL(/^https?:/i.test(s)?s:'https://'+s)}catch(e){return null}const h=u.hostname.toLowerCase().replace(/^(www|m|music)\./,'');if(!['youtube.com','youtu.be','youtube-nocookie.com'].includes(h))return null;const P=u.pathname.split('/').filter(Boolean);let id=h==='youtu.be'?P[0]:u.searchParams.get('v')||(['shorts','live','embed','v'].includes(P[0])?P[1]:'');id=/^[\w-]{11}$/.test(id||'')?id:'';let list=u.searchParams.get('list')||'';list=/^[\w-]{10,64}$/.test(list)&&!/^(RD|WL|LL)/.test(list)?list:'';const m=/^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?$/.exec(u.searchParams.get('t')||u.searchParams.get('start')||'');const at=m?(+m[1]||0)*3600+(+m[2]||0)*60+(+m[3]||0):0;return id||list?{id,list,at}:null};
  W.put=s=>{const q=W.parse(s);if(!q)return false;if(!W.on)W.power(true);own();W.id=q.id;W.list=q.list;W.at=q.at;W.pl=true;W.stamp=Math.max(now(),bootT+BOOT);if(q.id)keep(q.id,past.find(a=>a.v===q.id)?.t||'');stop();tell();draw_();return true};
  /* ---- the remote: a panel on a computer or phone ---- */
  let pan,inp,msg,bs={},pastEl;
  function make(){pan=el('section',{id:'tvM',hidden:true});pan.setAttribute('aria-label','TV remote');inp=el('input',{type:'text',id:'tvIn',placeholder:'https://youtu.be/...',autocomplete:'off',spellcheck:false,enterKeyHint:'go'});inp.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter')go();if(e.key==='Escape')W.show(false)});inp.addEventListener('keyup',e=>e.stopPropagation());
    const go=()=>{if(W.put(inp.value)){msg.textContent='';inp.value='';inp.blur()}else msg.textContent='That is not a YouTube link. In YouTube press Share, then Copy link, and paste it here.'},B=(k,t,f)=>bs[k]=el('button',{type:'button',textContent:t,onclick:f});msg=el('p',{id:'tvMsg'});msg.setAttribute('role','status');pastEl=el('div',{className:'tvPast'});const lab=el('label',{htmlFor:'tvIn',textContent:'Paste a YouTube link'}),pg=B('go','Play it',go);pg.className='go';const x=B('x','Close',()=>{W.show(false);X.lock()});
    pan.append(el('h2',{textContent:'firestick v1'}),lab,el('div',{className:'tvRow'},inp,pg),msg,el('div',{className:'grid'},B('pause','Pause',()=>W.play(!W.pl)),B('back','Back 10 s',()=>W.skip(-10)),B('fwd','Forward 10 s',()=>W.skip(10)),B('dn','Quieter',()=>W.volume(W.vol-10)),B('up','Louder',()=>W.volume(W.vol+10)),B('big','Full screen',()=>full(true)),B('home','Stop video',()=>W.home()),B('pow','Turn off',()=>W.power(!W.on))),pastEl,x);document.body.append(pan);
    bs.exit=el('button',{type:'button',id:'tvExit',textContent:'Back to the cinema',hidden:true,onclick:()=>full(false)});document.body.append(bs.exit)}
  function draw_(){shown='';paint();if(!pan||pan.hidden)return;const v=!!(W.id||W.list);for(const k of['pause','back','fwd','big','home'])bs[k].disabled=!v||(k==='back'||k==='fwd')&&!W.id||k==='big'&&!fr;bs.pause.textContent=W.pl||!v?'Pause':'Play';bs.pow.textContent=W.on?'Turn off':'Turn on';bs.dn.disabled=!W.vol;bs.up.disabled=W.vol>99;if(W.err)msg.textContent=W.err+'. Pick another one.';pastEl.replaceChildren(...(past.length?[el('h3',{textContent:'Watched before'})]:[]),...past.map(q=>el('button',{type:'button',textContent:q.t||'Video '+q.v,onclick:()=>{msg.textContent='';W.put(q.v)}})))}
  function full(on){W.big=on&&!!fr;if(bs.exit)bs.exit.hidden=!W.big;if(W.big)W.show(false);place()}
  // the first press turns it on; the remote comes up once it has started
  let auto=false;W.use=()=>{if(!W.on){W.power(true);auto=true}else W.show(true)};W.show=on=>{auto=false;if(on&&!pan)make();if(!pan)return;pan.hidden=!on;W.open=on;if(on){msg.textContent='';X.unlock();draw_();if(!X.coarse)inp.focus()}};
  // put the player exactly where the screen is in the picture
  function place(){if(!box||!fr)return;const D=X.renderer.domElement,w=D.clientWidth||innerWidth,h=D.clientHeight||innerHeight,s=box.style,f=fr.style;if(W.big){s.zIndex=60;s.background='#000';s.perspective='none';f.width='100%';f.height='100%';f.transform='none';hole.visible=false;X.hole(false);return}
    s.zIndex='';s.background='none';f.width='1280px';f.height='720px';const on=vis&&!!loadT&&(live||now()-loadT>2.5)&&!W.err;hole.visible=on;X.hole(on);if(!on)return;
    const F=X.camera.projectionMatrix.elements[5]*h/2;s.perspective=F+'px';s.perspectiveOrigin='50% 50%';X.camera.updateMatrixWorld();hole.updateWorldMatrix(true,false);const m=q0.copy(X.camera.matrixWorld).invert().multiply(hole.matrixWorld).elements,k=SW/1280,e=[m[0]*k,-m[1]*k,m[2]*k,0,-m[4]*k,m[5]*k,-m[6]*k,0,m[8],-m[9],m[10],0,m[12],-m[13],m[14],1];
    f.transform=`translate(${w/2-640}px,${h/2-360}px) translateZ(${F}px) matrix3d(${e.map(v=>+v.toFixed(7)).join()})`}
  W.place=place;
  Object.defineProperty(W,'inside',{get:()=>{if(!ready)return false;v0.copy(X.head).x-=X.FX;v0.sub(c);const d=v0.dot(n),a=v0.x*n.z-v0.z*n.x;return d>-.2&&d<25.3&&Math.abs(a)<9.8&&v0.y<4.8}});
  // looking at the screen from inside the hall
  W.seen=()=>{if(!W.inside)return false;X.dir(v0);return v0.dot(n)<-.6};
  W.row=()=>['TV',W.on?[['Turn off',()=>W.power(false)],...(W.id||W.list?[[W.pl?'Pause':'Play',()=>W.play(!W.pl)],['Stop video',()=>W.home()]]:[]),...(X.renderer.xr.isPresenting?[['Leave VR to watch',()=>X.renderer.xr.getSession()?.end()]]:[['Remote',()=>{S.show(false);W.show(true)}]])]:[['Turn on',()=>W.power(true)]]];
  W.tick=()=>{if(!ready)return;const t=now()-bootT;if(auto&&t>BOOT){auto=false;if(W.on&&W.inside&&!X.renderer.xr.isPresenting&&!S.open&&!(W.id||W.list))W.show(true)}if(W.on&&t<BOOT&&W.inside){const N=[[.6,196],[.95,294],[1.3,392],[1.65,587]];while(tones<4&&t>N[tones][0])X.burst(N[tones++][1],14,.7,2.2)}paint();
    const i=W.inside,xr=X.renderer.xr.isPresenting;if(i!==here){here=i;if(!i){full(false);W.show(false)}}const want=W.on&&t>BOOT&&(W.id||W.list)&&i&&!xr;vis=!!want;
    if(want&&cur!==W.id+'|'+W.list){start();draw_()}else if(!want&&fr){stop();draw_()}if(fr&&!live&&(sayT-=1)<0){sayT=20;hello()}
    // YouTube has not started by itself (an iPhone wants a tap, or it has something to say): bring its own player to the front so it can be pressed
    if(fr&&vis&&W.pl&&!tried&&loadT&&now()-loadT>6){tried=true;if(st!==1&&st!==3){full(true);X.note('Press play on the video, then Back to the cinema.',6)}}place()};
  W.off=()=>{if(!ready)return;stop();W.show(false);if(bs.exit)bs.exit.hidden=true;W.on=false;W.id=W.list='';W.pl=false;here=false;shown=''};
  W.dbg={get fr(){return fr},pos,get live(){return live},get st(){return st},scr:()=>scr};
  return W}

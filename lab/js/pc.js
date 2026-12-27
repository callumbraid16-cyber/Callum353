// The computer in front of you when you start: ROOM, NAME and COLOR, on a keyboard you press with your fingers.
// On a keyboard and mouse, click the screen to type; on a phone, tap the keys.
import {T,V,scene,screen,lit,inVR} from './core.js';import {world} from './world.js';import {P,VR} from './player.js';import {play} from './audio.js';
import {mine,save,ui} from './state.js';import {party,join,leave,rename,me} from './party.js';import {paint} from './apes.js';
export const pc={tab:'ROOM',on:false,text:{ROOM:'',NAME:'',COLOR:'',SHOP:''}};let S=null,msg='',dirty=true,K=[],caps=null,capP=null,base=null,pad=null,t=0,cur=0;
// what coins buy. mine.own keeps the letters of what you have
export const GEAR=[['L','Bright light',60,'A stronger flashlight'],['P','Big pockets',120,'Carry 6 loot instead of 3'],['S','Fast shoes',150,'Move 10 percent faster'],['J','Spring soles',150,'Jump higher'],['M','Loot magnet',200,'Grab loot from further away']],SHOP=GEAR.map(q=>[q[0],q[1].toUpperCase(),q[2],q[3].toUpperCase()]),owns=k=>(mine.own||'').includes(k);
const ROWS=['1234567890','QWERTYUIOP','ASDFGHJKL','ZXCVBNM'],PIT=.068,SZ=.06;
export function build(){const[x,y,z]=world.spots.computer;S=screen(.84,.58,840);S.m.position.set(x,1.175,z-.115);scene.add(S.m);
  pad=new T.Group();pad.position.set(x,y+.035,z+.23);pad.rotation.x=.14;scene.add(pad);
  // the keys: name, middle, width
  ROWS.forEach((r,j)=>[...r].forEach((c,i)=>K.push({c,x:-.42+i*PIT+j*.018,z:-.1+j*PIT,w:SZ})));K.push({c:'DEL',x:-.42+10.35*PIT,z:-.1,w:.1},{c:'ENTER',x:-.42+9.75*PIT+.036,z:-.1+2*PIT,w:.17,col:'#2f7d4c'});
  ['ROOM','NAME','COLOR','LEAVE'].forEach((c,j)=>K.push({c,x:.395+.03,z:-.1+j*PIT,w:.125,col:j<3?'#24476f':'#8b2a22'}));
  K.push({c:'SHOP',x:.25,z:-.1+3*PIT,w:.125,col:'#7a5a12'});
  const slab=new T.Mesh(new T.BoxGeometry(1.0,.03,.32),lit(new T.MeshStandardMaterial({color:0x6e695c,roughness:.6})));slab.position.set(.03,-.008,0);pad.add(slab);
  const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d'),pos=[],uv=[],nor=[],idx=[];g.textAlign='center';g.textBaseline='middle';
  K.forEach((k,n)=>{const cx=n%10,cy=Math.floor(n/10),X=cx*102.4,Y=cy*102.4;k.n=n;g.fillStyle=k.col||'#d6d1c1';g.fillRect(X,Y,102.4,102.4);g.fillStyle=k.col?'#fff':'#1d1c19';g.font=`700 ${k.c.length>1?(k.c.length>4?25:30):62}px "Share Tech Mono",monospace`;g.fillText(k.c,X+51,Y+53);
    const W=k.w/2,H=SZ/2,b=.007,q=pos.length/3,h0=.008,h1=.03,A=[[-W,h0,-H],[W,h0,-H],[W,h0,H],[-W,h0,H],[-W+b,h1,-H+b],[W-b,h1,-H+b],[W-b,h1,H-b],[-W+b,h1,H-b]],U=(x,z)=>[(X+8+(x/k.w+.5)*86)/1024,1-(Y+8+(z/SZ+.5)*86)/512];
    const F=[[7,6,5,4,0,1,0],[3,2,6,7,0,.4,.9],[1,0,4,5,0,.4,-.9],[2,1,5,6,.9,.4,0],[0,3,7,4,-.9,.4,0]];for(const[a,b2,c2,d,nx,ny,nz]of F){const s=pos.length/3;for(const i of[a,b2,c2,d]){pos.push(k.x+A[i][0],A[i][1],k.z+A[i][2]);nor.push(nx,ny,nz);uv.push(...U(A[i][0],A[i][2]))}idx.push(s,s+1,s+2,s,s+2,s+3)}k.from=q;k.to=pos.length/3;k.down=0});
  const G=new T.BufferGeometry();capP=new T.BufferAttribute(new Float32Array(pos),3);base=new Float32Array(pos);G.setAttribute('position',capP);G.setAttribute('normal',new T.Float32BufferAttribute(nor,3));G.setAttribute('uv',new T.Float32BufferAttribute(uv,2));G.setIndex(idx);const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;
  caps=new T.Mesh(G,lit(new T.MeshStandardMaterial({map:tx,roughness:.5})));pad.add(caps);for(const m of[slab,caps])m.material.userData.amb.value.setRGB(.34,.42,.38);pad.updateMatrixWorld(true)}
const say=s=>{msg=s;dirty=true};party.changed=()=>{dirty=true;if(party.status)say(party.status);else if(party.on)say('YOU ARE IN ROOM '+party.code)};
export async function press(c){const k=K.find(k=>k.c===c);if(k)k.down=.14;play('key',{p:pad.position,g:.5});const T_=pc.text,tab=pc.tab;dirty=true;
  if(c==='ROOM'||c==='NAME'||c==='COLOR'||c==='SHOP'){pc.tab=c;msg=c==='ROOM'&&party.on?'YOU ARE IN ROOM '+party.code:'';return}
  if(c==='LEAVE'){if(party.code){leave();say('YOU LEFT THE ROOM')}return}
  if(tab==='SHOP'){const q=SHOP[+c-1];if(!q)return say('PRESS 1 TO 5 TO BUY');if(owns(q[0]))return say('YOU HAVE THAT');if((mine.coins||0)<q[2])return say('YOU NEED '+(q[2]-(mine.coins||0))+' MORE COINS');mine.coins-=q[2];mine.own=(mine.own||'')+q[0];save();play('coins',{g:.5});return say(q[1]+' IS YOURS')}
  if(c==='DEL'){T_[tab]=T_[tab].slice(0,-1);return}
  if(c==='ENTER'){const v=T_[tab];
    if(tab==='ROOM'){if(party.code===v&&v)return say('YOU ARE ALREADY IN '+v);say('CONNECTING...');const e=await join(v);if(e)say(e)}
    else if(tab==='NAME'){if(!v)return say('TYPE A NAME FIRST');mine.name=v;save();rename();T_.NAME='';say('YOUR NAME IS '+v)}
    else{if(v.length<3)return say('TYPE 3 NUMBERS, 0 TO 9');mine.fur=v;save();paint();me();T_.COLOR='';say('LOOKING GOOD')}return}
  if(tab==='COLOR'){if(/\d/.test(c)&&T_.COLOR.length<3)T_.COLOR+=c;else if(!/\d/.test(c))say('NUMBERS ONLY, 0 TO 9')}else if(T_[tab].length<10)T_[tab]+=c}
export function key(e){if(e.key==='Escape'){pc.on=false;return}const c=e.key==='Backspace'?'DEL':e.key==='Enter'?'ENTER':e.key.length===1?e.key.toUpperCase():'';if(e.key==='Tab')return press({ROOM:'NAME',NAME:'COLOR',COLOR:'SHOP',SHOP:'ROOM'}[pc.tab]);if(c&&K.some(k=>k.c===c))press(c)}
/* a click or a tap: on a key, press it. On the screen, start typing. Says whether it hit the computer */
const rc=new T.Raycaster();export function click(o,d){rc.set(o,d);rc.far=3.6;const h=rc.intersectObjects([caps,S.m],false)[0];if(!h)return false;if(h.object===caps){const p=pad.worldToLocal(h.point.clone()),k=K.find(k=>Math.abs(p.x-k.x)<k.w/2+.004&&Math.abs(p.z-k.z)<SZ/2+.004);if(k)press(k.c);return true}return'screen'}
export const lookingAt=(o,d)=>{rc.set(o,d);rc.far=3.6;return rc.intersectObjects([caps,S.m],false).length>0};
const tip=V(),was=[0,0];
export function tick(dt){t+=dt;for(const k of K)if(k.down>0||k.was){k.down-=dt;const y=k.down>0?-.011:0;k.was=k.down>0;for(let i=k.from;i<k.to;i++)capP.array[i*3+1]=base[i*3+1]+y;capP.needsUpdate=true}
  if(inVR())for(const s of[0,1]){const p=VR.tip(s);if(!p)continue;pad.worldToLocal(tip.copy(p));if((was[s]-=dt)<0&&tip.y<.036&&tip.y>-.07){const k=K.find(k=>Math.abs(tip.x-k.x)<k.w/2&&Math.abs(tip.z-k.z)<SZ/2);if(k){was[s]=.26;press(k.c);VR.buzz(s,.6,25)}}if(tip.y>.05)was[s]=Math.min(was[s],.03)}
  const c=t%1<.55?1:0;if(c!==cur){cur=c;dirty=true}if(dirty){dirty=false;draw()}}
function draw(){S.draw((g,W,H)=>{g.fillStyle='#04140d';g.fillRect(0,0,W,H);const F=n=>g.font=`${n}px "Share Tech Mono",monospace`,G='#7dffb0',D='#3c9c69';g.textBaseline='alphabetic';g.textAlign='left';
  ['ROOM','NAME','COLOR','SHOP'].forEach((n,i)=>{const on=pc.tab===n;if(on){g.fillStyle=G;g.fillRect(36+i*156,30,142,58)}else{g.strokeStyle=D;g.lineWidth=3;g.strokeRect(37+i*156,31,140,56)}g.fillStyle=on?'#04140d':G;F(38);g.textAlign='center';g.fillText(n,107+i*156,73)});g.textAlign='right';g.fillStyle=G;F(30);g.fillText((mine.coins||0)+' COINS',W-30,70,140);g.textAlign='left';
  const v=pc.text[pc.tab],C=cur?'_':' ';g.fillStyle=G;
  if(pc.tab==='ROOM'){F(32);g.fillText('TYPE A CODE, THEN PRESS ENTER.',36,150);g.fillText('FRIENDS TYPE THE SAME CODE.',36,190);F(78);g.fillText('> '+v+C,36,288);F(28);const L=party.list;if(L.length){g.fillStyle=D;g.fillText('ROOM '+party.code+'  '+L.length+'/8',36,352);g.fillStyle=G;L.forEach((q,i)=>g.fillText(q.n,36+(i%4)*196,394+Math.floor(i/4)*36,186))}else{g.fillStyle=D;g.fillText('PLAYING ALONE',36,352)}}
  else if(pc.tab==='SHOP'){SHOP.forEach((q,i)=>{const y=140+i*70,o=owns(q[0]);F(35);g.fillStyle=o?D:G;g.fillText((i+1)+'  '+q[1],36,y);g.textAlign='right';g.fillText(o?'YOURS':q[2]+' COINS',W-36,y);g.textAlign='left';g.fillStyle=D;F(23);g.fillText(q[3],80,y+27)})}
  else if(pc.tab==='NAME'){F(32);g.fillText('YOUR NAME: '+mine.name,36,160);F(78);g.fillText('> '+v+C,36,288)}
  else{F(32);g.fillText('3 NUMBERS, 0 TO 9: RED GREEN BLUE',36,160);F(78);g.fillText('> '+v.split('').join(' ')+C,36,288);const s=v.length===3?v:mine.fur;g.fillStyle=`rgb(${[...s].map(d=>d/9*255|0)})`;g.fillRect(W-216,210,180,120);g.strokeStyle=G;g.lineWidth=3;g.strokeRect(W-216,210,180,120)}
  g.fillStyle=pc.on?'#ffd27a':G;F(32);g.fillText(msg||(pc.on?'TYPE NOW. ESC WHEN DONE.':'READY.'),36,H-44,W-72);
  g.fillStyle='rgba(0,0,0,.2)';for(let y=0;y<H;y+=4)g.fillRect(0,y,W,2)})}
export const redraw=()=>dirty=true;

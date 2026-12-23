// Builds the lab, where you spawn after the tutorial: node build_lab.mjs  ->  ../lab.glb
// Light groups: 0 steady ceiling lights, 1 the broken one, 2 the ring, 3 red alarm lamps, 4 (green) specimen tanks
import {T,log,R,rr,V,mix,mat,vtx,box,Q,beam,tube,rope,lanterns,disc,blob,sign,save} from './kit.mjs';
const W=8,E=18,D=6,H=4.4,q0=Q(),S=(m,x,y,z,a,b,c,o={})=>box(m,V(x,y,z),V(a,b,c),q0,{tint:1,...o}),light=(x,y,z,g,i)=>lanterns.push({p:[x,y,z],g,i,h:0});
// a flat surface cut into small squares, so the baked light has somewhere to land
function sheet(m,o,u,v,s=2,step=.27,tint=()=>1){m=mat(m);const n=V().crossVectors(u,v).normalize(),U=u.length(),X=v.length(),a=Math.max(1,Math.round(U/step)),b=Math.max(1,Math.round(X/step)),base=m.P.length/3;for(let j=0;j<=b;j++)for(let i=0;i<=a;i++){const p=o.clone().addScaledVector(u,i/a).addScaledVector(v,j/b);vtx(m,p,n,i/a*U/s,j/b*X/s,tint(p))}for(let j=0;j<b;j++)for(let i=0;i<a;i++){const k=base+j*(a+1)+i;m.I.push(k,k+1,k+a+2,k,k+a+2,k+a+1)}}
const grime=p=>rr(.86,1)*(p.y<.4?.72:1);
// the first room is x -8 to 8; the sector hall carries on from there to x = 18
const LEN=W+E,MID=(E-W)/2;
sheet('tile',V(-W,0,D),V(LEN,0,0),V(0,0,-2*D),2);
sheet('panel',V(-W,0,-D),V(LEN,0,0),V(0,H,0),2.2,.27,grime);sheet('panel',V(E,0,D),V(-LEN,0,0),V(0,H,0),2.2,.27,grime);sheet('panel',V(-W,0,D),V(0,0,-2*D),V(0,H,0),2.2,.27,grime);sheet('panel',V(E,0,-D),V(0,0,2*D),V(0,H,0),2.2,.27,grime);
sheet('concrete',V(-W,H,-D),V(LEN,0,0),V(0,0,2*D),2.6,.4,()=>.7);
// solid backs, so nobody can slip through the thin walls
S('steel',-W-.3,H/2,0,.56,H+1,2*D+1);S('steel',E+.3,H/2,0,.56,H+1,2*D+1);for(const s of[-1,1])S('steel',MID,H/2,s*(D+.3),LEN+1,H+1,.56);S('steel',MID,-.3,0,LEN+1,.56,2*D+1);S('steel',MID,H+.3,0,LEN+1,.56,2*D+1);
for(const s of[-1,1])for(let i=0;i<13;i++)S('steel',-7+i*2,.09,s*(D-.03),1.98,.18,.06);for(let i=0;i<6;i++)for(const x of[-W+.03,E-.03])S('steel',x,.09,-5+i*2,.06,.18,1.98);
for(const x of[-5.4,0,5.4,11,15.4]){for(let i=0;i<12;i++)S('steel',x,H-.14,-5.5+i,.2,.28,1)}
// the way through to the hall: two thick posts, a beam with a sign on it, and a track in the floor
for(const s of[-1,1]){S('steel',W,H/2,s*4.75,.5,H,.5);S('steel',W,H/2,s*5.6,.24,H,.8);for(const k of[.5,1.0])S('hazard',W-.01,k,s*4.75,.54,.16,.54);S('glow2',W-.27,2.2,s*4.75,.02,2.2,.05);S('glow2',W+.27,2.2,s*4.75,.02,2.2,.05);light(W-.6,2.2,s*4.4,2,.3);light(W+.6,2.2,s*4.4,2,.3)}S('steel',W,H-.42,0,.42,.84,9.2);for(const s of[-1,1])S('hazard',W+s*.215,H-.82,0,.02,.07,9);
for(const s of[-1,1])for(let i=0;i<14;i++)S('hazard',5.6+i*.5,.007,s*1.15,.36,.01,.07);
// pipes and cables you can grab
for(const[z,y,r]of[[-2.1,3.75,.09],[-1.75,3.78,.06],[2.6,3.7,.11]]){tube('steel',[...Array(33)].map((_,i)=>V(-W+i*.5,y,z)),(i)=>r*(i%8===4?1.35:1),10,{cap:false});for(const x of[-6,-2,2,6])S('metal',x,(y+H)/2,z,.03,H-y,.03)}
for(let i=0;i<5;i++)rope(V(-5.4+rr(-.1,.1),H-.3,-4+i*1.9),V(0,H-.3,-4.6+i*1.7),rr(.1,.3),.014,14);rope(V(3.2,H-.02,1.2),V(3.5,2.5,1.1),0,.012,6);
// ceiling lights
const tubeLight=(x,z,g,i,tilt=0)=>{const q=Q(0,0,tilt),y=H-.36-Math.abs(tilt)*.9;box('steel',V(x,y+.06,z),V(1.7,.06,.34),q);for(const s of[-.08,.08])box('glow'+g,V(x,y+.01,z+s),V(1.55,.04,.045),q);for(const s of[-.55,0,.55])light(x+s,y-.12,z,g,i/3);for(const s of[-.7,.7])S('metal',x+s,H-.17,z,.02,.36,.02)};
tubeLight(-2.7,.4,0,2.6);tubeLight(2.7,-.6,1,2.6,.1);tubeLight(-5.9,-4.3,0,1.3);tubeLight(5.6,3.7,0,2.2);tubeLight(-3.6,4.1,0,1.4);
light(-2.7,1.6,.4,0,.5);light(3.5,1.7,1.5,0,.45);light(0,2.2,3.5,0,.4); // bounced light
/* ---------- the ring: step in to play ---------- */
const RING=V(0,1.62,-4.1),RR=1.42;{disc('steel',V(0,.13,-4.1),1.9);tube('hazard',[V(0,0,-4.1),V(0,.07,-4.1),V(0,.13,-4.1)],()=>1.9,48,{cap:false});
  const arc=(r,dz=0,k=56)=>[...Array(k+1)].map((_,i)=>{const a=i/k*6.28318;return V(Math.sin(a)*r,RING.y-Math.cos(a)*r,RING.z+dz)});
  tube('metal',arc(RR+.17),i=>i%7===0?.17:.12,12,{cap:false});for(const z of[-.13,.13])tube('glow2',arc(RR+.03,z),()=>.022,6,{cap:false});
  for(let i=1;i<8;i++){const a=i/8*6.28318;box('steel',V(Math.sin(a)*(RR+.24),RING.y-Math.cos(a)*(RR+.24),RING.z),V(.42,.2,.42),Q(0,0,a-Math.PI/2+Math.PI/2));box('hazard',V(Math.sin(a)*(RR+.36),RING.y-Math.cos(a)*(RR+.36),RING.z),V(.44,.03,.44),Q(0,0,a))}
  for(const s of[-1,1]){beam('steel',V(s*2.1,0,-4.5),V(s*1.55,2.2,-4.2),.16);S('steel',s*2.35,.5,-5.2,.6,1,.6);S('glow2',s*2.35,.72,-4.895,.36,.05,.012);S('glow2',s*2.35,.6,-4.895,.22,.05,.012);tube('rope',[V(s*2.35,.95,-5),V(s*2.2,1.7,-5.2),V(s*1.75,2.3,-4.7),V(s*1.4,2.7,-4.2)],()=>.04,7,{cap:false});tube('rope',[V(s*2.5,.06,-4.9),V(s*3.1,.05,-4.2),V(s*3.6,.05,-4.9),V(s*3.7,.06,-5.9)],()=>.045,7,{cap:false})}
  for(let i=0;i<10;i++){const a=i/10*6.28318;light(Math.sin(a)*RR*.8,Math.max(.4,RING.y-Math.cos(a)*RR*.8),RING.z+(i%2?.35:-.35),2,.34)}
  sign(V(0,H-.62,-D+.25),V(0,0,1),3,1.0,'labsigns')}
/* ---------- specimen tanks ---------- */
const TANKS=[];for(const[z,full]of[[-2.3,1],[0,0],[2.3,1]]){const x=-6.75,c=(y)=>V(x,y,z);tube('steel',[c(0),c(.2),c(.42)],i=>[.72,.72,.62][i],28);tube('steel',[c(2.55),c(2.7),c(2.95)],i=>[.62,.7,.6][i],28);tube('steel',[c(2.95),c(3.5),V(x-.3,3.9,z),V(x-1.2,4,z)],()=>.13,10,{cap:false});
  TANKS.push([x,.42,z,2.13,full]);
  if(full){tube('glass',[c(.42),c(1.5),c(2.55)],()=>.56,28,{cap:false});for(const y of[.75,1.5,2.2])for(const[a,b]of[[.75,0],[0,.75],[0,-.75]])light(x+a,y,z+b,4,.17);}
  else{const g=mat('glass'),tri=(a,b,c)=>{const n=V().subVectors(b,a).cross(V().subVectors(c,a)).normalize(),k=[a,b,c].map(p=>vtx(g,p,n,0,0,1));g.I.push(...k)},rim=a=>{const f=Math.max(0,Math.cos(a-2.95));return .1+1.35*f*f},P=(a,y)=>V(x+Math.cos(a)*.56,.42+y,z+Math.sin(a)*.56);
    for(let i=0;i<30;i++){const a=i/30*6.28318,b=(i+1)/30*6.28318,h=rim(a)*rr(.55,1),h2=rim(b)*rr(.55,1),m=(a+b)/2,t=Math.max(h,h2)*rr(1,1.55);tri(P(a,0),P(b,0),P(b,h2*.55));tri(P(a,0),P(b,h2*.55),P(a,h*.55));tri(P(a,h*.55),P(b,h2*.55),P(m+rr(-.07,.07),t))}
    for(let i=0;i<60;i++){const r=.7+1.7*Math.pow(R(),1.4),a=rr(-1.25,1.25),c=V(x+Math.cos(a)*r,.008+R()*.01,z+Math.sin(a)*r),k=rr(.03,.15),t=R()*6.28;tri(...[0,1,2].map(q=>c.clone().add(V(Math.cos(t+q*2.1+rr(-.5,.5))*k*rr(.4,1.2),rr(0,.012),Math.sin(t+q*2.1+rr(-.5,.5))*k*rr(.4,1.2)))))}
    for(let i=0;i<7;i++){const s=i%2?1:-1,px=x+1.1+i*.46,pz=z+s*.13+i*.12;blob('cloth',V(px,.006,pz),V(.1,.006,.065),Q(-.25),10,5,.25);for(let t=0;t<4;t++)blob('cloth',V(px+.12,.006,pz+(t-1.5)*.04),V(.035,.005,.014),Q(-.25),8,4,.25)}}} // wet prints leading out of the broken one
/* ---------- the sector doors ---------- */
// all of them stand open: the leaves have slid back into the frame and a portal fills the gap (made in index.html). a = which way the door faces
const DOORS=[[2,12,-D,0,4],[7,15.8,-D,0,2],[3,E,-3.7,-Math.PI/2,2],[4,E,1.1,-Math.PI/2,3],[5,12,D,Math.PI,2],[6,15.8,D,Math.PI,2]].map(([n,x,z,a,g])=>{const q=Q(a),at=(u,y,d)=>V(u,y,d).applyQuaternion(q).add(V(x,0,z)),b=(m,u,y,d,w,h,t,o={})=>box(m,at(u,y,d),V(w,h,t),q,{tint:1,...o}),gl=g===3?'glow3':'glow2';
  for(const s of[-1,1]){b('hazard',s*1.35,1.4,.11,.22,2.8,.28);for(let i=0;i<3;i++)b('steel',s*1.2,.45+i*.88,.16,.09,.84,.1,{tint:rr(.8,1.1)});b(gl,s*1.25,1.4,.26,.02,2.6,.015)}b('hazard',0,2.86,.11,2.92,.2,.28);{const p=at(0,3.12,.22);blob(gl,p,V(.08,.07,.08),q0,12,8)}b('steel',0,3.12,.12,.3,.24,.08);
  for(const s of[-.8,0,.8]){const p=at(s,1.5,.56);light(p.x,p.y,p.z,g,.35)}{const p=at(0,3.05,.5);light(p.x,p.y,p.z,g,g===3?.9:.4)}const p=at(0,1.4,.16);return[n,p.x,p.y,p.z,a,2.5,2.76]});
// the board next to Sector 4 where you choose the map (its face is made in index.html)
const HUNT=[E-.12,1.62,4.25,-Math.PI/2,2.3,1.72];S('steel',E-.05,1.62,4.25,.1,1.9,2.48);S('hazard',E-.07,.6,4.25,.14,.06,2.48);S('hazard',E-.07,2.62,4.25,.14,.06,2.48);light(E-.7,1.7,4.25,0,.5);
// lamps in the hall, and a few things left lying about
tubeLight(12,-2.6,0,2.4);tubeLight(12,2.8,0,2.2);tubeLight(16.4,-.6,0,2.0,-.08);light(12.5,1.7,0,0,.6);light(16,2,4,0,.35);
{for(let i=0;i<3;i++){tube('steel',[V(13.4,.02,-.1),V(13.4,.1,-.1)],()=>.86-i*.02,28)}tube('steel',[V(13.4,.1,-.1),V(13.4,.55,-.1),V(13.4,.82,-.1)],i=>[.42,.34,.62][i],24);disc('metal',V(13.4,.82,-.1),.62);tube('glow2',[...Array(33)].map((_,i)=>V(13.4+Math.sin(i/32*6.28318)*.56,.835,-.1+Math.cos(i/32*6.28318)*.56)),()=>.012,6,{cap:false});light(13.4,1.3,-.1,2,.5)} // a round table with a glowing rim
for(const[x,z]of[[9.2,-5.45],[9.75,-5.5]]){S('steel',x,1.0,z,.5,2.0,.5,{tint:rr(.8,1.15)});for(let k=0;k<4;k++)S('metal',x,1.75-k*.05,z+.255,.26,.014,.012);S('metal',x+.17,1.05,z+.26,.03,.12,.03)}
rope(V(9.2,H-.3,-4.4),V(17.6,H-.3,-3.6),.25,.014,16);rope(V(9.4,H-.3,4.2),V(17.6,H-.3,4.9),.3,.014,16);
/* ---------- the catwalk and crates: something to climb ---------- */
{const y=2.05;for(let i=0;i<14;i++)S('steel',-7.72+i*.5,y,5.1,.47,.05,1.7,{tint:rr(.85,1.1)});for(const z of[4.27,5.93])for(let i=0;i<7;i++)S('metal',-7.5+i,y-.07,z,1,.12,.06);for(const x of[-7.8,-4.6,-1.2]){S('metal',x,y/2,4.3,.09,y,.09);S('metal',x,y+.5,4.28,.05,1,.05)}tube('metal',[...Array(14)].map((_,i)=>V(-7.8+i*.508,y+1,4.28)),()=>.03,8);tube('metal',[...Array(14)].map((_,i)=>V(-7.8+i*.508,y+.55,4.28)),()=>.018,6);
  const crate=(x,z,s,y=0,r=0,m='wood')=>{const q=Q(r),o=V(x,y,z),h=s/2;box(m,o.clone().add(V(0,h,0)),V(s-.05,s-.05,s-.05),q,{tint:.6});for(const u of[-1,1])for(const v of[-1,1]){box(m,V(0,h+u*(h-.04),v*h).applyQuaternion(q).add(o),V(s+.03,.08,.03),q);box(m,V(v*h,h+u*(h-.04),0).applyQuaternion(q).add(o),V(s+.03,.08,.03),q.clone().multiply(Q(1.5708)))}};
  crate(.85,5.2,.62,0,.05);crate(-.05,5.25,1.05,0,-.04);crate(-.62,5.3,.5,1.05,.2);crate(.1,5.25,.45,1.05,.5);crate(6.9,5.1,.9,0,.2);crate(6.95,5.15,.55,.9,-.2);crate(5.9,5.4,.5,0,.4);crate(9.1,5.2,.95,0,.12);crate(9.15,5.25,.6,.95,-.3);crate(9.95,5.4,.5,0,.5)}
// the bed you were put on, and a desk with the big screen above it
{const x=3.6,z=5.1;S('steel',x,.52,z,2.1,.05,.85);S('paint',x,.6,z,2.0,.12,.78);blob('paint',V(x+.75,.72,z),V(.24,.09,.3),q0,16,10,1,.6);for(const a of[-.95,.95])for(const b of[-.36,.36])S('metal',x+a,.27,z+b,.045,.5,.045);for(const s of[-1,1])S('metal',x+s*1.03,.85,z,.04,.6,.8);for(let i=0;i<5;i++)blob('cloth',V(x-.6+i*.26,.68,z+.05),V(.17,.045+.02*(i%2),.36),q0,14,8,1.2,.6)}
{S('steel',4.3,.76,-5.5,2.4,.06,.8);for(const a of[-1.1,1.1])for(const b of[-.32,.32])S('metal',4.3+a,.38,-5.5+b,.05,.76,.05);S('metal',4.3,.82,-5.35,.5,.03,.17);for(let i=0;i<3;i++)S('paint',5.1+rr(-.05,.05),.8+i*.005,-5.4+rr(-.05,.05),.21,.004,.29);tube('metal',[V(3.5,.79,-5.3),V(3.5,.9,-5.3)],()=>.042,12);S('metal',4.3,2.0,-5.93,2.24,1.32,.1);light(4.3,1.9,-5.3,0,.35)}
sign(V(-2.9,1.75,-D+.03),V(0,0,1),2,1.5,'labsigns');
for(let i=0;i<4;i++){const x=-4.9-i*.52;S('steel',x,1.0,-5.72,.5,2.0,.5,{tint:rr(.8,1.15)});for(let k=0;k<4;k++)S('metal',x,1.75-k*.05,-5.465,.26,.014,.012);S('metal',x+.17,1.05,-5.46,.03,.12,.03)} // lockers
/* ---------- the computer: its keys and screen are made in index.html ---------- */
const PC=[3.4,-1.2,-.427];{const q=Q(PC[2]),at=(x,y,z)=>V(x,y,z).applyQuaternion(q).add(V(PC[0],0,PC[1])),b=(m,x,y,z,a,c,d,rx=0,t=1)=>box(m,at(x,y,z),V(a,c,d),q.clone().multiply(new T.Quaternion().setFromAxisAngle(V(1,0,0),rx)),{tint:t});
  b('steel',0,.05,-.05,.8,.1,.62);b('steel',0,.36,-.1,.62,.58,.42,0,.85);b('hazard',0,.12,.262,.8,.03,.01);for(let i=0;i<5;i++)b('metal',0,.24+i*.06,.115,.4,.014,.012);
  b('steel',0,.7,.13,.94,.07,.5,.3);b('steel',0,.72,-.2,.94,.14,.34,0,.9);b('paint',0,1.13,-.24,.74,.6,.3,-.08,.62);b('paint',0,1.11,-.44,.5,.42,.22,-.08,.5);b('metal',0,.82,-.22,.34,.06,.26);
  for(const s of[-1,1]){b('paint',s*.35,1.13,-.075,.05,.6,.06,-.08,.7);b('paint',0,1.125+s*.275,-.075-s*.02,.74,.05,.06,-.08,.7)}
  tube('rope',[at(.2,.95,-.52),at(.3,.5,-.6),at(.25,.06,-.6),at(.6,.03,-1.3),at(.3,.04,-2.1)],()=>.022,7,{cap:false});const l=at(0,1.15,.35);light(l.x,l.y,l.z,4,.2)}
/* ---------- the owner's room: it stands apart behind the hall, and only the portal leads there ---------- */
const O=[10.5,18.5,9,16],OC=[14.5,12.5];{const[a,b,c,d]=O,w=b-a,l=d-c,[x,z]=OC;sheet('tile',V(a,0,d),V(w,0,0),V(0,0,-l),2);sheet('panel',V(a,0,c),V(w,0,0),V(0,H,0),2.2,.27,grime);sheet('panel',V(b,0,d),V(-w,0,0),V(0,H,0),2.2,.27,grime);sheet('panel',V(a,0,d),V(0,0,-l),V(0,H,0),2.2,.27,grime);sheet('panel',V(b,0,c),V(0,0,l),V(0,H,0),2.2,.27,grime);sheet('concrete',V(a,H,c),V(w,0,0),V(0,0,l),2.6,.4,()=>.7);
  S('steel',a-.3,H/2,z,.56,H+1,l+1);S('steel',b+.3,H/2,z,.56,H+1,l+1);S('steel',x,H/2,c-.3,w+1,H+1,.56);S('steel',x,H/2,d+.3,w+1,H+1,.56);S('steel',x,-.3,z,w+1,.56,l+1);S('steel',x,H+.3,z,w+1,.56,l+1);
  for(const s of[-1,1]){S('hazard',x+s*(w/2-.02),.1,z,.05,.2,l);S('hazard',x+s*(w/2-.02),3.5,z,.05,.07,l);S('hazard',x+s*1.32,1.4,c+.1,.2,2.8,.24)}for(const q of[c+.02,d-.02])S('hazard',x,3.5,q,w,.07,.05);S('hazard',x,.1,d-.02,w,.2,.05);S('hazard',x,2.86,c+.1,2.84,.2,.24);
  S('steel',x,1.33,d-.05,3.8,2.2,.1);S('hazard',x,2.46,d-.07,3.8,.07,.16);S('steel',b-.05,1.5,z,.1,2.4,3.3);disc('steel',V(a+1.1,.16,z),1.15);tube('hazard',[V(a+1.1,0,z),V(a+1.1,.08,z),V(a+1.1,.16,z)],()=>1.15,40,{cap:false});
  tubeLight(x,z-1.2,0,3.2);tubeLight(x,z+2,0,2.8);light(a+1.6,2.4,z,0,1.1);light(x,1.8,d-1.2,0,.8);light(b-1,1.8,z,0,.7);light(x,1.5,c+.9,0,.5)}
await save('lab.glb','The lab',{spawn:[1.4,.02,3.2],look:[-.19,0,-1],ring:RING.toArray(),ringR:RR,screen:[4.3,2.0,-5.87,2.1,1.18],tanks:TANKS,pc:PC,doors:DOORS,hunt:HUNT,box:[-W,E,D],own:{box:O,board:[14.5,1.3,15.89,Math.PI,3.6,2.025],sign:[18.39,1.5,12.5,-Math.PI/2,3.1,2.18],throne:[11.6,0,12.5,Math.PI/2],exit:[14.5,1.4,9.1,0]},beam:[W,H-.42,.22],lanterns});

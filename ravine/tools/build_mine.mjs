// Builds Sector 3, the drowned mine: node build_mine.mjs  ->  ../mine.glb
// The water's surface is y = 0. Light groups: 0 red emergency lamps, 1 the main lights (dark until the generator runs), 2 candles, 3 the lift
// The carts, crates, props, generator, lift and beds are modelled in Blender by maps/mine.py; remaster/remaster.py finishes the file (npm run mine)
// The rock has no pictures of its own: index.html uses the forest's
import {T,log,R,rr,reseed,V,cl,ss,mix,noise,mat,vtx,box,Q,beam,tube,rope,lanterns,blob,save} from './kit.mjs';
import fs from 'node:fs';const BL=JSON.parse(fs.readFileSync(process.argv[2]||'/tmp/mine_parts.json')),AS={heart:'wood'};
function blend(name,o,q=Q(),k=1,tint=1){const s=k.isVector3?k:V(k,k,k);for(const n in BL[name]){const g=BL[name][n],m=mat(AS[n]||n),b=m.P.length/3;for(let i=0;i<g.P.length/3;i++)vtx(m,V(g.P[i*3],g.P[i*3+1],g.P[i*3+2]).multiply(s).applyQuaternion(q).add(o),V(g.N[i*3],g.N[i*3+1],g.N[i*3+2]).divide(s).normalize().applyQuaternion(q),g.U[i*2],g.U[i*2+1],g.C[i]*tint);for(const i of g.I)m.I.push(b+i)}}
reseed(3303);const WET=-.34;
/* ---------- the plan: rooms [name, x, z, radius, height, floor] and the tunnels between them ---------- */
const N=[['lift',0,0,3.6,3.3,.3],['fork',0,-13,3.3,3.2,WET],['cavern',-17,-13,6.4,5.2,WET],['bunks',-19,-31,4.6,3.1,.3],['power',2,-32,6,4.4,.35],['ore',19,-14,6.4,5,WET],['shaft',23,-33,4.8,4.4,WET],['shrine',-34,-21,4.3,3.4,.25],['deep',11,-48,5,3.8,WET]];
const E=[[0,1],[1,2,[-8,-10.5]],[1,5,[9,-16]],[1,4,[-1.5,-19],[2.5,-24]],[2,3,[-14,-22]],[2,7,[-26,-14]],[7,3,[-28,-29]],[3,4,[-8,-34.5]],[5,6,[25.5,-23]],[4,6,[13,-30.5]],[4,8,[3,-42]],[8,6,[20,-43]]];
const P2=(x,z)=>V(x,0,z),paths=E.map(([a,b,...m])=>{const c=new T.CatmullRomCurve3([P2(N[a][1],N[a][2]),...m.map(q=>P2(...q)),P2(N[b][1],N[b][2])],false,'centripetal'),n=Math.ceil(c.getLength()/1.5);return c.getSpacedPoints(n)});
const floor=(x,z)=>{let f=WET;for(const[,a,b,r,,y]of N)f=Math.max(f,mix(WET,y,ss(r+2.4,r-1.1,Math.hypot(x-a,z-b))));return f},fl=(x,z)=>floor(x,z)+.09*noise(x*.7,3,z*.7)+.035*noise(x*2.6,8,z*2.6);
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25};
const segs=paths.flatMap(p=>p.slice(1).map((q,i)=>[p[i].x,p[i].z,q.x,q.z]));
const LIFT=[0,1.1],air=(x,y,z)=>{let d=9;for(const[a,b,c,e]of segs){if(Math.min(a,c)-4>x||Math.max(a,c)+4<x||Math.min(b,e)-4>z||Math.max(b,e)+4<z)continue;const ux=c-a,uz=e-b,t=cl(((x-a)*ux+(z-b)*uz)/(ux*ux+uz*uz),0,1);d=Math.min(d,Math.hypot(x-a-ux*t,(y-1)*.93,z-b-uz*t)-1.72)}
  for(const[,a,b,r,h,f]of N){const q=Math.hypot(x-a,z-b);if(q>r+3)continue;const k=Math.hypot(q/r,(y-f)/h);d=smin(d,(k-1)*Math.min(r,h),1.1)}
  d=smin(d,Math.max(Math.hypot(x-LIFT[0],z-LIFT[1])-1.55,Math.abs(y-4.5)-2.7),.4);
  d+=.3*noise(x*.55,y*.55,z*.55)+.13*noise(x*1.5,y*1.5,z*1.5);return-smin(-d,-(fl(x,z)-y),.35)};
/* ---------- the rock: a net over the edge of the air ---------- */
{const S=.4,lo=[-40.6,-1.4,-55.2],hi=[30.2,7.8,6.4],n=lo.map((v,i)=>Math.ceil((hi[i]-v)/S)+1),at=(i,j,k)=>i+n[0]*(j+n[1]*k),D=new Float32Array(n[0]*n[1]*n[2]);for(let k=0;k<n[2];k++)for(let j=0;j<n[1];j++)for(let i=0;i<n[0];i++)D[at(i,j,k)]=air(lo[0]+i*S,lo[1]+j*S,lo[2]+k*S);
  const m=mat('rock'),vi=new Int32Array(D.length).fill(-1),C=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let k=0;k<n[2]-1;k++)for(let j=0;j<n[1]-1;j++)for(let i=0;i<n[0]-1;i++){const c=[];let q=0;for(let a=0;a<8;a++){const v=D[at(i+(a&1),j+(a>>1&1),k+(a>>2&1))];c.push(v);if(v<0)q++}if(!q||q===8)continue;let x=0,y=0,z=0,w=0;for(const[a,b]of C)if(c[a]<0!==c[b]<0){const t=c[a]/(c[a]-c[b]);x+=mix(a&1,b&1,t);y+=mix(a>>1&1,b>>1&1,t);z+=mix(a>>2&1,b>>2&1,t);w++}
    const p=V(lo[0]+(i+x/w)*S,lo[1]+(j+y/w)*S,lo[2]+(k+z/w)*S),e=.16,nn=V(air(p.x-e,p.y,p.z)-air(p.x+e,p.y,p.z),air(p.x,p.y-e,p.z)-air(p.x,p.y+e,p.z),air(p.x,p.y,p.z-e)-air(p.x,p.y,p.z+e)).normalize();vi[at(i,j,k)]=vtx(m,p,nn,p.x/3,p.z/3,1)}
  for(let k=1;k<n[2]-1;k++)for(let j=1;j<n[1]-1;j++)for(let i=1;i<n[0]-1;i++){const s=D[at(i,j,k)]<0;for(let ax=0;ax<3;ax++){if(s===D[ax===0?at(i+1,j,k):ax===1?at(i,j+1,k):at(i,j,k+1)]<0)continue;const g=(a,b)=>ax===0?vi[at(i,j-a,k-b)]:ax===1?vi[at(i-b,j,k-a)]:vi[at(i-a,j-b,k)],q=[g(0,0),g(1,0),g(1,1),g(0,1)];if(q.some(v=>v<0))continue;if(s)q.reverse();m.I.push(q[0],q[1],q[2],q[0],q[2],q[3])}}log('rock',m.P.length/3)}
const roof=(x,z)=>{for(let y=1.2;y<7.6;y+=.05)if(air(x,y,z)>0)return y;return 7.6},lamp=(x,y,z,g,i)=>lanterns.push({p:[x,y,z],g,i,h:0}),J=(a=.03)=>rr(-a,a);
// the nearest wall from a point, going one way
const wall=(x,y,z,a,max=9)=>{for(let q=.2;q<max;q+=.05)if(air(x+Math.sin(a)*q,y,z+Math.cos(a)*q)>0)return q;return max};
/* ---------- props ---------- */
const BLOCK=[]; // what the thing in the water has to swim round
const S=(m,x,y,z,a,b,c,q=Q(),o={})=>box(m,V(x,y,z),V(a,b,c),q,o);
let made=0;function crate(x,z,s,y=fl(x,z),r=rr(-.5,.5)){BLOCK.push([x,z,s*.62+.3]);blend('crate'+made%2,V(x,y,z),Q(r+(made++%4)*1.5708),(s+.03)/1.03,rr(.8,1.05))}
function cart(x,z,r,y=fl(x,z)){BLOCK.push([x,z,1.2]);blend('cart',V(x,y,z),Q(r))}
// a pit prop from a to b
const prop=(a,b,k=1)=>blend('post'+made++%3,a,new T.Quaternion().setFromUnitVectors(V(0,1,0),b.clone().sub(a).normalize()).multiply(Q(R()*6.28)),V(k,a.distanceTo(b)/2.4,k),rr(.85,1.15));
const bulb=(x,z,g=1,i=2.4,y)=>{y??=Math.min(roof(x,z)-.35,3.4);const t=roof(x,z);rope(V(x,t+.1,z),V(x,y+.1,z),0,.012,2);blend('lamp',V(x,y+.14,z));blob('glow'+g,V(x,y-.02,z),V(.055,.075,.055),Q(),8,6);lamp(x,y-.1,z,g,i)};
/* timber frames down every tunnel, rails under the water, lamps */
const inRoom=(x,z,m)=>N.some(q=>Math.hypot(x-q[1],z-q[2])<q[3]+m);
paths.forEach((p,e)=>{let since=9,ls=5;for(let i=1;i<p.length-1;i++){const q=p[i],d=p[i+1].clone().sub(p[i-1]).normalize(),r=V(-d.z,0,d.x);since+=1.5;ls+=1.5;if(inRoom(q.x,q.z,-.2))continue;const y=fl(q.x,q.z);
    if(since>=4.4){since=0;const tilt=J(.05),top=Math.min(2.28,roof(q.x,q.z)-.12),a=q.clone().addScaledVector(r,1.32).setY(y-.2),b=q.clone().addScaledVector(r,-1.32).setY(y-.2);prop(a,a.clone().setY(top).addScaledVector(r,-.1+tilt));prop(b,b.clone().setY(top).addScaledVector(r,.1+tilt));prop(a.clone().setY(top+.06).addScaledVector(r,.2),b.clone().setY(top+.02+J(.08)).addScaledVector(r,-.2),1.08);
      if(R()<.4)beam('wood',a.clone().setY(top-.55).addScaledVector(r,-.05),q.clone().addScaledVector(r,.72).setY(top),.09,.12,{tint:.6});if(R()<.35)rope(a.clone().setY(top),a.clone().setY(top-rr(.3,.8)).add(V(J(.1),0,J(.1))),0,.012,4)}
    if(ls>=8.5){ls=0;bulb(q.x+r.x*.4,q.z+r.z*.4,1,2.6)}}
  if([1,2,8,9,11].includes(e))for(let i=0;i<p.length-1;i++){const a=p[i],b=p[i+1],d=b.clone().sub(a).normalize(),r=V(-d.z,0,d.x),h=q=>fl(q.x,q.z);for(const s of[-.36,.36])beam('softrail',a.clone().addScaledVector(r,s).setY(h(a)+.09),b.clone().addScaledVector(r,s).setY(h(b)+.09),.09,.06);for(const t of[.25,.75]){const c=a.clone().lerp(b,t);beam('softwood',c.clone().addScaledVector(r,.65).setY(h(c)+.02),c.clone().addScaledVector(r,-.65).setY(h(c)+.02),.09,.2,{tint:rr(.4,.7)})}}});
/* the lift: step in, pull the lever */
const LY=.36;{const[x,z]=LIFT;blend('lift',V(x,0,z));blob('glow3',V(x,2.74,z),V(.16,.05,.16),Q(),12,6);lamp(x,2.6,z,3,3);lamp(x,1.4,z-1.6,3,.8);S('glow0',2.6,2.1,.5,.09,.14,.14);S('steel',2.75,2.1,.5,.2,.22,.22);lamp(2.4,2.05,.4,0,1)}
/* the generator */
const GEN=[2,-34.6];{const[x,z]=GEN,y=fl(x,z)-.03;blend('gen',V(x,y,z));S('glow0',x+1.62,y+1.65,z+.2,.12,.12,.12);lamp(x+1.5,y+1.7,z+1,0,1.5);for(const a of[-3.6,3.4])blend('fuel',V(x+a,y-.05,z+.9),Q(rr(-.3,.3)));for(let i=0;i<4;i++){const a=x-3.8+rr(-.7,.7),b=z+2.4+rr(-1,1);blend('barrel',V(a,fl(a,b)-.02,b),Q(R()*6),1,rr(.8,1.1))}}
const SLOT=[GEN[0]+.9,fl(...GEN)-.03+.95,GEN[1]+.73];
bulb(-1.3,-30.5,1,3.4);bulb(4.6,-30,1,3.4);bulb(-19,-31,1,3);bulb(0,-13,1,8);bulb(-15,-10.5,1,15);bulb(-19.5,-15.5,1,15);bulb(17,-11.5,1,15);bulb(21,-17,1,15);bulb(23,-33,1,12);bulb(11,-48,1,12);bulb(-1.9,-1.4,1,2.6);
/* flooded rooms: things to climb out of the water on */
cart(-12.6,-17.3,.7);cart(-21,-9.6,-.3);crate(-14,-8.6,1.25);crate(-14.9,-7.9,1.0);cart(15,-17.6,-.5);cart(22.6,-9.9,.9);crate(23.6,-15.4,1.3);crate(14.2,-11.4,1.2);cart(25.6,-35.2,.4);crate(20.2,-35.4,1.25);crate(26,-30.6,1.15);cart(8.4,-51,-.6);crate(13.7,-45.2,1.25);crate(14.7,-50.2,1.2);crate(1.9,-10.9,1.2);crate(-1.7,-15,1.2);
for(const[x,z]of[[-8.5,-9.7],[10,-16.9],[3.3,-22.6],[-13.2,-22.2],[24.6,-23.2],[4,-40.5]])crate(x,z,1.15);
// a walkway round the back of the cavern and the ore room, up on posts, with a step up to it
const deck=(cx,cz,r,a0,a1,y)=>{const n=Math.round((a1-a0)*r/.32);for(let i=0;i<=n;i++){const a=mix(a0,a1,i/n);if(i%9===5&&R()<.8)continue;S('wood',cx+Math.sin(a)*r,y+J(.012),cz+Math.cos(a)*r,1.35,.06,.27,Q(a+Math.PI/2),{tint:rr(.5,.9)})}for(let i=0;i<=5;i++){const a=mix(a0,a1,i/5);for(const k of[-.5,.5]){const x=cx+Math.sin(a)*(r+k),z=cz+Math.cos(a)*(r+k);beam('wood',V(x,fl(x,z)-.2,z),V(x,y-.04,z),.14,.14,{tint:.5})}}const a=a0-.24;crate(cx+Math.sin(a)*r,cz+Math.cos(a)*r,1.05,undefined,a)};
deck(-17,-13,4.75,2.75,4.6,1.45);deck(19,-14,4.7,-.4,1.35,1.45);
/* dry rooms: people lived here */
{const[x0,z0]=[-19,-31],y=.3;for(const[x,z,r]of[[-22.2,-32,1.57],[-21.4,-34,.9],[-16.4,-33.8,-.6]]){const q=Q(r),at=(a,b,c)=>V(a,b,c).applyQuaternion(q).add(V(x,fl(x,z),z));blend('bunk'+made++%2,at(0,0,0),q)}
  blend('table',V(x0+.4,0,z0+1.1),Q(.3));crate(-16.3,-29,.8);crate(-16.2,-29.8,.6)}
{const[x0,z0]=[-34,-21],g=(x,z)=>fl(x,z);for(let i=0;i<22;i++){const a=i/22*6.283,r=1.55+J(.12),x=x0+Math.sin(a)*r,z=z0+Math.cos(a)*r,h=rr(.06,.2);tube('wax',[V(x,g(x,z)-.02,z),V(x,g(x,z)+h,z)],()=>.032,8);blob('glow2',V(x,g(x,z)+h+.035,z),V(.012,.028,.012),Q(),6,5);if(i%4===0)lamp(x,g(x,z)+h+.12,z,2,.55)}
  // miners' helmets, stacked up, with their lamps to the middle
  for(let i=0;i<13;i++){const k=i<7?0:i<11?1:2,a=i*2.4,r=[.52,.27,.05][k],x=x0+Math.sin(a)*r,z=z0+Math.cos(a)*r,y=g(x,z)+.02+k*.17;blend('helmet',V(x,y,z),Q(a));}
  for(let i=0;i<5;i++){const a=2.6+i*.42,q=wall(x0,1.4,z0,a);beam('softwood',V(x0+Math.sin(a)*(q-.12),.6,z0+Math.cos(a)*(q-.12)),V(x0+Math.sin(a+.03)*(q-.1),2.1,z0+Math.cos(a+.03)*(q-.1)),.03,.07)}}
// what is left of somebody, in the deep room, and long hanging things that drip
// a skull: cranium, brow, cheeks, jaw with teeth, and black holes for the eyes and nose
const skull=(p,q)=>{const at=(a,b,c)=>V(a,b,c).applyQuaternion(q).add(p),B=(m,a,b,c,r,s,t,k=1,u=9)=>blob(m,at(a,b,c),V(r,s,t),q,u,7,k);B('bone',0,.03,-.02,.078,.08,.1,.85,14);B('bone',0,-.035,.06,.052,.055,.045,.8);B('bone',0,.012,.068,.062,.018,.026,.9);for(const s of[-1,1]){B('bone',s*.046,-.022,.062,.022,.016,.03,.85);B('ore',s*.029,-.004,.088,.02,.019,.016,.02);B('bone',s*.05,-.06,.03,.012,.034,.02,.75)}B('ore',0,-.034,.1,.008,.014,.012,.02,6);B('bone',0,-.1,.055,.045,.016,.042,.75);for(let i=-3;i<4;i++)B('bone',i*.0115,-.075+.004*Math.abs(i%2),.1-i*i*.0022,.0055,.012,.006,1.05,5)};
const bones=(x,z,k)=>{for(let i=0;i<k;i++){const a=R()*6.28,p=V(x+J(.5),fl(x,z)+.05+R()*.1,z+J(.5)),q=p.clone().add(V(Math.cos(a)*rr(.15,.4),J(.05),Math.sin(a)*rr(.15,.4)));tube('bone',[p,p.clone().lerp(q,.12),p.clone().lerp(q,.88),q],(i,t)=>t<.05||t>.95?.034:.018,7)}for(let i=0;i<2;i++)skull(V(x+J(.4),fl(x,z)+.12,z+J(.4)),Q(R()*6,J(.4)))};bones(-33.2,-23.6,12);bones(-20.4,-28.4,6);bones(4.9,-28.3,5);bones(-1.9,1.1,4);
for(let i=0;i<150;i++){const r=N[Math.floor(R()*N.length)],a=R()*6.28,q=r[3]*Math.sqrt(R())*.95,x=r[1]+Math.sin(a)*q,z=r[2]+Math.cos(a)*q,t=roof(x,z);if(t>7||Math.hypot(x-LIFT[0],z-LIFT[1])<2)continue;const L=rr(.15,.75);tube('rock',[V(x,t+.15,z),V(x+J(.02),t-L*.4,z+J(.02)),V(x+J(.03),t-L,z+J(.03))],k=>[rr(.08,.17),.05,.006][k],7,{cap:false})}
/* ---------- places the game needs ---------- */
// where a fuse can lie: on top of something, or on the floor of a dry room
const FUSE=[[-21,-9.6,.95],[-33.9,-20.95,'helmets'],[-18.6,-29.9,1.04],[23.6,-15.4,1.3],[25.6,-35.2,.95],[13.7,-45.2,1.25],[8.4,-51,.95],[-19.1,-17.26,'deck'],[14.2,-11.4,1.2]].map(([x,z,h])=>[x,+(h==='deck'?1.52:h==='helmets'?.74:h===1.04?1.07:fl(x,z)+h+(h===.95?.44:.04)).toFixed(3),z]);
// stones to throw
const STONES=[[1.6,-1.5],[-1.2,-11.2],[-14.9,-14.8],[-17.5,-28.4],[-1.4,-29.5],[16.8,-15.9],[21,-31],[-31.6,-19.6],[9.6,-46.3],[5.5,-33]].map(([x,z])=>{const y=fl(x,z);for(let i=0;i<6;i++)blob('ore',V(x+J(.22),y+.04+(i>3?.08:0),z+J(.22)),V(rr(.07,.12),rr(.05,.08),rr(.06,.11)),Q(R()*6),7,5,rr(.9,1.3));return[x,+(y+.1).toFixed(3),z]});
// signs: [x, y, z, facing, what it says]. They hang where two ways part
const sg=(x,z,a,t,y=1.55)=>{const q=wall(x,y,z,a);return[+(x+Math.sin(a)*(q-.62)).toFixed(2),y,+(z+Math.cos(a)*(q-.62)).toFixed(2),a+Math.PI,t]}; // (turned flat to the rock below)
const flat=s=>{const[x,y,z]=s,e=.35,gx=air(x+e,y,z)-air(x-e,y,z),gz=air(x,y,z+e)-air(x,y,z-e);s[3]=+Math.atan2(-gx,-gz).toFixed(3);return s};
const SIGNS=[sg(0,-13,.75,'< LIFT'),sg(0,-13,2.55,'GENERATOR >'),sg(0,-13,-2.5,'< CAVERN'),sg(2,-32,2.2,'DEEP TUNNELS >'),sg(-17,-13,-2.6,'BUNKS >'),sg(-19,-31,.9,'IT CANNOT SEE US'),sg(19,-14,2.6,'OLD SHAFT >'),sg(-34,-21,-1.6,'DO NOT SPLASH'),sg(11,-48,3.0,'IT HEARS THE WATER'),sg(0,-1,1.9,'NO POWER, NO LIFT')].map(flat);
// where it can swim: half-metre squares of open water that join up with the fork, one row of hex digits for each z
const NAV={x:-41,z:-56,s:.5,w:144,h:128};{const ok=new Uint8Array(NAV.w*NAV.h),at=(i,j)=>i+j*NAV.w;for(let j=0;j<NAV.h;j++)for(let i=0;i<NAV.w;i++){const x=NAV.x+(i+.5)*.5,z=NAV.z+(j+.5)*.5;ok[at(i,j)]=fl(x,z)<-.16&&air(x,.25,z)<-.42&&!BLOCK.some(b=>Math.hypot(x-b[0],z-b[1])<b[2])?1:0}
  const seen=new Uint8Array(ok.length),st=[at(Math.round((0-NAV.x)*2),Math.round((-13-NAV.z)*2))];seen[st[0]]=1;let n=0;while(st.length){const c=st.pop();n++;for(const d of[1,-1,NAV.w,-NAV.w])if(ok[c+d]&&!seen[c+d]){seen[c+d]=1;st.push(c+d)}}
  NAV.rows=Array.from({length:NAV.h},(_,j)=>{let o='';for(let i=0;i<NAV.w;i+=4){let v=0;for(let k=0;k<4;k++)v|=seen[at(i+k,j)]<<k;o+=v.toString(16)}return o});log('water squares',n);for(const q of N){let k=0;for(let j=0;j<NAV.h;j++)for(let i=0;i<NAV.w;i++)if(seen[at(i,j)]&&Math.hypot(NAV.x+i/2-q[1],NAV.z+j/2-q[2])<q[3]+2)k++;log(q[0],k)}log('fuses',JSON.stringify(FUSE))}
await save('mine.glb','The drowned mine',{spawn:[0,LY,LIFT[1]-.2],look:[0,0,-1],lift:[LIFT[0],LY,LIFT[1]],lever:[LIFT[0]+.86,1.1,LIFT[1]+.58],gen:[GEN[0],fl(...GEN),GEN[1]],slot:SLOT,fuses:FUSE,stones:STONES,signs:SIGNS,lanterns,nav:NAV,nodes:N.map(q=>[q[1],q[2],q[3],q[5]]),box:[-41,-1.6,-56,31,8,7]},false);

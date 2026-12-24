// Builds every piece of the endless forest: node build_woods.mjs  ->  ../woods.glb   (the game puts the pieces together as you walk)
// Each piece stands on y=0 on its own spot in a long row, so the pieces do not shade each other. Plants, bark, litter and props are scans (nature_scans.py); the rest uses textures from ravine.glb.
import fs from 'node:fs';import {T,log,R,reseed,rr,V,mix,noise,M,mat,vtx,box,Q,beam,tube,rope,lanterns,lantern,disc,blob,setPart,setGround,boulder,save} from './kit.mjs';import {scan,tent,graves,plane} from './places.mjs';
// the built things are modelled in Blender by maps/woods.py
const BL=JSON.parse(fs.readFileSync(process.argv[2]||'/tmp/woods_parts.json'));function blend(name){for(const n in BL[name]){const g=BL[name][n],m=mat(n),b=m.P.length/3;for(let k=0;k<g.P.length/3;k++)vtx(m,V(g.P[k*3],g.P[k*3+1],g.P[k*3+2]).add(O),V(g.N[k*3],g.N[k*3+1],g.N[k*3+2]),g.U[k*2],g.U[k*2+1],g.C[k]);for(const i of g.I)m.I.push(b+i)}}
const parts={},GAP=46;let O=V(),count=0;
function piece(name,f,o={}){reseed(900+count*77);O=V(count++*GAP,0,0);setPart(name);setGround(()=>0);box('occl',O.clone().add(V(0,-.55,0)),V(30,1,30),Q());f((x,y,z)=>V(x,y,z).add(O));parts[name]={at:O.x,...o}}
const cb=(m,p,s,q=Q(),o={})=>box(m,p,s,q,o);
/* ---------- scanned props, slimmed down by simplify_scans.mjs ---------- */
const PL='leavesplants';
// a strip of card that bends: uv box on the plant sheet, root at the bottom edge
function card(path,side,w,[u0,v0,u1,v1],nrm,c0=.5,c1=1){const m=mat(PL),n=path.length-1,id=path.map((p,i)=>[-.5,.5].map(e=>vtx(m,p.clone().addScaledVector(side,e*w),nrm(p,e,i/n),e<0?u0:u1,mix(v1,v0,i/n),mix(c0,c1,i/n))));for(let i=0;i<n;i++){const[a,b]=id[i],[c,d]=id[i+1];m.I.push(a,b,d,a,d,c)}}
const BOUGH=[0,.055,.625,1];
function bough(p,az,L,rise,droop,far,tint=1){const o=V(Math.cos(az),0,Math.sin(az)),s=V(-o.z,0,o.x),K=far?2:3,path=[...Array(K+1)].map((_,i)=>{const t=i/K;return p.clone().addScaledVector(o,L*t*(1-.12*t)).add(V(0,L*(rise*t-droop*t*t),0))});
  for(const r of far?[0]:[-.38,.38]){const sd=s.clone().multiplyScalar(Math.cos(r)).add(V(0,Math.sin(r),0));card(path,sd,L*.66,BOUGH,(q,e,t)=>V(0,.85,0).addScaledVector(o,.45*t).addScaledVector(s,e*.7).normalize(),.38*tint,tint)}}
/* ---------- firs, near and far versions ---------- */
function fir(H,r,l,far,dead,h0){const la=R()*6.28,f1=R()*9,path=[],K=far?5:12,y0=-.45,at=t=>V(O.x+Math.cos(la)*l*t*t+.3*noise(f1,t*3,1)*H*.05*Math.min(1,t*4),y0+H*t,Math.sin(la)*l*t*t+.3*noise(f1,t*3,9)*H*.05*Math.min(1,t*4)),rad=t=>r*(1-.86*Math.pow(t,.9));
  for(let i=0;i<=K;i++)path.push(at(Math.pow(i/K,1.35)));tube('pine',path,(i,_,a)=>{const h=path[i].y-y0;return rad(h/H)*(1+.05*Math.sin(a*3+h)+.05*Math.sin(a*5-h*.7))+(far?0:r*1.25*Math.exp(-h/.42)*(.3+.7*Math.pow(.5+.5*Math.sin(a*5+f1),2)))},far?6:12,{ur:Math.max(2,Math.round(r*6)),vs:1.7,cap:!!dead,tint:1});
  // roots that run out along the ground and sink into it
  if(!far)for(let i=0;i<5;i++){const a=(i+.25)*1.2566-f1/5+rr(-.25,.25),L=rr(.9,1.7),d=V(Math.cos(a),0,Math.sin(a)),w=V(-d.z,0,d.x),b=rr(-.35,.35);tube('pine',[0,.33,.66,1].map(t=>V(O.x,0,0).addScaledVector(d,r*.7+L*t).addScaledVector(w,b*t*t).add(V(0,mix(.2,-.12,Math.pow(t,.7)),0))),(k,t)=>mix(r*.36,.035,t),6,{ur:1,vs:.9,cap:false,tint:.85})}
  // dead lower branches: a few are thick enough to climb on
  let az=R()*6.28;for(let h=far?2.4:1.7;h<(dead?H-.6:h0+1.5);h+=far?1.6:rr(.42,.8)){az+=2.4+rr(-.5,.5);const t=(h-y0)/H,b=at(t),big=!far&&R()<.34,L=big?rr(1.2,2.3):rr(.35,1.5),r0=big?rr(.055,.085):rr(.016,.034),dd=V(Math.cos(az),rr(-.12,.3),Math.sin(az)).normalize(),n=far?2:3,pts=[b];let q=b.clone();for(let i=0;i<n;i++){dd.add(V(rr(-.2,.2),rr(-.22,.1),rr(-.2,.2))).normalize();q=q.clone().addScaledVector(dd,L/n);pts.push(q)}tube('pine',pts,(i,u)=>mix(r0,r0*.22,u),far?3:big?6:4,{ur:1,vs:.9,cap:false,tint:.8});
    if(!far&&R()<.6){const e=pts[2],s=V(-dd.z,rr(-.3,.3),dd.x).multiplyScalar(R()<.5?-1:1);tube('pine',[e,e.clone().addScaledVector(s,.25),e.clone().addScaledVector(s,.5).add(V(0,-.1,0))],(i,u)=>mix(r0*.45,.004,u),3,{ur:1,vs:.9,cap:false,tint:.8})}}
  if(dead)return;az=R()*6.28;const step=far?1.15:.6;for(let h=h0;h<H-.9;h+=step*mix(1.1,.75,h/H)){const k=(h-h0)/(H-h0),b=at((h-y0)/H),L0=mix(3.5,.75,Math.pow(k,.85))*Math.min(1,.55+k*5),n=far?4:h>H*.8?4:5;az+=.9;for(let i=0;i<n;i++){const L=L0*rr(.72,1.15);if(!far&&k<.25&&R()<.2)continue;bough(b.clone().add(V(0,rr(-.2,.2),0)),az+i*6.2832/n+rr(-.22,.22),L*(far?1.12:1),mix(.1,.75,k*k),mix(.42,.3,k),far,rr(.75,1.05))}}
  const top=at(.93);for(const a of[0,1.571]){const s=V(Math.cos(a),0,Math.sin(a));card([top.clone().add(V(0,-.6,0)),top.clone().add(V(0,1.5,0))],s,1.0,BOUGH,()=>V(0,1,0),.7,1)}}
const TREES=[[17,.36,.7,0,4.6],[21,.46,.6,0,6.2],[12,.25,.9,0,2.9],[18,.4,1.7,0,5.2],[12,.33,1.2,1,99]];
TREES.forEach(([H,r,l,dead,h0],i)=>{for(const far of[false,true])piece((far?'far':'tree')+i,()=>{reseed(4000+i*31);fir(H,r,l,far,dead,h0)})});
/* ---------- what grows and lies on the forest floor ---------- */
[[0,0,.62],[1,1,.5],[2,3,.42],[3,5,.3]].forEach(([i,k,s])=>piece('rock'+i,P=>scan('mossrock',k,P(0,-.03,0),0,s)));
piece('stump',P=>scan('stump',0,P(0,-.05,0)));piece('trunk',P=>scan('deadlog',0,P(0,-.08,0)));
for(let i=0;i<3;i++)piece('twigs'+i,P=>scan('twigs',i,P(0,.0,0),0,1.25));
const FERN=[0,1,2].map(i=>[(646+i*126+1)/1024,4/1024,(646+i*126+121)/1024,602/1024]),TUFT=[[.648,.598,.985,.786],[.655,.81,.992,.99]];
function fern(P,n,S){let az=R()*6;for(let i=0;i<n;i++){az+=2.4;const L=S*rr(.75,1.15),el=rr(.75,1.15),o=V(Math.cos(az),0,Math.sin(az)),s=V(-o.z,0,o.x),K=4;card([...Array(K+1)].map((_,k)=>{const t=k/K;return P(0,-.03,0).addScaledVector(o,.04+L*t*mix(.62,.8,t)).add(V(0,L*(el*t-.95*t*t),0))}),s,L*.24,FERN[i%3],(q,e,t)=>V(0,.8,0).addScaledVector(o,.3-.5*t).addScaledVector(s,e*.5).normalize(),.4,rr(.85,1.1))}}
piece('fern0',P=>fern(P,10,.85));piece('fern1',P=>fern(P,7,.6));
[0,1].forEach(k=>piece('grass'+k,P=>{for(let i=0;i<3;i++){const a=i*1.047+rr(-.2,.2),s=V(Math.cos(a),0,Math.sin(a)),h=rr(.3,.42),b=V(-s.z,0,s.x).multiplyScalar(rr(-.09,.09));card([P(0,-.04,0).add(b),P(0,h,0).addScaledVector(b,2.4)],s,h*1.85,TUFT[(i+k)%2],()=>V(0,1,0),.42,1)}}));
piece('bush',P=>{const H=1.9;tube('pine',[P(0,-.1,0),P(.02,H*.5,.02),P(0,H,0)],(i,t)=>mix(.028,.006,t),5,{ur:1,cap:false});let az=0;for(let h=.18;h<H-.15;h+=.19){az+=1.1;const L=mix(.8,.2,h/H);for(let i=0;i<4;i++)bough(P(0,h,0),az+i*1.571+rr(-.2,.2),L*rr(.8,1.15),.35,.3,false,rr(.8,1.1))}bough(P(0,H-.35,0),0,.02,0,0,true);for(const a of[0,1.57])card([P(0,H-.35,0),P(0,H+.3,0)],V(Math.cos(a),0,Math.sin(a)),.36,BOUGH,()=>V(0,1,0))});
/* ---------- the roof used by the cabin and the tower ---------- */
function roof(P,W,D,H,rg,over=.5){const run=D+over,ey=H-rg*over/D;for(let i=0;i<6;i++){const x=mix(-W-.1,W+.1,i/5);for(const s of[-1,1])beam('wood',P(x,ey-.03,s*run),P(x,H+rg-.08,0),.11,.08)}const m=mat('shingle');
  for(const s of[-1,1]){const n=V(0,run,s*(H+rg-ey)).normalize(),e=V(0,H+rg-ey,-s*run).normalize(),L=Math.hypot(run,H+rg-ey),gx=14,gz=8,g=(i,j,o)=>P(mix(-W-.45,W+.45,i/gx),ey,s*run).addScaledVector(e,L*j/gz).addScaledVector(n,o).add(V(0,-.05*Math.sin(i/gx*3.14)*(j/gz),0));
    for(const[o,nn,c]of[[.07,n,1],[0,n.clone().negate(),.5]]){const b=[];for(let j=0;j<=gz;j++)for(let i=0;i<=gx;i++)b.push(vtx(m,g(i,j,o),nn,i/gx*4.4,1-j/gz*L/1.55,c));for(let j=0;j<gz;j++)for(let i=0;i<gx;i++){const a=b[j*(gx+1)+i],B=b[j*(gx+1)+i+1],c2=b[(j+1)*(gx+1)+i+1],d=b[(j+1)*(gx+1)+i];m.I.push(...((s>0)===(o>0)?[a,B,c2,a,c2,d]:[a,c2,B,a,d,c2]))}}
    for(const x of[-W-.45,W+.45])beam('wood',P(x,ey+.02,s*run),P(x,H+rg+.03,0),.17,.06);beam('wood',P(-W-.45,ey+.02,s*(run+.02)),P(W+.45,ey+.02,s*(run+.02)),.15,.05)}beam('wood',P(-W-.47,H+rg+.08,0),P(W+.47,H+rg+.08,0),.08,.2)}
/* ---------- the cabin: door towards +z, the campfire is out in front. It has been standing here far too long ---------- */
// the cut end of a log, facing n
function endcap(c,n,r,tint=1){const m=mat('heart'),a=V(0,1,0).cross(n).normalize();if(a.lengthSq()<.5)a.set(1,0,0);const b=V().crossVectors(n,a),o=vtx(m,c.clone().addScaledVector(n,.004),n,.5,.5,tint),S=12,k=[...Array(S)].map((_,i)=>{const t=i/S*6.2832,p=c.clone().addScaledVector(a,Math.cos(t)*r).addScaledVector(b,Math.sin(t)*r);return vtx(m,p,n,.5+Math.cos(t)*.42,.5+Math.sin(t)*.42,tint*.8)});for(let i=0;i<S;i++)m.I.push(o,k[i],k[(i+1)%S])}
function slog(m,a,b,r,o={}){const L=a.distanceTo(b),n=Math.max(2,Math.round(L/.8)),d=b.clone().sub(a).normalize(),f=R()*50,w=o.wob??.02;tube(m,[...Array(n+1)].map((_,i)=>a.clone().lerp(b,i/n).add(V(0,w*noise(f,i*.6,1),d.x?w*noise(f,i*.6,7):0))),(i,t,g)=>r*(1+.05*noise(f+i*.4,Math.cos(g)*1.2,Math.sin(g)*1.2)+.03*Math.sin(g*3+f)),o.s||10,{ur:1,vs:1.5,tint:o.tint||rr(.72,1.05),cap:false});endcap(a,d.clone().negate(),r*1.0,o.end||rr(.45,.75));endcap(b,d,r*1.0,o.end||rr(.45,.75))}
piece('cabin',P=>{const W=3,D=2.5,F=.22,H=2.75,lg=(a,b)=>{const L=a.distanceTo(b);if(L<.15)return;const d=b.clone().sub(a).normalize();slog('logs',a.clone().addScaledVector(d,-rr(0,.09)*(L>1.7)),b.clone().addScaledVector(d,rr(0,.09)*(L>1.7)),rr(.128,.146),{wob:.022});cb('chink',a.clone().lerp(b,.5).add(V(0,.128,0)),V(L-(L>4?.5:.05),.13,.13),Math.abs(d.x)>.5?Q():Q(Math.PI/2),{tint:rr(.7,1)})};
  for(let i=0;i<10;i++){const y=.16+i*.255,win=y>1.15&&y<2.0,door=y<2.3;for(const s of[-1,1]){const gaps=s>0&&door?[[-.62,.62]]:[];let x=-W-.3;for(const[a,b]of gaps){lg(P(x,y,s*D),P(a,y,s*D));x=b}lg(P(x,y,s*D),P(W+.3,y,s*D));const yy=y+.127;if(win){lg(P(s*W,yy,-D-.3),P(s*W,yy,-.5));lg(P(s*W,yy,.5),P(s*W,yy,D+.3))}else lg(P(s*W,yy,-D-.3),P(s*W,yy,D+.3))}}
  // boards inside: warped, uneven, some darker with damp
  const wall=(x0,x1,y0,y1,z,side)=>{let u0=x0;while(u0<x1-.02){let w=Math.min(rr(.15,.27),x1-u0);if(x1-u0-w<.08)w=x1-u0;const u=u0+w/2;u0+=w;const h=(y1-y0),c=side?P(z+rr(-.006,.006),y0+h*.5,u):P(u,y0+h*.5,z+rr(-.006,.006));cb('plank',c,V(h,w-.009,.045),new T.Quaternion().setFromEuler(new T.Euler(0,side?Math.PI/2:0,Math.PI/2+rr(-.004,.004),'YXZ')),{tint:rr(.5,1)*(R()<.12?.6:1)})}};
  const iz=D-.15,ix=W-.15;wall(-ix,ix,F,H,-iz);wall(-ix,-.62,F,H,iz);wall(.62,ix,F,H,iz);wall(-.62,.62,2.28,H,iz);for(const s of[-1,1]){wall(-iz,-.5,F,H,s*ix,1);wall(.5,iz,F,H,s*ix,1);wall(-.5,.5,F,1.22,s*ix,1);wall(-.5,.5,2.1,H,s*ix,1);
    cb('logs',P(s*W,1.2,0),V(.42,.05,1.16));cb('logs',P(s*W,2.12,0),V(.36,.06,1.1));cb('plank',P(s*W,1.66,0),V(.05,.9,.04));cb('plank',P(s*W,1.66,0),V(.05,.04,1));for(const z of[-.52,.52])cb('logs',P(s*W,1.66,z),V(.36,.95,.05));
    for(const[y,z]of[[1.44,-.25],[1.44,.25],[1.88,.25],...(s>0?[[1.88,-.25]]:[])])cb('pane',P(s*W,y,z),V(.006,.41,.47)); // one pane is gone
    // a shutter hanging off one hinge, and ragged curtains
    {const q=Q(0,s*.0+rr(.05,.12),0);for(let i=0;i<4;i++)cb('logs',P(s*(W+.17),1.62-(s>0?.06:0),-.62-i*.135),V(.035,.92-(i===2?.2:0),.125),q,{tint:rr(.55,.8)});for(const y of[1.35,1.9])cb('logs',P(s*(W+.2),y-(s>0?.05:0),-.82),V(.03,.08,.52),q,{tint:.6})}
    for(const e of[-1,1]){const m=mat('cloth'),K=7,J=5,b=[];for(let j=0;j<=J;j++)for(let i=0;i<=K;i++){const u=i/K,v=j/J;b.push(vtx(m,P(s*(ix-.07-.025*Math.sin(u*15+v)),2.17-v*(1.02-(i%3)*.05*(j===J?1:0)),e*(.56-u*(.3+.05*v))),V(-s,0,.4*Math.cos(u*15)).normalize(),u,v,.75+.25*Math.sin(u*15)))}for(let j=0;j<J;j++)for(let i=0;i<K;i++){const a=b[j*(K+1)+i],B=a+1,c=a+K+1,d=c+1;m.I.push(a,B,d,a,d,c,a,d,B,a,c,d)}}beam('metal',P(s*(ix-.07),2.2,-.62),P(s*(ix-.07),2.2,.62),.015)}
  for(const x of[-.68,.68])cb('logs',P(x,1.25,D),V(.11,2.14,.42));cb('logs',P(0,2.33,D),V(1.5,.12,.42));
  {const q=Q(-1.95,0,.012),h=P(-.62,0,D+.15);for(let i=0;i<6;i++)cb('logs',V(.1+i*.196,1.23-(i%2)*.012,0).applyQuaternion(q).add(h),V(.186,1.98-(i===4?.1:0),.05),q,{tint:rr(.55,.85)});for(const y of[.6,1.85])cb('logs',V(.6,y,.045).applyQuaternion(q).add(h),V(1.12,.14,.04),q,{tint:.6});beam('logs',V(.1,.68,.045).applyQuaternion(q).add(h),V(1.1,1.78,.045).applyQuaternion(q).add(h),.12,.035,{tint:.6});for(const y of[.6,1.85])cb('metal',V(.24,y,.072).applyQuaternion(q).add(h),V(.46,.045,.012),q);tube('metal',[0,1,2,3,4].map(i=>V(1.08,1.2+Math.cos(i/4*3.14)*.08,.05+Math.sin(i/4*3.14)*.05).applyQuaternion(q).add(h)),()=>.011,6)}
  for(let z=-D+.1;z<D-.02;){const w=rr(.17,.27);cb('plank',P(0,F-.04+rr(-.005,.005),z+w/2),V(2*W-.1,.07,w-.01),Q(0,0,rr(-.0015,.0015)),{tint:rr(.5,.95)});z+=w}cb('logs',P(0,-.1,0),V(2*W,.4,2*D),Q(),{tint:.4});
  for(let i=0;i<7;i++)cb('logs',P(rr(-.05,.05),.13+rr(-.008,.008),D+.32+i*.215),V(3.5+rr(-.12,.12),.055,.2),Q(rr(-.008,.008)),{tint:rr(.6,1)});cb('logs',P(0,-.05,D+.95),V(3.2,.3,1.4),Q(),{tint:.35});slog('logs',P(-.8,.0,D+1.95),P(.8,.0,D+1.95),.11);
  // stones it stands on
  for(let i=0;i<4;i++)for(const s of[-1,1]){const r=rr(.2,.3);scan('mossrock',i%3+(s>0?1:0),P(-W+.1+i*1.95,-.12,s*(D+.12)),R()*6,r*.55)}
  // gable ends and roof: rows of split shakes, no two the same, a few slipped or missing
  for(const s of[-1,1])for(let i=0;i<6;i++){const y=H+.02+i*.24,w=(1-(i+.35)/6.3)*D;if(w>.1)lg(P(s*W,y,-w),P(s*W,y,w))}
  {const rg=1.55,h0=H-.05,run=D+.7,ey=h0-rg*.7/D,sag=x=>-.13*Math.cos(x/(W+.45)*1.57),L=Math.hypot(run,h0+rg-ey);for(let i=0;i<7;i++){const x=mix(-W-.1,W+.1,i/6);for(const s of[-1,1])beam('logs',P(x,ey-.07,s*run),P(x,h0+rg-.13+sag(x),0),.12,.09,{tint:.55})}
    for(const s of[-1,1]){const e=V(0,h0+rg-ey,-s*run).normalize(),n=V(0,run,s*(h0+rg-ey)).normalize(),q0=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(e,n,V().crossVectors(e,n))),g=(x,d,o)=>P(x,ey,s*run).addScaledVector(e,d).addScaledVector(n,o).add(V(0,sag(x)*d/L,0));
      for(let j=0;j<13;j++)cb('plank',g(0,(j+.5)*L/13,-.03),V(2*W+.8,.03,L/13-.012),new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(V(1,0,0),n,V().crossVectors(V(1,0,0),n))),{tint:rr(.45,.8)}); // boards under the shakes
      for(let j=0;j<12;j++){let x=-W-.48;while(x<W+.44){const w=rr(.13,.3),u=x+w/2;x+=w;const miss=R();if(miss<.035&&j)continue;const slip=miss<.09?rr(.06,.16):0;cb('logs',g(Math.min(u,W+.44),(j+.55)*L/12-slip+rr(-.02,.02),.035+rr(0,.014)),V(L/12*1.75,.02,w-.012),q0.clone().multiply(Q(rr(-.03,.03)+slip*.5,rr(-.012,.012),-.075)),{tint:rr(.4,.95)})}}
      for(const x of[-W-.47,W+.47])beam('logs',P(x,ey-.02,s*run),P(x,h0+rg-.01+sag(x),0),.17,.05,{tint:.6});beam('logs',P(-W-.47,ey-.05,s*(run+.01)),P(W+.47,ey-.05,s*(run+.01)),.13,.04,{tint:.55})}
    for(let i=0;i<8;i++){const x=mix(-W-.3,W+.3,i/7);for(const s of[-1,1])cb('logs',P(x,h0+rg+.05+sag(x),s*.085),V(.92,.025,.2),Q(0,s*.55,0),{tint:rr(.45,.8)})}}
  for(const x of[-1.5,1.5])slog('logs',P(x,H-.08,-D+.1),P(x,H-.08,D-.1),.085,{tint:.6});
  // bed, table, stove, shelf
  for(const z of[-2.32,-.42])for(const x of[-2.7,-1.7])slog('logs',P(x,F,z),P(x,z<-1?1.15:.88,z),.045,{tint:.8,s:7});for(const z of[-2.32,-.42])for(const y of[.5,z<-1?1.0:.76])beam('logs',P(-2.7,y,z),P(-1.7,y,z),.07,.05);for(const x of[-2.7,-1.7])beam('logs',P(x,.5,-2.32),P(x,.5,-.42),.11,.05);
  {const m=mat('cloth'),A=16,C=12,b=[];for(let j=0;j<=A;j++)for(let i=0;i<=C;i++){const u=i/C,v=j/A,x=mix(-2.8,-1.6,u),z=mix(-1.75,-.36,v),e=Math.max(0,Math.abs(u-.5)*2-.84)/.16;const f=(x,z)=>.69+.05*noise(x*4,z*4,2)+.025*noise(x*11,z*8,5);b.push(vtx(m,P(x,f(x,z)-e*.24,z),V(f(x-.03,z)-f(x+.03,z)+(u-.5)*e*.12,.06,f(x,z-.03)-f(x,z+.03)).normalize(),u,v,.9))}for(let j=0;j<A;j++)for(let i=0;i<C;i++){const a=b[j*(C+1)+i],B=a+1,c=a+C+1,d=c+1;m.I.push(a,d,B,a,c,d)}}cb('wax',P(-2.2,.58,-1.35),V(1.0,.14,1.85),Q(),{tint:.4});blob('wax',P(-2.2,.72,-2.05),V(.33,.09,.19),Q(.12),16,10,.55,.7);
  for(let i=0;i<4;i++)cb('plank',P(1.9+rr(-.02,.02),.98,-1.78+i*.205),V(1.45+rr(-.04,.04),.045,.197),Q(rr(-.006,.006)),{tint:rr(.75,1.05)});for(const x of[1.3,2.5])for(const z of[-1.75,-1.15])cb('plank',P(x,.6,z),V(.74,.07,.07),Q(0,0,1.571));for(const z of[-1.75,-1.15])cb('plank',P(1.9,.9,z),V(1.2,.09,.03));for(let i=0;i<5;i++)cb('wax',P(1.75+rr(-.3,.3),1.006+i*.002,-1.45+rr(-.16,.16)),V(.2,.0015,.28),Q(rr(-1,1)),{tint:rr(.25,.5)});tube('metal',[P(2.35,1,-1.65),P(2.35,1.1,-1.65)],i=>.042,12);
  tube('wax',[P(1.42,1.0,-1.7),P(1.42,1.07,-1.7),P(1.42,1.13,-1.7)],i=>[.032,.026,.022][i],9);cb('glow0',P(1.42,1.155,-1.7),V(.01,.034,.01));cb('metal',P(1.42,1.005,-1.7),V(.12,.008,.12));lanterns.push({p:P(1.42,1.25,-1.65).toArray(),g:0,i:.35});
  for(let i=0;i<3;i++)cb('plank',P(1.45+i*.14,.47,-.7),V(.42,.04,.135),Q(1.571+.1));for(const a of[-.15,.15])for(const b of[-.15,.15])beam('plank',P(1.59+a*1.25,F,-.7+b*1.25),P(1.59+a,.46,-.7+b),.04,.04);
  cb('plank',P(.2,1.75,-2.2),V(1.4,.035,.26));for(const x of[-.35,.75])beam('plank',P(x,1.45,-2.32),P(x,1.73,-2.1),.04,.04);for(let i=0;i<7;i++){const x=-.36+i*.185+rr(-.03,.03),h=rr(.09,.2),r=rr(.035,.058),mm=['metal','wax','rug'][i%3];tube(mm,[P(x,1.77,-2.2),P(x,1.77+h*.8,-2.2),P(x,1.77+h,-2.2)],k=>r*[1,1,.72][k],11,{tint:rr(.5,1)})}
  // papers pinned up over the table
  for(let i=0;i<9;i++)cb('wax',P(1.35+i%4*.3+rr(-.06,.06),1.5+(i>>2)*.32+rr(-.05,.05),-iz+.028+i*.0008),V(rr(.14,.24),rr(.18,.28),.0015),Q(0,0,rr(-.16,.16)),{tint:rr(.16,.42)});
  // rug, boots and a coat somebody left behind
  {const m=mat('rug'),A=14,b=[];for(let j=0;j<=A;j++)for(let i=0;i<=A;i++){const x=mix(-1.15,1.0,i/A),z=mix(-.95,.75,j/A);b.push(vtx(m,P(x+.03*noise(z*5,1,1),F+.004+.012*Math.max(0,noise(x*3,z*3,8)),z+.04*noise(x*5,2,2)),V(.12*noise(x*6,z*6,3),1,.12*noise(x*6,z*6,9)).normalize(),0,0,(j<1||j===A||i<1||i===A)?.35:(j%4===1||i===2||i===A-2)?.95:((i+j)%3?.42:.6)*rr(.8,1.1)))}for(let j=0;j<A;j++)for(let i=0;i<A;i++){const a=b[j*(A+1)+i],B=a+1,c=a+A+1,d=c+1;m.I.push(a,d,B,a,c,d)}}
  for(const x of[-1.25,-1.02]){blob('metal',P(x,F+.05,1.95),V(.05,.055,.14),Q(rr(-.2,.2)),10,7,.35);tube('metal',[P(x,F+.04,1.88),P(x+.01,F+.32,1.87)],()=>.055,9,{tint:.35})}
  blob('cloth',P(-1.7,1.35,iz-.1),V(.24,.52,.08),Q(),16,12,.55,.75);for(const s of[-1,1])tube('cloth',[P(-1.7+s*.2,1.72,iz-.1),P(-1.7+s*.29,1.35,iz-.1),P(-1.7+s*.27,.98,iz-.12)],i=>[.07,.065,.055][i],8,{tint:.5});cb('plank',P(-1.7,1.86,iz-.04),V(1.1,.09,.03));
  scan('stove',0,P(2.33,F,1.55),-1.571,.95);tube('metal',[P(2.33,.9,1.55),P(2.33,2.2,1.55),P(2.33,3.1,1.55),P(2.33,4.75,1.55)],()=>.075,12);cb('metal',P(2.33,4.8,1.55),V(.26,.02,.26));lanterns.push({p:P(2.0,.55,1.4).toArray(),g:0,i:.45});
  scan('bucket',0,P(1.55,F,2.0),.6,.8);scan('axe',0,P(3.95,.5,5.0),0,1.1,{q:Q(.5,0,2.5)});scan('stump',0,P(3.95,-.1,4.95),1,.62);
  // outside: firewood under the eaves, a rain barrel, a bucket
  for(let j=0;j<5;j++)for(let i=0;i<9-(j===4?4:0);i++){const r=rr(.062,.088),x=1.05+i*.178+(j%2)*.08,y=.27+j*.145;slog(R()<.6?'pine':'logs',P(x,y,D+.2),P(x+rr(-.02,.02),y+rr(-.01,.01),D+.2+rr(.38,.5)),r,{s:7,wob:0,tint:rr(.6,1),end:rr(.7,1.1)})}
  scan('barrel',0,P(-2.35,0,D+.62),1,1);scan('bucket',0,P(-3.4,.0,D+.9),2,1);scan('bucket',1,P(-3.4,.0,D+.9),2,1);for(let i=0;i<5;i++)slog('pine',P(2.9+rr(-.5,.9),.07,4.1+rr(-.5,.6)),P(3.2+rr(-.5,.9),.07,4.2+rr(-.5,.6)),.06,{s:7,end:1});
  lantern(P(0,2.02,-.2),0,1.15,.45);lantern(P(1.15,2.0,D+.55),1,.55,.3);beam('logs',P(1.15,2.5,D),P(1.15,2.5,D+.65),.07);
  // everything leans a little
  for(const n in M)if(n.startsWith('cabin|')){const p=M[n].P;for(let i=0;i<p.length;i+=3){const x=p[i]-O.x,y=p[i+1];if(y<.3||Math.abs(p[i+2])>3.4&&y<1.2)continue;p[i]+=.013*(y-.3);p[i+1]+=.02*noise(x*.45,2,p[i+2]*.45)*Math.min(1,y-.3)}}},{r:9});
piece('ring',P=>{for(let i=0;i<11;i++){const a=i*.571+rr(-.1,.1);scan('mossrock',[0,1,3,5][i%4],P(Math.cos(a)*.7,.045,Math.sin(a)*.7),R()*6,rr(.12,.17),{tint:.5})}for(let i=0;i<6;i++){const a=i*1.05+rr(-.2,.2);slog('pine',P(Math.cos(a)*.42,.05,Math.sin(a)*.42),P(-Math.cos(a)*.08,.3,-Math.sin(a)*.08),.04,{s:7,tint:.22,end:.15})}
  for(const a of[.7,2.5,3.9]){const d=V(Math.cos(a),0,Math.sin(a)),s=V(-d.z,0,d.x),c=P(d.x*2.15,.17,d.z*2.15);const yw=Math.atan2(-s.z,s.x),k=0.436,mid=V(0.088*k,0,0.009*k).applyQuaternion(Q(yw));scan('deadlog',0,c.clone().sub(mid).setY(c.y-.17-(-0.315)*k-.03),yw,k,{tint:.8})}});
/* ---------- places to find ---------- */
piece('camp',P=>{tent(P);scan('firepit',0,P(3.05,-.09,0),.4,.86);for(let i=0;i<5;i++){const a=i*1.26+.3;slog('pine',P(3.05+Math.cos(a)*.4,.04,Math.sin(a)*.4),P(3.05-Math.cos(a)*.08,.24,-Math.sin(a)*.08),.04,{s:7,tint:.2,end:.12})}
  scan('pot',0,P(3.75,0,.72),2.1,1);scan('stool',0,P(2.75,0,1.35),.5,1);scan('stool',0,P(4.25,.14,-.35),0,1,{q:Q(.7,1.35,.2)});scan('boots',0,P(1.72,0,-.42),1.75,1);for(const[x,z,t]of[[3.95,.3,0],[4.05,.42,1.57],[2.3,.75,1.57],[3.3,-1.15,0]])scan('tin',0,P(x,t?.055:0,z),0,.85,{q:Q(x*3,t,0)});
  slog('pine',P(2.5,.16,-1.9),P(4.1,.15,-1.75),.19,{s:12,end:.8,tint:.65});scan('lamp',0,P(1.95,0,.95),.9,1);cb('glow1',P(1.95,.17,.95),V(.05,.09,.05));lanterns.push({p:P(1.95,.3,.95).toArray(),g:1,i:1})},{r:5,loot:[[2.2,-1.3]],page:[1.7,1.6]});
piece('shrooms',P=>{blend('shrooms');for(let k=0;k<7;k++){const a=k*.93;lanterns.push({p:P(Math.cos(a)*1.9,1,Math.sin(a)*1.9).toArray(),g:4,i:.5})}},{r:5,loot:[[2.4,1.2]]});
piece('graves',graves,{r:6,loot:[[-3.4,3.4]],page:[0,-3.3]});
piece('tower',P=>{const y=6.4;blend('tower');lantern(P(0,y+1.85,0),1,1.4,.4)},{r:5,loot:[[-1.1,1.1,6.45]],page:[1.0,-1.1,6.45]});
piece('stones',P=>{blend('stones');for(let i=0;i<9;i+=3){const a=i*.7;lanterns.push({p:P(Math.cos(a)*1.5,.45,Math.sin(a)*1.5).toArray(),g:1,i:.6})}for(let i=0;i<9;i++)cb('glow1',P(Math.cos(i*.7)*1.5,.2,Math.sin(i*.7)*1.5),V(.014,.045,.014));
  for(const[a,h]of[[.35,2.2],[3.5,2.4]]){const c=P(Math.cos(a)*2.9,0,Math.sin(a)*2.9),k=(x,y)=>c.clone().add(V(x,h*.5+y,0));beam('bark',c,k(0,h*.35),.05);tube('bark',[k(-.5,.2),k(0,.28),k(.5,.2)],()=>.03,6);tube('bark',[k(0,-.2),k(-.18,-.5),k(-.3,-.9)],()=>.028,6);tube('bark',[k(0,-.2),k(.18,-.5),k(.3,-.9)],()=>.028,6);tube('bark',[...Array(9)].map((_,i)=>k(Math.sin(i/8*6.283)*.16,h*.35+.16-Math.cos(i/8*6.283)*.16)),()=>.022,5,{cap:false})}},{r:6,loot:[[1.4,.9],[-3,2]],page:[-1.1,-1.3]});
piece('plane',plane,{r:8,loot:[[-7.4,-2.2],[.6,.35,.55],[-6.6,3.3]],page:[-2.6,.35,.42]});
// the room behind the bunker door: somebody lived here, and counted
function inside(P){for(const[y,k]of[[.42,1],[1.35,.8]]){cb('steel',P(-1.75,y,-3.6),V(.8,.05,1.9));cb('cloth',P(-1.75,y+.09,-3.6),V(.74,.13,1.82),Q(),{tint:k});blob('cloth',P(-1.75,y+.2,-2.9),V(.27,.08,.18),Q(),12,8,1.2)}for(const x of[-2.13,-1.37])for(const z of[-4.52,-2.68])cb('metal',P(x,.95,z),V(.05,1.85,.05));
  cb('wood',P(1.75,.76,-4.3),V(.75,.06,1.6));for(const x of[1.44,2.08])for(const z of[-5.02,-3.58])cb('wood',P(x,.38,z),V(.07,.74,.07));cb('steel',P(1.95,.97,-4.75),V(.32,.36,.5));cb('glow1',P(1.785,1.03,-4.62),V(.01,.05,.12));for(const z of[-4.72,-4.86])tube('metal',[P(1.79,.92,z),P(1.75,.92,z)],()=>.028,8);tube('metal',[P(1.95,1.14,-4.92),P(1.9,1.9,-4.98)],()=>.006,4);
  scan('stool',0,P(1.05,.04,-4.2),.4);scan('pot',0,P(1.7,.79,-3.72),1);scan('tin',0,P(1.55,.79,-3.95),1);scan('boots',0,P(-1.3,.04,-4.9),2.2);
  // days, in fives, on the back wall
  for(let r=0;r<4;r++)for(let g=0;g<(r===3?2:6);g++){const x=-.35+g*.36,y=1.95-r*.24;for(let i=0;i<4;i++)cb('wax',P(x+i*.05+rr(-.006,.006),y+rr(-.01,.01),-6.146),V(.011,.15,.006),Q(0,0,rr(-.09,.09)),{tint:.6});if(!(r===3&&g===1))cb('wax',P(x+.075,y,-6.144),V(.25,.011,.006),Q(0,0,.5),{tint:.6})}
  tube('metal',[P(0,2.3,-3.9),P(0,2.05,-3.9)],()=>.012,5);cb('glow1',P(0,2.02,-3.9),V(.5,.05,.09));lanterns.push({p:P(0,1.85,-3.9).toArray(),g:1,i:1.5})}
piece('bunker',P=>{blend('bunker');inside(P);
  cb('glow1',P(0,2.12,-1.05),V(.5,.07,.07));lanterns.push({p:P(0,1.9,-.6).toArray(),g:1,i:1.1});for(const[x,z]of[[-3.1,-1.6],[3.2,-2.4],[-3.2,-5]])boulder(O.x+x,z,1.1,.3);},{r:7.4,loot:[[-.75,.2,.05],[.75,.5,.05],[-1.55,-5.6,.05],[-.75,-5.75,.05],[1.6,-2.4,.05]],page:[1.75,-4.1,.83]});
/* ---------- things you pick up ---------- */
piece('crate',P=>{blend('crate');cb('occl',P(0,-5,0),V(.1,.1,.1))});
piece('lid',()=>blend('lid'));
piece('log',()=>blend('log'));
piece('can',()=>blend('can'));
piece('page',P=>{cb('wax',P(0,.012,0),V(.21,.006,.29),Q(.2));cb('wax',P(.03,.02,.02),V(.21,.006,.29),Q(-.15));boulder(O.x-.03,.02,.055,-.1)});
const tx={leavesplants:{c:'plants.png',mask:.42},pine:{c:'pine.jpg',n:'pine_n.jpg'},litter:{c:'litter.jpg',n:'litter_n.jpg'}};for(const n of['stump','mossrock','deadlog','stove','axe','bucket','barrel','twigs','suitcase','spade','lamp','vest','pot','stool','tin','boots','firepit'])tx['s_'+n]={c:`s_${n}.jpg`,n:`s_${n}_n.jpg`};
for(const n of['hull','canvas','soil','seat','grave','epitaph'])tx[n]={c:n+'.jpg',n:n+'_n.jpg'};tx.stripe=tx.frame=tx.hull;tx.bedding=tx.canvas;tx.decal={c:'decal.png',mask:.4};
// the leaf litter only comes along for its textures
piece('litter',P=>cb('litter',P(0,0,0),V(.1,.1,.1)));
/* ---------- later finds. They stand after everything else, so the older pieces come out exactly as before ---------- */
// a camper somebody lived in. You can hide in it: the monster cannot see you in there while your light is off
piece('camper',P=>{const L=4.4,W=2.1,f=.42,t=.07,top=2.5,hw=W/2,hl=L/2,wall=(m,x0,x1,y0,y1,z)=>cb(m,P((x0+x1)/2,(y0+y1)/2,z),V(x1-x0,y1-y0,t),Q(),{su:2});
  cb('wood',P(0,f-.05,0),V(L,.1,W));cb('metal',P(0,f-.17,0),V(L-.3,.14,W-.5));
  // back wall with a long window, front wall with the door and a small one
  wall('hull',-hl,hl,f,1.3,-hw);wall('hull',-hl,hl,1.86,top,-hw);wall('hull',-hl,-1.5,1.3,1.86,-hw);wall('hull',-.2,hl,1.3,1.86,-hw);
  wall('hull',-hl,.35,f,1.3,hw);wall('hull',-hl,.35,1.86,top,hw);wall('hull',-hl,-1.4,1.3,1.86,hw);wall('hull',-.5,.35,1.3,1.86,hw);wall('hull',1.2,hl,f,top,hw);wall('hull',.35,1.2,2.3,top,hw);
  for(const s of[-1,1])cb('hull',P(s*hl,(f+top)/2,0),V(t,top-f,W),Q(),{su:2});cb('hull',P(0,top+.03,0),V(L-.16,.08,W-.16),Q(),{su:2});
  for(const s of[-1,1]){tube('hull',[P(-hl,top-.05,s*(hw-.05)),P(0,top-.05,s*(hw-.05)),P(hl,top-.05,s*(hw-.05))],()=>.12,8,{ur:1,vs:2});tube('hull',[P(s*(hl-.05),top-.05,-hw),P(s*(hl-.05),top-.05,0),P(s*(hl-.05),top-.05,hw)],()=>.12,8,{ur:1,vs:2});for(const k of[-1,1])tube('hull',[P(s*(hl-.02),f-.1,k*(hw-.02)),P(s*(hl-.02),1.4,k*(hw-.02)),P(s*(hl-.02),top,k*(hw-.02))],()=>.07,7,{ur:1,vs:2})}
  for(const[x0,x1]of[[-hl,.35],[1.2,hl]])cb('stripe',P((x0+x1)/2,.98,hw+.04),V(x1-x0,.15,.012));cb('stripe',P(0,.98,-hw-.04),V(L,.15,.012));
  // what is left of the windows, and rags for curtains
  cb('pane',P(-1.18,1.58,-hw),V(.6,.54,.012));cb('pane',P(-1.2,1.44,hw),V(.36,.26,.012),Q(0,0,.12));for(const[x,z,w]of[[-1.42,-hw+.09,.22],[-.3,-hw+.09,.3],[-.56,hw-.09,.26]]){for(let i=0;i<3;i++)cb('bedding',P(x+(i-1)*w/3,1.52+rr(-.02,.02),z+rr(-.015,.015)),V(w/3+.02,.74+rr(-.1,.06),.02),Q(rr(-.25,.25)))}tube('metal',[P(-1.6,1.9,-hw+.09),P(-.9,1.88,-hw+.09),P(-.1,1.9,-hw+.09)],()=>.011,5);
  // the door hangs open, with a plank up to it
  cb('hull',P(1.42,1.36,hw+.42),V(.84,1.8,.05),Q(-1.15),{su:2});cb('wood',P(.78,.2,hw+.52),V(.66,.05,1.16),Q(0,.4));
  // inside: benches and a table at one end, a bed at the other
  cb('wood',P(-1.85,.62,0),V(.55,.4,1.9),Q(),{tint:.7});cb('seat',P(-1.85,.88,0),V(.56,.14,1.88));cb('seat',P(-2.08,1.16,0),V(.12,.46,1.88));cb('wood',P(-1.12,1.06,-.35),V(.62,.04,.9));beam('metal',P(-1.12,f,-.35),P(-1.12,1.05,-.35),.05);
  cb('wood',P(1.72,.6,-.1),V(.86,.36,1.8),Q(),{tint:.6});cb('bedding',P(1.72,.85,-.1),V(.84,.16,1.76));cb('bedding',P(1.68,.95,.15),V(.9,.07,1.0),Q(.12,.03,.05));cb('bedding',P(1.72,.98,-.78),V(.6,.12,.34),Q(.2));
  cb('glow1',P(-1.2,1.17,-.55),V(.07,.12,.07));for(const y of[1.095,1.245])cb('metal',P(-1.2,y,-.55),V(.11,.025,.11));lanterns.push({p:P(-1.0,1.5,-.2).toArray(),g:1,i:.55});
  // flat wheels, the hitch, and what they left outside
  for(const s of[-1,1]){tube('iron',[P(-.45,.2,s*(hw-.12)),P(-.45,.2,s*(hw+.1))],()=>.31,18,{tint:.3});tube('metal',[P(-.45,.2,s*(hw+.1)),P(-.45,.2,s*(hw+.115))],()=>.15,12)}
  for(const s of[-1,1])beam('metal',P(hl,.3,s*.6),P(hl+1.0,.22,0),.07);tube('metal',[P(hl+.9,.0,0),P(hl+.9,.5,0)],()=>.04,8);cb('wood',P(-1.9,.1,.6),V(.4,.3,.4));
  scan('stool',0,P(-1.0,0,2.35),.6);scan('pot',0,P(-.45,0,2.7),1.1);scan('boots',0,P(.1,.0,1.5),2.4);boulder(O.x-2.9,1.3,.4,-.05)},{r:5,loot:[[-.35,-.62,.42],[-3.2,-.8]],page:[-1.12,-.12,1.085]});
// an old well with a little roof. Something is down there
piece('well',P=>{blend('well');scan('bucket',0,P(1.35,0,.75),.8)},{r:5,loot:[[-1.8,1.0],[1.9,-1.2]],page:[.0,1.45]});
/* ---------- the ending: the other ring, where Moss waits, and the blue lanterns that lead there. +z is where you come from ---------- */
piece('gate',P=>{const RZ=-3.2,cy=1.75,r0=1.85,pt=(a,r=r0,z=0)=>P(Math.cos(a)*r,cy+Math.sin(a)*r,RZ+z);
  // broken concrete slabs round it
  for(let i=0;i<5;i++)for(let j=0;j<4;j++){if(R()<.16&&i%4)continue;cb('concrete',P(-2.5+i*1.25+rr(-.04,.04),-.02+rr(-.025,.025),RZ-1.4+j*1.15+rr(-.04,.04)),V(1.2,.2,1.1),Q(rr(-.04,.04),rr(-.02,.02),rr(-.02,.02)),{su:1.2,tint:rr(.6,1)})}
  // the ring, with a piece torn out of the outside so the insides show
  const N=22;for(let i=0;i<N;i++){const a=i/N*6.2832,b=(i+.93)/N*6.2832,torn=i>2&&i<6;tube(torn?'iron':'hull',[a,(a+b)/2,b].map(q=>pt(q)),(k,t,g)=>torn?.075:.19*(1+.1*Math.cos(g*4)),torn?8:14,{ur:2,vs:1,tint:rr(.3,.55)});if(!torn){tube('hazard',[a+.02,a+.05].map(q=>pt(q)),()=>.2,14,{tint:.25});if(i%2)cb('iron',pt((a+b)/2,r0+.17),V(.3,.16,.34),Q(0,0,(a+b)/2+1.571))}else{for(let k=0;k<3;k++)tube('softwire',[pt(a,r0+rr(-.09,.09),rr(-.09,.09)),pt((a+b)/2,r0+rr(-.16,.16),rr(-.14,.14)),pt(b,r0+rr(-.09,.09),rr(-.09,.09))],()=>.017,5,{cap:false});if(i===4)for(let k=0;k<4;k++)tube('softwire',[pt(a,r0,0),pt(a,r0+.25,.1*k-.15),pt(a,r0+.42+.05*k,.12*k-.2).add(V(.1,-.35-.12*k,0)),pt(a,r0+.44+.05*k,.13*k-.2).add(V(.14,-.75-.2*k,0))],()=>.015,5)}}
  for(const s of[-1,1]){cb('concrete',P(s*1.62,.3,RZ),V(.75,.75,.95),Q(0,0,s*.06),{su:1.4});beam('iron',P(s*2.6,0,RZ-.7),P(s*1.55,1.25,RZ-.1),.13);beam('iron',P(s*2.6,0,RZ+.7),P(s*1.55,1.25,RZ+.1),.13)}
  cb('concrete',P(0,.08,RZ+.75),V(2.4,.16,.5),Q(),{su:1.4});cb('iron',P(0,.1,RZ),V(2.6,.06,.8));
  // the machine with the lever, and its cables
  cb('hull',P(2.25,.42,-1.5),V(.62,.84,.5),Q(),{tint:.45});cb('hazard',P(2.25,.845,-1.5),V(.64,.03,.52),Q(),{tint:.6});cb('iron',P(2.25,.5,-1.24),V(.44,.4,.03));for(let i=0;i<3;i++)blob('glowblue',P(2.1+i*.15,.62,-1.222),V(.022,.022,.014));for(let i=0;i<4;i++)cb('metal',P(2.25,.36+i*.05,-1.22),V(.34,.015,.02));
  for(let k=0;k<4;k++)tube('softwire',[P(2.1+k*.1,.3,-1.76),P(2.2+k*.12,.03,-2.1),P(2.1+k*.09,.03,-2.7),P(1.75+k*.06,.2,RZ+.25)],()=>.028,6);
  // Moss's camp: he has been here a while
  tent((x,y,z)=>P(-5.0+x*.0+z*.95,y,-1.9-x*.95),0);scan('stool',0,P(-2.0,-.01,-2.0),.9);scan('lamp',0,P(-2.7,1.32,-1.9),0);for(const a of[0,2.1,4.2])beam('bark',P(-2.7+Math.cos(a)*.34,0,-1.9+Math.sin(a)*.34),P(-2.7+Math.cos(a)*.05,1.32,-1.9+Math.sin(a)*.05),.05);blob('glowblue',P(-2.7,1.47,-1.9),V(.055,.075,.055));lanterns.push({p:P(-2.7,1.6,-1.6).toArray(),g:1,i:.7});
  {const c=P(-3.3,0,.9);cb('wood',c.clone().add(V(0,.28,0)),V(.95,.06,.6));for(const x of[-.4,.4])for(const z of[-.22,.22])cb('wood',c.clone().add(V(x,.13,z)),V(.07,.28,.07));cb('metal',c.clone().add(V(-.12,.49,0)),V(.46,.34,.26),Q(.25));cb('iron',c.clone().add(V(-.04,.49,.135)),V(.17,.22,.02),Q(.25));blob('glowblue',c.clone().add(V(-.24,.57,.17)),V(.016,.016,.012));tube('metal',[c.clone().add(V(-.3,.64,-.05)),c.clone().add(V(-.36,1.55,-.12))],()=>.007,5);scan('tin',0,c.clone().add(V(.3,.31,.05)),.5);cb('wax',c.clone().add(V(.24,.315,-.16)),V(.2,.006,.27),Q(.4))}
  scan('pot',0,P(-1.9,.0,1.9),.4);scan('boots',0,P(-4.0,0,1.6),1);
  // tally marks: a post for every ten nights
  for(let k=0;k<3;k++){const p=P(4.3+k*.42,0,1.5-k*.7);tube('bark',[p,p.clone().add(V(rr(-.04,.04),1.25+k*.12,rr(-.04,.04)))],()=>.085,9,{ur:1,vs:1.2});for(let i=0;i<10;i++)cb('wax',p.clone().add(V(0,.35+i*.08,.084)),V(.1,.012,.014),Q(0,0,rr(-.12,.12)))}
  for(let i=0;i<6;i++){const a=[2.4,.5,3.6,5.9,5.2,4.4][i];boulder(O.x+Math.cos(a)*rr(6.4,7.2),-1+Math.sin(a)*rr(5.8,6.4),rr(.5,1.0),.3)}},{r:8});
piece('gatelever',P=>{tube('iron',[P(0,0,0),P(0,.2,0),P(0,.4,0)],()=>.021,9);blob('hazard',P(0,.43,0),V(.052,.06,.052),Q(),14,10);cb('occl',P(0,-5,0),V(.1,.1,.1))});
piece('bluelamp',P=>{blend('bluelamp');const c=P(.44,1.62,0);rope(c.clone().add(V(0,.33,0)),c.clone().add(V(0,.17,0)),0,.008,1);for(const y of[.14,-.14])cb('metal',c.clone().add(V(0,y,0)),V(.19,.03,.19));cb('metal',c.clone().add(V(0,.175,0)),V(.1,.045,.1));for(const a of[-1,1])for(const b of[-1,1])cb('metal',c.clone().add(V(a*.078,0,b*.078)),V(.013,.27,.013));cb('glowblue',c,V(.115,.22,.115));});
// the bunker door, hung on its left edge
piece('bunkdoor',()=>blend('bunkdoor'));
await save('woods.glb','The endless forest',{parts},tx);

// Builds The Ravine: node build_map.mjs  ->  ../ravine.glb   (y is up, 1 unit = 1 metre)
import * as T from 'three';import fs from 'node:fs';import {Worker} from 'node:worker_threads';
const t0=Date.now(),log=(...a)=>console.log(((Date.now()-t0)/1000).toFixed(1)+'s',...a);
let seed=20260;const R=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},rr=(a,b)=>a+(b-a)*R();
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),cl=(x,a,b)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
/* ---------- noise ---------- */
const PM=new Uint8Array(512);{const p=[...Array(256).keys()];for(let i=255;i;i--){const j=R()*(i+1)|0;[p[i],p[j]]=[p[j],p[i]]}for(let i=0;i<512;i++)PM[i]=p[i&255]}
const gr=(h,x,y,z)=>{h&=15;const u=h<8?x:y,v=h<4?y:h===12||h===14?x:z;return((h&1)?-u:u)+((h&2)?-v:v)},fd=t=>t*t*t*(t*(t*6-15)+10);
function noise(x,y,z){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z);x-=X;y-=Y;z-=Z;const u=fd(x),v=fd(y),w=fd(z),i=X&255,j=Y&255,k=Z&255,A=PM[i]+j,AA=PM[A&255]+k,AB=PM[(A+1)&255]+k,B=PM[i+1]+j,BA=PM[B&255]+k,BB=PM[(B+1)&255]+k;
  return mix(mix(mix(gr(PM[AA],x,y,z),gr(PM[BA],x-1,y,z),u),mix(gr(PM[AB],x,y-1,z),gr(PM[BB],x-1,y-1,z),u),v),mix(mix(gr(PM[AA+1],x,y,z-1),gr(PM[BA+1],x-1,y,z-1),u),mix(gr(PM[AB+1],x,y-1,z-1),gr(PM[BB+1],x-1,y-1,z-1),u),v),w)}
/* ---------- the land ---------- */
const STUMP={x:-4,z:-17,y:2.7,r:4.95,ri:4.1,h:12.5},PAV={x:11,z:-7,y:1.1};
function ground0(x,z){return 1.1*noise(x*.07,3.3,z*.07)+.55*noise(x*.19,8.1,z*.19)+.16*noise(x*.6,1.7,z*.6)+3*Math.exp(-((x-STUMP.x)**2+(z-STUMP.z)**2)/95)-1.1*Math.exp(-((x-z*.25-1)**2)/10)*ss(-9,-2,z)+.5}
function ground(x,z){let g=ground0(x,z);g=mix(STUMP.y,g,ss(6.4,9.6,Math.hypot(x-STUMP.x,z-STUMP.z)));g=mix(PAV.y-.12,g,ss(3.6,6.5,Math.hypot((x-PAV.x)*.85,z-PAV.z)));return g}
const wallR=a=>27+2.3*Math.sin(2*a+.6)+1.5*Math.sin(3*a+2)+.9*Math.sin(5*a+1);
const gy=ground(21,0),CAVE=[[V(20.5,gy+1.1,0),1.7],[V(27,gy+1.0,.8),1.5],[V(32.5,gy+.4,-1.5),1.45],[V(36,gy+.6,-6),1.5],[V(36.5,gy+1.9,-10.5),3.6],[V(35,gy+4.2,-14.5),1.5],[V(31.5,gy+7.6,-17),1.4],[V(27,10.4,-16.5),1.5],[V(20,10.5,-14.5),1.7]];
function cave(p){let d=1e9;for(let i=0;i<CAVE.length-1;i++){const[a,ra]=CAVE[i],[b,rb]=CAVE[i+1],e=b.clone().sub(a),t=cl(p.clone().sub(a).dot(e)/e.lengthSq(),0,1),q=a.clone().addScaledVector(e,t).distanceTo(p)-mix(ra,rb,t);d=Math.min(d,q)}return d}
// density: above 0 is solid rock or soil
function solid(x,y,z){const g=ground(x,z)-y,r=Math.hypot(x,z);if(r<14&&y>0)return g;const a=Math.atan2(z,x);
  const n=1.9*noise(x*.13,y*.1,z*.13)+1.5*(.5-Math.abs(noise(x*.26,y*.2+9,z*.26))*2)+.5*noise(x*.6,y*.6,z*.6);
  const led=.8*ss(.3,.75,Math.abs(((y*.17+noise(x*.05,2,z*.05)*1.2)%1+1)%1*2-1)); // rough ledges
  let w=Math.min(r-(wallR(a)-y*.03)+n+led-.6,27+3*noise(x*.1,5,z*.1)-y);
  const k=1.6,h=cl(.5+.5*(g-w)/k,0,1);let s=mix(w,g,h)+k*h*(1-h);
  if(r>16){const c=cave(V(x,y,z))+.35*noise(x*.5,y*.5,z*.5);s=Math.min(s,c)}
  return s}
const M={};const mat=n=>M[n]||(M[n]={P:[],N:[],U:[],C:[],I:[],k:n==='leaves'?1:0});
const vtx=(m,p,n,u,v,c=1)=>{m.P.push(p.x,p.y,p.z);m.N.push(n.x,n.y,n.z);m.U.push(u,v);m.C.push(c);return m.P.length/3-1};
function terrain(){const S=.62,X0=-46,Z0=-46,Y0=-6,nx=149,nz=149,ny=59,D=new Float32Array(nx*ny*nz),id=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)D[id(i,j,k)]=solid(X0+i*S,Y0+j*S,Z0+k*S);
  const vi=new Int32Array(nx*ny*nz).fill(-1),pos=[],E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const c=[];let neg=0;for(let q=0;q<8;q++){const v=D[id(i+(q&1),j+(q>>1&1),k+(q>>2&1))];c.push(v);if(v>0)neg++}if(!neg||neg===8)continue;
    let x=0,y=0,z=0,n=0;for(const[a,b]of E)if(c[a]>0!==c[b]>0){const t=c[a]/(c[a]-c[b]);x+=mix(a&1,b&1,t);y+=mix(a>>1&1,b>>1&1,t);z+=mix(a>>2&1,b>>2&1,t);n++}
    vi[id(i,j,k)]=pos.length;pos.push(V(X0+(i+x/n)*S,Y0+(j+y/n)*S,Z0+(k+z/n)*S))}
  const nor=pos.map(p=>{const e=.22;return V(solid(p.x-e,p.y,p.z)-solid(p.x+e,p.y,p.z),solid(p.x,p.y-e,p.z)-solid(p.x,p.y+e,p.z),solid(p.x,p.y,p.z-e)-solid(p.x,p.y,p.z+e)).normalize()});
  const cache=new Map(),put=(a,ax,m,nm)=>{const key=a*8+ax+(nm?4:0);let v=cache.get(key);if(v===undefined){const p=pos[a],s=ax===1?2.6:3.6;v=vtx(m,p,nor[a],(ax===0?p.z:p.x)/s,(ax===1?p.z:p.y)/s);cache.set(key,v)}return v};
  const tri=(a,b,c)=>{const A=pos[a],r=Math.hypot(A.x,A.z);if(r>34&&A.y>12||r>43)return;const n=V().subVectors(pos[b],A).cross(V().subVectors(pos[c],A)).normalize(),up=n.y>.6,ax=up?1:Math.abs(n.x)>Math.abs(n.z)?0:2,m=mat(up?'ground':'rock');m.I.push(put(a,ax,m,up),put(b,ax,m,up),put(c,ax,m,up))};
  for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const s=D[id(i,j,k)]>0;for(let ax=0;ax<3;ax++){const o=ax===0?id(i+1,j,k):ax===1?id(i,j+1,k):id(i,j,k+1);if(s===D[o]>0)continue;
    const g=(a,b)=>ax===0?vi[id(i,j-a,k-b)]:ax===1?vi[id(i-b,j,k-a)]:vi[id(i-a,j-b,k)];let q=[g(0,0),g(1,0),g(1,1),g(0,1)];if(q.some(v=>v<0))continue;if(!s)q.reverse();tri(q[0],q[1],q[2]);tri(q[0],q[2],q[3])}}}
/* ---------- shapes ---------- */
// box: centre, size (x is the long, grain direction), rotation
function box(m,c,s,q,o={}){m=mat(m);const su=o.su||1.4,ou=R(),ov=R(),tint=o.tint||rr(.78,1.08),h=[s.x/2,s.y/2,s.z/2];
  for(const[ax,u,v]of[[0,2,1],[1,0,2],[2,0,1]])for(const d of[1,-1]){const n=V().setComponent(ax,d),b=[];for(const[i,j]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=V();p.setComponent(ax,d*h[ax]);p.setComponent(u,i*h[u]);p.setComponent(v,j*h[v]);const uu=p.getComponent(u)/su+ou,vv=p.getComponent(v)/su+ov;b.push(vtx(m,p.applyQuaternion(q).add(c),n.clone().applyQuaternion(q),uu,vv,tint))}
    const a=V().setComponent(u,1).cross(V().setComponent(v,1)).getComponent(ax)*d>0;m.I.push(...(a?[b[0],b[1],b[2],b[0],b[2],b[3]]:[b[0],b[2],b[1],b[0],b[3],b[2]]))}}
const Q=(y=0,x=0,z=0)=>new T.Quaternion().setFromEuler(new T.Euler(x,y,z,'YXZ')),along=(a,b,roll=0)=>{const x=b.clone().sub(a).normalize(),z=V().crossVectors(x,V(0,1,0));if(z.lengthSq()<1e-4)z.set(0,0,1);z.normalize();const y=V().crossVectors(z,x);return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z)).multiply(new T.Quaternion().setFromAxisAngle(V(1,0,0),roll))};
const beam=(m,a,b,h,w=h,o)=>box(m,a.clone().lerp(b,.5),V(a.distanceTo(b),h,w),along(a,b),o);
// tube along a path. rad(i,t,angle) gives the radius
function tube(m,path,rad,sides,o={}){m=mat(m);const n=path.length,ur=o.ur||1,vs=o.vs||1.6,tint=o.tint||rr(.85,1.05),off=R();let len=0,base=[],up=null;
  const rows=path.map((p,i)=>{const t=V().subVectors(path[Math.min(n-1,i+1)],path[Math.max(0,i-1)]).normalize();if(!up)up=Math.abs(t.y)>.9?V(1,0,0):V(0,1,0);const b=V().crossVectors(t,up).normalize(),a=V().crossVectors(b,t).normalize();up=a;if(i)len+=p.distanceTo(path[i-1]);
    const ring=[];for(let s=0;s<=sides;s++){const an=s%sides/sides*6.28318,r=rad(i,i/(n-1),an);ring.push(p.clone().addScaledVector(a,Math.cos(an)*r).addScaledVector(b,Math.sin(an)*r))}return{ring,len,p}});
  rows.forEach((w,i)=>{for(let s=0;s<=sides;s++){const d1=V().subVectors(rows[Math.min(n-1,i+1)].ring[s],rows[Math.max(0,i-1)].ring[s]),d2=V().subVectors(w.ring[(s+1)%sides],w.ring[(s+sides-1)%sides]),nn=d2.cross(d1).normalize();if(nn.dot(V().subVectors(w.ring[s],w.p))<0)nn.negate();const v=vtx(m,w.ring[s],nn,s/sides*ur+off,w.len/vs,tint);if(!s)base.push(v)}});
  const dirOK=()=>{const A=rows[0].ring[0],B=rows[0].ring[1],D=rows[1].ring[0];return V().subVectors(B,A).cross(V().subVectors(D,A)).dot(V().subVectors(A,rows[0].p))>0},ok=dirOK();
  for(let i=0;i<n-1;i++)for(let s=0;s<sides;s++){const a=base[i]+s,b=a+1,c=base[i+1]+s,d=c+1;m.I.push(...(ok?[a,b,d,a,d,c]:[a,d,b,a,c,d]))}
  if(o.cap!==false)for(const e of[0,n-1]){const w=rows[e],nn=V().subVectors(w.p,path[e?n-2:1]).normalize(),c=vtx(m,w.p,nn,.5,.5,tint),b=w.ring.slice(0,sides).map((q,s)=>vtx(m,q,nn,.5+Math.cos(s/sides*6.283)*.3,.5+Math.sin(s/sides*6.283)*.3,tint));for(let s=0;s<sides;s++)m.I.push(...((e?ok:!ok)?[c,b[s],b[(s+1)%sides]]:[c,b[(s+1)%sides],b[s]]))}}
const rope=(a,b,sag=0,r=.018,k=8)=>tube('rope',[...Array(k+1)].map((_,i)=>a.clone().lerp(b,i/k).add(V(0,-sag*4*(i/k)*(1-i/k),0))),()=>r,5,{ur:1,vs:.2,cap:false});
function boulder(x,z,s,sink=.35,y){const g=new T.IcosahedronGeometry(1,5),p=g.attributes.position,o=R()*99,sc=V(rr(.8,1.3),rr(.6,.95),rr(.8,1.2)),f=v=>{let q=1+.34*noise(v.x*1.1+o,v.y*1.1+o,v.z*1.1)+.13*noise(v.x*2.7+o,v.y*2.7+o,v.z*2.7)+.05*noise(v.x*6+o,v.y*6+o,v.z*6);return v.clone().multiply(sc).multiplyScalar(s*q)};
  const m=mat('rock'),c=V(x,(y??ground(x,z))+s*(sc.y-sink-.3),z),map=new Map();for(let i=0;i<p.count;i++){const v=V().fromBufferAttribute(p,i),key=v.toArray().map(q=>q.toFixed(4)).join();if(!map.has(key)){const a=V(0,1,0).cross(v);if(a.lengthSq()<1e-6)a.set(1,0,0);a.normalize();const b=v.clone().cross(a),e=.05,w=f(v),n=f(v.clone().addScaledVector(a,e).normalize()).sub(w).cross(f(v.clone().addScaledVector(b,e).normalize()).sub(w)).normalize();if(n.dot(v)<0)n.negate();const u=w.add(c);map.set(key,vtx(m,u,n,(u.x+u.z*.5)/3,(u.y+u.z*.5)/3))}m.I.push(map.get(key))}}
/* ---------- lanterns: light is baked in per group, so each group can flicker on its own ---------- */
const lanterns=[];
function lantern(p,g,i=1,hang=.35){const c=p;if(hang)rope(c.clone().add(V(0,hang+.17,0)),c.clone().add(V(0,.17,0)),0,.008,1);const q=Q(R()*6);
  box('metal',c.clone().add(V(0,.13,0)),V(.17,.03,.17),q);box('metal',c.clone().add(V(0,.16,0)),V(.09,.04,.09),q);box('metal',c.clone().add(V(0,-.13,0)),V(.17,.03,.17),q);
  for(const a of[-1,1])for(const b of[-1,1])box('metal',c.clone().add(V(a*.07,0,b*.07).applyQuaternion(q)),V(.012,.25,.012),q);
  box('glow'+g,c,V(.1,.2,.1),q);lanterns.push({p:c.toArray(),g,i})}
/* ---------- the giant hollow stump ---------- */
const doorA=1.25,winA=[[-.9,7.1],[3.3,6.5],[4.6,8.2]],UP={a:2.45,y:6.2}; // angles measured from +x towards +z
function stump(){const m=mat('bark'),hm=mat('heart'),nt=132,ny=46,C=V(STUMP.x,STUMP.y,STUMP.z),top=a=>STUMP.h+1.1*noise(Math.cos(a)*2.2,4,Math.sin(a)*2.2)+.7*noise(Math.cos(a)*7,1,Math.sin(a)*7);
  const flare=(a,y)=>1.5*Math.exp(-y/1.1)*(.45+.55*Math.pow(.5+.5*Math.sin(a*7+1+Math.sin(a*2)),2)),ro=(a,y)=>STUMP.r-y*.035+flare(a,y)+.22*noise(Math.cos(a)*5,y*.22,Math.sin(a)*5)+.1*Math.sin(a*19+noise(a*3,y*.3,1)*5),ri=(a,y)=>STUMP.ri-y*.02+.14*noise(Math.cos(a)*4,y*.4+7,Math.sin(a)*4);
  const ad=(a,b)=>Math.atan2(Math.sin(a-b),Math.cos(a-b)),HO=[[doorA,.7,.95,1.75],[UP.a,UP.y+.95,.8,1.15],...winA.map(([b,c])=>[b,c,.42,.5])],hv=([b,c,w,h],a,y)=>Math.pow(Math.pow(Math.abs(ad(a,b)*4.5/w),2.6)+Math.pow(Math.abs((y-c)/h),2.6),1/2.6),open=(a,y)=>HO.some(q=>hv(q,a,y)<1);
  const yAt=(a,k)=>{const f=k/ny;return f*f*.25*top(a)+f*.75*top(a)-.7*(1-f)},A=j=>j/nt*6.28318,cellO=(j,k)=>k>=0&&k<ny&&open(A(j+.5),yAt(A(j+.5),k+.5)),warps=new Map(),warp=(a,k)=>{const j=a/6.28318*nt,y=yAt(a,k);if(Math.abs(j-Math.round(j))>1e-6||k%1)return[a,y];const J=Math.round(j)%nt,key=J*1000+k;if(!warps.has(key)){const c=[cellO(J-1,k-1),cellO(J,k-1),cellO(J-1,k),cellO(J,k)];let w=[0,0];if(c.some(q=>q)&&!c.every(q=>q)){const q=HO.reduce((m,h)=>hv(h,a,y)<hv(m,a,y)?h:m),v=hv(q,a,y);w=[ad(a,q[0])*(1/v-1),(y-q[1])*(1/v-1)]}warps.set(key,w)}const w=warps.get(key);return[a+w[0],y+w[1]]},at=(a,k,o)=>{const w=warp(a,k);a=w[0];const y=w[1],r=(o?ro:ri)(a,Math.max(0,y));return V(Math.cos(a)*r,y,Math.sin(a)*r).add(C)};
  const nn=(a,k,o)=>{const e=.02,u=at(a+e,k,o).sub(at(a-e,k,o)),v=at(a,Math.min(ny,k+.3),o).sub(at(a,Math.max(0,k-.3),o)),n=v.cross(u).normalize();return o?n:n.negate()};
  const ids=[0,1].map(o=>[...Array(ny+1)].map((_,k)=>[...Array(nt+1)].map((_,j)=>vtx(o?m:hm,at(A(j),k,o),nn(A(j),k,o),j/nt*(o?16:9),k/ny*(o?7:4.5),1))));
  const isO=(j,k)=>{j=(j+nt)%nt;return k>=0&&k<ny&&cellO(j,k)};
  const side=(a,b,c,d,n)=>{const v=[a,b,c,d].map((p,i)=>vtx(hm,p,n,(p.x+p.z)*.45,p.y*.35,.8)),f=V().subVectors(b,a).cross(V().subVectors(c,a)).dot(n)>0;hm.I.push(...(f?[v[0],v[1],v[2],v[0],v[2],v[3]]:[v[0],v[2],v[1],v[0],v[3],v[2]]))};
  for(let k=0;k<ny;k++)for(let j=0;j<nt;j++){if(isO(j,k))continue;const q=o=>[ids[o][k][j],ids[o][k][j+1],ids[o][k+1][j+1],ids[o][k+1][j]];let[a,b,c,d]=q(1);m.I.push(a,c,b,a,d,c);[a,b,c,d]=q(0);hm.I.push(a,b,c,a,c,d);
    const e=(j1,k1,j2,k2,n)=>side(at(A(j1),k1,1),at(A(j2),k2,1),at(A(j2),k2,0),at(A(j1),k1,0),n),am=A(j+.5),tg=V(-Math.sin(am),0,Math.cos(am));
    if(isO(j-1,k))e(j,k,j,k+1,tg.clone().negate());if(isO(j+1,k))e(j+1,k,j+1,k+1,tg.clone());if(k&&isO(j,k-1))e(j,k,j+1,k,V(0,-1,0));if(k===ny-1||isO(j,k+1))e(j,k+1,j+1,k+1,V(0,1,0))}
  // plank floor, spiral steps up the inside wall, and a ledge at the upper doorway
  disc('rings',C.clone().add(V(0,.06,0)),4.5,1,(x,z)=>.018*noise(x*1.3,2,z*1.3));
  const N=19,st=doorA+1.0,en=UP.a+6.283-.55;for(let i=0;i<N;i++){const f=i/(N-1),a=mix(st,en,f),y=mix(.65,UP.y-.45,f),r=STUMP.ri-.38;box('wood',C.clone().add(V(Math.cos(a)*r,y,Math.sin(a)*r)),V(1.0,.09,.74),Q(-a,0,rr(-.05,.05)));beam('wood',C.clone().add(V(Math.cos(a)*(r-.3),y-.04,Math.sin(a)*(r-.3))),C.clone().add(V(Math.cos(a)*(r+.45),y-.5,Math.sin(a)*(r+.45))),.07)}
  for(let i=0;i<6;i++){const r=STUMP.ri-.95+i*.34;box('wood',C.clone().add(V(Math.cos(UP.a)*r,UP.y-.05,Math.sin(UP.a)*r)),V(2.0,.07,.32),Q(-UP.a+1.5708))}
  lantern(C.clone().add(V(.5,2.75,.3)),0,2.3,5.85);beam('wood',C.clone().add(V(-4,8.8,.3)),C.clone().add(V(4,8.8,.3)),.18,.18);
  const dv=V(Math.cos(doorA+.42),0,Math.sin(doorA+.42));lantern(C.clone().add(dv.clone().multiplyScalar(5.6)).add(V(0,2.35,0)),0,.8,.25);beam('wood',C.clone().add(dv.clone().multiplyScalar(4.4)).add(V(0,2.8,0)),C.clone().add(dv.clone().multiplyScalar(5.7)).add(V(0,2.8,0)),.08);
  den(C,ri)}
// round slab top (a slice of trunk); uv covers the whole picture once
function disc(n,c,r,tint=1,f=()=>0){const m=mat(n),K=r>1?14:2,S=r>1?64:14,row=[];for(let k=0;k<=K;k++)row.push([...Array(S)].map((_,s)=>{const a=s/S*6.28318,q=r*k/K,x=Math.cos(a)*q,z=Math.sin(a)*q;return vtx(m,V(c.x+x,c.y+f(x,z),c.z+z),V(0,1,0),.5+x/r*.5,.5+z/r*.5,tint)}));for(let k=0;k<K;k++)for(let s=0;s<S;s++){const a=row[k][s],b=row[k][(s+1)%S],d=row[k+1][s],e=row[k+1][(s+1)%S];m.I.push(a,e,d);if(k)m.I.push(a,b,e)}}
function blob(n,c,s,q=Q(),A=12,B=8,tint=1,pw=1){const m=mat(n),id=[];for(let i=0;i<=B;i++)for(let j=0;j<=A;j++){const p=i/B*Math.PI,a=j/A*6.28318,u=V(Math.sin(p)*Math.cos(a),Math.cos(p),Math.sin(p)*Math.sin(a)),w=V(...u.toArray().map(v=>Math.sign(v)*Math.abs(v)**pw));id.push(vtx(m,w.multiply(s).applyQuaternion(q).add(c),u.clone().divide(s).normalize().applyQuaternion(q),j/A,i/B,tint))}for(let i=0;i<B;i++)for(let j=0;j<A;j++){const a=id[i*(A+1)+j],b=id[i*(A+1)+j+1],d=id[(i+1)*(A+1)+j],e=id[(i+1)*(A+1)+j+1];m.I.push(a,b,e,a,e,d)}}
/* ---------- the ranger's hideout: where you start ---------- */
const RADIO=V(),WALKIES=[];
function den(C,ri){const dir=a=>V(Math.cos(a),0,Math.sin(a)),wall=(a,y,o=.1)=>C.clone().addScaledVector(dir(a),ri(a,y)-o).add(V(0,y,0)),at=(a,r,y=.07)=>C.clone().addScaledVector(dir(a),r).add(V(0,y,0)),face=a=>dir(a).negate();
  sign(wall(5.5,1.35,.16),face(5.5),0,1.1,'boards');sign(wall(.22,1.2,.16),face(.22),1,1.05,'boards');sign(wall(doorA,3.05,.16),face(doorA),2,.85,'boards');
  sign(wall(1.86,1.15,.15),face(1.86),2,.46);sign(wall(2.03,1.55,.15),face(2.03),2,.4);sign(wall(1.99,.85,.15),face(1.99),2,.36);
  // desk, radio, mug, papers, and a log to sit on
  {const a=5.5,q=Q(-a-1.5708),o=at(a,3.35,0),L=(x,y,z)=>V(x,y,z).applyQuaternion(q).add(o);for(let i=0;i<4;i++)box('wood',L(0,.56,(i-1.5)*.17),V(1.7,.05,.16),q);for(const x of[-.74,.74])for(const z of[-.24,.24])box('wood',L(x,.3,z),V(.08,.5,.08),q);for(const z of[-.24,.24])box('wood',L(0,.46,z),V(1.5,.09,.04),q);
    const s=wall(a,.75,.1).sub(L(0,.75,0)).dot(V(0,0,1).applyQuaternion(q))>0?1:-1,rq=q.clone().multiply(Q(.22)),r=L(-.42,.72,s*.06),K=(x,y,z)=>V(x,y,z).applyQuaternion(rq).add(r);RADIO.copy(r);box('metal',r,V(.46,.27,.2),rq);box('wood',K(0,.145,0),V(.48,.025,.22),rq);box('glow0',K(.1,.055,-s*.101),V(.18,.05,.008),rq);for(const x of[.04,.12,.19])blob('metal',K(x,-.05,-s*.105),V(.022,.022,.016),rq,8,6);for(let i=0;i<5;i++)box('rope',K(-.12,.07-i*.032,-s*.102),V(.15,.01,.008),rq);tube('metal',[K(-.18,.14,s*.04),K(-.25,.42,s*.05),K(-.32,.72,s*.06)],()=>.005,5,{cap:false});
    box('metal',L(.03,.6,s*.13),V(.4,.035,.1),q);for(let i=0;i<4;i++)WALKIES.push([...L(-.12+i*.1,.685,s*.13).toArray(),Math.atan2(V(0,0,-s).applyQuaternion(q).x,V(0,0,-s).applyQuaternion(q).z)]); // charging rack
    lanterns.push({p:K(.1,.08,-s*.3).toArray(),g:0,i:.1,h:0});tube('metal',[L(.3,.585,.02),L(.3,.7,.02)],()=>.042,10);for(let i=0;i<4;i++)box('wax',L(.5+rr(-.12,.12),.588+i*.004,rr(-.12,.12)),V(.2,.003,.28),q.clone().multiply(Q(rr(-.7,.7))),{tint:.9});
    const st=at(a,2.45);tube('bark',[st,st.clone().add(V(0,.17,0)),st.clone().add(V(0,.33,0))],()=>.2,14,{ur:2,cap:false});disc('rings',st.clone().add(V(0,.33,0)),.2)}
  {const st=at(.3,2.9);tube('bark',[st,st.clone().add(V(0,.13,0)),st.clone().add(V(0,.26,0))],()=>.24,14,{ur:2,cap:false});disc('rings',st.clone().add(V(0,.26,0)),.24)}
  // supply crates
  for(const[a,r,y,s,t]of[[6.02,3.45,0,.46,.3],[5.99,3.42,.47,.36,-.2]]){const q=Q(t),o=at(a,r,y+.07),h=s/2;box('wood',o.clone().add(V(0,h,0)),V(s-.05,s-.05,s-.05),q,{tint:.55});for(const u of[-1,1])for(const v of[-1,1]){box('wood',V(0,h+u*(h-.035),v*h).applyQuaternion(q).add(o),V(s+.03,.07,.03),q);box('wood',V(v*h,h+u*(h-.035),0).applyQuaternion(q).add(o),V(s+.03,.07,.03),q.clone().multiply(Q(1.5708)));box('wood',V(u*(h-.02),h,v*(h+.004)).applyQuaternion(q).add(o),V(s-.1,.06,.03),q.clone().multiply(new T.Quaternion().setFromAxisAngle(V(0,0,1),1.5708)))}}
  // a bedroll against the wall
  {const a=4.72,q=Q(-a-1.5708),o=at(a,3.2);for(let i=0;i<6;i++)blob('cloth',V((i-2.5)*.27,.07,0).applyQuaternion(q).add(o),V(.16,i>3?.095:.075,.34-(i<1?.05:0)),q.clone().multiply(Q(rr(-.05,.05))),20,10,.8,.55);blob('wax',V(.86,.12,.02).applyQuaternion(q).add(o),V(.14,.07,.24),q.clone().multiply(Q(.15)),18,10,.55,.6)}
  // the cellar hatch: chained shut, with light under it
  {const a=3.35,q=Q(-a),o=at(a,2.25,.03),L=(x,y,z)=>V(x,y,z).applyQuaternion(q).add(o),W=1.12;box('glow3',L(0,.045,0),V(W-.1,.012,W-.1),q);for(let i=0;i<5;i++)box('wood',L(0,.1,(i-2)*.222),V(W,.055,.165),q,{tint:.8});for(const s of[-1,1]){box('wood',L(0,.075,s*(W/2+.06)),V(W+.26,.13,.12),q);box('wood',L(s*(W/2+.06),.075,0),V(W,.13,.12),q.clone().multiply(Q(1.5708)));box('metal',L(s*.36,.133,0),V(.07,.012,W),q)}
    for(let i=0;i<17;i++){const t=(i-8)*.072;box('metal',L(t*.72,.15+.012*Math.cos(i*2),t*.95),V(.085,i%2?.014:.034,i%2?.034:.014),q.clone().multiply(Q(-.92)))}box('metal',L(.02,.185,.02),V(.12,.05,.1),q.clone().multiply(Q(.5)));
    lanterns.push({p:L(0,.42,0).toArray(),g:3,i:.6,h:0});const p=L(.5,0,-.85),n=face(a);beam('wood',p,p.clone().add(V(0,.95,0)),.07);sign(p.clone().addScaledVector(n,.06).add(V(0,.72,0)),n,3,.5,'boards')}
  // roots that have pushed in through the wall
  for(const[a,h,l]of[[4.2,2.5,1.0],[5.02,2.1,.75],[.72,2.3,.7],[2.9,1.1,.5]]){const p=[wall(a-.05,h,-.12),wall(a,h*.72,.02),wall(a+.05,h*.4,.1),wall(a+.03,.22,.24),at(a-.02,ri(a,0)-.24-l*.6,.1),at(a-.12,ri(a,0)-.24-l,.05)];tube('bark',p,(i,t)=>mix(.15,.035,t),9,{ur:1,vs:1,tint:.6});tube('bark',[p[2],p[2].clone().lerp(wall(a+.22,.5,.08),.6),wall(a+.26,.1,.1)],(i,t)=>mix(.07,.02,t),7,{ur:1,vs:1,tint:.6})}
  // glowing shelf mushrooms
  for(const[a,y,k]of[[4.42,.95,6],[.86,1.75,5],[2.62,2.75,5],[5.0,4.6,5],[3.5,7.0,4]]){for(let i=0;i<k;i++){const b=a+rr(-.16,.16),h=y+(i-k/2)*.16+rr(-.04,.04),s=rr(.07,.17);blob('fungus',wall(b,h,.0),V(s,s*.42,s*1.05),Q(-b,0,-.2),14,8,rr(.45,.8))}lanterns.push({p:wall(a,y,.45).toArray(),g:4,i:.5})}}
// a flat sign from the 2x2 picture sheet
function sign(c,n,cell,w,sheet='signs'){const m=mat(sheet),r=V(0,1,0).cross(n).normalize(),u0=cell%2*.5,v0=(cell>>1)*.5,b=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>vtx(m,c.clone().addScaledVector(r,i*w/2).add(V(0,j*w/2,0)).addScaledVector(n,.03),n,u0+(i+1)/4,v0+(1-j)/4));m.I.push(b[0],b[1],b[2],b[0],b[2],b[3]);
  if(cell<2||sheet==='boards')box('wood',c.clone().addScaledVector(n,.005),V(w+.05,w+.05,.04),new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(r,V(0,1,0),n)))}
/* ---------- platforms, plank bridges, ramps ---------- */
const PL=[{x:-11,z:-6,y:7.2,r:1.8},{x:2,z:2,y:8.2,r:2.3},{x:14,z:6,y:6,r:1.9},{x:-9.5,z:10,y:5,r:1.9},{x:4.5,z:16,y:9.4,r:1.8},{x:15.5,z:-13.5,y:9.1,r:1.8}],pv=(p,dy=0)=>V(p.x,p.y+dy,p.z);
const LINKS=[],flat=(a,b)=>V(b.x-a.x,0,b.z-a.z).normalize();
{const link=(i,j)=>{const a=pv(PL[i]),b=pv(PL[j]),d=flat(a,b);LINKS.push([a.addScaledVector(d,PL[i].r-.12),b.addScaledVector(d,-PL[j].r+.12)])};link(0,1);link(1,2);link(1,4);link(0,3);link(3,4);link(2,5);
  const s=V(STUMP.x+Math.cos(UP.a)*4.8,STUMP.y+UP.y-.02,STUMP.z+Math.sin(UP.a)*4.8),a=pv(PL[0]);LINKS.push([s,a.addScaledVector(flat(a,s),PL[0].r-.12)]);
  const b=pv(PL[5]),e=V(21.6,9.15,-14.9);LINKS.push([b.addScaledVector(flat(b,e),PL[5].r-.12),e])}
const RAMPS=[[V(-15.6,0,14.6),pv(PL[3]),1.9],[V(15.5,0,13.5),pv(PL[2]),1.9]].map(([a,b,r])=>{a.y=ground(a.x,a.z)-.1;const d=flat(b,a);return[a,b.addScaledVector(d,r-.1).add(V(0,-.02,0))]});
function platform(p){const a0=R()*3.14,q=Q(-a0),wd=.24,ax=V(Math.cos(a0),0,Math.sin(a0)),sd=V(-Math.sin(a0),0,Math.cos(a0)),c=pv(p,-.04);for(let s=-p.r;s<p.r-.05;s+=wd+.018){const m=s+wd/2,L=2*Math.sqrt(Math.max(.05,p.r*p.r-m*m))+rr(-.12,.12);box('wood',c.clone().addScaledVector(sd,m).add(V(0,rr(-.008,.008),0)),V(L,.07,wd),q.clone().multiply(Q(rr(-.012,.012))))}
  for(const k of[-.62,.62])beam('wood',c.clone().addScaledVector(ax,k*p.r).addScaledVector(sd,-p.r*.76).add(V(0,-.11,0)),c.clone().addScaledVector(ax,k*p.r).addScaledVector(sd,p.r*.76).add(V(0,-.11,0)),.14,.12);
  for(let i=0;i<4;i++){const a=a0+.785+i*1.5708,d=V(Math.cos(a),0,Math.sin(a));beam('wood',c.clone().addScaledVector(d,p.r*.85).add(V(0,-.12,0)),c.clone().addScaledVector(d,.3).add(V(0,-1.45,0)),.12)}}
function bridge([a,b]){const L=a.distanceTo(b),sag=L*.055,n=Math.round(L/.27),d=flat(a,b),s=V(-d.z,0,d.x),at=t=>a.clone().lerp(b,t).add(V(0,-4*sag*t*(1-t)-.04,0));
  for(let i=0;i<n;i++){const t=(i+.5)/n,p=at(t),e=at(t+.01).sub(at(t-.01)).normalize();const q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(s,V().crossVectors(e.clone(),s).multiplyScalar(-1).normalize().y>0?V().crossVectors(e,s).multiplyScalar(-1).normalize():V().crossVectors(e,s).normalize(),V().crossVectors(s,V().crossVectors(e,s).normalize()).normalize()));
    const det=new T.Matrix4().makeRotationFromQuaternion(q).determinant();box('wood',p.add(V(0,rr(-.006,.006),0)),V(1.35+rr(-.07,.07),.055,.245),Math.abs(det-1)<.01?q.multiply(Q(rr(-.025,.025))):Q(Math.atan2(-s.z,s.x)))}
  for(const k of[-.6,.6]){const o=s.clone().multiplyScalar(k),P=(h,K)=>[...Array(K+1)].map((_,i)=>at(i/K).add(o).add(V(0,h,0)));tube('rope',P(-.05,16),()=>.03,6,{vs:.25,cap:false});tube('rope',P(.85,16),()=>.028,6,{vs:.25,cap:false});const K=Math.max(3,Math.round(L/1.5));for(let i=0;i<=K;i++){const p=at(i/K).add(o);if(i===0||i===K)beam('wood',p.clone().add(V(0,-.25,0)),p.clone().add(V(0,1,0)),.09);else rope(p.clone().add(V(0,.85,0)),p.clone().add(V(0,-.05,0)),0,.014,1)}}}
function ramp([a,b]){const d=b.clone().sub(a),L=d.length(),q=along(a,b),s=V(-d.z,0,d.x).normalize();for(const k of[-.42,-.14,.14,.42])box('wood',a.clone().lerp(b,.5).addScaledVector(s,k*1.02).add(V(0,-.03,0)),V(L+rr(-.2,.1),.06,.27),q);for(let i=1;i<L/.55;i++)box('wood',a.clone().lerp(b,i*.55/L).add(V(0,.004,0)),V(1.12,.035,.07),new T.Quaternion().setFromUnitVectors(V(1,0,0),s));
  const m=a.clone().lerp(b,.55);for(const k of[-.5,.5]){const p=m.clone().addScaledVector(s,k);beam('wood',V(p.x,ground(p.x,p.z)-.3,p.z),p.add(V(0,-.08,0)),.13)}}
/* ---------- trees ---------- */
const segD=(x,z,a,b)=>{const ex=b.x-a.x,ez=b.z-a.z,t=cl(((x-a.x)*ex+(z-a.z)*ez)/(ex*ex+ez*ez),0,1);return[Math.hypot(x-a.x-ex*t,z-a.z-ez*t),mix(a.y,b.y,t)]};
function blocked(p){for(const q of PL)if(Math.hypot(p.x-q.x,p.z-q.z)<q.r+.35&&p.y>q.y-1.3&&p.y<q.y+2.1)return true;for(const[a,b]of[...LINKS,...RAMPS]){const[d,y]=segD(p.x,p.z,a,b);if(d<1.05&&p.y>y-1.4&&p.y<y+1.9)return true}
  if(Math.hypot(p.x-STUMP.x,p.z-STUMP.z)<5.6&&p.y<STUMP.y+13.5)return true;if(Math.abs(p.x-PAV.x)<4.1&&Math.abs(p.z-PAV.z)<3.4&&p.y<5.8)return true;return Math.hypot(p.x,p.z)>25.5&&p.y<27}
const twigs=[];let treeN=0;
function clump(p,d,s){const m=mat('leaves'),tint=rr(.7,1.12);for(let i=0;i<4;i++){const dir=d.clone().multiplyScalar(.9).add(V(rr(-1,1),rr(-.45,.7),rr(-1,1))).normalize(),side=V().crossVectors(dir,V(rr(-.5,.5),1,rr(-.5,.5))).normalize(),nrm=V().crossVectors(side,dir).normalize();if(nrm.y<0)nrm.negate();const L=s*rr(.85,1.25),o=p.clone().addScaledVector(dir,-.12*L),id=[];
    for(let k=0;k<=2;k++)for(const u of[-.5,.5]){const f=k/2,q=o.clone().addScaledVector(dir,L*f).addScaledVector(side,u*L).add(V(0,-.22*L*f*f,0));id.push(vtx(m,q,nrm.clone().multiplyScalar(.6).add(V(0,.5,0)).addScaledVector(dir,.35*f).addScaledVector(side,u*.5).normalize(),u+.5,1-f,tint*mix(.55,1,f)))}
    m.I.push(id[0],id[1],id[3],id[0],id[3],id[2],id[2],id[3],id[5],id[2],id[5],id[4])}}
function tree(x,z,H,r,o={}){seed=7001+treeN++*131;const y0=(o.y??ground(x,z))-.35,l=o.lean??.6,la=R()*6.28,f1=R()*9,path=[],K=o.far?6:13,at=t=>V(x+Math.cos(la)*l*t*t+.35*noise(f1,t*3,1)*H*.08,y0+H*t,z+Math.sin(la)*l*t*t+.35*noise(f1,t*3,9)*H*.08);
  const pin=o.pin?at((o.pin-y0)/H).sub(V(x,o.pin,z)):V();const P=t=>{const p=at(t);p.x-=pin.x*Math.min(1,t*4);p.z-=pin.z*Math.min(1,t*4);return p};for(let i=0;i<=K;i++)path.push(P(Math.pow(i/K,1.25)));
  const rad=t=>r*(1-.72*t);tube('bark',path,(i,_,a)=>{const h=path[i].y-y0;return rad(h/H)*(1+.07*Math.sin(a*3+h)+.06*Math.sin(a*5-h*.7))+(o.far?0:r*1.15*Math.exp(-h/.38)*(.35+.65*Math.pow(.5+.5*Math.sin(a*5+f1),2)))},o.far?6:12,{ur:Math.max(2,Math.round(r*7)),vs:1.7});
  let az=R()*6.28;for(let h=o.far?H*.3:1.7;h<H-.4;h+=o.far?1.9:rr(.8,1.25)){az+=2.4+rr(-.4,.4);const t=(h+.35)/H,b=P(t),L=mix(3.4,1.3,Math.pow(h/H,1.4))*rr(.75,1.15)*(o.far?1.1:1),r0=Math.min(rad(t)*.55,.15)*(o.far?1.4:1),d=V(Math.cos(az),rr(.02,.3),Math.sin(az)),pts=[b.clone()];let q=b.clone(),dd=d.clone();
    for(let i=0;i<5;i++){dd.add(V(rr(-.3,.3),rr(-.14,.24),rr(-.3,.3))).normalize();q=q.clone().addScaledVector(dd,L/5);pts.push(q)}
    if(!o.far){let cut=pts.findIndex((p,i)=>i&&blocked(p));if(cut>=0){if(cut<3)continue;pts.length=cut}}
    const n=pts.length;tube('bark',pts,(i,t)=>mix(r0,r0*.28,t),o.far?4:7,{ur:1,vs:.9,cap:!o.far});if(o.dead)continue;
    if(!o.far&&n===6&&h>3&&h<9)twigs.push(pts[3]);
    for(let i=2;i<n;i++){const s=rr(.95,1.5)*(o.far?1.7:1);clump(pts[i],dd,s);if(!o.far&&i<n-1&&R()<.6){const sd=V(-dd.z,rr(0,.4),dd.x).multiplyScalar(R()<.5?-1:1).normalize(),e=pts[i].clone().addScaledVector(sd,rr(.5,.95));if(!blocked(e)){tube('bark',[pts[i],pts[i].clone().lerp(e,.5).add(V(0,.05,0)),e],(k,t)=>mix(.035,.014,t),4,{vs:.9,cap:false});clump(e,sd,s*.85)}}}}
  if(!o.dead)for(let i=0;i<3;i++)clump(P(.96),V(rr(-1,1),1,rr(-1,1)).normalize(),1.3)}
/* ---------- picnic shelter ---------- */
function pavilion(){const C=V(PAV.x,PAV.y,PAV.z),W=3.1,D=2.3,H=2.5,rg=1.35;box('concrete',C.clone().add(V(0,-.25,0)),V(6.8,.6,5.2),Q(),{su:2.2,tint:1});
  for(const x of[-W+.35,0,W-.35])for(const z of[-D+.3,D-.3])tube('bark',[0,.5,1].map(t=>C.clone().add(V(x,t*H,z))),()=>.12,9,{ur:1,vs:1});
  for(const z of[-D+.3,D-.3])beam('wood',C.clone().add(V(-W-.3,H,z)),C.clone().add(V(W+.3,H,z)),.18,.16);beam('wood',C.clone().add(V(-W-.35,H+rg-.12,0)),C.clone().add(V(W+.35,H+rg-.12,0)),.2,.14);
  const run=D+.55,ey=H-.02-rg*.55/D*.6;for(let i=0;i<7;i++){const x=mix(-W-.2,W+.2,i/6);for(const s of[-1,1])beam('wood',C.clone().add(V(x,ey-.03,s*run)),C.clone().add(V(x,H+rg-.08,0)),.11,.08)}
  const m=mat('shingle');for(const s of[-1,1]){const n=V(0,run,s*(H+rg-ey)).normalize(),e=V(0,H+rg-ey,-s*run).normalize(),L=Math.hypot(run,H+rg-ey),gx=14,gy_=8,up=.07,g=(i,j,o)=>C.clone().add(V(mix(-W-.5,W+.5,i/gx),ey,s*run)).addScaledVector(e,L*j/gy_).addScaledVector(n,o).add(V(0,-.05*Math.sin(i/gx*3.14)*(j/gy_),0));
    for(const[o,nn,c]of[[up,n,1],[0,n.clone().negate(),.5]]){const b=[];for(let j=0;j<=gy_;j++)for(let i=0;i<=gx;i++)b.push(vtx(m,g(i,j,o),nn,i/gx*4.4,1-j/gy_*L/1.55,c));for(let j=0;j<gy_;j++)for(let i=0;i<gx;i++){const a=b[j*(gx+1)+i],B=b[j*(gx+1)+i+1],c2=b[(j+1)*(gx+1)+i+1],d=b[(j+1)*(gx+1)+i];m.I.push(...((s>0)===(o>0)?[a,B,c2,a,c2,d]:[a,c2,B,a,d,c2]))}}
    for(const x of[-W-.5,W+.5])beam('wood',C.clone().add(V(x,ey+.02,s*run)),C.clone().add(V(x,H+rg+.03,0)),.17,.06);beam('wood',C.clone().add(V(-W-.5,ey+.02,s*(run+.02))),C.clone().add(V(W+.5,ey+.02,s*(run+.02))),.15,.05)}
  beam('wood',C.clone().add(V(-W-.52,H+rg+.08,0)),C.clone().add(V(W+.52,H+rg+.08,0)),.08,.2);
  const tq=Q(.18),tc=C.clone().add(V(-.3,.05,0)),L=(x,y,z)=>V(x,y,z).applyQuaternion(tq).add(tc);for(let i=0;i<5;i++)box('wood',L(0,.78,(i-2)*.17),V(2.1,.05,.16),tq);for(const s of[-1,1]){for(const k of[-.09,.09])box('wood',L(0,.45,s*.78+k),V(2.1,.05,.16),tq);for(const x of[-.75,.75]){beam('wood',L(x,.76,s*.12),L(x,.0,s*.75),.09,.05);beam('wood',L(x,.42,-.86),L(x,.42,.86),.09,.05)}}
  lantern(C.clone().add(V(-.3,1.95,0)),1,1.3,1.6);sign(C.clone().add(V(-W-.02,1.55,D-.3)).add(V(-.12,0,0)),V(-1,0,0),0,.62);
  // a fallen plank up to the roof
  beam('wood',V(PAV.x+5.8,ground(PAV.x+5.8,PAV.z+2.4)-.05,PAV.z+2.4),C.clone().add(V(W+.35,H+.45,1.35)),.06,.34)}
function effigy(p,s=1){const c=p.clone().add(V(0,-rr(.7,1.3),0));rope(p,c.clone().add(V(0,.3*s,0)),0,.007,1);const q=Q(R()*6),L=(x,y)=>V(x*s,y*s,0).applyQuaternion(q).add(c),k=(a,b)=>tube('bark',[a,a.clone().lerp(b,.5).add(V(rr(-.01,.01),0,rr(-.01,.01))),b],()=>.013*s,5,{vs:.5});
  k(L(0,.32),L(0,-.12));k(L(-.24,.12),L(.24,.14));k(L(0,-.1),L(-.17,-.42));k(L(0,-.1),L(.17,-.42));k(L(-.09,.2),L(.09,.36));k(L(.09,.2),L(-.09,.36));for(const y of[.13,-.1,.28])box('rope',L(0,y),V(.05,.05,.05),q)}
/* ---------- put it all together ---------- */
log('terrain');terrain();log('props');stump();PL.forEach(platform);LINKS.forEach(bridge);RAMPS.forEach(ramp);pavilion();
const spots=PL.map(p=>({x:p.x,z:p.z}));PL.forEach((p,i)=>tree(p.x,p.z,[16.5,19,15.5,14.5,19.5,18][i],i===1?.62:.46,{pin:p.y,lean:.5}));
const TENT=V(-17.5,0,2);TENT.y=ground(TENT.x,TENT.z);
for(let k=0;k<4000&&spots.length<33;k++){const a=R()*6.283,r=Math.sqrt(R())*22.5,x=Math.cos(a)*r,z=Math.sin(a)*r;if(spots.some(s=>Math.hypot(s.x-x,s.z-z)<3.5)||Math.hypot(x-STUMP.x,z-STUMP.z)<7.9||Math.abs(x-PAV.x)<5.6&&Math.abs(z-PAV.z)<4.6||Math.hypot(x-TENT.x,z-TENT.z)<4||Math.hypot(x-20.5,z)<4||Math.hypot(x+1,z+9)<3.4)continue;
  if(LINKS.concat(RAMPS).some(([p,q])=>segD(x,z,p,q)[0]<1.7))continue;spots.push({x,z});tree(x,z,rr(11,18.5),rr(.24,.46),{dead:R()<.14,lean:rr(.2,1.6)})}
for(let i=0;i<34;i++){const a=i/34*6.283+rr(-.07,.07),r=wallR(a)+rr(1.5,5);tree(Math.cos(a)*r,Math.sin(a)*r,rr(7,12),.3,{far:true,y:27+3*noise(Math.cos(a)*r*.1,5,Math.sin(a)*r*.1)-.5})}
// a fallen trunk you can run along
{const a=V(-14,0,5),b=V(-3.5,0,9.5);a.y=ground(a.x,a.z)+.25;b.y=ground(b.x,b.z)+1.25;tube('bark',[...Array(9)].map((_,i)=>a.clone().lerp(b,i/8).add(V(0,.1*Math.sin(i),0))),(i,t,an)=>mix(.62,.4,t)*(1+.08*Math.sin(an*3+i*.4)),14,{ur:4,vs:1.7});boulder(-3.9,9.4,1.05)}
for(const[x,z,s]of[[7.5,-14,1.5],[-19,-7,1.8],[19.5,5.5,1.3],[20.5,-5.5,1.6],[-7.5,17.5,1.6],[10.5,13,1.1],[-2,-7.2,.7],[5.2,-3.4,.8],[-15,-12.5,1.2],[18,11.5,1.7],[-1.5,21,1.8],[8.5,1.6,.6],[-6.2,2.8,.9]])boulder(x,z,s);
for(let i=0;i<60;i++){const a=R()*6.28,r=rr(8,24),x=Math.cos(a)*r,z=Math.sin(a)*r;if(Math.hypot(x-STUMP.x,z-STUMP.z)<7||Math.abs(x-PAV.x)<3.8&&Math.abs(z-PAV.z)<3)continue;const m=mat('leaves');for(let k=0;k<2;k++)clump(V(x+rr(-.6,.6),ground(x,z)-.05,z+rr(-.6,.6)),V(rr(-.7,.7),1,rr(-.7,.7)).normalize(),rr(.55,.95))}
// the empty camp: sagging tent, cold fire ring, a lantern still burning
{const m=mat('cloth'),q=Q(.5),L=(x,y,z)=>V(x,y,z).applyQuaternion(q).add(TENT),n=8;for(const s of[-1,1])for(const f of[1,-1]){const b=[];for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const u=i/n,v=j/n,p=L(mix(-1.3,1.3,u),1.45*(1-v)-.12*Math.sin(u*3.14)*(1-v)-.02,s*(v*1.15-.16*Math.sin(v*3.14))+.03*noise(u*6,v*6,s)),nn=V(.0,.62,s*.78).applyQuaternion(q).multiplyScalar(f);b.push(vtx(m,p.addScaledVector(nn,f*.004),nn,u*2,v*1.5,f>0?1:.6))}for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=b[j*(n+1)+i],B=a+1,d=a+n+1,c=d+1;m.I.push(...((s>0)===(f>0)?[a,c,B,a,d,c]:[a,B,c,a,c,d]))}}
  for(const x of[-1.32,1.32]){beam('wood',L(x,-.2,0),L(x,1.52,0),.05)}lantern(L(1.9,.14,.7),1,1,0);const F=L(3.1,0,-.4);F.y=ground(F.x,F.z);for(let i=0;i<9;i++)boulder(F.x+Math.cos(i*.7)*.62,F.z+Math.sin(i*.7)*.62,.17,.1);for(let i=0;i<4;i++)beam('bark',F.clone().add(V(Math.cos(i*1.5)*.4,.06,Math.sin(i*1.5)*.4)),F.clone().add(V(-Math.cos(i*1.5)*.15,.28,-Math.sin(i*1.5)*.15)),.07,.07,{tint:.35})}
// lantern posts on two platforms, signs, and the cave's candles
for(const[i,a]of[[1,2.2],[3,-1.2],[5,1.9]]){const p=PL[i],b=V(p.x+Math.cos(a)*(p.r-.2),p.y-.1,p.z+Math.sin(a)*(p.r-.2)),t=b.clone().add(V(0,2,0)),e=t.clone().add(V(-Math.cos(a)*.55,-.05,-Math.sin(a)*.55));beam('wood',b,t,.1);beam('wood',t,e,.07);lantern(e.clone().add(V(0,-.45,0)),2,1.15,.25)}
{const x=1.6,z=-9.4,y=ground(x,z),n=V(-.25,0,-1).normalize();beam('wood',V(x,y-.4,z),V(x,y+1.75,z),.1);sign(V(x,y+1.4,z).addScaledVector(n,.07),n,1,.7)}
{const c=CAVE[4][0],f=c.y-3.3;let k=0;for(let i=0;i<15;i++){const a=i*2.39,r=.35+.09*i,x=c.x+Math.cos(a)*r,z=c.z+Math.sin(a)*r;let y=c.y;while(solid(x,y,z)<0&&y>f-3)y-=.03;const h=rr(.06,.2);box('wax',V(x,y+h/2-.01,z),V(.05,h+.04,.05),Q(R()*3));box('glow3',V(x,y+h+.035,z),V(.014,.045,.014),Q(R()*3));if(i%5===0)lanterns.push({p:[x,y+h+.25,z],g:3,i:.75})}
  for(let i=0;i<7;i++){const a=i*.9,x=c.x+Math.cos(a)*1.7,z=c.z+Math.sin(a)*1.7;let y=c.y;while(solid(x,y,z)<0&&y<c.y+9)y+=.05;effigy(V(x,y,z),1.15)}
  const n=V(-1,0,0);let x=c.x;while(solid(x,c.y-1,c.z)<0)x+=.03;sign(V(x-.28,c.y-.9,c.z),n,3,1.5);
  const b=CAVE[2][0];let y=b.y;while(solid(b.x,y,b.z)<0)y+=.03;lantern(V(b.x,y-.5,b.z),3,.9,.35)}
twigs.sort(()=>R()-.5).slice(0,9).forEach(p=>effigy(p));
log('bake');
/* ---------- bake ---------- */
const names=Object.keys(M),sab=(A,a)=>{const s=new SharedArrayBuffer(a.length*4);new A(s).set(a);return s};let P=[],N=[],kind=[],oP=[],oI=[];
for(const n of names){const m=M[n];m.o=P.length/3;for(const v of m.P)P.push(v);for(const v of m.N)N.push(v);for(let i=0;i<m.P.length/3;i++)kind.push(m.k);if(!/leaves|glow|rope|signs|boards|fungus/.test(n)){const b=oP.length/3;for(const v of m.P)oP.push(v);for(const i of m.I)oI.push(i+b)}}
const nv=P.length/3,kS=new SharedArrayBuffer(nv);new Uint8Array(kS).set(kind);const D={P:sab(Float32Array,P),N:sab(Float32Array,N),kind:kS,occP:sab(Float32Array,oP),occI:sab(Uint32Array,oI),ao:new SharedArrayBuffer(nv*4),sky:new SharedArrayBuffer(nv*4),glow:new SharedArrayBuffer(nv*20),lanterns,of:4};
await Promise.all([0,1,2,3].map(id=>new Promise((ok,no)=>new Worker(new URL('./bake.mjs',import.meta.url),{workerData:{...D,id}}).on('message',ok).on('error',no))));
const ao=new Float32Array(D.ao),sky=new Float32Array(D.sky),glow=new Float32Array(D.glow);
/* ---------- write the .glb ---------- */
const bin=[],views=[],acc=[];let off=0;const view=(b,target)=>{b=Buffer.from(b.buffer??b,b.byteOffset??0,b.byteLength);const pad=(4-b.length%4)%4;bin.push(b,Buffer.alloc(pad));views.push({buffer:0,byteOffset:off,byteLength:b.length,...(target&&{target})});off+=b.length+pad;return views.length-1};
const accessor=(a,ct,type,count,target,x={})=>{acc.push({bufferView:view(a,target),componentType:ct,count,type,...x});return acc.length-1};
const images=[],textures=[],tex=f=>{const mime=f.endsWith('png')?'image/png':'image/jpeg';images.push({bufferView:view(fs.readFileSync(new URL('./tex/'+f,import.meta.url))),mimeType:mime,name:f});textures.push({source:images.length-1,sampler:0});return{index:textures.length-1}};
const materials=[],meshes=[],nodes=[];const TX={ground:1,rock:1,bark:1,wood:1,shingle:1,concrete:1,heart:1,rings:1};
for(const n of names){const m=M[n],c=m.P.length/3;if(!c)continue;const col=new Uint8Array(c*4),gl=new Uint8Array(c*4),sk=new Uint8Array(c*4);
  for(let i=0;i<c;i++){const k=m.o+i,a=cl(mix(.22,1,Math.pow(ao[k],1.15))*m.C[i],0,1)*255;col.set([a,a,a,255],i*4);for(let q=0;q<4;q++)gl[i*4+q]=cl(Math.sqrt(glow[k*5+q]/6),0,1)*255;sk[i*4]=cl(sky[k]*1.25,0,1)*255;sk[i*4+1]=cl(Math.sqrt(glow[k*5+4]/6),0,1)*255}
  const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<m.P.length;i++){const v=Math.fround(m.P[i]);lo[i%3]=Math.min(lo[i%3],v);hi[i%3]=Math.max(hi[i%3],v)}
  const nb={normalized:true},pr={attributes:{POSITION:accessor(new Float32Array(m.P),5126,'VEC3',c,34962,{min:lo,max:hi}),NORMAL:accessor(new Float32Array(m.N),5126,'VEC3',c,34962),TEXCOORD_0:accessor(new Float32Array(m.U),5126,'VEC2',c,34962),COLOR_0:accessor(col,5121,'VEC4',c,34962,nb),_GLOW:accessor(gl,5121,'VEC4',c,34962,nb),_SKY:accessor(sk,5121,'VEC4',c,34962,nb)},indices:c<65536?accessor(new Uint16Array(m.I),5123,'SCALAR',m.I.length,34963):accessor(new Uint32Array(m.I),5125,'SCALAR',m.I.length,34963),material:materials.length};
  const g=n.startsWith('glow'),k={name:n,pbrMetallicRoughness:{metallicFactor:n==='metal'?.6:0,roughnessFactor:n==='metal'?.55:n==='wood'?.82:.95}};if(TX[n]){k.pbrMetallicRoughness.baseColorTexture=tex(n+'.jpg');k.normalTexture=tex(n+'_n.jpg')}if(n==='leaves'){k.pbrMetallicRoughness.baseColorTexture=tex('leaves.png');k.alphaMode='MASK';k.alphaCutoff=.4;k.doubleSided=true}if(n==='signs'||n==='boards')k.pbrMetallicRoughness.baseColorTexture=tex(n+'.jpg');
  const f={metal:[.05,.045,.04,1],rope:[.2,.15,.09,1],cloth:[.13,.15,.1,1],wax:[.62,.54,.4,1],fungus:[.45,.62,.5,1]}[n];if(f)k.pbrMetallicRoughness.baseColorFactor=f;if(n==='fungus')k.emissiveFactor=[.008,.11,.07];if(g){k.emissiveFactor=[1,.62,.25];k.pbrMetallicRoughness.baseColorFactor=[1,.7,.35,1]}
  materials.push(k);meshes.push({name:n,primitives:[pr]});nodes.push({name:n,mesh:meshes.length-1});log(n.padEnd(9),c,'verts',m.I.length/3,'tris')}
const extras={walkies:WALKIES,stump:[STUMP.x,STUMP.y,STUMP.z],doors:[[doorA,.95,.7,1.75],[UP.a,UP.y+.95,.8,1.15]],fire:(p=>[p.x,ground(p.x,p.z),p.z])(V(3.1,0,-.4).applyQuaternion(Q(.5)).add(TENT)),platforms:PL.map(p=>[p.x,p.y,p.z,p.r]),radio:RADIO.toArray(),spawn:[STUMP.x-Math.cos(doorA)*1.7,STUMP.y+.1,STUMP.z-Math.sin(doorA)*1.7],look:[Math.cos(doorA),0,Math.sin(doorA)],lanterns,cave:CAVE[4][0].toArray()};
const js={asset:{version:'2.0',generator:'ravine build_map.mjs'},scene:0,scenes:[{name:'The Ravine',nodes:nodes.map((_,i)=>i),extras}],nodes,meshes,materials,textures,images,samplers:[{magFilter:9729,minFilter:9987,wrapS:10497,wrapT:10497}],accessors:acc,bufferViews:views,buffers:[{byteLength:off}]};
let J=Buffer.from(JSON.stringify(js));J=Buffer.concat([J,Buffer.alloc((4-J.length%4)%4,32)]);const h=Buffer.alloc(20);h.write('glTF',0);h.writeUInt32LE(2,4);h.writeUInt32LE(28+J.length+off,8);h.writeUInt32LE(J.length,12);h.writeUInt32LE(0x4E4F534A,16);const bh=Buffer.alloc(8);bh.writeUInt32LE(off,0);bh.writeUInt32LE(0x004E4942,4);
fs.writeFileSync(new URL('../ravine.glb',import.meta.url),Buffer.concat([h,J,bh,...bin]));log('done',((28+J.length+off)/1e6).toFixed(1)+' MB',nv,'verts',lanterns.length,'lights');

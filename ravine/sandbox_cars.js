// Parked cars for the sandbox. One car shape is made here and drawn many times over; far cars use a simpler one.
export function makeCars({T,lite}){
  const PAINT=[0x9aa0a6,0x0c0d10,0xe2e3e4,0x12305e,0x7d1015,0x3a3f45,0xb9bec3,0x1d2a24,0x5b6b78,0xe8e8e6],C=h=>new T.Color(h);
  const lerp=(a,b,t)=>a+(b-a)*t,sm=t=>t*t*(3-2*t);
  function curve(K,z){let i=0;while(i<K.length-2&&z>K[i+1][0])i++;const t=sm(Math.min(1,Math.max(0,(z-K[i][0])/(K[i+1][0]-K[i][0]))));return K[i].slice(1).map((v,k)=>lerp(v,K[i+1][k+1],t))}
  class G{constructor(){this.P=[];this.C=[];this.I=[]}
    v(x,y,z,c){this.P.push(x,y,z);this.C.push(c.r,c.g,c.b);return this.P.length/3-1}
    quad(a,b,c,d,col){const i=[a,b,c,d].map(p=>this.v(...p,col));this.I.push(i[0],i[1],i[2],i[0],i[2],i[3])}
    box(x,y,z,a,h,d,c){const X=a/2,Y=h/2,Z=d/2,p=(i,j,k)=>[x+i*X,y+j*Y,z+k*Z];this.quad(p(-1,-1,1),p(1,-1,1),p(1,1,1),p(-1,1,1),c);this.quad(p(1,-1,-1),p(-1,-1,-1),p(-1,1,-1),p(1,1,-1),c);this.quad(p(1,-1,1),p(1,-1,-1),p(1,1,-1),p(1,1,1),c);this.quad(p(-1,-1,-1),p(-1,-1,1),p(-1,1,1),p(-1,1,-1),c);this.quad(p(-1,1,1),p(1,1,1),p(1,1,-1),p(-1,1,-1),c)}
    disc(x,y,z,r,n,c,s,r0=0){const a=k=>k*Math.PI*2/n;for(let k=0;k<n;k++){const p=(q,R)=>[x,y+Math.sin(a(q))*R,z+Math.cos(a(q))*R];const L=[p(k,r0),p(k,r),p(k+1,r),p(k+1,r0)];s>0?this.quad(...L.reverse(),c):this.quad(...L,c)}}
    geo(smooth){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(this.P,3));g.setAttribute('color',new T.Float32BufferAttribute(this.C,3));g.setIndex(this.I);g.computeVertexNormals();return g}}
  const WHITE=C(0xffffff),BLACK=C(0x0b0c0d),GLASS=C(0x0a0f13),TYRE=C(0x121212),RIM=C(0x9ba0a5),LAMP=C(0xf2f5f7),TAIL=C(0x9c0c10),PLATE=C(0xe8d25a),PLATEF=C(0xeeeeea);
  function shape(van,low){const paint=new G(),trim=new G();
    // z, bottom, top of the lower body, half width
    const K=van?[[-2.3,.42,.95,.8],[-2.15,.28,1.02,.9],[1.3,.26,1.02,.9],[1.75,.27,.95,.88],[2.15,.3,.84,.8],[2.3,.42,.68,.66]]:[[-2.1,.44,.76,.66],[-2.0,.3,.9,.8],[-1.4,.25,.95,.88],[.7,.24,.92,.89],[1.25,.25,.86,.88],[1.85,.27,.74,.8],[2.02,.32,.66,.72],[2.1,.42,.58,.58]];
    const z0=K[0][0],z1=K.at(-1)[0],N=low?6:20,M=low?6:12,rings=[];
    for(let i=0;i<=N;i++){const z=low?K[Math.min(K.length-1,Math.round(i*(K.length-1)/N))][0]:lerp(z0,z1,i/N),[b,t,w]=curve(K,z),r=[];for(let k=0;k<=M;k++){const a=Math.PI*k/M,c=Math.cos(a),s=Math.sin(a),x=Math.sign(c)*Math.abs(c)**.34*w,y=b+(t-b)*(k===0||k===M?.12:lerp(.45,1,Math.abs(s)**.55)),belt=Math.abs(c)>.5?.985+.03*Math.sin(Math.PI*(y-b)/(t-b)):1;r.push(paint.v(x*belt,y,z,WHITE))}rings.push(r)}
    for(let i=0;i<N;i++)for(let k=0;k<M;k++){const a=rings[i][k],b=rings[i+1][k],c=rings[i+1][k+1],d=rings[i][k+1];paint.I.push(a,d,c,a,c,b)}
    for(const[r,s]of[[rings[0],1],[rings[N],-1]])for(let k=1;k<M;k++)s>0?paint.I.push(r[0],r[k+1],r[k]):paint.I.push(r[0],r[k],r[k+1]);
    // the cabin: dark glass all round, a painted roof and pillars
    const B=van?[-2.2,1.35,.86,1.0]:[-1.95,1.05,.84,.9],R=van?[-2.1,.75,.74,1.92]:[-1.35,.18,.6,1.43],lo=[[-B[2],B[3],B[0]],[B[2],B[3],B[0]],[B[2],B[3]-.03,B[1]],[-B[2],B[3]-.03,B[1]]],hi=[[-R[2],R[3]-.06,R[0]],[R[2],R[3]-.06,R[0]],[R[2],R[3]-.06,R[1]],[-R[2],R[3]-.06,R[1]]];
    const mid=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
    for(const[i,j]of[[1,0],[2,1],[3,2],[0,3]]){const side=i!==1&&i!==3||false,g=van&&(i===1||(i===2||i===0));if(!g)trim.quad(lo[i],lo[j],hi[j],hi[i],GLASS);else if(i===1)paint.quad(lo[i],lo[j],hi[j],hi[i],WHITE);else{const f=i===2?[lo[2],lo[1],hi[1],hi[2]]:[lo[3],lo[0],hi[0],hi[3]],t=.34;const a=mid(f[0],f[1],t),b=mid(f[3],f[2],t);i===2?(trim.quad(f[0],a,b,f[3],GLASS),paint.quad(a,f[1],f[2],b,WHITE)):(trim.quad(a,f[0],f[3],b,GLASS),paint.quad(f[1],a,b,f[2],WHITE))}}
    {const n=low?2:5,m=low?2:6,id=[];for(let i=0;i<=n;i++)for(let k=0;k<=m;k++){const z=lerp(R[0]-.06,R[1]+.05,i/n),x=lerp(-R[2]-.02,R[2]+.02,k/m),e=1-Math.max(Math.abs(k/m*2-1)**4,Math.abs(i/n*2-1)**4);id.push(paint.v(x,R[3]-.07+.075*e,z,WHITE))}for(let i=0;i<n;i++)for(let k=0;k<m;k++){const a=i*(m+1)+k;paint.I.push(id[a],id[a+m+1],id[a+m+2],id[a],id[a+m+2],id[a+1])}}
    if(!low){const bar=(p,q,w)=>{for(const s of[-1,1]){const a=[s*(Math.abs(p[0])+.012),p[1],p[2]],b=[s*(Math.abs(q[0])+.012),q[1],q[2]],L=[[a[0],a[1],a[2]-w],[a[0],a[1],a[2]+w],[b[0],b[1],b[2]+w],[b[0],b[1],b[2]-w]];s>0?paint.quad(...L.reverse(),WHITE):paint.quad(...L,WHITE)}};
      if(!van){bar(lo[0],hi[0],.13);bar(lo[2],hi[2],.05);bar(mid(lo[2],lo[1],.52),mid(hi[2],hi[1],.42),.045)}
      for(const s of[-1,1]){paint.box(s*(K[3][3]+.09),B[3]+.06,van?1.15:.72,.17,.13,.09,WHITE);for(const z of van?[.75]:[.62,-.42]){trim.box(s*.893,.62,z,.012,.5,.012,BLACK);trim.box(s*.9,.8,z-.16,.03,.03,.14,BLACK)}}
      trim.box(0,.36,z1-.05,1.12,.15,.1,BLACK);trim.box(0,.58,z1-.03,.7,.09,.06,BLACK);trim.box(0,.34,z0+.03,1.2,.12,.08,BLACK)}
    for(const s of[-1,1]){trim.box(s*.56,van?.72:.62,z1-.1,.3,.12,.16,LAMP);trim.box(s*.62,van?.86:.74,z0+.05,.22,van?.3:.17,.12,TAIL);
      for(const z of van?[-1.4,1.45]:[-1.28,1.3]){const x=s*.9;if(low){trim.disc(x+s*.01,.32,z,.35,7,TYRE,s,.19);trim.disc(x+s*.01,.32,z,.19,5,RIM,s);continue}trim.disc(x+s*.004,.34,z,.385,16,BLACK,s);trim.disc(x+s*.018,.315,z,.315,16,TYRE,s,.2);trim.disc(x+s*.021,.315,z,.21,10,RIM,s);for(let k=0;k<5;k++){const a=k*1.2566+.6;trim.disc(x+s*.026,.315+Math.sin(a)*.12,z+Math.cos(a)*.12,.04,5,BLACK,s)}trim.box(s*.8,.17,z,.19,.34,.3,TYRE)}}
    trim.box(0,.5,z1+.01,.5,.11,.02,PLATEF);trim.box(0,van?.6:.56,z0-.01,.5,.11,.02,PLATE);return[paint.geo(),trim.geo()]}
  const root=new T.Group(),mP=new T.MeshPhysicalMaterial({color:0xffffff,vertexColors:true,roughness:.32,metalness:.25,clearcoat:lite?0:1,clearcoatRoughness:.06,side:T.DoubleSide}),mT=new T.MeshStandardMaterial({vertexColors:true,roughness:.16,metalness:.1,side:T.DoubleSide}),mats=[mP,mT],sets=[],m4=new T.Matrix4(),q=new T.Quaternion(),UP=new T.Vector3(0,1,0),one=new T.Vector3(1,1,1),last=new T.Vector3(1e9,0,0);let cars=[];
  const W={root,mats};
  W.build=L=>{cars=L.map(([x,y,z,r,c,v])=>({p:new T.Vector3(x,y,z),m:new T.Matrix4().compose(new T.Vector3(x,y,z),q.setFromAxisAngle(UP,r),one).clone(),c:C(PAINT[c%PAINT.length]),v,k:v?0:(x>0)+(z>0)*2}));
    for(const v of[0,1])for(const low of[0,1])for(const k of v||!low?[-1]:[0,1,2,3]){const n=cars.filter(c=>c.v===v&&(k<0||c.k===k)).length;if(!n)continue;const g=shape(v,low),a=new T.InstancedMesh(g[0],mP,n),b=new T.InstancedMesh(g[1],mT,n);a.setColorAt(0,WHITE);for(const o of[a,b]){o.castShadow=o.receiveShadow=true;o.frustumCulled=k>=0;o.count=0;root.add(o)}sets.push({v,low,k,a,b})}W.tick(new T.Vector3(),true)};
  // which cars are near enough for the good shape; only looked at again after a few steps
  W.tick=(p,force)=>{if(!force&&last.distanceToSquared(p)<6)return;last.copy(p);const near=lite?13:26;for(const s of sets){let n=0;for(const c of cars){if(c.v!==s.v||s.k>=0&&c.k!==s.k||(c.p.distanceTo(p)<near)===!!s.low)continue;s.a.setMatrixAt(n,c.m);s.b.setMatrixAt(n,c.m);s.a.setColorAt(n++,c.c)}s.a.count=s.b.count=n;if(s.k>=0&&n){s.a.computeBoundingSphere();s.b.boundingSphere=s.a.boundingSphere}s.a.instanceMatrix.needsUpdate=s.b.instanceMatrix.needsUpdate=s.a.instanceColor.needsUpdate=true}};
  return W}

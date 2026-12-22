// One baking worker: ray-traced corner shadows, how much sky each point sees, and lantern light.
import {parentPort,workerData as W} from 'node:worker_threads';
import * as T from 'three';import {MeshBVH} from 'three-mesh-bvh';
const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(W.occP),3));g.setIndex(new T.BufferAttribute(new Uint32Array(W.occI),1));
const bvh=new MeshBVH(g),P=new Float32Array(W.P),N=new Float32Array(W.N),kind=new Uint8Array(W.kind),ao=new Float32Array(W.ao),sky=new Float32Array(W.sky),glow=new Float32Array(W.glow);
const ray=new T.Ray(),o=ray.origin,d=ray.direction,n=new T.Vector3(),a=new T.Vector3(),b=new T.Vector3(),RN=20;
for(let i=W.id;i<P.length/3;i+=W.of){
  n.fromArray(N,i*3);o.fromArray(P,i*3).addScaledVector(n,.04);const leaf=kind[i]===1;
  a.set(Math.abs(n.y)<.9?0:1,Math.abs(n.y)<.9?1:0,0).cross(n).normalize();b.crossVectors(n,a);
  let near=0,far=0,wt=0;const spin=(i*.7548)%1;
  for(let k=0;k<RN;k++){const u=(k+.5)/RN,ph=6.2832*((k*.618+spin)%1),r=Math.sqrt(u),z=Math.sqrt(1-u);
    d.set(0,0,0).addScaledVector(a,r*Math.cos(ph)).addScaledVector(b,r*Math.sin(ph)).addScaledVector(n,z).normalize();if(leaf)d.y=Math.abs(d.y);
    const h=bvh.raycastFirst(ray,T.DoubleSide),t=h?h.distance:1e9;near+=Math.min(1,t/2.2);const w=.35+Math.max(0,d.y);wt+=w;if(t>70&&d.y>-.05)far+=w}
  ao[i]=near/RN;sky[i]=far/wt;
  for(const L of W.lanterns){d.set(...L.p).sub(o);const q=d.length();if(q>13)continue;d.divideScalar(q);const c=leaf?.55:Math.max(0,n.dot(d)*.85+.15);if(!c)continue;
    let vis=1;if(q>.35){const h=bvh.raycastFirst(ray,T.DoubleSide);if(h&&h.distance<q-.3)vis=0}
    if(vis){const f=1-q/13;glow[i*4+L.g]+=L.i*c*f*f/(q*q*.55+.35)}}
}
parentPort.postMessage(1);

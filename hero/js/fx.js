// Sparks, smoke, flashes, beams and light-lines.
import {T,V,cl,rnd,scene,camera,dot,lite,UP} from './core.js';
const MAX=lite?500:1400;
class Cloud{constructor(add){this.n=0;const g=this.g=new T.BufferGeometry();this.P=new Float32Array(MAX*3);this.C=new Float32Array(MAX*4);this.S=new Float32Array(MAX);this.L=[];
    g.setAttribute('position',new T.BufferAttribute(this.P,3).setUsage(T.DynamicDrawUsage));g.setAttribute('col',new T.BufferAttribute(this.C,4).setUsage(T.DynamicDrawUsage));g.setAttribute('size',new T.BufferAttribute(this.S,1).setUsage(T.DynamicDrawUsage));
    const m=this.m=new T.ShaderMaterial({uniforms:{map:{value:dot},k:{value:1}},vertexShader:'attribute vec4 col;attribute float size;varying vec4 c;uniform float k;void main(){c=col;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=min(300.,size*k*projectionMatrix[1][1]/max(.1,-p.z));}',
      fragmentShader:`uniform sampler2D map;varying vec4 c;void main(){float a=texture2D(map,gl_PointCoord).r;${add?'':'a=smoothstep(0.,.55,a);'}gl_FragColor=vec4(c.rgb,c.a*a);if(gl_FragColor.a<.01)discard;}`,transparent:true,depthWrite:false,blending:add?T.AdditiveBlending:T.NormalBlending});
    const o=new T.Points(g,m);o.frustumCulled=false;o.renderOrder=add?5:4;scene.add(o)}
  add(p,v,c,s,life,{g=0,drag=0,grow=0}={}){if(this.L.length>=MAX)this.L.shift();this.L.push({x:p.x,y:p.y,z:p.z,vx:v.x,vy:v.y,vz:v.z,r:c[0],gg:c[1],b:c[2],a:c[3]??1,s,t:life,T:life,g,drag,grow})}
  tick(dt,h){this.m.uniforms.k.value=h*.5;let n=0;const L=this.L;for(let i=0;i<L.length;i++){const q=L[i];if((q.t-=dt)<=0)continue;const d=Math.exp(-q.drag*dt);q.vx*=d;q.vy=q.vy*d-q.g*dt;q.vz*=d;q.x+=q.vx*dt;q.y+=q.vy*dt;q.z+=q.vz*dt;q.s+=q.grow*dt;const k=q.t/q.T;this.P[n*3]=q.x;this.P[n*3+1]=q.y;this.P[n*3+2]=q.z;this.C[n*4]=q.r;this.C[n*4+1]=q.gg;this.C[n*4+2]=q.b;this.C[n*4+3]=q.a*Math.min(1,k*2);this.S[n]=q.s;L[n++]=q}
    L.length=n;const g=this.g;g.setDrawRange(0,n);for(const k of['position','col','size'])g.attributes[k].needsUpdate=true}}
const hot=new Cloud(true),dark=new Cloud(false),v=V();
const spray=(s)=>v.set(rnd(-1,1),rnd(-1,1),rnd(-1,1)).normalize().multiplyScalar(rnd(.2,1)*s);
export const sparks=(p,n=14,c=[1,.7,.3],s=11,z=.16)=>{for(let i=0;i<(lite?n*.6:n);i++)hot.add(p,spray(s),c,rnd(.5,1)*z,rnd(.25,.7),{g:14,drag:1.2})};
export const smoke=(p,n=6,s=3,z=1.6,c=[.2,.2,.21,.55],life=2.2)=>{for(let i=0;i<(lite?Math.ceil(n*.5):n);i++)dark.add(p,spray(s),c,rnd(.6,1.2)*z,rnd(.6,1)*life,{g:-1.2,drag:1.3,grow:z*.7})};
export const flame=(p,z=1)=>{v.set(rnd(-.6,.6),rnd(2,4.5),rnd(-.6,.6));hot.add(p,v,[1,rnd(.25,.5),.08,.7],z*rnd(.8,1.6),rnd(.4,.9),{g:-1,grow:-z*.8})};
export const trail=(p,c,z=.5,life=.5)=>hot.add(p,spray(.3),[...c,.6],z,life,{grow:-z/life*.7});
const rings=[],flashes=[];
export function ring(p,c=0xffc27a,size=14,life=.55,n=UP){const m=new T.Mesh(ringG,new T.MeshBasicMaterial({color:c,transparent:true,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide}));m.position.copy(p);m.quaternion.setFromUnitVectors(V(0,0,1),n);scene.add(m);rings.push({m,t:0,life,size})}const ringG=new T.RingGeometry(.82,1,48);
export function flash(p,c=0xffe0b0,size=12,life=.25){const s=new T.Sprite(new T.SpriteMaterial({map:dot,color:c,transparent:true,blending:T.AdditiveBlending,depthWrite:false,fog:false}));s.position.copy(p);scene.add(s);flashes.push({m:s,t:0,life,size})}
export function boom(p,k=1){flash(p,0xffd9a0,16*k,.3);ring(p,0xffb060,11*k);sparks(p,26*k,[1,.6,.2],17*k,.32*k);for(let i=0;i<8*k;i++)flame(v.copy(p).add(spray(1.5*k)).clone(),1.7*k);smoke(p,10*k,6*k,2.6*k)}
// a straight glowing rod between two places
export class Rod{constructor(col,w,core=true){const mk=(c,o)=>{const m=new T.Mesh(rodG,new T.MeshBasicMaterial({color:c,transparent:true,opacity:o,blending:T.AdditiveBlending,depthWrite:false,fog:false}));m.frustumCulled=false;m.visible=false;scene.add(m);return m};this.a=mk(col,.5);this.b=core?mk(0xffffff,.9):null;this.w=w}
  from(p){if(this.q)this.set(p.clone(),this.q,this.k)}
  set(p,q,k=1){(this.q??=V()).copy(q);this.k=k;const d=v.copy(q).sub(p),l=d.length()||.01;for(const[m,w]of[[this.a,this.w],[this.b,this.w*.35]]){if(!m)continue;m.visible=true;m.position.copy(p);m.quaternion.setFromUnitVectors(UP,d.clone().divideScalar(l));m.scale.set(w*k,l,w*k)}}
  hide(){this.a.visible=false;if(this.b)this.b.visible=false}color(c){this.a.material.color.set(c)}}const rodG=new T.CylinderGeometry(1,1,1,8,1,true);rodG.translate(0,.5,0);
/* a glowing cord: it bends when it is slack, shakes when it is fired, and falls when it is let go */
const SEG=12,cordG=new T.CylinderGeometry(1,1,1,6,1,true),cordM=new T.MeshBasicMaterial({color:new T.Color(.25,1.25,1.08),toneMapped:false}),_m=new T.Matrix4(),_q=new T.Quaternion(),_s=V(),_d=V(),_c=V();cordG.translate(0,.5,0);const armG=new T.CylinderGeometry(1,1,1,12,1,true);armG.translate(0,.5,0);
const stitch=(m,pts,w)=>{for(let i=0;i<SEG;i++){_d.copy(pts[i+1]).sub(pts[i]);const l=_d.length()||.001;_q.setFromUnitVectors(UP,_d.divideScalar(l));m.setMatrixAt(i,_m.compose(pts[i],_q,_s.set(w,l*1.02,w)))}m.instanceMatrix.needsUpdate=true};
const newCord=(M=cordM)=>{const m=new T.InstancedMesh(M===cordM?cordG:armG,M,SEG);m.frustumCulled=false;m.visible=false;scene.add(m);return m};
const falling=[];
export class Cord{constructor(w=.017,M){this.a=newCord(M);this.w=w;this.pts=Array.from({length:SEG+1},()=>V());this.p=V();this.q=V();this.slack=0;this.shake=0}
  set(p,q,k=1,slack=0,shake=0){this.p.copy(p);this.q.copy(q);this.slack=slack;this.shake=shake;this.a.visible=true;const L=p.distanceTo(q),sag=Math.min(L*.4,Math.sqrt(Math.max(0,slack)*L*.375));_d.copy(q).sub(p).normalize();_c.crossVectors(_d,UP).normalize();for(let i=0;i<=SEG;i++){const t=i/SEG,o=this.pts[i].copy(p).lerp(q,t),b=Math.sin(t*Math.PI);o.y-=sag*4*t*(1-t);if(shake>0)o.addScaledVector(_c,Math.sin(t*19-shake*40)*b*shake*.9)}stitch(this.a,this.pts,this.w)}
  from(p){if(this.a.visible)this.set(p.clone(),this.q.clone(),1,this.slack,this.shake)}
  hide(){this.a.visible=false}
  drop(v){const m=falling.length>5?falling.shift().m:newCord();m.visible=true;falling.push({m,w:this.w,t:0,l:this.p.distanceTo(this.q)/SEG,p:this.pts.map(o=>o.clone()),o:this.pts.map((o,i)=>o.clone().addScaledVector(v,-(1-i/SEG)*.012))});this.hide()}}
function fall(dt){for(let i=falling.length;i--;){const f=falling[i];f.t+=dt;if(f.t>1.7){scene.remove(f.m);f.m.dispose();falling.splice(i,1);continue}for(let k=0;k<SEG;k++){const p=f.p[k],o=f.o[k];_d.copy(p).sub(o).multiplyScalar(.985);o.copy(p);p.add(_d);p.y-=16*dt*dt}for(let r=0;r<4;r++)for(let k=SEG;k--;){const p=f.p[k],q=f.p[k+1];_d.copy(p).sub(q);const l=_d.length()||.001,e=(l-f.l)/l;if(k+1<SEG){p.addScaledVector(_d,-e*.5);q.addScaledVector(_d,e*.5)}else p.addScaledVector(_d,-e)}stitch(f.m,f.p,f.w*(1-f.t/1.7))}}
export function tick(dt,h){fall(dt);hot.tick(dt,h);dark.tick(dt,h);for(const[L,f]of[[rings,(q,k)=>{q.m.scale.setScalar(.2+q.size*(1-(1-k)*(1-k)));q.m.material.opacity=1-k}],[flashes,(q,k)=>{q.m.scale.setScalar(q.size*(.5+.5*k));q.m.material.opacity=1-k}]])for(let i=L.length;i--;){const q=L[i];q.t+=dt;const k=q.t/q.life;if(k>=1){scene.remove(q.m);q.m.material.dispose();L.splice(i,1)}else f(q,k)}}

// Shrinks the raw models for the web. Run: node pack.mjs <folder with *_raw.glb> <out folder>
import {NodeIO,Logger} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {reorder,quantize,prune,dedup,weld} from '@gltf-transform/functions';import {EXTMeshoptCompression} from '@gltf-transform/extensions';import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer';import fs from 'fs';
const [src,out]=process.argv.slice(2);await MeshoptEncoder.ready;await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
for(const n of['city','props']){
  const d=await io.read(`${src}/${n}_raw.glb`);d.setLogger(new Logger(Logger.Verbosity.ERROR));let t=0;
  for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives()){t+=(p.getIndices()?.getCount()||0)/3;if(n==='city'&&['asphalt','grass','forest','paving','water','paint','metal'].includes(p.getMaterial().getName()))p.setAttribute('TEXCOORD_0',null);if(n==='props'&&p.getMaterial().getName()!=='leaves')p.setAttribute('TEXCOORD_0',null)}
  await d.transform(weld(),dedup({propertyTypes:['Accessor']}),prune({keepAttributes:true}),reorder({encoder:MeshoptEncoder}),quantize({quantizePosition:16,quantizeNormal:8,quantizeColor:8,quantizeTexcoord:14}));
  d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});
  await io.write(`${out}/${n}.glb`,d);console.log(n,t|0,'triangles',(fs.statSync(`${out}/${n}.glb`).size/1e6).toFixed(1),'MB');
  if(n==='props')for(const m of d.getRoot().listMeshes())console.log(' ',m.getName(),m.listPrimitives().map(p=>p.getMaterial().getName()+' '+p.getIndices().getCount()/3+' '+p.listSemantics()).join(' | '));else console.log(d.getRoot().listMeshes()[0].listPrimitives()[0].listSemantics().join(),d.getRoot().listMeshes().find(m=>/walls/.test(m.getName())).listPrimitives()[0].getAttribute('COLOR_0').getType())}

// Speaks Moss's lines (the "lines" block in ../index.html) into ../voice/*.mp3 with the Kokoro voice model (Apache-2.0).
// Setup, in an empty folder:  npm i kokoro-js@1.2.1  and  npm pack kokoro-q8-shards@1.0.0 (unpack it)
// Run:  node make_voice.mjs <that folder> <folder with kokoro-q8.part*.bin> [line names...]     needs ffmpeg
import fs from 'node:fs';import {createRequire} from 'node:module';import {execFileSync} from 'node:child_process';import path from 'node:path';import os from 'node:os';import {pathToFileURL} from 'node:url';
const [kit,shards,...only]=process.argv.slice(2),req=createRequire(path.resolve(kit,'x.js')),ort=req('onnxruntime-node'),{phonemize}=await import(pathToFileURL(req.resolve('phonemizer')));
const sym='$;:,.!?¡¿—…"«»“” ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzɑɐɒæɓʙβɔɕçɗɖðʤəɘɚɛɜɝɞɟʄɡɠɢʛɦɧħɥʜɨɪʝɭɬɫɮʟɱɯɰŋɳɲɴøɵɸθœɶʘɹɺɾɻʀʁɽʂʃʈʧʉʊʋⱱʌɣɤʍχʎʏʑʐʒʔʡʕʢǀǁǂǃˈˌːˑʼʴʰʱʲʷˠˤ˞↓↑→↗↘',id=new Map([...sym].map((c,i)=>[c,i]));id.set('ᵻ',177);
for(const[c,n]of[['ɑ',69],['ˈ',156],['ː',158]])if(id.get(c)!==n)throw Error('symbol table '+c+id.get(c));
const model=Buffer.concat([0,1,2,3,4,5].map(i=>fs.readFileSync(path.join(shards,`kokoro-q8.part${i}.bin`)))),S=await ort.InferenceSession.create(model),vb=fs.readFileSync(path.join(path.dirname(req.resolve('kokoro-js')),'..','voices','am_puck.bin')),voice=new Float32Array(vb.buffer.slice(vb.byteOffset,vb.byteOffset+vb.length));
const lines=JSON.parse(fs.readFileSync(new URL('../index.html',import.meta.url),'utf8').match(/id="lines">([\s\S]*?)<\/script>/)[1]),out=new URL('../voice/',import.meta.url).pathname;
for(const[k,text]of Object.entries(lines)){if(only.length&&!only.includes(k))continue;let ph='';for(const part of text.match(/[^.,!?;:]+|[.,!?;:]+/g)){if(/^[.,!?;:]/.test(part))ph+=part.replace(/\.\.\./,'…')+' ';else if(part.trim())ph+=(await phonemize(part.trim(),'en-us')).join(' ')}
  ph=ph.replace(/ʲ/g,'j').replace(/r/g,'ɹ').replace(/x/g,'k').replace(/ɬ/g,'l').trim();const ids=[...ph].map(c=>id.get(c)).filter(v=>v!==undefined),n=Math.min(ids.length,509);
  const r=await S.run({input_ids:new ort.Tensor('int64',BigInt64Array.from([0,...ids,0].map(BigInt)),[1,ids.length+2]),style:new ort.Tensor('float32',voice.slice(n*256,n*256+256),[1,256]),speed:new ort.Tensor('float32',[k==='quiet'?1.08:.98],[1])}),a=r[S.outputNames[0]].data;
  const f=path.join(os.tmpdir(),'moss-'+process.pid+'.f32');fs.writeFileSync(f,Buffer.from(a.buffer,a.byteOffset,a.byteLength));
  execFileSync('ffmpeg',['-y','-loglevel','error','-f','f32le','-ar','24000','-ac','1','-i',f,'-af','asetrate=26200,aresample=24000,silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-16:TP=-1.5','-ar','24000','-b:a','48k',out+k+'.mp3']);fs.unlinkSync(f);console.log(k,(a.length/26200).toFixed(1)+'s')}

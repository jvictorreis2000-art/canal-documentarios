// uso: node render.js PASTA folha | completo | ver t1 t2...
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn,execSync,fork}=require('child_process');
const P=path.resolve(process.argv[2]),modo=process.argv[3],FPS=30,N=JSON.parse(fs.readFileSync(P+'/narracao/palavras.json')),DUR=Math.round((N.duracao+.05)*FPS)/FPS,NQ=Math.round(DUR*FPS),R=P+'/render';fs.mkdirSync(R,{recursive:true});
async function abre(){const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.log('ERRO',e.message);process.exit(1)});
 await p.route('**/cenas.js',r=>r.fulfill({body:fs.readFileSync(P+'/cenas.js','utf8'),contentType:'text/javascript'}));await p.goto('file://'+__dirname+(fs.readFileSync(P+'/cenas.js','utf8').includes('IMERSIVO')?'/imersivo.html':'/motor.html'));await p.evaluate(async([n,d,q])=>{PAL=n.palavras;try{QN=q}catch{}DUR=d;blocos();await Promise.all([document.fonts.load('800 40px B'),document.fonts.load('900 40px I'),document.fonts.load('500 40px R')]);prepara()},[N,DUR,fs.existsSync(__dirname+'/../elenco/quadros.json')?JSON.parse(fs.readFileSync(__dirname+'/../elenco/quadros.json')):{}]);return[b,p]}
const foto=async(p,t)=>{await p.evaluate(async t=>{quadro(t);if(typeof pronto!=='undefined')await pronto()},t);return p.screenshot({type:'jpeg',quality:95})};
(async()=>{
 if(modo==='parte'){const[k,a,z]=process.argv.slice(4).map(Number),[b,p]=await abre(),f=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-color_range','tv',`${R}/v${k}.mp4`],{stdio:['pipe','inherit','inherit']});
  for(let n=a;n<z;n++){const j=await foto(p,n/FPS);if(!f.stdin.write(j))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r));await b.close();return}
 if(modo==='completo'){const c=[0,1,2,3,4].map(i=>Math.round(NQ*i/4));await Promise.all([0,1,2,3].map(k=>new Promise((ok,er)=>fork(__filename,[P,'parte',k,c[k],c[k+1]]).on('exit',x=>x?er(Error('parte '+k)):ok()))));
  fs.writeFileSync(R+'/lista.txt',[0,1,2,3].map(k=>`file 'v${k}.mp4'\n`).join(''));execSync(`ffmpeg -y -v error -f concat -safe 0 -i ${R}/lista.txt -c copy ${R}/mudo.mp4`);console.log('quadros',NQ);return}
 const[b,p]=await abre(),ts=modo==='ver'?process.argv.slice(4).map(Number):Array.from({length:40},(_,i)=>(i+.5)*DUR/40);let i=0;fs.mkdirSync(R+'/f',{recursive:true});
 for(const t of ts)fs.writeFileSync(`${R}/f/${String(i++).padStart(2,'0')}.jpg`,await foto(p,t));await b.close();
 execSync(`ffmpeg -y -v error -framerate 1 -i ${R}/f/%02d.jpg -frames:v 1 -vf "trim=end_frame=${ts.length},scale=256:-2,tile=${modo==='ver'?ts.length:10}x${modo==='ver'?1:4}" ${R}/folha.jpg`);
 if(modo!=='ver')fs.writeFileSync(R+'/eventos.json',JSON.stringify(await (async()=>{const[b,p]=await abre();const e=await p.evaluate(()=>EVENTOS);await b.close();return e})()))})();

/* Escritório em pixel, visto de cima. Mundo de 320 x 584 pontos. */
const Cena=(()=>{
const W=320,H=584,AL=140,CX=160;                       // tamanho, altura da sala, centro do corredor
const SX=[8,176],SY=[8,152,296,440],LS=136;                 // cantos das salas
const salas=[[0,0,'madeira'],[1,0,'carpete'],[0,1,'madeira2'],[1,1,'piso'],[0,2,'cafe'],[1,2,'madeira'],[0,3,'carpete'],[1,3,'madeira2']];
const MESA={recepcao:[0,0,0],analista:[0,0,1],olheiro:[1,0,0],pesquisador:[1,0,1],roteirista:[0,1,0],capista:[0,1,1],editor:[1,1,0],conferente:[1,1,1],financeiro:[0,3,0],estrategista:[1,3,0]};
const VIS={recepcao:['#d8402f','#8d5a3b','#1c1420'],analista:['#7a4fd0','#c98b62','#3b2219'],olheiro:['#1f93a0','#f1c39c','#b5651d'],pesquisador:['#b8622f','#f1c39c','#2b1a14'],roteirista:['#e3a11b','#6d432c','#141018'],capista:['#dc4a92','#c98b62','#5a2d82'],editor:['#2c62d6','#8d5a3b','#141018'],conferente:['#e8e6ee','#f1c39c','#7d7d86'],financeiro:['#2f9e57','#8d5a3b','#2b1a14'],estrategista:['#e0352b','#f1c39c','#3b2219']};
const pos=id=>{const [c,l,n]=MESA[id],x=SX[c],y=SY[l];return{mx:x+36+n*64,y0:y,seat:[x+36+n*64,y+58],ais:x+68,lane:y+137}};
const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
const r=(k,x,y,w,h)=>{g.fillStyle=k;g.fillRect(x|0,y|0,w,h)};
const planta=(x,y)=>{r('#0005',x-6,y-2,13,3);r('#c88a2c',x-4,y-7,9,7);r('#8f5d18',x-4,y-2,9,2);for(const [a,b,w,h,k] of [[-7,-15,5,6,'#2f7d3c'],[3,-16,5,7,'#2f7d3c'],[-3,-21,7,9,'#48a552'],[-5,-12,11,5,'#256a32'],[-1,-19,2,8,'#7fd07c']])r(k,x+a,y+b,w,h)};
const quadro=(x,y,w,h,k)=>{r('#5b3a21',x,y,w,h);r(k,x+1,y+1,w-2,h-2)};
const estante=(x,y)=>{r('#5b3a21',x,y,30,26);for(let j=0;j<3;j++){r('#2d1b10',x+2,y+2+j*8,26,7);for(let i=0;i<8;i++)r(['#d8402f','#e3a11b','#2c62d6','#e8e6ee','#1f93a0'][(i*3+j*2)%5],x+3+i*3,y+3+j*8+(i%3?0:1),2,6)}};
function fundo(){
 r('#221d2e',0,0,W,H);r('#4c4a58',144,4,32,H-4);for(let y=4;y<H;y+=16)for(let x=144;x<176;x+=16){r((x+y)/16&1?'#55535f':'#4c4a58',x,y,16,16);r('#64626f',x+3,y+5,5,1)}
 salas.forEach(([co,l,t])=>{const x=SX[co],y=SY[l],h=l===3?136:AL-0;
  const P={madeira:['#8a5230','#7b4728','#6b3c20'],madeira2:['#b8783f','#ab6d37','#93592a'],cafe:['#c98d4f','#bd8145','#a46c35'],carpete:['#4f6f7a','#4a6973','#435f69'],piso:['#7f8894','#788190','#6a7381']}[t];
  if(t==='piso'||t==='carpete')for(let j=0;j<h;j+=12)for(let i=0;i<LS;i+=12){r((i+j)/12&1?P[0]:P[1],x+i,y+j,Math.min(12,LS-i),Math.min(12,h-j));if(t==='piso')r(P[2],x+i,y+j,Math.min(12,LS-i),1)}
  else for(let j=0;j<h;j+=6){r(j/6&1?P[0]:P[1],x,y+j,LS,Math.min(6,h-j));r(P[2],x,y+j,LS,1);r(P[2],x+((j*13)%LS),y+j,1,Math.min(6,h-j))}
  r({madeira:'#d9b98a',madeira2:'#e4c9a0',cafe:'#e8d9b8',carpete:'#b9ccd0',piso:'#c3c9d6'}[t],x,y,LS,30);r('#0003',x,y+26,LS,4);r('#0002',x,y+30,LS,4);
  r('#f4f0e6',x-3,y-3,LS+6,3);r('#f4f0e6',x-3,y-3,3,h+3);r('#f4f0e6',x+LS,y-3,3,h+3);
  r(P[0],co?x-3:x+LS,y+110,3,26);r('#6b3c20',co?x-4:x+LS-1,y+107,5,3);r('#6b3c20',co?x-4:x+LS-1,y+136,5,3)});
 r('#f4f0e6',5,H-8,139,3);r('#f4f0e6',176,H-8,139,3);r('#6f8f3a',146,H-10,28,8);r('#86a84a',148,H-8,24,4);
 // gerência + números
 let [x,y]=[SX[0],SY[0]];r('#2b3f73',x+6,y+42,60,58);r('#c9a14a',x+8,y+44,56,54);r('#34508f',x+9,y+45,54,52);
 quadro(x+22,y+5,30,18,'#f08a4b');r('#ffd35c',x+32,y+11,8,6);r('#40224f',x+23,y+17,28,5);for(let i=0;i<6;i++)r('#40224f',x+24+i*5,y+13+(i*7%4),3,6);
 for(const i of [6,58]){r('#e3b53a',x+i+1,y+7,6,5);r('#e3b53a',x+i+3,y+12,2,3);r('#5b3a21',x+i,y+15,8,3)}
 quadro(x+82,y+4,46,21,'#141a2e');[5,9,7,13,11,16].forEach((h,i)=>r(['#ffd21f','#4fc1c6'][i&1],x+86+i*6,y+22-h,4,h));planta(x+130,y+48);planta(x+7,y+122);
 // pesquisa
 [x,y]=[SX[1],SY[0]];quadro(x+8,y+4,44,21,'#3f7fae');r('#58a45c',x+13,y+8,12,7);r('#58a45c',x+17,y+15,5,6);r('#58a45c',x+31,y+7,16,8);r('#58a45c',x+34,y+15,6,5);r('#d8402f',x+38,y+10,2,2);estante(x+70,y+2);estante(x+102,y+2);planta(x+129,y+122);
 // redação
 [x,y]=[SX[0],SY[1]];quadro(x+8,y+4,46,21,'#c99a63');[['#fff',4,3],['#ffe27a',14,5],['#ff9fb8',25,3],['#bfe7ff',34,6],['#fff',9,12],['#ffe27a',22,12]].forEach(([k,a,b])=>r(k,x+8+a,y+4+b,7,6));
 for(let i=0;i<3;i++){quadro(x+74+i*20,y+4,17,21,['#dc4a92','#2c62d6','#e3a11b'][i]);r('#fff',x+77+i*20,y+16,11,2);r('#fff',x+79+i*20,y+8,7,5)}planta(x+7,y+122);
 // estúdio
 [x,y]=[SX[1],SY[1]];for(const i of [4,28]){r('#141a2e',x+i,y+4,22,15);r('#2c62d6',x+i+2,y+6,18,5);r('#d8402f',x+i+2,y+13,11,2);r('#ffd21f',x+i+9,y+16,8,1)}r('#3d4350',x+54,y+3,10,24);r('#141a2e',x+56,y+5,6,6);r('#141a2e',x+55,y+14,8,9);
 quadro(x+84,y+4,40,21,'#f7f7fa');for(let i=0;i<3;i++){r('#2f9e57',x+88,y+7+i*6,3,3);r('#9aa3b5',x+94,y+8+i*6,24-i*5,1)}planta(x+129,y+122);
 // café
 [x,y]=[SX[0],SY[2]];r('#8fd0f0',x+8,y+4,22,18);r('#fff',x+18,y+4,2,18);r('#c95e5e',x+6,y+3,4,20);r('#c95e5e',x+28,y+3,4,20);r('#8b8f9c',x+42,y+18,86,20);r('#d9dce6',x+42,y+16,86,5);r('#262a36',x+50,y+3,14,14);r('#d8402f',x+53,y+6,3,2);r('#8d5a3b',x+55,y+12,4,4);for(let i=0;i<4;i++)r('#fff',x+72+i*8,y+12,5,5);r('#e6e9f2',x+110,y-1+1,16,18);r('#b8bfd0',x+110,y+8,16,1);
 r('#7a3f4c',x+4,y+58,16,50);r('#97505f',x+7,y+61,13,44);r('#7a3f4c',x+7,y+82,13,1);planta(x+12,y+130);
 // reunião
 [x,y]=[SX[1],SY[2]];quadro(x+40,y+3,56,23,'#f7f7fa');r('#2c62d6',x+45,y+18,8,4);r('#2c62d6',x+56,y+13,8,9);r('#d8402f',x+67,y+9,8,13);r('#9aa3b5',x+80,y+9,11,1);r('#9aa3b5',x+80,y+13,8,1);planta(x+10,y+48);planta(x+128,y+48);r('#dfe8f2',x+4,y+84,10,20);r('#5fb4e8',x+5,y+76,8,9);
 // financeiro: cofre, gráfico e pilhas de moeda
 [x,y]=[SX[0],SY[3]];quadro(x+8,y+4,44,21,'#f7f7fa');[14,11,8,5,3].forEach((h,i)=>r(i?'#2f9e57':'#d8402f',x+13+i*7,y+22-h,5,h));r('#0004',x+82,y+58,44,4);r('#3d4350',x+82,y+16,42,44);r('#5a6275',x+85,y+19,36,38);r('#3d4350',x+88,y+22,30,32);oval('#c9a14a',x+103,y+38,9,9);oval('#7d5f22',x+103,y+38,5,5);r('#ffe27a',x+102,y+29,2,19);r('#ffe27a',x+94,y+37,19,2);for(const [i,n] of [[86,3],[95,5],[104,2]])for(let j=0;j<n;j++){r('#8f6a14',x+i,y+72-j*3,8,3);r('#ffd21f',x+i,y+72-j*3,8,2)}planta(x+7,y+122);planta(x+128,y+120);
 // acervo livre: estantes, rolos de filme e projetor
 [x,y]=[SX[1],SY[3]];r('#141a2e',x+6,y+3,56,24);r('#e0352b',x+10,y+7,20,14);for(let i=0;i<5;i++)r('#fff',x+17+i,y+10+i,1,9-i*2);[4,7,6,11,15].forEach((h,i)=>r('#4fc1c6',x+35+i*5,y+23-h,4,h));for(const i of [70,103])estante(x+i,y+2);for(const [a,b] of [[104,60],[104,92]]){r('#7b4728',x+a-13,y+b+4,27,10);r('#a4693a',x+a-13,y+b,27,5);oval('#1a1c26',x+a,y+b-5,8,8);oval('#9aa3b5',x+a,y+b-5,6,6);oval('#1a1c26',x+a,y+b-5,2,2);for(const [p,q] of [[-4,-1],[3,-1],[-1,-4],[-1,3]])r('#1a1c26',x+a+p,y+b-5+q,2,2)}planta(x+128,y+122);
 const b=document.createElement('canvas');b.width=W;b.height=H;b.getContext('2d').drawImage(c,0,0);return b}
const oval=(k,x,y,a,b)=>{for(let j=-b;j<=b;j++){const w=Math.round(a*Math.sqrt(1-j*j/(b*b)));r(k,x-w,y+j,2*w,1)}};
function mesaReuniao(){const x=SX[1]+68,y=SY[2]+76;oval('#0004',x,y+5,38,20);oval('#17274f',x,y+3,36,19);oval('#28407c',x,y,36,19);oval('#34508f',x,y,31,15);for(const [a,b] of [[-20,-4],[14,-6],[-6,-12],[-4,8],[18,5],[-22,6]])r('#eef1f8',x+a,y+b,6,4)}
function mesinha(){const x=SX[0]+78,y=SY[2]+78;oval('#0004',x,y+4,20,10);oval('#7b4728',x,y+2,19,10);oval('#a4693a',x,y,19,10);r('#fff',x-9,y-2,4,4);r('#fff',x+5,y-3,4,4);r('#d8402f',x-1,y-1,3,3)}
function mesa(id,est,t){const p=pos(id),x=p.mx-24,y=p.y0+62,ch=id==='recepcao';r('#0004',x-1,y+20,50,5);
 r(ch?'#5a2c17':'#9a5f33',x,y+8,48,14);r(ch?'#7b3f22':'#b87541',x+2,y+10,20,10);r(ch?'#7b3f22':'#b87541',x+26,y+10,20,10);r('#e3b53a',x+11,y+14,3,1);r('#e3b53a',x+35,y+14,3,1);
 r(ch?'#8d4a28':'#d2935a',x,y,48,9);r('#fff3',x,y,48,1);const on=est==='trabalhando';
 r('#1a1c26',x+28,y-9,17,12);r('#2c3040',x+29,y-8,15,10);r('#1a1c26',x+34,y+3,5,3);if(on){r((t/500|0)&1?'#ffe27a':'#9fe8ff',x+27,y-10,19,1)}
 r('#eef1f8',x+4,y+2,8,5);r('#9aa3b5',x+5,y+3,5,1);
 if(id==='recepcao'){r('#2f9e57',x+15,y+1,7,4);r('#ffe27a',x+16,y-4,5,4)}if(id==='olheiro'){r('#1a1c26',x+15,y-4,9,3);r('#1a1c26',x+18,y-1,2,5)}if(id==='pesquisador')for(let i=0;i<4;i++)r(['#d8402f','#2c62d6','#e3a11b','#1f93a0'][i],x+14,y+3-i*2,10,2);if(id==='roteirista'){r('#3d4350',x+14,y-1,11,6);r('#fff',x+16,y-5,7,5)}if(id==='capista'){['#d8402f','#ffd21f','#2c62d6'].forEach((k,i)=>r(k,x+15+i*3,y,2,5))}if(id==='editor'){r('#3d4350',x+14,y,12,5);for(let i=0;i<4;i++)r('#ffd21f',x+15+i*3,y+1+(i&1),1,2)}if(id==='conferente'){r('#d8402f',x+16,y-3,5,3);r('#7b3f22',x+15,y,7,4)}if(id==='financeiro'){for(let i=0;i<3;i++)r(i&1?'#c9941a':'#ffd21f',x+15,y+3-i*2,8,2)}if(id==='estrategista'){r('#e0352b',x+14,y-1,10,7);r('#fff',x+18,y+1,2,3)}if(id==='analista'){r('#fff',x+14,y,10,6);r('#d8402f',x+16,y+2,2,3);r('#2c62d6',x+19,y+1,2,4)}}
function boneco(id,x,y,o){const [cam,pel,cab]=VIS[id],f=o.anda?(o.t/130|0)%4:0,b=o.anda&&f&1?1:0;x=Math.round(x);y=Math.round(y);
 r('#0004',x-6,y-1,12,3);if(!o.senta){r('#2a2d3e',x-4,y-7,3,7-(f===1?2:0));r('#2a2d3e',x+1,y-7,3,7-(f===3?2:0))}
 y-=b;r(cam,x-5,y-15,10,9);r('#0002',x-5,y-8,10,2);const br=o.senta&&o.trab?((o.t/160|0)&1):0;
 r(cam,x-7,y-14,2,7-br);r(cam,x+5,y-14,2,7-(1-br)*(o.trab?1:0));r(pel,x-7,y-7-br,2,2);r(pel,x+5,y-7-(o.trab?1-br:0),2,2);
 if(o.mao){r(cam,x+5,y-20,2,7);r(pel,x+5,y-22,2,2)}
 r(pel,x-5,y-25,10,10);r(cab,x-6,y-28,12,5);r(cab,x-6,y-24,2,o.costas?8:4);r(cab,x+4,y-24,2,o.costas?8:4);
 if(o.costas)r(cab,x-5,y-24,10,7);else{const d=o.dir||0;r('#1a1420',x-3+d,y-20,2,2);r('#1a1420',x+2+d,y-20,2,2);if(id==='pesquisador'||id==='conferente'){r('#1a1420',x-4+d,y-21,4,1);r('#1a1420',x+1+d,y-21,4,1)}}
 if(id==='editor'){r('#1a1c26',x-7,y-23,2,5);r('#1a1c26',x+5,y-23,2,5);r('#1a1c26',x-5,y-29,10,1)}if(id==='capista')r('#dc4a92',x-6,y-29,9,3);if(id==='recepcao')r('#ffd21f',x-1,y-14,2,5);if(id==='financeiro')r('#1a5c33',x-6,y-24,12,2);if(id==='estrategista')r('#fff',x-1,y-14,2,4);
 if(o.papel){r('#fff',x+(o.dir<0?-12:6),y-13,7,8);r('#9aa3b5',x+(o.dir<0?-11:7),y-11,5,1);r('#9aa3b5',x+(o.dir<0?-11:7),y-9,4,1)}}
function balao(x,y,t,k){const w=t==='...'?15:11;x=Math.round(x-w/2);y=Math.round(y);r('#1a1420',x-1,y-1,w+2,11);r(k||'#fff',x,y,w,9);r(k||'#fff',x+w/2-1,y+9,3,2);const q='#1a1420',m=x+(w>>1);
 if(t==='!'){r(q,m-1,y+1,2,4);r(q,m-1,y+6,2,2)}else if(t==='ok'){r(q,m-3,y+4,2,2);r(q,m-1,y+5,2,2);r(q,m+1,y+2,2,3)}else if(t==='x'){r(q,m-3,y+2,2,2);r(q,m+1,y+2,2,2);r(q,m-1,y+4,2,2);r(q,m-3,y+6,2,2);r(q,m+1,y+6,2,2)}else for(let i=0;i<3;i++)r(q,x+3+i*4,y+4-((balao.t/250|0)%3===i?1:0),2,2)}
const VAGAS=[['cafe',SX[0]+48,SY[2]+72],['cafe',SX[0]+108,SY[2]+72],['cafe',SX[0]+62,SY[2]+54],['cafe',SX[0]+92,SY[2]+54],['reuniao',SX[1]+24,SY[2]+82],['reuniao',SX[1]+112,SY[2]+82],['reuniao',SX[1]+48,SY[2]+56],['reuniao',SX[1]+88,SY[2]+56]];
const ids=Object.keys(MESA),B={};ids.forEach(id=>{const p=pos(id);B[id]={x:p.seat[0],y:p.seat[1],cam:[],loc:'mesa',ate:0,vaga:-1,est:'sem'}});
const saida=(b,id)=>{const p=pos(id);if(b.loc==='mesa')return[[p.ais,p.seat[1]],[p.ais,p.lane],[CX,p.lane]];if(b.loc==='visita'){const q=pos(b.alvo);return[[q.ais,q.lane],[CX,q.lane]]}const v=VAGAS[b.vaga],co=v[0]==='cafe'?0:1,ly=SY[2]+122,ax=co?v[1]:v[1];return[[co?SX[1]+(v[1]<SX[1]+68?16:120):SX[0]+(v[1]<SX[0]+78?40:120),v[2]],[co?SX[1]+(v[1]<SX[1]+68?16:120):SX[0]+(v[1]<SX[0]+78?40:120),ly],[CX,ly]]};
function vai(id,loc,arg){const b=B[id],s=b.meio?b.volta:saida(b,id);let ch;if(b.vaga>=0&&loc!=='vaga')b.vaga=-1;
 if(loc==='mesa'){const p=pos(id);ch=[[CX,p.lane],[p.ais,p.lane],[p.ais,p.seat[1]],p.seat]}
 else if(loc==='visita'){const q=pos(arg);b.alvo=arg;ch=[[CX,q.lane],[q.ais,q.lane],[q.ais,q.seat[1]+14]]}
 else{b.vaga=arg;ch=saida({loc:'vaga',vaga:arg},id).reverse().concat([[VAGAS[arg][1],VAGAS[arg][2]]])}
 b.cam=s.concat(ch);b.meio=true;b.volta=[[CX,b.cam[b.cam.length-ch.length][1]]];b.dest=loc}
function passo(id,dt,t){const b=B[id];if(b.cam.length){const [a,c2]=b.cam[0],dx=a-b.x,dy=c2-b.y,d=Math.hypot(dx,dy),v=dt*.045;b.dir=Math.abs(dx)>1?Math.sign(dx):0;b.costas=Math.abs(dy)>Math.abs(dx)&&dy<0;
  if(d<=v){b.x=a;b.y=c2;b.cam.shift();if(!b.cam.length){b.meio=false;b.loc=b.dest;b.costas=false;b.dir=0;b.ate=t+(b.loc==='visita'?6000:9000+Math.random()*14000);if(b.loc!=='visita')b.papel=false}}else{b.x+=dx/d*v;b.y+=dy/d*v}return}
 if(b.loc==='visita'){if(t>b.ate){b.papel=false;vai(id,'mesa')}return}
 if(b.entrega){const e=b.entrega;b.entrega=null;b.papel=true;vai(id,'visita',e);return}
 if(b.est==='livre'||b.est==='sem'){if(t>b.ate){if(b.loc==='mesa'){const l=VAGAS.map((_,i)=>i).filter(i=>!ids.some(o=>B[o].vaga===i));if(l.length&&Math.random()<.6)vai(id,'vaga',l[Math.random()*l.length|0]);else b.ate=t+8000}else vai(id,'mesa')}}
 else if(b.loc!=='mesa')vai(id,'mesa')}
let base,tela,tc,ant=0,parado=matchMedia('(prefers-reduced-motion:reduce)').matches;
function desenha(t){balao.t=t;g.drawImage(base,0,0);const L=[];
 ids.forEach(id=>{const b=B[id],s=b.loc==='mesa'&&!b.cam.length,p=pos(id);L.push([p.y0+84,()=>mesa(id,b.est,t)]);
  L.push([s?p.y0+60:b.y,()=>{if(s){r('#1f2233',b.x-7,b.y-18,14,14)}boneco(id,b.x,b.y+(s?3:0),{t,anda:b.cam.length>0,senta:s,trab:s&&b.est==='trabalhando',mao:s&&b.est==='esperando',papel:b.papel,dir:b.dir,costas:b.costas})}])});
 L.push([SY[2]+88,mesaReuniao],[SY[2]+86,mesinha]);L.sort((a,b)=>a[0]-b[0]).forEach(l=>l[1]());
 ids.forEach(id=>{const b=B[id],y=b.y-39;if(b.loc==='visita'&&!b.cam.length)balao(b.x,y,'...');else if(!b.cam.length&&b.est==='trabalhando')balao(b.x,y,'...','#ffe27a');else if(!b.cam.length&&b.est==='esperando')balao(b.x,y,'!','#ffd21f');else if(!b.cam.length&&b.est==='problema')balao(b.x,y,'x','#ff8a75');else if(b.vaga>=0&&!b.cam.length&&((t/4000+b.vaga*3)|0)%4===0&&ids.some(o=>o!==id&&B[o].vaga>=0&&!B[o].cam.length&&VAGAS[B[o].vaga][0]===VAGAS[b.vaga][0]))balao(b.x,y,'...')});
 tc.imageSmoothingEnabled=false;tc.drawImage(c,0,0,tela.width,tela.height)}
function laco(t){const d=t-ant;if(d>=33){ant=t;ids.forEach(i=>passo(i,Math.min(d,100),t));desenha(t)}requestAnimationFrame(laco)}
return{W,H,ids,pos,B,liga(el){tela=el;tela.width=W*3;tela.height=H*3;tc=tela.getContext('2d');base=fundo();ids.forEach((i,n)=>B[i].ate=2500+n*2300);if(parado)desenha(0);else requestAnimationFrame(laco)},
 estado(id,e){B[id].est=e;if(parado)desenha(0)},entrega(de,para){if(B[de]&&B[para]&&de!==para&&!parado)B[de].entrega=para}}})();

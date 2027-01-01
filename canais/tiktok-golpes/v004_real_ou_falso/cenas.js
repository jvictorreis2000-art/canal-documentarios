// IMERSIVO TELAS. V004 real ou falso
function prepara(){const LA=['Compra aprovada: <b>R$ 2.318,00</b>.<br>Não reconhece? Ligue agora: <b>0800 000 0000</b>','Compra aprovada: <b>R$ 54,90</b>.<br>Não reconhece? Veja no aplicativo.','Compra aprovada: <b>R$ 54,90</b>.<br>Não reconhece? Veja no <b style="color:#ff6b6b">link</b>.'];
// A em cima, B embaixo; g=-1 sem resposta
const duas=(o,{g=-1,b=1,barra=-1,f=0}={})=>{const c=(i,y)=>{const k=sai((o-i*.12)/.25),cor=g<0?'#2a2f36':i?'#12633f':'#7a1f24';return`<div style="position:absolute;left:44px;right:44px;top:${y}px;height:490px;background:${cor};border-radius:40px;padding:40px 44px 0 210px;font:400 56px/1.32 R;color:#fff;transform:translateY(${(i?500:-500)*(1-k)}px);opacity:${f&&f!==i+1?.25:1}"><div style="position:absolute;left:36px;top:40px;width:134px;height:134px;border-radius:50%;background:${i?'#3ddc97':'#FFD60A'};color:#111;font:900 96px/134px I;text-align:center">${i?'B':'A'}</div>${LA[i?b:0]}<div style="font:400 34px R;color:#ffffff99;margin-top:18px">SMS · 19:42</div></div>`};
return`<div class="z" style="background:#0f1216">${st()}${barra<0?'':`<div style="position:absolute;left:44px;right:44px;top:110px;height:30px;border-radius:15px;background:#2a2f36"><div style="height:30px;border-radius:15px;background:#FFD60A;width:${100*(1-lin(barra))}%"></div></div>`}${c(0,190)}${c(1,730)}</div>`};
const tv=em('Valendo'),tu=em('um O golpe'),b=t=>(t-tv)/(tu+.3-tv),z=()=>({});
const appB=(o)=>app(`${cabe('Banco Exemplo')}${linha('Saldo','R$ •••••',90)}${linha('Últimas compras','')}<div style="margin-top:30px;border-radius:30px;background:#1b2338;padding:44px;font:500 54px R">Nenhuma compra de R$ 2.318,00<div style="font:400 42px R;color:#3ddc97;margin-top:14px">✓ Era golpe</div></div>`);
cenas([
[0,(o)=>T2(duas(o+.35),9),'bate'],
['Acha ela antes',(o)=>gente('mae_preocupada',o,0,{z:1.04+.03*o})],
['Valendo',(o,t)=>T2(duas(9,{barra:b(t)}),9),'para'],
['Mensagem A',(o,t)=>T2(duas(9,{barra:b(t),f:1}),9,z(0)),'pop'],
['Não reconhece',(o,t)=>T2(duas(9,{barra:b(t),f:1}),9,{z:1+.01*o},risco(235,440,430,88,o-.9,"#FFD60A"))],
['Mensagem B',(o,t)=>T2(duas(9,{barra:b(t),f:2}),9,z(1)),'pop'],
[['Não reconhece',2],(o,t)=>T2(duas(9,{barra:b(t),f:2}),9,{z:1+.01*o},risco(235,905,320,84,o-.9,"#FFD60A"))],
['Escolheu',(o,t)=>gente('mae_cozinha',o,0,{x:540,y:800,z:1.15})],
['Três',(o,t)=>T2(duas(9,{barra:b(t)}),9,{},grande(o,'3',520,480,'#FFD60A')),'bate'],
['dois um',(o,t)=>T2(duas(9,{barra:b(t)}),9,{},grande(o,'2',520,480,'#FFD60A')),'bate'],
['um O golpe',(o,t)=>T2(duas(9,{barra:b(t)}),9,{},grande(o,'1',520,480,'#FFD60A')),'bate'],
['O golpe é a mensagem',(o)=>T2(duas(9,{g:0}),9),'errado'],
['E o que entrega',(o)=>T2(duas(9,{g:0,f:1}),9,z(0))],
['É o caminho',(o)=>T2(duas(9,{g:0,f:1}),9,{},risco(235,440,430,88,o-.05,'#fff')),'marca'],
['Ela te assusta',(o)=>gente('mae_preocupada',o,60,{x:540,y:740,z:1.25+.04*o,tr:o}),'bate'],
['Só que quem atende',(o)=>gente('golpista',o,0,{x:640,y:1000,z:1.1+.06*o,tr:o}),'liga'],
['pronto pra pedir',(o)=>gente('golpista_maos',o,40,{x:540,y:860,z:1.15+.05*o})],
['A mensagem B não',(o)=>T2(duas(9,{g:0,f:2}),9,z(1)),'certo'],
['Só manda olhar',(o)=>gente('mae_cozinha',o,60,{z:1.05+.03*o})],
['Agora a pegadinha',(o)=>gente('golpista_maos',o,100,{x:540,y:900,z:1.3+.05*o,tr:o}),'bate'],
['e trocar uma palavra',(o)=>T2(duas(9,{b:2,f:2}),9,{},risco(828,838,160,86,o-.5)),'marca'],
['Aí como você',(o)=>gente('mae_preocupada',o,110,{z:1.08+.04*o})],
['Não precisa descobrir',(o)=>gente('mae_banco',o,0,{x:600,y:900,z:1.06+.03*o})],
['Faz igual com',(o)=>T2(duas(9),9,{},o>.9?risco(60,200,960,470,o-.9)+risco(60,740,960,470,o-1.5):''),'pop'],
['Abre você mesmo',(o)=>T2(appB(o),o),'abre'],
['Ficou na dúvida',(o)=>gente('mae_banco',o,90,{x:640,y:800,z:1.2+.03*o})],
['Liga pro número',(o)=>{poe(cartao(o),{z:1.02+.03*o});$('som').style.opacity=1;$('fx').innerHTML=''},'abre'],
['Já ligou',(o)=>gente('mae_preocupada',o,140,{x:540,y:720,z:1.32+.03*o,tr:o}),'bate'],
['Avisa o banco',(o)=>gente('mae_ligando',o,0,{z:1.05+.03*o}),'liga'],
['Se foi Pix',(o)=>T2(medT('R$ 2.318,00','Central Exemplo',o-1.1),o),'abre'],
['E faz boletim',(o)=>gente('mae_banco',o,160,{x:640,y:1240,z:1.35+.03*o})],
['Agora mostra',(o)=>gente('filho_atende',o,0,{z:1.05+.03*o})],
['e vê se acerta',(o)=>T2(duas(9),o),'pop']])}

"""EP001 — o que aparece na tela em cada cena.
Cada plano é (âncora, função, opções): a âncora é uma frase da narração, então os cortes seguem a fala mesmo se ela for regravada."""
import json, os
import motor as m
from motor import *
import graficos as g
from graficos import icone, glitch, tremor, vazamento, queimado, bate_carimbo, datilo, tres_cartoes, fluxo, ficha, mural, barras, pessoas, seta
EP = m.RAIZ+'/episodios/ep001/'
def I(n, **k):
    a = f'recon/R{n:02d}_imagem.jpg'
    if not os.path.exists(EP+a): return sobre(textos([]), [(f'[R{n:02d}]', 0, .5, {})])
    return imagem(a, **k)
def Vd(n, **k):
    a = f'recon/R{n:02d}_video.mp4'
    if not os.path.exists(EP+a): return sobre(textos([]), [(f'[R{n:02d} video]', 0, .5, {})])
    return video(a, **k)
D = documento
def dur(n): return json.load(open(f'{EP}narracao/ep001_cena{n:02d}.json'))['duracao']
# ---------- material real ----------
FT = dict(v='U.S. Army film, 1959', m='Archive film “Mental Hospital”, Oklahoma, 1953', o='Archive film, 1950', l='U.S. government film, 1940s', e='Film from CIA records, 1960', n='New York, archive film, 1941', s='San Francisco, amateur film, 1940',
    f='San Francisco, archive film, 1956', t='New York, archive film, 1950s', b='U.S. nuclear test film, c. 1952', k='Archive film, 1952', d='U.S. Civil Defense film, 1951', p='U.S. Army press conference on its LSD tests, 1975', g='U.S. Army laboratory, 1959', i='Inauguration in Washington, January 1953')
FF = dict(ny_times_square_1953='New York, 1953 · Library of Congress', ny_broadway_1953='New York, 1953 · Library of Congress', ny_empire_1953='New York, 1953 · Library of Congress', ny_rio_1953='New York, 1953 · Library of Congress', statler_1976='The same hotel in 1976 · Library of Congress',
    atlanta_vista_1910='Atlanta federal prison, 1910 · Library of Congress', atlanta_entrada_1910='Atlanta federal prison, c. 1910 · Library of Congress', atlanta_celas_1910='Atlanta federal prison, c. 1910 · Library of Congress', ford_1975='President Ford, 1975 · Library of Congress', ford_salao_1975='President Ford, 1975 · Library of Congress',
    mcgill_1890='McGill University, Montreal, c. 1890 · Library of Congress', cia_langley_1973='CIA headquarters · National Archives', cia_aerea='CIA headquarters, Virginia · Library of Congress', cia_sede='CIA headquarters today · CIA.gov', dulles_carteira='Allen Dulles’s CIA identification card · CIA.gov', detrick_470='Fort Detrick, Maryland', turner_1977='Stansfield Turner, 1977 · public domain')
def A(n, **k): return arquivo(f'fontes/arquivo/{n}.mp4', FT[n[0]], **k)
def Ab(n, **k): return A(n, fundo_de=True, **k)
def F(n, **k): return foto_real(f'fontes/arquivo/{n}.jpg', FF[n], **{**dict(z0=1.02, z1=1.14), **k})
def Fb(n, **k): return F(n, fundo_de=True, **k)
def tem(n): return f'episodios/ep001/fontes/arquivo/{n}.jpg' if os.path.exists(f'{EP}fontes/arquivo/{n}.jpg') else None
PS = m.RAIZ+'/assets/personagem/'
def Ar(n, **k):
    """The Archivist: vídeo se existir, senão paralaxe. Sempre DRAMATIZATION."""
    a = {1: 'A01_corredor', 2: 'A02_gaveta', 3: 'A03_mural', 4: 'A04_caixas', 5: 'A05_mesa', 6: 'A06_apagando'}[n]; v = f'{PS}{a[:3]}_video.mp4'
    return video(v, **{**dict(vel=.95), **k}) if not k.pop('foto', 0) and os.path.exists(v) else imagem(f'{PS}{a}.jpg', **k)
G = dict(tam=84); P = dict(tam=40, cor=PAPEL); MN = dict(tam=34, cor=PAPEL, fnt='mono'); AM = dict(tam=40, cor=AMBAR, fnt='monob')
FONTE_AUD = 'U.S. Senate hearing on MKULTRA, August 3, 1977'
DEEP, DETR, NY, SF, MTL, ATL = (-79.35, 39.52), (-77.43, 39.44), (-73.99, 40.75), (-122.42, 37.77), (-73.58, 45.50), (-84.39, 33.75)

import re
_n = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
@functools.lru_cache(None)
def palavras(n):
    f = f'{EP}narracao/ep001_cena{n:02d}.json'
    return json.load(open(f))['palavras'] if os.path.exists(f) else []
def anc(n, fr, fim=False):
    """tempo em que começa (ou termina) a frase fr na cena n; 'frase#2' = segunda ocorrência"""
    if not isinstance(fr, str): return fr
    fr, _, oc = fr.partition('#'); oc = int(oc or 1); al = [_n(x) for x in fr.split()]; P = palavras(n); w = [_n(x[0]) for x in P]
    for i in range(len(w)-len(al)+1):
        if w[i:i+len(al)] == al:
            oc -= 1
            if not oc: return P[i+len(al)-1][2] if fim else max(0, P[i][1]-.04)
    raise KeyError(f'cena {n}: "{fr}"')
def monta(n, planos):
    o = []; ex = []
    for i, x in enumerate(planos):       # lista de planos: reparte o tempo até a próxima âncora, cortando em início de palavra
        L = x[1]
        if not isinstance(L, list): ex.append(x); continue
        t0 = anc(n, x[0]); t1 = anc(n, planos[i+1][0]) if i+1 < len(planos) else dur(n); c = t0; W_ = [w[1]-.03 for w in palavras(n)]
        for k, f in enumerate(L):
            ex.append((c, f, x[2] if k == 0 and len(x) > 2 else {})); al = c+(t1-c)/(len(L)-k); cand = [w for w in W_ if abs(w-al) < .45 and w > c+.8 and w < t1-.8]; c = min(cand, key=lambda w: abs(w-al)) if cand else al
    for x in ex:
        t0 = anc(n, x[0]); r = lambda f, d=0., t0=t0: anc(n, f)-t0+d
        o.append((t0, x[1](r) if callable(x[1]) and getattr(x[1], '__name__', '') == '<lambda>' else x[1], x[2] if len(x) > 2 else {}))
    return o
w = {'w': 1}; w_ = lambda *s: {'w': 1, 'som': list(s)}; som = lambda *s: {'som': list(s)}
B = lambda n, **k: I(n, fundo_de=True, **k)   # imagem para fundo escurecido de cartela

def mural_caso(cam, quando=None, fios=None):
    q = quando or {}; I_ = [dict(tipo='nota', x=960, y=250, w=430, h=180, txt='MKULTRA', tam=66, ang=-1.5, t=q.get(0, -9)),
        dict(tipo='foto', x=300, y=520, w=430, h=320, arq='episodios/ep001/fontes/arquivo/ny_times_square_1953.jpg', leg='NEW YORK 1953', foco=(.45, .5, 1.), ang=-4, t=q.get(1, -9)),
        dict(tipo='foto', x=960, y=620, w=430, h=320, arq='episodios/ep001/fontes/arquivo/atlanta_celas_1910.jpg', leg='ATLANTA PRISON', foco=(.5, .5, 1.), ang=2.5, t=q.get(2, -9)),
        dict(tipo='doc', x=1620, y=520, w=330, h=430, arq='episodios/ep001/fontes/paginas/c17_turner_seven_boxes.png', foco=(.5, .5, 1.), ang=4, t=q.get(3, -9)),
        dict(tipo='nota', x=560, y=900, w=360, h=150, txt='$ INVOICES', tam=46, ang=3, t=q.get(4, -9)),
        dict(tipo='nota', x=1370, y=900, w=380, h=180, txt='149\nsubprojects', tam=38, ang=-3, t=q.get(5, -9))]
    return mural(I_, fios or [(0, 1, .2, .5), (0, 2, .5, .5), (0, 3, .8, .5), (1, 4, 1.1, .5), (2, 5, 1.4, .5), (3, 5, 1.7, .4)], cam)
def c01(): return monta(1, [
    (0, lambda r: icone(Ar(1, z0=1.02, z1=1.1), 'voce', .25, fim=1.9)),
    ('erase', lambda r: glitch(A('l_caixas2', z0=1.05, z1=1.15), r('secret', .05))),
    ('and missed', lambda r: A('l_caixas'), som('impacto_leve')),
    ('In January', lambda r: textos([('January 1973', .1, 0, dict(tam=120))], bg=Ab('l_corredor'), som=None), som('impacto')),
    ('inside', [lambda r: A('l_corredor', ini=1.2), lambda r: A('l_fichario', ini=1.)]),
    ('of files', lambda r: Vd(2)),
    ('They were not moved', lambda r: A('l_sala', ini=2.2)),
    ('They were not copied', lambda r: A('o_maquina')),
    ('They were destroyed', lambda r: tremor(glitch(D('c01_c16_destruicao_jan1973', [(173,2072,1456,2116),(133,2116,1460,2160),(133,2158,600,2200)], 'U.S. Senate report, reprinted in the 1977 hearing', t_zoom=.25, dur_zoom=.4), r('destroyed', .05)), r('destroyed', .1), 9), som('impacto', 'rasgo')),
    ('The order', lambda r: A('v_governo')),
    ('director of', lambda r: F('cia_aerea', z0=1.02, z1=1.15)),
    ('And the man', lambda r: D('c01_c16_cia_30jan1973', [(713,1031,1302,1075)], 'CIA internal memo on the destroyed files', t_zoom=.8, t_luz=r('let this', -.1), ocup=.5))])
def c02(): return monta(2, [
    (0, lambda r: A('l_fichario', ini=.2)),
    ('Four years', lambda r: icone(A('o_gavetas'), 'pista', .4, fim=2.0)),
    ('boxes that', lambda r: Ar(2, ini=.4)),
    ('Not research', lambda r: textos([('Not research files.', .02, -190, dict(tam=52, cor=PAPEL)), ('Receipts.', r('Receipts'), -70, G), ('Invoices.', r('Invoices'), 45, G), ('Payment records.', r('Payment'), 160, dict(tam=84, cor=AMBAR))], bg=[Ab('o_livro'), Ab('o_ficha')])),
    ('stored in', lambda r: A('l_papeis')),
    ('And those boxes', lambda r: D('c02_c18_capa_audiencia', [(223,232,1310,302),(261,332,1277,395)], None, t_zoom=.5, ocup=.6), w),
    ('spent twenty', lambda r: A('v_capitolio')),
    ('A story about', [lambda r: A('v_pipeta', ini=.6), lambda r: A('n_central', vel=.9)]),
    ('About a scientist', lambda r: F('ny_empire_1953', z0=1.02, z1=1.2, foco=(.7, .45)), w),
    ('About patients', lambda r: A('m_enfermeiras', vel=.8), {'x': 1}),
    ('and came out', lambda r: I(14, z0=1.12, z1=1.28), {'x': 1}),
    ('This is the story', lambda r: textos([('Project MKULTRA', .1, 0, dict(tam=120), dict(letra=1.0))], bg=Ab('v_psico'), som='maquina'), som('impacto')),
    ('And of the', lambda r: mural_caso([(0, 960, 560, 1.0), (3, 960, 600, .92)]))])
CHN = {'CHN'}
def c04(): return monta(4, [
    (0, [lambda r: A('b_trincheira'), lambda r: A('b_explosao', ini=.4)], w_('impacto_leve')),
    ('In the early', lambda r: A('i_selo')),
    ('American officials', [lambda r: A('i_discurso', ini=1), lambda r: A('k_moscou', ini=.6)]),
    ('and the Chinese', lambda r: mapa([(0, 40, 48, 250), (2.2, 70, 46, 190)], titulo=('The Cold War, early 1950s', .05), acende=[({'USA'}, 0, 'United States', -99, 39.5), (URSS, 0, 'Soviet Union', 95, 62), (CHN, .25, 'China', 103, 35)])),
    ('ways to break', lambda r: icone(A('k_tropas'), 'alegado', .3, fim=1.9)),
    ('Drugs.', lambda r: textos([('Drugs.', 0, -120, G), ('Hypnosis.', r('Hypnosis'), 0, G), ('Something new.', r('Something'), 120, dict(tam=84, cor=AMBAR))], bg=Ab('v_psico', ini=1.5))),
    ('If the enemy', [lambda r: A('k_tanques'), lambda r: A('v_mascaras')], w),
    ('Before MKUltra', lambda r: datilo([('Before MKUltra', .05, -190, dict(tam=36, fnt='mono')), ('BLUEBIRD', r('Bluebird'), -40, dict(tam=100)), ('ARTICHOKE', r('Artichoke'), 95, dict(tam=100))], folha=True, cps=16), w),
    ('testing', [lambda r: A('g_perigo'), lambda r: A('v_seringa')]),
    ('Then, on', lambda r: linha_tempo([(1953.28, 'April 13, 1953', 'MKUltra approved', r('thirteenth'), -1)], [(0, 1957, 200), (.7, 1953.4, 330), (4, 1953.3, 380)]), w),
    ('CIA director', lambda r: F('dulles_carteira', z0=1.05, z1=1.75, foco=(.5, .5), foco2=(.62, .68))),
    ('approved something', lambda r: icone(ficha('Allen W. Dulles', [('ROLE', 'Director of the CIA'), ('YEAR', '1953'), ('DECISION', 'MKUltra approved')], tem('dulles_cartao'), (.5, .5, 1.), 0, [.1, .3, .5], credito='From his CIA identification card · CIA.gov'), 'aprovado', .95, .80, .66, 130))])
def rede():
    """guarda-chuva: um centro, muitos fios"""
    import random as R
    r = R.Random(4); no = [(r.uniform(0, 6.283), r.uniform(.45, 1.0), 0.3+i*.03) for i in range(110)]
    c = Texto('MKULTRA', 62, BRANCO, 'monob'); leg = Texto('one program, many hidden contracts', **MN)
    def p(t, d):
        q = fundo(t); cx, cy = m.W/2, m.H*(.46 if not m.V else .42); RX = m.W*(.42 if not m.V else .46); RY = m.H*(.40 if not m.V else .26)
        for a, k, ti in no:
            o = ease((t-ti)/.7)
            if o <= 0: continue
            a += .015*t; x, y = cx+np.cos(a)*RX*k*o, cy+np.sin(a)*RY*k*o
            cv2.line(q, (int(cx*16), int(cy*16)), (int(x*16), int(y*16)), (58, 60, 62), 1, cv2.LINE_AA, 4)
            cv2.circle(q, (int(x*16), int(y*16)), 60, (120, 150, 165), -1, cv2.LINE_AA, 4)
        ret(q, cx-c.w/2, cy-c.h*.5, cx+c.w/2, cy+c.h*.5, PRETO, .95); c.por(q, cx, cy, fade(t, .1))
        leg.por(q, cx, m.H*(.93 if not m.V else .72), fade(t, 1.4, .2)); return q
    p.sons = lambda d: [(.3, 'contagem')]
    return p
def c05(): return monta(5, [
    (0, lambda r: A('g_vidro'), w),
    ('a CIA chemist', lambda r: ficha('Sidney Gottlieb', [('ROLE', 'CIA chemist'), ('PROGRAM', 'Ran MKUltra'), ('AFTER', 'Never charged. Died in 1999.')], tem('gottlieb'), (.5, .4, 1.), 0, [.25, .8, 1.5], credito='U.S. government photo · public domain' if tem('gottlieb') else None)),
    ('MKUltra was not', lambda r: A('o_salao2'), w),
    ('It was an', lambda r: rede()),
    ('a way to', [lambda r: A('o_salao', ini=1), lambda r: A('o_datilo')]),
    ('Under it', lambda r: icone(A('o_livro', ini=.4), 'acordo', .25)),
    ('a hundred', lambda r: contador(0, 149, 'subprojects', .05, r('subprojects', -.2), ap=0, bg=Ab('o_salao2')), w),
    ('Universities', lambda r: fluxo([[('CIA', -2)], [('MKUltra', -1.6, 1)], [('149 subprojects', -1.2)], [('Universities', 0), ('Hospitals', r('Hospitals')), ('Prisons', r('Prisons'))]])),
    ('Many of', lambda r: A('l_leitura', ini=2)),
    ('never knew', lambda r: D('c16_present_practice', [(242,1900,1452,1930)], FONTE_AUD, t_zoom=.3, ocup=.72)),
    ('One of the', lambda r: datilo([('June 9, 1953', .1, -110, dict(tam=44, fnt='mono')), ('Subproject 8 approved:', .6, -5, dict(tam=58)), ('LSD research', 1.35, 85, dict(tam=58))], folha=True, cps=30), w),
    ('little-understood', lambda r: A('v_gota', ini=1.2)),
    ('LSD.', lambda r: tremor(textos([('LSD', -1, 0, dict(tam=280))], zoom=.10, som=None, bg=Ab('v_pipeta')), .05), som('impacto'))])
# Olson: vítima. Só cortes suaves, sem ícones e sem efeitos.
x_ = {'x': 1}
def c06(): return monta(6, [
    (0, lambda r: queimado(mapa([(0, -84, 39, 40), (2.6, -79.0, 39.45, 8)], [(*DEEP, 'Deep Creek Lake, Maryland', 2.2, 0, -62)], estados=True, titulo=('November 1953', .2)))),
    ('met at a', lambda r: I(4, z0=1.02, z1=1.14)),
    ('in rural', lambda r: A('m_estrada', vel=.8)),
    ('them was Frank', lambda r: ficha('Frank Olson', [('AGE', '43'), ('ROLE', 'U.S. Army scientist'), ('PLACE', 'Fort Detrick, Maryland')], None, t0=0, tl=[r('a forty-three-year-old'), r('Army scientist'), r('Army scientist', 1.2)])),
    ('who worked', lambda r: A('v_mascaras2')),
    ('at Fort', lambda r: F('detrick_470') if tem('detrick_470') else A('v_maos', ini=1), x_),
    ('A husband', lambda r: I(40, z0=1.1, z1=1.22, foco=(.6, .5)), x_),
    ('On the evening', lambda r: I(4, z0=1.3, z1=1.45, foco=(.55, .5)), x_),
    ('the men had', lambda r: Vd(5)),
    ("What Olson didn't", lambda r: A('v_frasco2', vel=.8)),
    ('Gottlieb and', lambda r: nome(A('v_seringa', vel=.8, z0=1.15, z1=1.25, foco=(.5, .6)), 'Robert Lashbrook', 'Gottlieb’s deputy', r('Robert'))),
    ('had put', lambda r: A('v_frasco', vel=.8, z0=1.05, z1=1.2), som('impacto_leve')),
    ('He had not', lambda r: textos([('He had not agreed to it.', 0, -55, dict(tam=78)), ('None of them had.', r('None'), 65, dict(tam=78))], bg=Fb('ny_rio_1953')), x_)])
def c07(): return monta(7, [
    (0, lambda r: I(20, z0=1.02, z1=1.14), w),
    ('At dinner', lambda r: I(18, z0=1.04, z1=1.18), x_),
    ('He told', lambda r: textos([('“I’ve made a terrible mistake.”', r("I've", -.05), 0, dict(tam=84))], bg=B(40)), x_),
    ('A few days', lambda r: A('o_porta', vel=.8)),
    ('and asked', lambda r: A('m_mesa', vel=.8, foco=(.5, .45))),
    ('or whether', lambda r: A('o_papeis', vel=.7)),
    ('Then he came', lambda r: A('m_carro', vel=.8), x_),
    ('They said', lambda r: A('v_estrada', vel=.7), x_),
    ("The CIA's solution", lambda r: mapa([(0, -77.8, 39.6, 9), (1.2, -77.2, 39.8, 8), (4.2, -75.0, 40.4, 6.0)], [(*DETR, 'Frederick, Maryland', .2, 0, 58), (*NY, 'New York', r('New York'), 40, -58)], rota=(DETR, NY, .6, 1.6), estados=True), w),
    ('to see a', lambda r: A('t_empire')),
    ('Lashbrook went', lambda r: A('t_trem', vel=.8)),
    ('They shared', lambda r: F('statler_1976', z0=1.0, z1=1.12, foco=(.28, .8)), x_),
    ('in Manhattan', lambda r: F('ny_times_square_1953'), x_),
    ('At around', lambda r: textos([('November 28, 1953', r('November', -.1), 0, dict(tam=100)), ('around 2 a.m.', .15, 115, MN)], bg=Fb('ny_broadway_1953')), x_),
    ('Frank Olson went', lambda r: Vd(7, vel=.7), x_),
    ('He died', lambda r: F('ny_empire_1953', z0=1.1, z1=1.25, foco=(.4, .7), escuro=.25), x_),
    ('According to', lambda r: A('m_telefonista', vel=.8), x_),
    ('minutes later', lambda r: A('t_noite', ini=2.5, vel=.8), x_),
    ('placed a call', lambda r: I(21, z0=1.7, z1=1.9, foco=(.7, .8)), som('telefone')),
    ('The words', lambda r: A('m_telefonista', ini=3.2, vel=.7, z0=1.3, z1=1.4), x_),
    ("Well, he's", lambda r: textos([('“Well, he’s gone.”', 0, 0, dict(tam=100))], bg=Fb('ny_rio_1953'), som=None), x_)])
def tarja(t1, t2):
    a = Texto('an unnamed Army scientist', 62, PAPEL); b = Texto('Frank Olson', 110, BRANCO)
    def p(t, d):
        q = fundo(t); cy = m.H*(.5 if not m.V else .42); e = 1+.05*t/d
        a.por(q, m.W/2, cy-120*S_(), fade(t, .0, .2), e); b.por(q, m.W/2, cy+40*S_(), 1 if t > t1 else 0, e)
        k = ease((t-t1-.1)/t2); wd = b.w*.98; x0 = m.W/2-wd/2+wd*k
        ret(q, x0, cy+40*S_()-b.h*.42, m.W/2+wd/2, cy+40*S_()+b.h*.42, (4, 4, 4), 1); ret(q, x0, cy+40*S_()-b.h*.42, m.W/2+wd/2, cy+40*S_()-b.h*.42+2, PAPEL, .35)
        return q
    return p
def S_(): return m.S
def carta_carimbo(itens, car, ti, y=.62, tam=84, bg=None):
    base = textos(itens, bg=bg); c = carimbo(car, tam)
    def p(t, d):
        q = base(t, d)
        if t > ti: k = ease((t-ti)/.12); c.por(q, m.W/2, m.H*(y if not m.V else y-.08), .95*k, 1.6-.6*k)
        return q
    p.sons = lambda d: base.sons(d)+[(ti, 'impacto_leve')]
    return p
def c08(): return monta(8, [
    (0, lambda r: textos([('Official cause:', .1, -110, P), ('suicide', r('he had jumped'), 20, dict(tam=130))], bg=Fb('ny_empire_1953')), x_),
    ('No one mentioned LSD', lambda r: A('v_frasco2', vel=.8), x_),
    ('No one mentioned the', lambda r: A('b_aviso', vel=.9) if not m.V else A('t_noite2', vel=.8)),
    ('His widow', lambda r: A('m_formulario', vel=.8)),
    ('The real', lambda r: bate_carimbo(datilo([('The real', -1, -120, dict(tam=66)), ('circumstances', -1, -30, dict(tam=66)), (' ', -1, 80, dict(tam=60))], folha=True), 'CLASSIFIED', r('classified'), y=.575)),
    ('For twenty-two', lambda r: A('l_sala', ini=1.5, vel=.8), x_),
    ('Then, in', lambda r: linha_tempo([(1953.9, 'November 1953', 'Frank Olson dies', -2, 1), (1975.45, 'June 1975', 'Presidential commission report on the CIA', r('June'), -1)], [(0, 1970, 240), (r('June', .3), 1975.2, 210), (10, 1975.5, 230)]), w),
    ('investigating', [lambda r: A('p_silhueta')]),
    ('One short', lambda r: A('p_caderno', ini=.8, vel=.9)),
    ('described an', lambda r: g.tarjas([('an unnamed Army scientist', r('an unnamed')), ('given LSD without his knowledge', r('given LSD')), ('died days later, in a fall', r('died days')), ('from a New York hotel', r('New York'))])),
    ('The family realized', lambda r: tarja(.35, max(.4, r('Frank', -.4))), som(('impacto', .9))),
    ('In July', lambda r: F('ford_salao_1975', z0=1.02, z1=1.12)),
    ('Ford invited', lambda r: F('ford_1975', z0=1.15, z1=1.35, foco=(.62, .6))),
    ('and apologized', lambda r: icone(D('c08_ford_apology', [(892,1375,1830,1420),(355,1494,668,1526)], 'Draft statement for President Ford, 1975 — Gerald R. Ford Library', pagina=(250,280,2150,1700), t_zoom=.4, ocup=.7), 'desculpas', .9)),
    ('Congress later', lambda r: D('c08_lei_187500', [(893,1257,2083,1299),(353,1306,1993,1350)], '$187,500 to each of four family members = $750,000', pagina=(60,60,2330,2000), t_zoom=.5, ocup=.72)),
    ('But the Olsons', lambda r: A('l_capitolio', vel=.8), x_),
    ('They had a', lambda r: F('statler_1976', z0=1.1, z1=1.25, foco=(.25, .8)), x_)])
def causa(t1, t2, t3):
    a = Texto('Cause of death', **P); s = Texto('suicide', 110); u = Texto('unknown', 110, AMBAR)
    def p(t, d):
        q = fundo(t); cy = m.H*(.5 if not m.V else .42); s0 = m.S; k = ease((t-t2)/.2); e = 1+.06*t/d
        entra(a, q, m.W/2, cy-150*s0, t, t1, e=e); s.por(q, m.W/2, cy-20*s0, fade(t, t2-.6, .2)*(1-.55*k), e)
        if k > 0: wd = s.w*.5*e; ret(q, m.W/2-wd, cy-24*s0, m.W/2-wd+2*wd*k, cy-16*s0, VERM, 1)
        entra(u, q, m.W/2, cy+130*s0, t, t3, e=e); return q
    p.sons = lambda d: [(t1, 'clique'), (t2, 'papel'), (t3, 'impacto_leve')]
    return p
def c09(): return monta(9, [
    (0, lambda r: sobre(I(8, z0=1.02, z1=1.14), [('1994', .1, .46, dict(tam=130))]), w),
    ('for a new', lambda r: A('v_maos', ini=1, vel=.7), x_),
    ('The family', lambda r: F('ny_rio_1953'), x_),
    ("Frank Olson didn't", lambda r: F('statler_1976', z0=1.15, z1=1.3, foco=(.25, .8)), x_),
    ('They believe', lambda r: A('t_noite2', vel=.8), som('impacto_leve')),
    ('Prosecutors', lambda r: causa(.1, r('from suicide', .2), r('unknown', -.05)), x_),
    ('In 2012', lambda r: textos([('2012', .05, -80, dict(tam=48, cor=AMBAR, fnt='monob')), ('his sons sue the government', r('sued', -.2), 30, dict(tam=66))], bg=Ab('v_predio')), x_),
    ('A federal', lambda r: textos([('2013', .3, -85, dict(tam=48, cor=AMBAR, fnt='monob')), ('lawsuit dismissed', r('dismissed'), 40, dict(tam=84))], bg=I(31, fundo_de=True, z0=1.5, z1=1.6, foco=(.65, .7)))),
    ('in part', lambda r: A('o_livro2', ini=.6, vel=.8)),
    ('the family had', lambda r: D('c08_lei_187500', [(893,1257,2083,1299),(353,1306,1993,1350)], 'Act of Congress for the Olson family, 1976', pagina=(60,60,2330,2000), t_zoom=.1, dur_zoom=.4, ocup=.72)),
    ('What happened', lambda r: Vd(7, vel=.7), x_),
    ('has never', lambda r: F('ny_broadway_1953', z0=1.05, z1=1.18, escuro=.2), x_)])
def c10(): return monta(10, [
    (0, lambda r: vazamento(A('m_homens', vel=.9))),
    ('But many', [lambda r: A('n_estacao', ini=1), ]),
    ('To run', lambda r: A('e_rua')),
    ('the agency turned', lambda r: A('e_motel')),
    ('George Hunter', lambda r: nome(A('v_carro', vel=.9), 'George Hunter White', 'Federal Bureau of Narcotics', .02)),
    ('Starting in', lambda r: A('e_vigia')),
    ('White set', lambda r: A('e_microfone', ini=2.6)),
    ('First in', lambda r: mapa([(0, -92, 39.5, 50), (r('New York', .3), -76, 40.3, 26), (r('Then,', .1), -76, 40.3, 25), (r('San Francisco', .1), -119, 38, 26)], [(*NY, 'New York, 1953', r('New York'), 0, -60), (*SF, 'San Francisco, 1955', r('San Francisco'), 60, -60)], estados=True, titulo=('CIA safehouses', .05)), w),
    ('People were', lambda r: A('s_calcada')),
    ('given drugs', lambda r: A('v_gota', ini=1, vel=.9)),
    ('and watched', lambda r: A('e_escuta', ini=1)),
    ('Sometimes', lambda r: Vd(32), som('impacto_leve'))])
def c11(): return monta(11, [
    (0, lambda r: A('f_golden', vel=.9), w),
    ('had a name', lambda r: textos([('Operation', .05, -90, P), ('Midnight Climax', r('Midnight', -.05), 10, dict(tam=118))], bg=Ab('s_dancing')), som('impacto_leve')),
    ('Sex workers', [lambda r: A('s_dancing'), lambda r: A('s_rua2', ini=1)]),
    ('The men', lambda r: A('v_frasco')),
    ('and agents', lambda r: A('e_gravador2')),
    ('Over time', [lambda r: A('s_china2'), lambda r: A('s_rua')], w),
    ('and beaches', lambda r: A('s_praia', vel=.8)),
    ("We don't know how", lambda r: textos([('How many people?', .05, -190, P), ('Unknown.', r('were dosed', -.1), -100, dict(tam=88)), ('Their names?', r("We don't know their"), 60, P), ('Unknown.', r('names', .1), 150, dict(tam=88))], bg=[Ab('n_central'), Ab('n_rua2')]), w),
    ('Most of them', [lambda r: A('t_hotel', vel=.8), lambda r: A('s_bonde', ini=3.2, vel=.8)], x_)])
def c12(): return monta(12, [
    (0, lambda r: A('v_pelotao', ini=.5), w),
    ('they were often', lambda r: textos([('Volunteers', 0, -70, dict(tam=110)), ('with little power to say no', r('with little'), 60, dict(tam=50, cor=PAPEL))], bg=Fb('atlanta_celas_1910'))),
    ('In one program', lambda r: D('c12_kennedy_heroina_86inst', [(1349,219,1467,251),(162,261,1467,305),(161,306,609,348)], 'Senator Edward Kennedy — '+FONTE_AUD, t_zoom=.5, ocup=.62)),
    ('for taking', lambda r: A('v_prep')),
    ('Federal prisoners', lambda r: F('atlanta_entrada_1910', z0=1.05, z1=1.2, foco=(.5, .5)), x_),
    ('In 1956', lambda r: A('l_escreve')),
    ('to study', lambda r: A('v_lab')),
    ('on inmates', lambda r: mapa([(0, -86, 35, 34), (1.6, -84.4, 33.6, 11)], [(*ATL, 'Federal prison, Atlanta', 1.0, 0, -60)], estados=True, titulo=('1956', .1)), w),
    ('A prison is', lambda r: F('atlanta_celas_1910', z0=1.02, z1=1.2, foco=(.5, .55)), x_),
    ('And in Canada', lambda r: A('m_jardim', vel=.9), x_),
    ('the people on', lambda r: textos([('Heroin addicts', 0, -120, dict(tam=78, cor=PAPEL)), ('Federal prisoners', .4, 0, dict(tam=78, cor=PAPEL)), ('Psychiatric patients', r('psychiatric'), 120, dict(tam=78, cor=AMBAR))], bg=Ab('m_enfermeiras')), x_),
    ('People who', lambda r: A('m_formulario', vel=.9), x_)])
def c13(): return monta(13, [
    (0, lambda r: mapa([(0, -82, 44, 40), (2.2, -73.6, 45.4, 8)], [(*MTL, 'Montreal', .5, 0, -60)], estados=True), x_),
    ('stood the', lambda r: I(13, z0=1.02, z1=1.14), x_),
    ('the psychiatric', lambda r: F('mcgill_1890') if tem('mcgill_1890') else A('m_enfermeiras', ini=1.5, vel=.8), x_),
    ('Its director', lambda r: ficha('Dr. Ewen Cameron', [('ROLE', 'Director, Allan Memorial Institute'), ('YEARS', '1948–1964'), ('MONEY', 'Partly CIA, Subproject 68')], tem('cameron'), (.5, .38, 1.), 0, [.7, 1.4, 2.2], credito='Photo c. 1967 · public domain' if tem('cameron') else None)),
    ('respected psychiatrists', lambda r: A('m_junta3', ini=1, vel=.8)),
    ('Patients came', [lambda r: A('m_estrada', ini=1.4, vel=.8), lambda r: A('m_formulario', ini=.8, vel=.8)], x_),
    ('Some of', lambda r: I(40, z0=1.2, z1=1.4, foco=(.6, .5), escuro=.15), x_),
    ('to remember', lambda r: I(14, z0=1.7, z1=1.5, foco=(.65, .55), escuro=.3), x_)])
def some(r):
    L = [('Their own language.', r('own language'), 1.9), ('Their husbands and wives.', r('Their husbands'), 1.7), ('Their jobs.', r('Their jobs'), 1.5)]
    return textos([(a, b, -120+120*i, dict(tam=76), dict(fim=b+c)) for i, (a, b, c) in enumerate(L)], bg=[Ab('m_livros'), B(40)])
def c14():
    yy = .5; g_ = dict(tam=84)
    return monta(14, [
    (0, lambda r: A('g_relogio', vel=.9), x_),
    ('and rebuild', lambda r: A('v_grafico', vel=.9), x_),
    ('His patients', lambda r: sobre(I(14, z0=1.02, z1=1.14), [('Weeks of induced sleep', r('chemically'), yy, g_)]), x_),
    ('They were given', lambda r: sobre(Vd(36, ini=1.8), [('Electroshock', r('electroshock', -.1), yy, g_)]), x_),
    ('experimental', lambda r: sobre(A('v_frasco2', vel=.9), [('Experimental drugs', .02, yy, g_)]), x_),
    ('Then they', lambda r: sobre(A('e_gravador2', vel=.8), [('Recorded messages, on repeat', r('recorded'), yy, g_)]), {'x': 1, 'som': ['fita']}),
    ('over and over', lambda r: A('l_disco', vel=.9), x_),
    ('for hours', lambda r: A('v_relogio', vel=.9), x_),
    ('According to', lambda r: A('m_estrada', ini=1.5, vel=.7), x_),
    ('some patients', lambda r: some(r), x_),
    ('Julie Tanny', lambda r: textos([('Julie Tanny', .05, -45, dict(tam=96)), ('daughter of a patient · plaintiff', .5, 65, MN)], bg=B(13)), x_),
    ('her father', lambda r: A('m_carro', ini=1, vel=.8), x_),
    ('for facial', lambda r: A('m_jardim', ini=.2, vel=.7), x_),
    ('Most of his', lambda r: I(14, z0=1.4, z1=1.25, foco=(.6, .55), escuro=.1), x_),
    ('Another patient', lambda r: textos([('Velma Orlikow', r('Velma', -.05), -45, dict(tam=96)), ('patient at the Allan Memorial', r('Velma', .4), 65, MN)], bg=B(24)), x_),
    ('was the wife', lambda r: I(24, z0=1.02, z1=1.14), x_),
    ('She went', lambda r: A('m_enfermeiras', ini=.5, vel=.7), x_),
    ('Her granddaughter', lambda r: I(24, z0=1.3, z1=1.18, foco=(.55, .5)), x_),
    ('A woman who', lambda r: A('m_livros', ini=.4, vel=.8), x_),
    ('could no longer', lambda r: A('m_livros', ini=3.2, vel=.6, z0=1.25, z1=1.4, foco=(.45, .5)), x_)])
def c15(): return monta(15, [
    (0, lambda r: A('l_fichas', vel=.9), x_),
    ('through MKUltra', lambda r: fluxo([[('CIA', -1)], [('MKUltra', -.6, 1)], [('Subproject 68', r('Subproject'))], [('Dr. Cameron, Montreal', r('Subproject', .75))]])),
    ('In 1988', lambda r: A('v_predio', ini=.5)),
    ('the CIA paid', lambda r: contador(0, 750000, 'to nine former patients', .1, r('dollars')-.3, pref='$', bg=Ab('o_livro2'))),
    ('It never', lambda r: textos([('No admission of wrongdoing.', .02, 0, dict(tam=84))], bg=Ab('v_governo'))),
    ('In 1992', lambda r: linha_tempo([(1988.6, '1988', 'CIA pays $750,000 to nine former patients', -2, -1), (1992.8, '1992', 'Canada compensates 77 survivors', r('compensated', -.2), 1), (2025.5, '2025', 'Class action authorized in Quebec', r('2025', .4), -1)],
        [(0, 1989.4, 240), (.6, 1992, 240), (r('And in', -.1), 1992.4, 235), (r('2025', .3), 2024.8, 200), (12, 2025.2, 225)]), x_),
    ('a class action', lambda r: I(31, z0=1.5, z1=1.35, foco=(.3, .5)), x_),
    ('and their families', lambda r: A('m_jardim', vel=.8), x_)])
MARC = lambda *t: [(1963.55, '1963', 'Inspector General report', t[0], -1), (1964.5, '1964', 'Program ends', t[1], 1), (1973.08, 'January 1973', 'Files destroyed', t[2], -1)]
def c16(): return monta(16, [
    (0, lambda r: vazamento(linha_tempo(MARC(.8, 99, 99), [(0, 1955, 200), (.8, 1963.2, 260), (6, 1963.6, 320)]), sem=5)),
    ('inspector', lambda r: Ar(5, z0=1.05, z1=1.2)),
    ('report led', [lambda r: A('o_fichario'), lambda r: A('o_executivo', ini=0)]),
    ('The report also', lambda r: icone(A('o_dedo', vel=.75), 'atencao', .3)),
    ("The program's", lambda r: D('c16_present_practice', [(746,258,1451,288),(139,285,942,321)], 'CIA Inspector General, 1963 — quoted in the 1977 Senate hearing', t_zoom=.6, t_luz=r('was to keep'), ocup=.66)),
    ('By 1964', lambda r: A('v_maquina')),
    ('over', lambda r: linha_tempo(MARC(-2, -2, r('1973')), [(0, 1964.4, 290), (r('Then', .1), 1964.6, 290), (r('1973', -.05), 1972.8, 240), (8, 1973, 260)]), w),
    ('as Richard', lambda r: ficha('Richard Helms', [('ROLE', 'Director of the CIA'), ('YEARS', '1966–1973'), ('LAST ACT', 'MKUltra files destroyed')], tem('helms'), (.5, .4, 1.), 0, [.4, .9, 1.6], credito='U.S. government photo · public domain' if tem('helms') else None)),
    ('the remaining', lambda r: glitch(bate_carimbo(datilo([('MKULTRA', -1, -150, dict(tam=96)), ('research files', -1, -55, dict(tam=56, fnt='mono')), (' ', -1, 70, dict(tam=60))], folha=True), 'DESTROYED', r('destroyed', .05), y=.565), r('destroyed', .12)), som('rasgo')),
    ('The chief', lambda r: D('c16_chief_protested', [(445,724,1942,779)], 'CIA internal memo on the destroyed files', t_zoom=.3, ocup=.72)),
    ('Too late', lambda r: I(17, z0=1.4, z1=1.6), som('impacto_leve'))])
def c17(): return monta(17, [
    (0, lambda r: A('l_sala', ini=2), w),
    ('missed', lambda r: A('l_caixas2', vel=.8), som('impacto_leve')),
    ('Payments', lambda r: A('o_livro', ini=.5)),
    ('were kept', lambda r: icone(D('c16_present_practice', [(137,927,1452,957),(134,960,637,989)], FONTE_AUD, t_zoom=.4, ocup=.70), 'aponta_esq', .9, .93, .5, 120)),
    ('No one searched', lambda r: A('l_corredor', ini=4)),
    ('In March', lambda r: textos([('March 1977', .05, 0, dict(tam=128))], bg=Ab('v_capitolio')), w),
    ('responding', lambda r: A('o_datilo', ini=1.2)),
    ('from a researcher', lambda r: nome(A('o_maquina', ini=.3, z0=1.2, z1=1.3), 'John Marks', 'Researcher · Freedom of Information request', r('John'))),
    ('the CIA found', lambda r: Ar(4, vel=.8), w_('impacto')),
    ('of financial', lambda r: icone(D('c17_turner_seven_boxes', [(364,1568,556,1597)], 'CIA Director Stansfield Turner, 1977', t_zoom=.2, dur_zoom=.4, ocup=.26), 'confirmado', .75)),
    ('Thousands', lambda r: A('l_papeis', ini=.3)),
    ('Every invoice', lambda r: mural_caso([(0, 620, 640, 1.25), (r('Who was'), 760, 620, 1.05), (r('And when', .8), 960, 580, .95)], fios=[(0, 1, .1, .5), (1, 4, .6, .5), (0, 2, 1.3, .5), (2, 5, 1.9, .5), (0, 3, 2.5, .5), (3, 5, 3.2, .5)]))])
def c18(): return monta(18, [
    (0, lambda r: D('c02_c18_capa_audiencia', [(623,1663,905,1692)], None, t_zoom=.3, ocup=.34), w),
    ('the CIA director', lambda r: nome(F('turner_1977', z0=1.05, z1=1.2, foco=(.5, .4)), 'Stansfield Turner', 'CIA Director, 1977', .1) if tem('turner_1977') else A('p_plateia')),
    ('Before', lambda r: A('l_leitura', ini=2)),
    ('around thirty', lambda r: contador(30, 86, 'universities and institutions', r('eighty-six', -1.0), 1.0, ap=.05, bg=Ab('m_enfermeiras')), w),
    ('The Justice', lambda r: A('v_governo'), w),
    ('whether anyone', lambda r: A('v_predio', ini=2)),
    ('Its conclusion', lambda r: A('p_reporter', ini=.5)),
    ('Too much', lambda r: icone(A('g_relogio'), 'tempo', .3)),
    ('The only', lambda r: D('c18_doj_destruction_of_records', [(1808,2075,2048,2120),(363,2133,2065,2195)], 'U.S. Department of Justice memo, 1977', t_zoom=.5, t_luz=r('was the destruction', -.2), ocup=.62)),
    ('No one was', lambda r: textos([('No one was ever charged.', 0, 0, dict(tam=100))], zoom=.08, som=None, bg=Ab('v_capitolio')), som('impacto'))])
def c19(): return monta(19, [
    (0, lambda r: vazamento(Ar(3, foto=1, z0=1.05, z1=1.2), sem=9)),
    ('the question', lambda r: A('l_leitura', ini=1)),
    ('In May', lambda r: textos([('May 2026', .05, 0, dict(tam=128))], bg=Ab('l_capitolio')), w),
    ('told the', lambda r: A('v_capitolio', ini=1)),
    ('that the CIA', lambda r: textos([('A whistleblower’s claim:', .05, -120, dict(tam=52)), ('“40 boxes”', r('forty'), 10, dict(tam=130, cor=AMBAR))], bg=Ab('l_caixas'))),
    ('that were being', lambda r: A('o_gavetas', ini=2.5)),
    ('The CIA denies', lambda r: tres_cartoes(['People drugged without consent', 'Files destroyed, January 1973', '149 subprojects'], ['“40 boxes” taken back in 2026 (denied by the CIA)'], ['How many people were drugged', 'What the destroyed files said'], (.05, r('The CIA denies', .75), r('But it')))),
    ('We know MKUltra', lambda r: A('v_pipeta', ini=2, vel=.9), x_),
    ('We know at', lambda r: F('ny_empire_1953', z0=1.05, z1=1.2, foco=(.5, .5)), x_),
    ('We know patients', lambda r: A('m_enfermeiras', ini=2.4, vel=.8), x_),
    ("What we don't", lambda r: A('l_fichario', ini=3.8)),
    ('in the files', lambda r: A('l_fichas', ini=2)),
    ('And maybe', lambda r: Ar(6, vel=.9), x_),
    (anc(19, 'point', True)+.12, lambda r: preto)])
FRASES = ["Sidney Gottlieb died in 1999. He was never charged with a crime.",
    "Richard Helms was convicted of misleading Congress in 1977, over Chile, not MKUltra. He died in 2002.",
    "Frank Olson’s family received an apology from the President in 1975. In 2013, a court dismissed their last lawsuit. They still say they don’t know the whole truth.",
    "No one knows how many people were drugged without their knowledge.",
    "In Montreal, families of Dr. Cameron’s patients are still fighting in court, more than 60 years later.",
    "The research files destroyed in 1973 have never been recovered."]
def frase(tx):
    x = Texto(tx, 56, larg=.70, esp=1.6)
    def p(t, d):
        q = preto(t, d); return x.por(q, m.W/2, m.H/2, lin(t/.5)*(1-lin((t-5.5)/.5)), 1+.012*t/6)
    return p
def c20(): return [(6.2*i, frase(f), {'corte': True}) for i, f in enumerate(FRASES)]
def c21():
    NM = CHANNEL_NAME.upper(); a = Texto(NM[:-1], 78, larg=.95); tot = Texto(NM, 78, larg=.95); q_ = Texto('?', 78, AMBAR); h = Texto(HANDLE, 34, PAPEL, 'mono'); s = Texto('Sources in the description', 30, PAPEL, 'mono')
    def p(t, d):
        q = fundo(t); o = fade(t, .3, .8, 14.3, .7); W = m.W; y = 190
        x0 = W/2-(tot.f.getlength(NM))/2; la = a.f.getlength(NM[:-1])
        a.por(q, x0+la/2, y, o); q_.por(q, x0+la+q_.f.getlength('?')/2, y, o)
        l = 300*ease((t-.8)/1.2); ret(q, W/2-l, y+78, W/2+l, y+81, AMBAR, o)
        h.por(q, W/2, y+130, fade(t, 1.2, .6, 14.3, .7)); s.por(q, W/2, m.H-90, fade(t, 1.6, .6, 14.3, .7))
        return q
    return [(0, p)]


FRIO = {1, 2, 4, 5, 10, 11, 12, 16, 17, 18, 19}      # verde-azulado nos trechos de suspense; vítimas ficam neutras
ORDEM = [1, 3, 2]+list(range(4, 22))                  # vinheta logo depois do gancho
ATO = {n: a for a, L in {0: (1, 2, 3, 4, 5), 1: (6, 7, 8, 9), 2: (10, 11, 12), 3: (13, 14, 15), 4: (16, 17, 18), 5: (19,), 6: (20, 21)}.items() for n in L}
DUR = {n: dur(n) for n in range(1, 20) if n != 3}; DUR[19] = anc(19, 'point', True)+1.5; DUR[20] = 6.2*6; DUR[21] = 15.; DUR[3] = 5.
def cena(n):
    m.tom('frio' if n in FRIO else None)
    if n == 3: import vinheta; return Cena([(0, vinheta.plano())], vinheta.DUR)
    return Cena(globals()[f'c{n:02d}'](), DUR[n], palavras(n))

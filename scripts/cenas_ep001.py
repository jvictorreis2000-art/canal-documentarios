"""EP001 — o que aparece na tela em cada cena.
Cada plano é (âncora, função, opções): a âncora é uma frase da narração, então os cortes seguem a fala mesmo se ela for regravada."""
import json, os
import motor as m
from motor import *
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
    o = []
    for x in planos:
        t0 = anc(n, x[0]); r = lambda f, d=0., t0=t0: anc(n, f)-t0+d
        o.append((t0, x[1](r) if callable(x[1]) and getattr(x[1], '__name__', '') == '<lambda>' else x[1], x[2] if len(x) > 2 else {}))
    return o
w = {'w': 1}; w_ = lambda *s: {'w': 1, 'som': list(s)}; som = lambda *s: {'som': list(s)}
B = lambda n, **k: I(n, fundo_de=True, **k)   # imagem para fundo escurecido de cartela

def c01(): return monta(1, [
    (0, lambda r: textos([('January 1973', .12, 0, dict(tam=120))], bg=B(1), som=None), som('impacto')),
    ('inside', lambda r: Vd(1)),
    ('boxes', lambda r: Vd(2)),
    ('They were not moved', lambda r: I(2, z0=1.15, z1=1.3, foco=(.45, .4))),
    ('They were not copied', lambda r: I(38, z0=1.2, z1=1.08, foco=(.35, .6))),
    ('They were destroyed', lambda r: D('c01_c16_destruicao_jan1973', [(173,2072,1456,2116),(133,2116,1460,2160),(133,2158,600,2200)], 'U.S. Senate report, reprinted in the 1977 hearing', t_zoom=.25, dur_zoom=.4), som('impacto', 'rasgo')),
    ('The order', lambda r: I(41)),
    ('himself', lambda r: I(41, z0=1.5, z1=1.65, foco=(.6, .6))),
    ('And the man', lambda r: D('c01_c16_cia_30jan1973', [(713,1031,1302,1075)], 'CIA internal memo on the destroyed files', t_zoom=.8, t_luz=r('let this', -.1), ocup=.5))])
def c02(): return monta(2, [
    (0, lambda r: I(3, z0=1.02, z1=1.16)),
    ('Four years', lambda r: Vd(38)),
    ('boxes that', lambda r: I(16, z0=1.05, z1=1.2)),
    ('Not research', lambda r: textos([('Not research files.', .02, -190, dict(tam=52, cor=PAPEL)), ('Receipts.', r('Receipts'), -70, G), ('Invoices.', r('Invoices'), 45, G), ('Payment records.', r('Payment'), 160, dict(tam=84, cor=AMBAR))], bg=[B(17), B(25), B(16)])),
    ('stored in', lambda r: I(3, z0=1.35, z1=1.5, foco=(.4, .55))),
    ('And those boxes', lambda r: D('c02_c18_capa_audiencia', [(223,232,1310,302),(261,332,1277,395)], None, t_zoom=.5, ocup=.6), w),
    ('spent twenty', lambda r: I(41, z0=1.2, z1=1.35, foco=(.75, .35))),
    ('A story about', lambda r: Vd(5)),
    ('people who', lambda r: Vd(33)),
    ('About a scientist', lambda r: Vd(6), w),
    ('About patients', lambda r: Vd(35), w),
    ('and came out', lambda r: I(14, z0=1.12, z1=1.28)),
    ('This is the story', lambda r: textos([('Project MKULTRA', .1, 0, dict(tam=120), dict(letra=1.0))], bg=B(1), som='maquina'), som('impacto')),
    ('And of the', lambda r: I(25, z0=1.05, z1=1.2))])
CHN = {'CHN'}
def c04(): return monta(4, [
    (0, lambda r: I(41, z0=1.02, z1=1.14), w),
    ('In the early', lambda r: mapa([(0, 20, 38, 330), (r('the Soviets'), 25, 42, 290), (r('found ways'), 45, 48, 220)], titulo=('The Cold War, early 1950s', .15),
        acende=[({'USA'}, r('American'), 'United States', -99, 39.5), (URSS, r('Soviets'), 'Soviet Union', 95, 62), (CHN, r('Chinese'), 'China', 103, 35)]), w),
    ('found ways', lambda r: I(10, z0=1.05, z1=1.2)),
    ('Drugs.', lambda r: textos([('Drugs.', 0, -120, G), ('Hypnosis.', r('Hypnosis'), 0, G), ('Something new.', r('Something'), 120, dict(tam=84, cor=AMBAR))], bg=[B(27), B(37)])),
    ('If the enemy', lambda r: mapa([(0, 40, 48, 190), (1.9, -92, 40, 75)], acende=[({'USA'}, 0, 'United States', -99, 39.5), (URSS, 0, None, 0, 0)]), w),
    ('wanted to do', lambda r: I(32, z0=1.05, z1=1.18)),
    ('Before MKUltra', lambda r: textos([('Before MKUltra', .05, -190, MN), ('BLUEBIRD', r('Bluebird'), -40, dict(tam=96, fnt='monob')), ('ARTICHOKE', r('Artichoke'), 90, dict(tam=96, fnt='monob'))], bg=[B(28), B(38)]), w),
    ('testing', lambda r: I(10, z0=1.4, z1=1.55, foco=(.6, .65))),
    ('drugs and', lambda r: Vd(27)),
    ('Then, on', lambda r: linha_tempo([(1953.28, 'April 13, 1953', 'MKUltra approved', r('thirteenth'), -1)], [(0, 1957, 200), (.7, 1953.4, 330), (4, 1953.3, 380)]), w),
    ('CIA director', lambda r: nome(I(41, z0=1.35, z1=1.2, foco=(.4, .7)), 'Allen Dulles', 'CIA Director', r('Allen')))])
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
    (0, lambda r: nome(Vd(27), 'Sidney Gottlieb', 'CIA chemist', r('Sidney')), w),
    ('MKUltra was not', lambda r: rede(), w),
    ('without the', lambda r: I(25, z0=1.1, z1=1.25)),
    ('Under it', lambda r: contador(0, 149, 'subprojects', .3, r('subprojects', -.35)-.3+.3), w),
    ('Universities', lambda r: sobre(I(28), [('Universities', 0, .5, dict(tam=110))])),
    ('Hospitals', lambda r: sobre(I(35), [('Hospitals', 0, .5, dict(tam=110))])),
    ('Prisons', lambda r: sobre(I(22), [('Prisons', 0, .5, dict(tam=110))])),
    ('Many of', lambda r: D('c16_present_practice', [(242,1900,1452,1930)], FONTE_AUD, t_zoom=.5, ocup=.72)),
    ('One of the', lambda r: textos([('June 9, 1953', .1, -120, dict(tam=48, cor=AMBAR, fnt='monob')), ('Subproject 8 approved:\nLSD research', .7, 50, dict(tam=66))], bg=B(27)), w),
    ('little-understood', lambda r: I(27, z0=1.5, z1=1.75, foco=(.5, .5))),
    ('LSD.', lambda r: textos([('LSD', -1, 0, dict(tam=280))], zoom=.10, som=None), som('impacto'))])
def c06(): return monta(6, [
    (0, lambda r: mapa([(0, -84, 39, 40), (2.6, -79.0, 39.45, 8)], [(*DEEP, 'Deep Creek Lake, Maryland', 2.2, 0, -62)], estados=True, titulo=('November 1953', .2)), w),
    ('met at a', lambda r: I(4, z0=1.02, z1=1.14)),
    ('Among them', lambda r: nome(I(29, z0=1.02, z1=1.14, foco=(.4, .4)), 'Frank Olson', 'Army scientist, Fort Detrick', r('Frank'))),
    ('who worked', lambda r: I(27, z0=1.25, z1=1.1, foco=(.3, .4))),
    ('A husband', lambda r: I(40, z0=1.1, z1=1.22, foco=(.6, .5))),
    ('A father', lambda r: I(29, z0=1.9, z1=2.1, foco=(.32, .88))),
    ('On the evening', lambda r: I(4, z0=1.3, z1=1.45, foco=(.55, .5)), w),
    ('the men had', lambda r: Vd(5)),
    ("What Olson didn't", lambda r: I(12, z0=1.05, z1=1.18)),
    ('Gottlieb and', lambda r: nome(I(19, z0=1.05, z1=1.18), 'Robert Lashbrook', 'Gottlieb’s deputy', r('Robert'))),
    ('had put', lambda r: I(12, z0=1.45, z1=1.8, foco=(.55, .6)), som('impacto_leve')),
    ('He had not', lambda r: textos([('He had not agreed to it.', 0, -55, dict(tam=78)), ('None of them had.', r('None'), 65, dict(tam=78))], bg=B(5)))])
def c07(): return monta(7, [
    (0, lambda r: I(20, z0=1.02, z1=1.14), w),
    ('At dinner', lambda r: I(18, z0=1.04, z1=1.18)),
    ('He told', lambda r: textos([('“I’ve made a terrible mistake.”', r("I've", -.05), 0, dict(tam=84))], bg=B(40))),
    ('A few days', lambda r: I(19, z0=1.02, z1=1.14), w),
    ('or whether', lambda r: I(19, z0=1.5, z1=1.35, foco=(.75, .6))),
    ('Then he came', lambda r: I(20, z0=1.45, z1=1.3, foco=(.62, .6))),
    ('They said', lambda r: I(29, z0=1.15, z1=1.05, foco=(.6, .4))),
    ('he might', lambda r: I(18, z0=1.5, z1=1.65, foco=(.5, .55))),
    ("The CIA's solution", lambda r: mapa([(0, -77.8, 39.6, 9), (1.2, -77.2, 39.8, 8), (4.2, -75.0, 40.4, 6.0)], [(*DETR, 'Frederick, Maryland', .2, 0, 58), (*NY, 'New York', r('New York'), 40, -58)], rota=(DETR, NY, .6, 1.6), estados=True), w),
    ('Lashbrook went', lambda r: Vd(6, vel=.8)),
    ('They shared', lambda r: I(7, z0=1.02, z1=1.14)),
    ('At around', lambda r: textos([('November 28, 1953', r('November', -.1), 0, dict(tam=100)), ('around 2 a.m.', .15, 115, MN)], bg=B(6))),
    ('Frank Olson went', lambda r: Vd(7, vel=.7)),
    ('He died', lambda r: I(6, z0=1.35, z1=1.5, foco=(.5, .85), escuro=.4)),
    ('According to', lambda r: I(21, z0=1.02, z1=1.14)),
    ('minutes later', lambda r: I(7, z0=1.5, z1=1.35, foco=(.75, .6))),
    ('placed a call', lambda r: I(21, z0=1.7, z1=1.9, foco=(.7, .8)), som('telefone')),
    ('The words', lambda r: I(21, z0=1.4, z1=1.55, foco=(.35, .5))),
    ("Well, he's", lambda r: textos([('“Well, he’s gone.”', 0, 0, dict(tam=100))], bg=B(21), som=None))])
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
    (0, lambda r: textos([('Official cause:', .1, -110, P), ('suicide', r('he had jumped'), 20, dict(tam=130))], bg=B(7)), w),
    ('No one mentioned LSD', lambda r: I(27, z0=1.4, z1=1.55, foco=(.5, .5))),
    ('No one mentioned the', lambda r: I(41, z0=1.3, z1=1.15, foco=(.6, .5))),
    ('His widow', lambda r: I(40, z0=1.02, z1=1.12)),
    ('The real', lambda r: carta_carimbo([('The real circumstances', .1, -80, dict(tam=70))], 'CLASSIFIED', r('classified'), bg=B(38))),
    ('For twenty-two', lambda r: linha_tempo([(1953.9, 'November 1953', 'Frank Olson dies', .1, 1), (1975.45, 'June 1975', 'Presidential commission report on the CIA', r('June'), -1)], [(0, 1954, 260), (.4, 1954.2, 240), (r('June', -.1), 1975.2, 210), (10, 1975.5, 230)]), w),
    ('investigating', lambda r: Vd(30)),
    ('One short', lambda r: textos([('an unnamed Army scientist', r('an unnamed'), -120, dict(tam=62)), ('given LSD without his knowledge', r('given LSD'), -25, dict(tam=62)), ('died days later, in a fall', r('died days'), 70, dict(tam=62)), ('from a New York hotel', r('New York'), 165, dict(tam=62))], bg=[B(30), B(27), B(6)])),
    ('The family realized', lambda r: tarja(.35, max(.4, r('Frank', -.4))), som(('impacto', .9))),
    ('In July', lambda r: textos([('July 1975', .1, -50, dict(tam=110)), ('The White House', r('White House'), 80, dict(tam=52, cor=PAPEL))], bg=[B(30), B(40)]), w),
    ('and apologized', lambda r: D('c08_ford_apology', [(892,1375,1830,1420),(355,1494,668,1526)], 'Draft statement for President Ford, 1975 — Gerald R. Ford Library', pagina=(250,280,2150,1700), t_zoom=.4, ocup=.7)),
    ('Congress later', lambda r: D('c08_lei_187500', [(893,1257,2083,1299),(353,1306,1993,1350)], '$187,500 to each of four family members = $750,000', pagina=(60,60,2330,2000), t_zoom=.5, ocup=.72)),
    ('But the Olsons', lambda r: I(29, z0=1.25, z1=1.1, foco=(.5, .4))),
    ('They had a', lambda r: I(7, z0=1.3, z1=1.45, foco=(.4, .4)))])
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
    ('for a new', lambda r: I(8, z0=1.5, z1=1.35, foco=(.3, .6), foco2=(.45, .6))),
    ('The family', lambda r: I(20, z0=1.25, z1=1.1, foco=(.45, .5))),
    ("Frank Olson didn't", lambda r: I(7, z0=1.15, z1=1.3, foco=(.4, .4))),
    ('They believe', lambda r: I(6, z0=1.45, z1=1.75, foco=(.55, .3)), som('impacto_leve')),
    ('Prosecutors', lambda r: causa(.1, r('from suicide', .2), r('unknown', -.05)), w),
    ('In 2012', lambda r: textos([('2012', .05, -80, dict(tam=48, cor=AMBAR, fnt='monob')), ('his sons sue the government', r('sued', -.2), 30, dict(tam=66))], bg=B(31)), w),
    ('A federal', lambda r: textos([('2013', .3, -85, dict(tam=48, cor=AMBAR, fnt='monob')), ('lawsuit dismissed', r('dismissed'), 40, dict(tam=84))], bg=B(31, z0=1.5, z1=1.6, foco=(.65, .7)))),
    ('in part', lambda r: I(31, z0=1.02, z1=1.14)),
    ('the family had', lambda r: I(40, z0=1.4, z1=1.25, foco=(.4, .5))),
    ('What happened', lambda r: Vd(7, vel=.7)),
    ('has never', lambda r: I(7, z0=1.6, z1=1.45, foco=(.75, .75)))])
def c10(): return monta(10, [
    (0, lambda r: I(19, z0=1.2, z1=1.05)),
    ('But many', lambda r: Vd(11), w),
    ('To run', lambda r: I(9, z0=1.3, z1=1.18, foco=(.7, .5))),
    ('the agency turned', lambda r: nome(Vd(33), 'George Hunter White', 'Federal Bureau of Narcotics', r('George'))),
    ('Starting in', lambda r: mapa([(0, -98, 39.5, 62), (r('First in', -.4), -92, 39.5, 50), (r('New York', .3), -76, 40.3, 26), (r('Then,', .1), -76, 40.3, 25), (r('San Francisco', .1), -119, 38, 26)], [(*NY, 'New York, 1953', r('New York'), 0, -60), (*SF, 'San Francisco, 1955', r('San Francisco'), 60, -60)], estados=True, titulo=('CIA safehouses', r('called'))), w),
    ('People were', lambda r: I(9, z0=1.02, z1=1.14)),
    ('given drugs', lambda r: I(12, z0=1.2, z1=1.35)),
    ('and watched', lambda r: I(10, z0=1.05, z1=1.2)),
    ('Sometimes', lambda r: Vd(32), som('impacto_leve'))])
def c11(): return monta(11, [
    (0, lambda r: textos([('Operation', .1, -90, P), ('Midnight Climax', r('Midnight', -.05), 10, dict(tam=118))], bg=B(11)), w),
    ('Sex workers', lambda r: Vd(11, ini=.8)),
    ('brought men', lambda r: I(9, z0=1.35, z1=1.5, foco=(.35, .55))),
    ('The men', lambda r: I(12, z0=1.04, z1=1.2)),
    ('and agents', lambda r: Vd(32, ini=1.5)),
    ('Over time', lambda r: Vd(33), w),
    ('and beaches', lambda r: I(34, z0=1.05, z1=1.18, foco=(.4, .55))),
    ("We don't know how", lambda r: textos([('How many people?', .05, -190, P), ('Unknown.', r('were dosed', -.1), -100, dict(tam=88)), ('Their names?', r("We don't know their"), 60, P), ('Unknown.', r('names', .1), 150, dict(tam=88))], bg=[B(33), B(11)]), w),
    ('Most of them', lambda r: I(34, z0=1.6, z1=1.8, foco=(.37, .5)))])
def c12(): return monta(12, [
    (0, lambda r: textos([('Volunteers', r('volunteers'), -70, dict(tam=110)), ('with little power to say no', r('with little'), 60, dict(tam=50, cor=PAPEL))], bg=[B(28), B(22)]), w),
    ('In one program', lambda r: D('c12_kennedy_heroina_86inst', [(1349,219,1467,251),(162,261,1467,305),(161,306,609,348)], 'Senator Edward Kennedy — '+FONTE_AUD, t_zoom=.5, ocup=.62)),
    ('for taking', lambda r: I(27, z0=1.1, z1=1.25, foco=(.6, .55))),
    ('Federal prisoners', lambda r: I(22, z0=1.02, z1=1.14), w),
    ('In 1956', lambda r: I(19, z0=1.25, z1=1.4, foco=(.45, .45))),
    ('to study', lambda r: Vd(27, ini=1)),
    ('on inmates', lambda r: mapa([(0, -86, 35, 34), (1.6, -84.4, 33.6, 11)], [(*ATL, 'Federal prison, Atlanta', 1.2, 0, -60)], estados=True, titulo=('1956', .1)), w),
    ('A prison is', lambda r: I(22, z0=1.4, z1=1.6, foco=(.45, .5))),
    ('And in Canada', lambda r: textos([('Heroin addicts', 0, -120, dict(tam=78, cor=PAPEL)), ('Federal prisoners', .5, 0, dict(tam=78, cor=PAPEL)), ('Psychiatric patients', r('psychiatric'), 120, dict(tam=78, cor=AMBAR))], bg=[B(28), B(14)]), w),
    ('People who', lambda r: Vd(35))])
def c13(): return monta(13, [
    (0, lambda r: mapa([(0, -82, 44, 40), (2.2, -73.6, 45.4, 8)], [(*MTL, 'Montreal', .5, 0, -60)], estados=True), w),
    ('stood the', lambda r: I(13, z0=1.02, z1=1.14)),
    ('the psychiatric', lambda r: I(35, z0=1.02, z1=1.15)),
    ('Its director', lambda r: nome(I(36, z0=1.05, z1=1.2, foco=(.4, .5)), 'Dr. Ewen Cameron', 'Director, 1948–1964', r('Ewen', -.1))),
    ('one of the', lambda r: I(28, z0=1.05, z1=1.18)),
    ('Patients came', lambda r: Vd(35, ini=1.2)),
    ('anxiety', lambda r: I(14, z0=1.12, z1=1.25, foco=(.4, .5))),
    ('Some of', lambda r: I(40, z0=1.2, z1=1.4, foco=(.6, .5), escuro=.15)),
    ('to remember', lambda r: I(14, z0=1.7, z1=1.5, foco=(.65, .55), escuro=.3))])
def some(r):
    L = [('Their own language.', r('own language'), 1.9), ('Their husbands and wives.', r('Their husbands'), 1.7), ('Their jobs.', r('Their jobs'), 1.5)]
    return textos([(a, b, -120+120*i, dict(tam=76), dict(fim=b+c)) for i, (a, b, c) in enumerate(L)], bg=[B(24), B(40), B(14)])
def c14(): 
    yy = .5; g = dict(tam=84)
    return monta(14, [
    (0, lambda r: Vd(36), w),
    ('and rebuild', lambda r: I(36, z0=1.6, z1=1.75, foco=(.35, .45))),
    ('His patients', lambda r: sobre(I(14, z0=1.02, z1=1.14), [('Weeks of induced sleep', r('chemically'), yy, g)])),
    ('They were given', lambda r: sobre(Vd(36, ini=1.8), [('Electroshock', r('electroshock', -.1), yy, g)])),
    ('experimental', lambda r: sobre(I(27, z0=1.2, z1=1.35), [('Experimental drugs', .02, yy, g)])),
    ('Then they', lambda r: sobre(Vd(15, vel=.9), [('Recorded messages, on repeat', r('recorded'), yy, g)]), som('fita')),
    ('over and over', lambda r: I(37, z0=1.05, z1=1.2)),
    ('for hours', lambda r: I(15, z0=1.5, z1=1.35, foco=(.5, .35))),
    ('According to', lambda r: I(13, z0=1.2, z1=1.35, foco=(.5, .45)), w),
    ('some patients', lambda r: some(r)),
    ('Julie Tanny', lambda r: nome(I(13, z0=1.15, z1=1.28, foco=(.6, .5)), 'Julie Tanny', 'Daughter of a patient · plaintiff', .05), w),
    ('her father', lambda r: I(35, z0=1.1, z1=1.25)),
    ('Most of his', lambda r: I(14, z0=1.4, z1=1.25, foco=(.6, .55), escuro=.1)),
    ('simply vanished', lambda r: I(14, z0=1.8, z1=1.65, foco=(.62, .5), escuro=.45)),
    ('Another patient', lambda r: nome(I(24, z0=1.02, z1=1.14), 'Velma Orlikow', 'Patient at the Allan Memorial', r('Velma', -.05)), w),
    ('was the wife', lambda r: I(28, z0=1.1, z1=1.2)),
    ('She went', lambda r: I(13, z0=1.02, z1=1.14)),
    ('for postpartum', lambda r: I(35, z0=1.35, z1=1.5, foco=(.5, .45))),
    ('Her granddaughter', lambda r: I(24, z0=1.3, z1=1.18, foco=(.55, .5))),
    ('A woman who', lambda r: I(24, z0=1.9, z1=2.1, foco=(.84, .55))),
    ('could no longer', lambda r: I(40, z0=1.5, z1=1.7, foco=(.62, .45)))])
def c15(): return monta(15, [
    (0, lambda r: I(13, z0=1.3, z1=1.18, foco=(.4, .5), escuro=.2), w),
    ('was funded', lambda r: textos([('funded by the CIA', .1, -120, MN), ('Subproject 68', r('Subproject'), 0, dict(tam=120))], bg=[B(25), B(38)])),
    ('In 1988', lambda r: I(31, z0=1.02, z1=1.14), w),
    ('the CIA paid', lambda r: contador(0, 750000, 'to nine former patients', .1, r('dollars')-.3, pref='$', bg=B(31))),
    ('It never', lambda r: textos([('No admission of wrongdoing.', .02, 0, dict(tam=84))], bg=B(41))),
    ('In 1992', lambda r: linha_tempo([(1988.6, '1988', 'CIA pays $750,000 to nine former patients', -2, -1), (1992.8, '1992', 'Canada compensates 77 survivors', r('compensated', -.2), 1), (2025.5, '2025', 'Class action authorized in Quebec', r('2025', .4), -1)],
        [(0, 1989.4, 240), (.6, 1992, 240), (r('And in', -.1), 1992.4, 235), (r('2025', .3), 2024.8, 200), (12, 2025.2, 225)]), w),
    ('a class action', lambda r: I(31, z0=1.5, z1=1.35, foco=(.3, .5))),
    ('and their families', lambda r: I(40, z0=1.05, z1=1.18))])
MARC = lambda *t: [(1963.55, '1963', 'Inspector General report', t[0], -1), (1964.5, '1964', 'Program ends', t[1], 1), (1973.08, 'January 1973', 'Files destroyed', t[2], -1)]
def c16(): return monta(16, [
    (0, lambda r: linha_tempo(MARC(.8, 99, 99), [(0, 1955, 200), (.8, 1963.2, 260), (6, 1963.6, 320)]), w),
    ('reviewed', lambda r: Vd(30)),
    ('the end of', lambda r: I(9, z0=1.2, z1=1.05)),
    ('The report also', lambda r: I(25, z0=1.05, z1=1.2)),
    ("The program's", lambda r: D('c16_present_practice', [(746,258,1451,288),(139,285,942,321)], 'CIA Inspector General, 1963 — quoted in the 1977 Senate hearing', t_zoom=.6, t_luz=r('was to keep'), ocup=.66)),
    ('By 1964', lambda r: linha_tempo(MARC(-2, .3, r('1973')), [(0, 1963.6, 300), (.6, 1964.2, 300), (r('Then', -.1), 1964.4, 290), (r('1973', -.05), 1972.8, 240), (8, 1973, 260)]), w),
    ('as Richard', lambda r: nome(I(19, z0=1.3, z1=1.15, foco=(.4, .55)), 'Richard Helms', 'CIA Director', r('Richard'))),
    ('the remaining', lambda r: Vd(2, ini=.5)),
    ('were destroyed', lambda r: I(17, z0=1.02, z1=1.14), som('impacto', 'rasgo')),
    ('The chief', lambda r: D('c16_chief_protested', [(445,724,1942,779)], 'CIA internal memo on the destroyed files', t_zoom=.3, ocup=.72)),
    ('Too late', lambda r: I(17, z0=1.4, z1=1.6), som('impacto_leve'))])
def c17(): return monta(17, [
    (0, lambda r: I(17, z0=1.3, z1=1.15), w),
    ('missed', lambda r: I(3, z0=1.02, z1=1.2), som('impacto_leve')),
    ('Payments', lambda r: I(25, z0=1.35, z1=1.2, foco=(.45, .45))),
    ('were kept', lambda r: D('c16_present_practice', [(137,927,1452,957),(134,960,637,989)], FONTE_AUD, t_zoom=.4, ocup=.70)),
    ('No one searched', lambda r: Vd(38)),
    ('In March', lambda r: textos([('March 1977', .05, 0, dict(tam=128))], bg=B(38)), w),
    ('responding', lambda r: I(30, z0=1.05, z1=1.2)),
    ('from a researcher', lambda r: nome(I(25, z0=1.05, z1=1.18), 'John Marks', 'Researcher · Freedom of Information request', r('John'))),
    ('the CIA found', lambda r: textos([('Seven boxes', r('seven'), 0, dict(tam=140, cor=AMBAR))], bg=B(3)), w_('impacto')),
    ('of financial', lambda r: D('c17_turner_seven_boxes', [(364,1568,556,1597)], 'CIA Director Stansfield Turner, 1977', t_zoom=.2, dur_zoom=.4, ocup=.26)),
    ('Thousands', lambda r: I(16, z0=1.02, z1=1.2)),
    ('Every invoice', lambda r: I(25, z0=1.6, z1=1.8, foco=(.5, .42))),
    ('Who was', lambda r: textos([('Who was paid.', 0, -120, G), ('For what.', r('For what'), 0, G), ('And when.', r('And when'), 120, dict(tam=84, cor=AMBAR))], bg=[B(16), B(25)]))])
def c18(): return monta(18, [
    (0, lambda r: D('c02_c18_capa_audiencia', [(623,1663,905,1692)], None, t_zoom=.3, ocup=.34), w),
    ('the CIA director', lambda r: I(23, z0=1.02, z1=1.16)),
    ('Before', lambda r: contador(30, 86, 'universities and institutions', r('eighty-six', -1.0), 1.0, ap=.6, bg=[B(28), B(35), B(22)]), w),
    ('The Justice', lambda r: sobre(I(31, z0=1.02, z1=1.14), [('Department of Justice, 1977', .2, .5, dict(tam=76))]), w),
    ('Its conclusion', lambda r: I(31, z0=1.6, z1=1.8, foco=(.65, .7))),
    ('Too much', lambda r: I(23, z0=1.4, z1=1.25, foco=(.6, .6))),
    ('The only', lambda r: D('c18_doj_destruction_of_records', [(1808,2075,2048,2120),(363,2133,2065,2195)], 'U.S. Department of Justice memo, 1977', t_zoom=.5, t_luz=r('was the destruction', -.2), ocup=.62)),
    ('No one was', lambda r: textos([('No one was ever charged.', 0, 0, dict(tam=100))], zoom=.08, som=None), som('impacto'))])
def c19(): return monta(19, [
    (0, lambda r: Vd(17, vel=.95), w),
    ('the question', lambda r: I(1, z0=1.2, z1=1.35)),
    ('In May', lambda r: textos([('May 2026', .05, 0, dict(tam=128))], bg=B(23)), w),
    ('told the', lambda r: textos([('A whistleblower’s claim:', .05, -170, dict(tam=52)), ('“40 boxes”', r('forty'), -50, dict(tam=130, cor=AMBAR)), ('claim denied by the CIA', r('denies', -.1), 95, dict(tam=56))], bg=[B(23), B(39), B(38)])),
    ('It has not', lambda r: textos([('It has not been proven.', 0, 0, dict(tam=88))], bg=B(17))),
    ('But it shows', lambda r: I(3, z0=1.2, z1=1.4)),
    ('We know MKUltra', lambda r: I(12, z0=1.1, z1=1.25), w),
    ('We know at', lambda r: I(6, z0=1.1, z1=1.3, foco=(.5, .35))),
    ('We know patients', lambda r: I(14, z0=1.12, z1=1.28)),
    ("What we don't", lambda r: Vd(17, ini=1., vel=.8)),
    ('in the files', lambda r: I(39, z0=1.3, z1=1.15, foco=(.38, .5))),
    ('And maybe', lambda r: I(17, z0=1.05, z1=1.3)),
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

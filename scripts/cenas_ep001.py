"""EP001 — o que aparece na tela em cada cena. Tempos em segundos da narração da própria cena."""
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

def c01(): return [
    (0, textos([('January 1973', .35, 0, dict(tam=96))])),
    (2.45, Vd(1)), (7.25, Vd(2)),
    (11.75, D('c01_c16_destruicao_jan1973', [(173,2072,1456,2116),(133,2116,1460,2160),(133,2158,600,2200)], 'U.S. Senate report, reprinted in the 1977 hearing', t_zoom=.7, dur_zoom=1.4)),
    (16.6, D('c01_c16_cia_30jan1973', [(713,1031,1302,1075)], 'CIA internal memo on the destroyed files', t_zoom=.5, dur_zoom=1.4, ocup=.5))]
def c02(): return [
    (0, I(3, z0=1.02, z1=1.12)),
    (5.95, I(16, z0=1.05, z1=1.14)),
    (12.1, D('c02_c18_capa_audiencia', [(223,232,1310,302),(261,332,1277,395)], None, t_zoom=1.0, ocup=.6)),
    (16.95, Vd(5)), (20.75, Vd(6)), (23.35, I(14, z0=1.12, z1=1.03)),
    (28.45, textos([('Project MKULTRA', .15, 0, dict(tam=104), dict(letra=1.5))]))]
CHN = ({'CHN','TWN'}-{'TWN'})
def c04(): return [
    (0, mapa([(0, 20, 38, 330), (6.4, 20, 40, 300), (12.6, 40, 48, 235)], titulo=('The Cold War, early 1950s', .8),
        acende=[({'USA'}, 6.5, 'United States', -99, 39.5), (URSS, 8.2, 'Soviet Union', 95, 62), (CHN, 9.2, 'China', 103, 35)])),
    (12.75, textos([('Drugs.', .1, -120, G), ('Hypnosis.', .75, 0, G), ('Something new.', 1.9, 120, dict(tam=84, cor=AMBAR))])),
    (15.75, mapa([(0, 20, 45, 200), (4.0, -92, 40, 78)], acende=[({'USA'}, 0, 'United States', -99, 39.5), (URSS, 0, None, 0, 0)])),
    (19.95, textos([('Before MKUltra', .3, -190, MN), ('BLUEBIRD', 3.3, -40, dict(tam=96, fnt='monob')), ('ARTICHOKE', 4.0, 90, dict(tam=96, fnt='monob')), ('interrogation  ·  drugs  ·  hypnosis', 5.2, 220, MN)])),
    (27.75, linha_tempo([(1953.28, 'April 13, 1953', 'MKUltra approved', 1.0, -1)], [(0, 1957, 200), (1.6, 1953.4, 330), (7.2, 1953.3, 350)]))]
def rede():
    """guarda-chuva: um centro, muitos fios"""
    import random as R
    r = R.Random(4); no = [(r.uniform(0, 6.283), r.uniform(.45, 1.0), 1.2+i*.055) for i in range(110)]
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
        leg.por(q, cx, m.H*(.93 if not m.V else .72), fade(t, 2.8)); return q
    return p
def c05(): return [
    (0, textos([('Sidney Gottlieb', 2.6, -30, dict(tam=100)), ('CIA chemist', 1.2, 80, dict(tam=44, cor=PAPEL))], linha=(1.0, 28, 220))),
    (4.45, rede()),
    (12.8, contador(0, 149, 'subprojects', .6, 3.0)),
    (17.05, textos([('Universities', .1, -120, G), ('Hospitals', 1.2, 0, G), ('Prisons', 2.1, 120, G)])),
    (20.1, D('c16_present_practice', [(242,1900,1452,1930)], FONTE_AUD, t_zoom=.6, dur_zoom=1.3, ocup=.72)),
    (24.05, textos([('June 9, 1953', .2, -70, dict(tam=48, cor=AMBAR, fnt='monob')), ('Subproject 8 approved:\nLSD research', .9, 50, dict(tam=66))])),
    (28.55, textos([('LSD', -1, 0, dict(tam=260))], zoom=.08), {'corte': True})]
def c06(): return [
    (0, mapa([(0, -84, 39, 40), (5.6, -79.0, 39.45, 7.5)], [(*DEEP, 'Deep Creek Lake, Maryland', 4.4, 0, -62)], estados=True, titulo=('November 1953', .7))),
    (7.0 - .0, I(4, z0=1.02, z1=1.08)),
    (9.0, textos([('Frank Olson', .15, -110, dict(tam=100)), ('Army scientist, Fort Detrick', 2.4, 0, dict(tam=46, cor=PAPEL)), ('A husband.', 6.2, 130, dict(tam=46)), ('A father of three.', 7.2, 200, dict(tam=46))], linha=(2.2, -45, 200))),
    (17.7, Vd(5)),
    (22.75, textos([('Sidney Gottlieb', .1, -60, dict(tam=74)), ('Robert Lashbrook', 1.6, 60, dict(tam=74))])),
    (25.55, I(12, z0=1.02, z1=1.16))]
def c07(): return [
    (0, I(20, z0=1.02, z1=1.07)), (3.75, I(18, z0=1.04, z1=1.12)),
    (7.9, textos([('“I’ve made a terrible mistake.”', .35, 0, dict(tam=78))], zoom=.04)),
    (12.45, I(19, z0=1.02, z1=1.10)), (19.7, I(20, z0=1.45, z1=1.30, foco=(.62, .6), foco2=(.55, .55))),
    (23.5, I(18, z0=1.35, z1=1.45, foco=(.4, .55))),
    (27.3, mapa([(0, -77.8, 39.6, 8), (2.4, -77.2, 39.8, 8), (6.6, -75.0, 40.4, 6.0)], [(*DETR, 'Frederick, Maryland', .3, 0, 58), (*NY, 'New York', 3.4, 40, -58)], rota=(DETR, NY, 1.0, 2.6), estados=True)),
    (35.3, Vd(6, vel=.8)),
    (41.4, textos([('November 28, 1953', .2, 0, dict(tam=92)), ('around 2 a.m.', 1.0, 110, MN)])),
    (44.6, Vd(7, vel=.72)),
    (51.75, I(21, z0=1.02, z1=1.12)), (59.1, I(21, z0=1.5, z1=1.6, foco=(.35, .5))),
    (61.9, textos([('“Well, he’s gone.”', .25, 0, dict(tam=92))], zoom=.04))]
def tarja(): 
    a = Texto('an unnamed Army scientist', 62, PAPEL); b = Texto('Frank Olson', 110, BRANCO)
    def p(t, d):
        q = fundo(t); cy = m.H*(.5 if not m.V else .42); e = 1+.02*t/d
        a.por(q, m.W/2, cy-120*S_(), fade(t, .05), e); b.por(q, m.W/2, cy+40*S_(), 1 if t > .5 else 0, e)
        k = ease((t-1.35)/.55); w = b.w*.98; x0 = m.W/2-w/2+w*k
        ret(q, x0, cy+40*S_()-b.h*.42, m.W/2+w/2, cy+40*S_()+b.h*.42, (4, 4, 4), 1); ret(q, x0, cy+40*S_()-b.h*.42, m.W/2+w/2, cy+40*S_()-b.h*.42+2, PAPEL, .35)
        return q
    return p
def S_(): return m.S
def carta_carimbo(itens, car, ti, y=.62, tam=84):
    base = textos(itens); c = carimbo(car, tam)
    def p(t, d):
        q = base(t, d)
        if t > ti: k = ease((t-ti)/.16); c.por(q, m.W/2, m.H*(y if not m.V else y-.08), .95*k, 1.5-.5*k)
        return q
    return p
def c08(): return [
    (0, textos([('Official cause:', .1, -80, P), ('suicide', 1.4, 20, dict(tam=130))])),
    (3.0, I(7, z0=1.05, z1=1.15)),
    (6.95, carta_carimbo([('The real circumstances', 2.4, -80, dict(tam=70))], 'CLASSIFIED', 4.6)),
    (12.65, linha_tempo([(1953.9, 'November 1953', 'Frank Olson dies', .1, 1), (1975.45, 'June 1975', 'Presidential commission report on the CIA', 5.0, -1)], [(0, 1954, 260), (.8, 1954.2, 240), (4.9, 1975.2, 210), (10, 1975.5, 230)])),
    (22.9, textos([('One short passage:', .3, -210, MN), ('an unnamed Army scientist', 1.9, -90, dict(tam=58)), ('given LSD without his knowledge', 4.3, 10, dict(tam=58)), ('died days later, in a fall', 6.7, 110, dict(tam=58)), ('from a New York hotel', 8.4, 200, dict(tam=58))])),
    (33.3, tarja()),
    (36.0, D('c08_ford_apology', [(892,1375,1830,1420),(355,1494,668,1526)], 'Draft statement for President Ford, 1975 — Gerald R. Ford Library', pagina=(250,280,2150,1700), t_zoom=2.0, ocup=.7)),
    (43.9, D('c08_lei_187500', [(893,1257,2083,1299),(353,1306,1993,1350)], '$187,500 to each of four family members = $750,000', pagina=(60,60,2330,2000), t_zoom=.7, dur_zoom=1.3, ocup=.72)),
    (48.5, I(7, z0=1.3, z1=1.42, foco=(.5, .4)))]
def causa():
    a = Texto('Cause of death', **P); s = Texto('suicide', 110); u = Texto('unknown', 110, AMBAR)
    def p(t, d):
        q = fundo(t); cy = m.H*(.5 if not m.V else .42); s0 = m.S; k = ease((t-3.5)/.4); e = 1+.02*t/d
        a.por(q, m.W/2, cy-150*s0, fade(t, .8), e); s.por(q, m.W/2, cy-20*s0, fade(t, 1.6)*(1-.55*k), e)
        if k > 0: w = s.w*.5*e; ret(q, m.W/2-w, cy-24*s0, m.W/2-w+2*w*k, cy-16*s0, VERM, 1)
        u.por(q, m.W/2, cy+130*s0, fade(t, 4.0), e); return q
    return p
def c09(): return [
    (0, sobre(I(8, z0=1.02, z1=1.10), [('1994 — exhumation', 1.0, .46, dict(tam=84), dict(fim=5.4))])),
    (6.1, I(8, z0=1.35, z1=1.25, foco=(.3, .5), foco2=(.45, .5))),
    (9.35, I(6, z0=1.25, z1=1.35, foco=(.5, .35))),
    (11.7, causa()),
    (17.1, textos([('2012', .3, -170, AM), ('his sons sue the government', .9, -100, dict(tam=58)), ('2013', 3.4, 50, AM), ('lawsuit dismissed', 4.0, 125, dict(tam=72))])),
    (27.35, I(7, z0=1.02, z1=1.10))]
def c10(): return [
    (0, I(11, z0=1.02, z1=1.09)), (5.75, I(9, z0=1.3, z1=1.2, foco=(.7, .5))),
    (8.5, textos([('George Hunter White', .15, -40, dict(tam=88)), ('Federal Bureau of Narcotics', 1.6, 75, dict(tam=44, cor=PAPEL))], linha=(1.4, 22, 220))),
    (12.0, mapa([(0, -98, 39.5, 62), (4.0, -96, 39.5, 58), (5.7, -76, 40.3, 26), (6.9, -76, 40.3, 25), (8.7, -119, 38, 26)], [(*NY, 'New York, 1953', 5.6, 0, -60), (*SF, 'San Francisco, 1955', 8.3, 60, -60)], estados=True, titulo=('CIA safehouses', 3.4))),
    (22.0, I(9, z0=1.02, z1=1.10)), (26.4, I(10, z0=1.02, z1=1.10))]
def c11(): return [
    (0, textos([('Operation', .3, -90, P), ('Midnight Climax', 2.7, 10, dict(tam=108))])),
    (4.6, Vd(11)), (8.4, I(9, z0=1.35, z1=1.48, foco=(.35, .55))), (12.25, I(12, z0=1.04, z1=1.14)),
    (16.75, textos([('How many people?', .2, -190, P), ('Unknown.', 1.1, -100, dict(tam=88)), ('Their names?', 2.3, 60, P), ('Unknown.', 3.0, 150, dict(tam=88))])),
    (20.7, I(11, z0=1.3, z1=1.2, foco=(.6, .5)))]
def c12(): return [
    (0, textos([('Volunteers', 1.6, -70, dict(tam=100)), ('with little power to say no', 3.7, 60, dict(tam=48, cor=PAPEL))])),
    (5.85, D('c12_kennedy_heroina_86inst', [(1349,219,1467,251),(162,261,1467,305),(161,306,609,348)], 'Senator Edward Kennedy — '+FONTE_AUD, t_zoom=.8, ocup=.62)),
    (12.05, I(22, z0=1.02, z1=1.09)),
    (15.6, mapa([(0, -86, 35, 34), (5.6, -84.4, 33.6, 11)], [(*ATL, 'Federal prison, Atlanta', 4.6, 0, -60)], estados=True, titulo=('1956', .4))),
    (23.0, I(22, z0=1.4, z1=1.55, foco=(.45, .5))),
    (27.05, textos([('Heroin addicts', .1, -120, dict(tam=74, cor=PAPEL)), ('Federal prisoners', .7, 0, dict(tam=74, cor=PAPEL)), ('Psychiatric patients', 2.3, 120, dict(tam=74, cor=AMBAR))])),
    (31.05, I(14, z0=1.02, z1=1.07))]
def c13(): return [
    (0, mapa([(0, -82, 44, 40), (5, -73.6, 45.4, 7)], [(*MTL, 'Montreal', 1.0, 0, -60)], estados=True)),
    (5.1, I(13, z0=1.02, z1=1.09)),
    (8.4, textos([('Dr. Ewen Cameron', .9, -30, dict(tam=96)), ('1948–1964', 2.4, 85, dict(tam=44, cor=AMBAR, fnt='monob'))])),
    (14.1, I(14, z0=1.12, z1=1.04, foco=(.4, .5))),
    (18.6, I(13, z0=1.35, z1=1.5, foco=(.5, .4), escuro=.25))]
def some():
    L = [('Their own language.', .0, 3.0), ('Their husbands and wives.', 1.4, 4.2), ('Their jobs.', 3.2, 5.4)]
    return textos([(a, b, -120+120*i, dict(tam=72), dict(fim=c)) for i, (a, b, c) in enumerate(L)])
def c14(): return [
    (0, I(14, z0=1.02, z1=1.08)),
    (4.1, textos([('Weeks of induced sleep', .9, -120, dict(tam=68)), ('Electroshock', 4.4, 0, dict(tam=68)), ('Experimental drugs', 5.3, 120, dict(tam=68))])),
    (11.3, sobre(Vd(15, vel=.9), [('Recorded messages, on repeat', 1.0, .80 if not m.V else .62, dict(tam=52))])),
    (16.9, I(15, z0=1.4, z1=1.3, foco=(.4, .5))),
    (19.0, some()),
    (23.5, textos([('Julie Tanny', .1, -30, dict(tam=92)), ('daughter of a patient · plaintiff', 1.0, 75, MN)])),
    (26.6, I(13, z0=1.15, z1=1.25, foco=(.6, .5), escuro=.15)),
    (29.2, I(14, z0=1.4, z1=1.2, foco=(.6, .55), escuro=.1)),
    (33.1, textos([('Velma Orlikow', .7, -30, dict(tam=92)), ('wife of a Canadian member of parliament', 2.1, 75, MN)])),
    (37.6, I(13, z0=1.02, z1=1.08)),
    (40.2, I(24, z0=1.02, z1=1.12))]
def c15(): return [
    (0, I(13, z0=1.3, z1=1.2, foco=(.4, .5), escuro=.2)),
    (2.95, textos([('Subproject 68', 1.3, 0, dict(tam=108)), ('funded by the CIA', .4, -120, MN)])),
    (6.45, linha_tempo([(1988.6, '1988', 'CIA pays $750,000 to nine former patients', 3.4, -1)], [(0, 1966, 170), (1.8, 1988.4, 230), (9, 1988.8, 240)])),
    (14.6, textos([('No admission of wrongdoing.', .2, 0, dict(tam=72))])),
    (16.85, linha_tempo([(1988.6, '1988', 'CIA pays $750,000 to nine former patients', -2, -1), (1992.8, '1992', 'Canada compensates 77 survivors', 2.0, 1), (2025.5, '2025', 'Class action authorized in Quebec', 7.6, -1)],
        [(0, 1989.4, 240), (1.6, 1992, 240), (4.8, 1992.4, 235), (7.4, 2024.8, 200), (12, 2025.2, 215)]))]
MARC = lambda *t: [(1963.55, '1963', 'Inspector General report', t[0], -1), (1964.5, '1964', 'Program ends', t[1], 1), (1973.08, 'January 1973', 'Files destroyed', t[2], -1)]
def c16(): return [
    (0, linha_tempo(MARC(1.2, 99, 99), [(0, 1955, 200), (1.5, 1963.2, 260), (9, 1963.6, 300)])),
    (5.6, I(19, z0=1.3, z1=1.2, foco=(.4, .55))),
    (9.2, D('c16_present_practice', [(746,258,1451,288),(139,285,942,321)], 'CIA Inspector General, 1963 — quoted in the 1977 Senate hearing', t_zoom=1.6, ocup=.66)),
    (18.35, linha_tempo(MARC(-2, .6, 5.6), [(0, 1963.6, 300), (1, 1964.2, 300), (3.6, 1964.4, 290), (5.4, 1972.8, 240), (8, 1973, 250)])),
    (25.2, Vd(1, vel=1.)),
    (29.35, D('c16_chief_protested', [(445,724,1942,779)], 'CIA internal memo on the destroyed files', t_zoom=.4, dur_zoom=1.1, ocup=.72))]
def c17(): return [
    (0, I(3, z0=1.02, z1=1.12)),
    (3.45, D('c16_present_practice', [(137,927,1452,957),(134,960,637,989)], FONTE_AUD, t_zoom=1.4, ocup=.70)),
    (10.65, textos([('March 1977', .15, 0, dict(tam=108))])),
    (12.85, textos([('John Marks', 2.9, -30, dict(tam=96)), ('Freedom of Information Act request', .5, 80, dict(tam=44, cor=PAPEL))])),
    (17.0, D('c17_turner_seven_boxes', [(364,1568,556,1597)], 'CIA Director Stansfield Turner, 1977', t_zoom=.3, dur_zoom=1.2, ocup=.26)),
    (22.3, I(16, z0=1.02, z1=1.12))]
def c18(): return [
    (0, I(23, z0=1.02, z1=1.08)),
    (3.0, D('c02_c18_capa_audiencia', [(623,1663,905,1692)], None, t_zoom=.3, dur_zoom=1.2, ocup=.34)),
    (5.65, contador(30, 86, 'universities and institutions', 4.6, 1.9, ap=1.9)),
    (12.8, I(23, z0=1.3, z1=1.42, foco=(.45, .6))),
    (16.4, textos([('Department of Justice', .3, -40, dict(tam=72)), ('1977', .9, 60, AM)])),
    (18.4, D('c18_doj_destruction_of_records', [(1808,2075,2048,2120),(363,2133,2065,2195)], 'U.S. Department of Justice memo, 1977', t_zoom=1.4, ocup=.62)),
    (25.75, textos([('No one was ever charged.', .2, 0, dict(tam=88))], zoom=.05))]
def c19(): return [
    (0, Vd(17, vel=.95)),
    (4.45, textos([('May 2026', .15, 0, dict(tam=100))])),
    (7.0, textos([('A whistleblower’s claim:', .15, -170, dict(tam=52)), ('“40 boxes”', 2.3, -50, dict(tam=120, cor=AMBAR)), ('claim denied by the CIA', 7.9, 90, dict(tam=52))])),
    (16.5, textos([('It has not been proven.', .05, 0, dict(tam=78))])),
    (20.55, I(12, z0=1.1, z1=1.2)), (23.85, I(6, z0=1.1, z1=1.2, foco=(.5, .35))), (25.85, I(14, z0=1.12, z1=1.05)),
    (28.8, Vd(17, vel=.68)),
    (34.95, preto, {'corte': True})]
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

DUR = {n: dur(n) for n in range(1, 20) if n != 3}; DUR[20] = 6.2*6; DUR[21] = 15.
def cena(n):
    if n == 3: import vinheta; return Cena([(0, vinheta.plano())], vinheta.DUR)
    return Cena(globals()[f'c{n:02d}'](), DUR[n])

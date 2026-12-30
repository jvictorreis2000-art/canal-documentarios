# lista de planos: (início em s, desenho). EVENTOS = sons. MUDO = trechos sem legenda (o letreiro já diz)
FAF, FNASA = 'U.S. AIR FORCE PHOTO', 'NACA / NASA PHOTO'; FILM, FILMA = 'U.S. AIR FORCE FILM', 'ARMY AIR FORCES FILM'
EVENTOS, MUDO = [], []
def planos():
    I = em; P = []
    def p(t, d, *sons):
        P.append((max(0, t-.04) if t > .1 else 0., d)); [EVENTOS.append((t+(s[1] if isinstance(s, tuple) else 0), s[0] if isinstance(s, tuple) else s)) for s in sons]
    G = [w[1] for w in PAL[:N['n_gancho']]]; Z, FL = 'zoom', 'flash'
    # ---- 0 a 3 s: ação pura
    p(0, pancada(entra(acao('frente', .3, 1.12, 1.0, (.5, .42), trem=9), FL, .8), .38, .9), 'impacto')
    p(G[3], pancada(entra(acao('combate', .9, 1.0, 1.35, (.5, .5), (.6, .36), trem=8), FL), G[4]-G[3]), 'impacto_leve')
    p(G[5], entra(acao('frente', 3.55, 1.0, 1.1, trem=10), Z, .6), 'whoosh')
    # ---- o que é
    p(N['pre'], entra(acao('montanha', .1, 1.0, 1.12), 'esq'), 'whoosh')
    a = I('looked like'); p(a, entra(foto('rasante', FAF+' · KOREAN WAR', 1.2, 1.0, (.55, .5), par=2), 'dir'), 'whoosh')
    a = I('flying as one'); p(a, entra(acao('frente', 2.2, 1.0, 1.15, (.5, .45)), Z), 'zoom')
    a = I('And it was real'); r = I('real')-a; p(a, bate(pancada(entra(foto('nasa_helices', 'REAL PHOTO · NACA / NASA · 1949', 1.0, 1.5, (.52, .45), par=2), 'cima'), r), r, [('REAL.', 330, AMAR)], 1270), 'whoosh', ('impacto_leve', r)); MUDO.append((a+r-.05, a+r+.95))
    a = I('This is the'); b = I('F-82'); p(a, entra(foto('nasa_1948', FNASA+' · 1948', 1.5, 1.15, (.3, .5), (.5, .5), par=2), 'esq'), 'whoosh')
    p(b, bate(bate(pancada(entra(acao('oceano', .2, 1.25, 1.05, (.45, .5)), FL), 0, I('Twin')-b), 0, [('F-82', 380, OFF)], 1190), I('Twin')-b, [('TWIN MUSTANG', 150, AMAR)], 1455), 'impacto', ('impacto_leve', I('Twin')-b)); MUDO.append((b-.05, I('Two fuselages')-.05))
    # ---- dois, dois, dois, UM
    for fr, pal, n, d in (('Two fuselages', 'FUSELAGES', '2', acao('montanha', .3, 1.35, 1.6, (.5, .42))), ('Two engines', 'ENGINES', '2', acao('frente', .8, 2.0, 1.75, (.2, .5), (.8, .48))), ('Two cockpits', 'COCKPITS', '2', acao('cabines', .1, 1.05, 1.2, (.5, .45)))):
        a = I(fr); p(a, bate(pancada(entra(d, dict(FUSELAGES='esq', ENGINES='dir', COCKPITS='cima')[pal]), 0, f=.7), 0, [(n, 460, AMAR), (pal, 165, OFF)], 1130), 'impacto_leve')
    a = I('One airplane'); p(a, bate(pancada(entra(acao('combate', 3.45, 1.0, 1.12), FL), 0), 0, [('1', 460, VERM), ('AIRPLANE', 165, OFF)], 1130), 'impacto'); MUDO.append((I('Two fuselages')-.05, I('It looks like')-.05))
    # ---- não são dois P-51
    a = I('It looks like'); b = I('two P-51'); p(a, entra(acao('p51', .2, 1.3, 1.05, (.5, .42)), 'esq'), 'whoosh'); p(b, entra(acao('p51', 2.3, 1.0, 1.05), Z, .6), 'zoom')
    a = I("They didn't"); p(a, carimbo(pancada(acao('p51', 4.6, 1.0, 1.06, vel=.3), .2), .1), ('carimbo', .15)); MUDO.append((a-.05, I('It was a totally')-.05))
    a = I('It was a totally'); b = I('new design'); p(a, entra(foto('producao', 'USAF PHOTO · 1948', 1.2, 1.5, (.3, .4), (.6, .4), par=2), 'dir'), 'whoosh'); p(b, pancada(entra(foto('producao', 'USAF PHOTO · 1948', 2.0, 1.45, (.72, .82), par=2), FL), 0), 'impacto_leve')
    a = I('So why build'); p(a, bate(entra(acao('oceano', 1.8, 1.7, 1.2, (.5, .5)), Z), I('why')-a, [('WHY?', 380, AMAR)], 1270), 'zoom', ('impacto_leve', I('why')-a)); MUDO.append((I('why')-.05, I('In World War')-.05))
    # ---- guerra: escolta
    a = I('In World War'); p(a, selo(entra(filme('b29', FILMA, ini=.3, z=1.0, z1=1.2, alt=1920, fx=.5, fx1=.35, cy=960), 'cima'), 'WORLD WAR II', .1), 'whoosh')
    a = I('flew very'); p(a, entra(filme('b29', FILMA, ini=2.0, z=1.5, z1=1.2, alt=1920, fx=.4, fx1=.55, cy=960), Z, .7), 'zoom')
    a = I('and their fighter'); p(a, selo(entra(filme('escolta', FILMA, z=1.0, z1=1.2, fx=.35, fx1=.5, cy=960), 'dir'), 'FIGHTER ESCORTS', .1), 'whoosh'); p(I('had to go'), entra(filme('escolta', FILMA, ini=2.2, z=1.55, z1=1.25, fx=.7, fx1=.5, cy=960), Z, .7), 'zoom')
    p(I('The answer'), entra(foto('esquadrao68', FAF, 1.1, 1.55, (.35, .5), (.52, .5), par=2), 'esq'), 'whoosh')
    p(I('Bring a second'), entra(acao('cabines', .3, 1.0, 1.1), FL, .8), 'impacto_leve')
    a = I('One flies'); p(a, bate(entra(acao('cabines', 1.5, 1.75, 1.95, (.27, .47)), 'dir'), 0, [('ONE FLIES', 200, AMAR)], 1290), 'pop'); b = I('One rests'); p(b, bate(entra(acao('cabines', .1, 2.1, 2.3, (.75, .30)), 'esq'), 0, [('ONE RESTS', 200, OFF)], 1290), 'pop'); MUDO.append((a-.05, I('But the war')-.05))
    p(I('But the war'), entra(filme('rendicao', FILM, z=1.75, z1=1.35, fx=.5, fy=.5, alt=1150, cy=800), Z), 'impacto_leve'); p(I('before it could'), pancada(entra(filme('rendicao', FILM, ini=.7, z=1.0, z1=1.08, alt=1150, cy=800), FL), 0), 'zoom')
    p(I('So it proved'), entra(foto('nasa_1948', FNASA+' · 1948', 1.7, 1.3, (.38, .5), (.5, .5), par=2), 'dir'), 'whoosh')
    # ---- Havaí a Nova York
    a = I('In February'); f = I('one flew'); s = I('Nonstop'); m = I('About five'); h = I('roughly'); V = voo(f-a, s-a, m-a, h-a, inclina())
    p(a, selo(entra(acao('oceano', .1, 1.0, 1.15), FL), 'FEBRUARY 1947', .15), 'whoosh'); p(f, entra(desde(V, f-a), Z), 'whoosh', 'contagem')
    p(s, bate(pancada(entra(acao('oceano', 2.6, 1.3, 1.1, (.5, .52)), FL), 0), 0, [('NONSTOP', 235, AMAR)], 1290), 'impacto'); MUDO.append((s-.05, m-.05))
    p(m, entra(desde(V, m-a), Z), 'whoosh'); p(h, bate(entra(acao('oceano', 3.0, 1.0, 1.2), 'cima'), I('fourteen')-h, [('14½ HOURS', 215, AMAR)], 1290), 'impacto_leve'); MUDO.append((I('fourteen')-.05, I('Then came')-.05))
    # ---- Coreia
    a = I('Then came'); p(a, bate(pancada(entra(filme('mapa_coreia', FILM, z=1.0, z1=1.6, cy=960), FL), I('Korea')-a), I('Korea')-a, [('KOREA', 330, VERM)], 1270), 'impacto'); MUDO.append((I('Korea')-.05, I('On June')-.05))
    a = I('On June'); p(a, selo(entra(filme('tropas', FILM, z=1.0, z1=1.2, cy=960), 'cima'), 'JUNE 27, 1950', .1), 'maquina'); p(I('1950'), entra(filme('tropas', FILM, ini=2.4, z=1.6, z1=1.3, fx=.6, cy=960), Z, .7), 'zoom')
    p(I('an F-82 crew'), entra(acao('montanha', 1.2, 1.0, 1.15), 'esq'), 'whoosh'); a = I('scored the'); p(a, entra(acao('combate', .2, 1.0, 1.12), FL), 'impacto_leve')
    a = I('air-to-air victory'); b = I('victory of the war')-a; p(a, bate(pancada(entra(acao('combate', 1.9, 1.35, 1.1, (.55, .4), (.5, .5), trem=8), Z, .6), b), b, [('FIRST', 250, AMAR), ('VICTORY', 250, OFF)], 1200), ('impacto', b)); MUDO.append((a+b-.05, I('In 1953')-.05))
    a = I('In 1953'); p(a, entra(citacao('combate', 2.6, I('testimony and')-a), 'cima'), 'whoosh', ('maquina', .2))
    a = I('Lieutenant William'); p(a, selo(entra(acao('combate', .1, 1.3, 1.1, (.45, .62), trem=8), FL), 'LT. WILLIAM G. HUDSON', .1, tam=60), 'impacto_leve'); 
    p(I('got there'), entra(acao('montanha', 1.6, 1.25, 1.0), Z), 'zoom')
    a = I('But jets'); p(a, entra(filme('jatos2', FILM, z=1.0, z1=1.25, fx=.58, fy=.7, cy=960), 'dir'), 'whoosh')
    p(I('The Twin Mustang'), entra(foto('nasa_lama', FNASA+' · 1949', 1.5, 1.2, (.3, .5), (.42, .5), par=2), 'esq'), 'whoosh')
    a = I('the last propeller'); p(a, pancada(entra(acao('frente', 1.0, 1.55, 1.2, (.8, .48), (.5, .45)), FL), I('propeller')-a), 'impacto_leve')
    p(I('the Air Force', 2), entra(foto('rasante', FAF+' · KOREAN WAR', 1.3, 1.0, (.6, .5), par=2), 'dir'), 'whoosh'); p(I('bought in'), entra(foto('producao', 'USAF PHOTO · 1948', 1.0, 1.35, (.4, .25), (.55, .4), par=2), Z), 'zoom')
    p(I('Two planes in'), entra(acao('cabines', .2, 1.15, 1.0), 'cima'), 'whoosh')
    a = I('And the end'); p(a, entra(acao('frente', 2.75, 1.0, 1.0, trem=8), FL), 'impacto')
    b0 = acao('montanha', .2, 1.05, 1.2)
    def final(q, t, D, n): b0(q, t, D, n); q[:] = (q*.62).astype(np.uint8); letrao(q, [('WHAT SHOULD', 150, OFF), ('WE OPEN NEXT?', 150, AMAR)], t, 820); esc(q, 'POWER ARCHIVE', W/2, 1130, 58, OFF, 'mono', ease((t-.35)/.2), sombra=.8)
    final.classe = 'ia'; p(VOZ+.1, entra(final, Z), 'impacto'); return P

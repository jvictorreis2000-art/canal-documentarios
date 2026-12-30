# lista de planos: (início em s, desenho). EVENTOS = sons.
FAF, FNASA = 'U.S. AIR FORCE PHOTO', 'NACA / NASA PHOTO'
EVENTOS = []
def planos():
    I = lambda f, n=1: em(f, n); g = -.04; P = []
    def p(t, d, *sons):
        P.append((max(0, t+g) if t > .1 else 0., d)); [EVENTOS.append((t+(s[1] if isinstance(s, tuple) else 0), s[0] if isinstance(s, tuple) else s)) for s in sons]
    ac = I('And it was real')
    # prêmio no começo: a vitória na Coreia em três cortes rápidos, e só então a história do zero
    G = [w[1] for w in PAL[:N['n_gancho']]]
    p(0, batida(rotulo(foto('rasante', FAF+' · KOREAN WAR', 1.0, 1.1, (.5, .5), alt=1080), ('KOREA', .1, 60, 62)), .02), 'impacto')
    p(G[3], batida(foto('voo_coreia', FAF+' · KOREA, 1951', 1.0, 1.08, (.2, .5), (.26, .5), alt=1300), .02), 'whoosh')
    p(G[4], batida(foto('voo_coreia', FAF+' · KOREA, 1951', 1.0, 1.12, (.13, .5), (.16, .5)), .02), 'impacto_leve')
    p(N['pre'], foto('nasa_helices', FNASA+' · 1949', 1.0, 1.1, (.5, .5), (.56, .5), alt=1400), 'whoosh')
    p(I('flying as one'), foto('rasante', FAF+' · KOREAN WAR', 1.12, 1.0, (.5, .5), alt=1080), 'whoosh')
    p(ac, batida(foto('nasa_helices', FNASA+' · 1949', 1.75, 1.95, (.52, .42)), I('real')-ac), ('impacto_leve', I('real')-ac))
    a = I('This is the'); p(a, rotulo(foto('nasa_1948', FNASA+' · 1948', 1.0, 1.12, (.5, .55)), ('F-82 TWIN MUSTANG', I('F-82')-a, 60, 62)), 'whoosh')
    a = I('Two fuselages'); p(a, partes(0., I('Two engines')-a, I('Two cockpits')-a, I('One airplane')-a), 'pop', ('pop', I('Two engines')-a), ('pop', I('Two cockpits')-a), ('impacto_leve', I('One airplane')-a))
    a = I('It looks like'); p(a, junta(I("They didn't")-a, I('It was a totally')-a), 'whoosh', ('carimbo', I("They didn't")-a), ('whoosh', I('It was a totally')-a))
    p(I('new design'), foto('producao', 'USAF PHOTO · 1948', 1.35, 1.6, (.75, .85)), 'zoom')
    p(I('So why build'), foto('nasa_lama', FNASA+' · 1949', 1.05, 1.0, (.3, .5), (.62, .5), alt=1700), 'whoosh')
    a = I('In World War'); p(a, rotulo(filme('b29', 'ARMY AIR FORCES FILM', ini=.3, z1=1.08, alt=1250, fx=.42, fx1=.3), ('B-29 BOMBER', I('bombers')-a, 60, 46)), 'whoosh')
    a = I('and their fighter'); p(a, rotulo(filme('escolta', 'ARMY AIR FORCES FILM', z=1.0, z1=1.12, fx=.4, fx1=.62), ('P-51 ESCORTS', .1, 60, 46)), 'zoom')
    a = I('Bring a second'); p(I('The answer'), foto('esquadrao68', FAF, 1.15, 1.3, (.42, .56)), 'whoosh')
    a = I('One flies'); p(a, pilotos(0., I('One rests')-a), 'pop', ('pop', I('One rests')-a))
    p(I('But the war'), filme('multidao', 'U.S. AIR FORCE FILM', z=1.0, z1=1.08, alt=1500), 'impacto_leve')
    p(I('before it could'), batida(filme('rendicao', 'U.S. AIR FORCE FILM', z=1.0, z1=1.06, alt=960), .02), 'zoom')
    p(I('So it proved'), foto('nasa_1948', FNASA+' · 1948', 1.7, 1.5, (.38, .5), (.45, .5)), 'whoosh')
    a = I('In February'); p(a, rotulo(voo(I('one flew')-a-1.1, I('Nonstop')-a, I('About five')-a, I('roughly')-a), ('FEBRUARY 1947', .1, 118, 46)), 'whoosh', ('contagem', I('one flew')-a), ('impacto_leve', I('Nonstop')-a))
    a = I('Then came'); p(a, rotulo(filme('mapa_coreia', 'U.S. AIR FORCE FILM', z=1.0, z1=1.15, fx=.5, fy=.5, alt=1300), ('KOREA', I('Korea')-a, 60, 62)), 'impacto')
    a = I('On June'); p(a, rotulo(filme('tropas', 'U.S. AIR FORCE FILM', z=1.0, z1=1.08, alt=1400), ('JUNE 27, 1950', .05, 60, 54)), 'maquina')
    p(I('an F-82 crew'), foto('esquadrao68', FAF+' · 68TH SQUADRON', 1.0, 1.06, (.2, .5), (.6, .5), alt=1450), 'whoosh')
    a = I('first American'); p(a, batida(rotulo(foto('voo_coreia', FAF+' · KOREA, 1951', 1.0, 1.05, (.16, .5), (.8, .5), alt=1300), ('FIRST U.S. AIR-TO-AIR VICTORY', .05, 60, 42)), .02), 'impacto')
    a = I('But jets'); p(a, rotulo(filme('jatos2', 'U.S. AIR FORCE FILM', z=1.0, z1=1.05, fx=.58, fx1=.55, fy=.7, alt=1150), ('F-80 JETS', .05, 60, 50)), 'whoosh')
    a = I('The Twin Mustang'); p(a, foto('producao', 'USAF PHOTO · 1948', 1.5, 1.35, (.45, .3)), 'zoom')
    a = I('the last propeller'); p(a, rotulo(foto('rasante', FAF+' · KOREAN WAR', 1.0, 1.1, (.58, .45), alt=1500), ('LAST PROPELLER FIGHTER', .05, 60, 46), ('BOUGHT IN QUANTITY', I('bought')-a, 140, 46)), ('whoosh', 0))
    p(I('Two planes in'), foto('nasa_1948', FNASA+' · 1948', 1.45, 1.0, (.42, .5), (.5, .5)), 'whoosh')
    p(I('And the end'), foto('nasa_lama', FNASA+' · 1949', 1.4, 1.65, (.38, .5)), 'impacto_leve')
    def final(q, t, D, n):
        q[:] = grade(); k = sai(t/.3); aviao(q, F82, W/2, 590, 17*(1+.04*t/D), ease(t/.4), giro=t*40, cor=VERDE); esc(q, 'POWER ARCHIVE', W/2, 1060, 112, op=k); cx(q, W/2-330*k, 1140, W/2+330*k, 1146, VERM)
        esc(q, 'THE MACHINE FILES', W/2, 1200, 44, VERDE, 'mono', ease((t-.25)/.3)); esc(q, 'What should we open next?', W/2, 1330, 58, OFF, 's', ease((t-.6)/.3))
    final.classe = 'graf'; p(VOZ+.19, final, 'impacto'); return P

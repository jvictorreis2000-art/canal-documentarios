"""gera escritorio/posts.js (detalhes para postar) a partir dos publicacao.txt. uso: python3 scripts/posts_escritorio.py"""
import re, json
B = 'canais/power-archive/'
# ordem da fila; segundo campo = o que reconferir no dia
FILA = {'pa001_f82': '', 'pa004_guerra_fria_atual': 'Me peça para reconferir a promessa da Rússia e a conversa entre Trump, Xi e Putin.', 'pa005_cabos_submarinos': 'Me peça para reconferir o recurso do capitão e do contramestre.', 'pa003_starfish_prime': '', 'pa002_royce_williams': ''}
out = {}
for i, (k, antes) in enumerate(FILA.items(), 1):
    s = open(B+k+'/publicacao.txt').read(); g = lambda a, b: re.search(a+r'\n(.*?)\n\n'+b, s, re.S).group(1).strip()
    selo = s.split('SELO DE IA')[1]; out[k[:5]] = dict(titulo=g('TÍTULO', 'DESCRIÇÃO'), descricao=g('DESCRIÇÃO', 'TAGS'), tags=g('TAGS', 'SELO'), selo='Marcar NÃO.' if 'NÃO.' in selo[:60] else 'Marcar SIM.', quando=f'{i}º da fila. Às 16h de Manaus.', antes=antes)
open('escritorio/posts.js', 'w').write('const POSTS='+json.dumps(out, ensure_ascii=False, indent=1)+';\n'); print(list(out))

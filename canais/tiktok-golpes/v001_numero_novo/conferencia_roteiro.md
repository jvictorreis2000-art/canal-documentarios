# Conferência do roteiro V001 · v1 · 01/01/2027

**Resultado: REPROVADO por ora. Com as trocas 1, 3 e 4 abaixo, fica APROVADO para gravar a voz.** As outras são de fala e recomendadas.

## Trocas (texto exato)

| # | Linha | Gravidade | Sai | Entra | Por quê |
| --- | --- | --- | --- | --- | --- |
| 1 | 3 | Alta | A foto é do filho. O jeito de escrever também é. | A foto é do filho. E o jeito de escrever até parece o dele. | Quem escreve é o golpista. A frase atual afirma uma coisa falsa. |
| 2 | 6 | Baixa | Pausa. Achou a armadilha? São três. | Para tudo. Achou a armadilha? São três. | "Pausa" lido em voz alta parece instrução de gravação. |
| 3 | 10 | Alta | E o que desmonta tudo é simples: ligar pro número antigo. | O que desmonta tudo é simples: liga pro número antigo. Não atendeu? Não paga até falar com ele. | O golpista diz que o celular quebrou: se o filho não atender, a vítima fica sem saída. A Febraban manda não transferir até falar com a pessoa. |
| 4 | 11 | Alta | O prazo é de até oitenta dias. Não é garantido, então corre. | Dá pra pedir até oitenta dias depois do Pix. Não é garantido, então corre. | O prazo conta da data do Pix. Do jeito atual parece que o banco tem 80 dias para devolver. |
| 5 | 11, tela | Alta (vai com a 4) | ATÉ 80 DIAS | PEÇA ATÉ 80 DIAS DEPOIS DO PIX | Mesmo motivo. |
| 6 | 12 | Média | Porque um dia, no celular da sua mãe... | E hoje, no celular da sua mãe... | "Porque" não liga com "é prova". Assim emenda em "Chegou essa mensagem". |

**Atenção, `cenas.js` já foi escrito com as falas antigas.** Ele procura "Pausa", "O jeito", "E o que desmonta", "ligar pro" e "Porque um dia": atualizar junto com as trocas. Na cena da ligação o filho atende; a fala "Não atendeu?" pede ajuste na tela. Trocar também o cartaz ATÉ 80 DIAS.

## Afirmações conferidas

| Afirmação | Situação | Fonte aberta |
| --- | --- | --- |
| Número novo, foto do parente, desculpa com o app do banco e pedido de dinheiro | Confere | [Febraban 3823](https://portal.febraban.org.br/noticia/3823/pt-br/), [Febraban 4097](https://portal.febraban.org.br/noticia/4097/pt-br/) |
| A foto pode ser copiada | Confere: pegam em redes sociais | Febraban 3823 |
| Pressa é sinal | Confere: suspeitar de pedido urgente | Febraban 3823 |
| Conferir o nome de quem recebe | Confere como cuidado. Ser "a maior" armadilha é opinião nossa | [Guia do MED, Banco Central, v. 4.4](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Guia_MED.pdf), 4.2.3 |
| Ligar para o número antigo | Confere: o número já salvo na agenda, nunca o que mandou a mensagem | Febraban 3823 |
| Quem pede o MED | A vítima, no app ou no atendimento do seu banco. O banco também pode abrir | Guia do MED, 4.2.1 e 6 |
| Até 80 dias | Confere, contados do dia do Pix até a abertura do pedido | Guia do MED, 4.2.4, 6 e perguntas 10 e 11 |
| Não é garantido | Confere: depende da análise e de saldo na conta de quem recebeu | Guia do MED, 4.2.4, 6 e pergunta 13 |
| Correr ajuda | Confere: rapidez aumenta a chance de recuperar | Guia do MED, 4.2.2 e 4.2.4 |
| Guardar a conversa | Confere: salvar prints e registrar boletim de ocorrência | [Ministério da Justiça](https://www.gov.br/mj/pt-br/acesso-a-informacao/acoes-e-programas/sofri-um-golpe-e-agora/minha-conta-em-redes-socias-foi-invadida-ou-clonada) (a página trata de conta invadida ou clonada) |

## Outros pontos

- **Ensina o golpe?** Não. Mostra só a conversa e os sinais, sem ferramenta nem como obter dados. Não acrescentar isso na tela.
- **Ri da vítima?** Não.
- **Português falado:** natural, com os ajustes acima.
- **Pedido de inscrição:** não há.
- **Duração:** cerca de 180 palavras já com as trocas. Passar de 60 s é provável, mas só a voz pronta confirma. Mirar em 65 s ou mais.
- **Tela:** manter SIMULAÇÃO durante toda a conversa. Foto em desenho, sem marca de aplicativo ou banco.

## Não conferido

A página do Banco Central para o público sobre o MED não mostrou o texto (depende de JavaScript). Usei o guia oficial, que abriu. Vídeo e voz ainda não existem.

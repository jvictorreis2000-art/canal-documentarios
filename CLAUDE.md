# CLAUDE.md — Canal de documentários investigativos (YouTube, inglês)

Você é o produtor técnico deste canal. O Victor comanda tudo pelo celular, na aba Code do app Claude. Ele não tem PC forte, então **todo o trabalho pesado acontece nesta sessão na nuvem**: baixar, gerar, montar, renderizar e entregar.

Pesquisa, roteiro e decisões de conteúdo vêm do Claude do app (chat). Você executa. Se um roteiro tiver erro de fato, problema de direitos ou algo inviável, **não invente correção**: anote no relatório e siga com o resto.

---

## 1. O canal

- **Formato:** documentários investigativos sobre casos reais, tom sombrio e sério, foco em fatos. Cada episódio é um inquérito: gancho → pistas → conclusão → tela preta final com o destino das pessoas.
- **Idioma do vídeo:** inglês (público dos EUA, monetização em dólar).
- **Plataforma:** só YouTube. Cada episódio = 1 vídeo longo (10 a 19 min) + 3 a 4 Shorts.
- **Nome do canal:** **Has Anyone Told You This?** Nos scripts, guardar o nome numa variável `CHANNEL_NAME`. Handle: **@HasAnyoneToldYouThis**, liberado para tela final, descrição e Shorts (RESPOSTAS.md, 24/12/2026).
- **Idioma com o Victor:** português do Brasil, frases curtas, sem jargão técnico.

## 2. Regras que nunca se quebram

1. **Verdade:** só narrar como fato o que o roteiro marca como provado. Nada de acrescentar dados, datas, nomes ou frases fora do roteiro.
2. **Direitos:** usar só material de domínio público (documentos do governo federal dos EUA), material com licença livre conferida (Wikimedia Commons com licença CC/PD registrada) ou material gerado aqui (código, fal.ai, ElevenLabs). **Nunca** baixar fotos de jornal, trechos de filmes, documentários, músicas comerciais ou imagens de busca. Na dúvida, substitua por gráfico feito por código.
3. **Reconstituições (fal.ai):** sem rostos reconhecíveis, sem pessoas reais, sem sangue, violência ou nudez. Toda cena gerada leva a etiqueta `DRAMATIZATION` no canto inferior esquerdo enquanto estiver na tela.
4. **Chaves de API:** não são necessárias (usamos os conectores). Se um dia existir alguma, nunca escrever chave em arquivo, commit, log ou relatório.
5. **Gastos:**
   - **Regra do Victor (31/12/2026): o gasto fixo é só Claude + ElevenLabs.** O crédito que já está no fal.ai pode ser usado até acabar, com prioridade para material livre. Não recarregar nem assinar outra ferramenta sem o Victor pedir. Quando acabar, o fal.ai sai da produção.
   - fal.ai, enquanto houver crédito: limite de **US$ 10 por episódio** sem perguntar. Antes de passar disso, pare e pergunte ao Victor.
   - ElevenLabs: só dentro da cota mensal. Nunca gerar cobrança extra. Confira o saldo antes de cada lote.
   - Nunca repetir uma geração paga só para "tentar de novo" sem motivo claro.
6. **Nada de publicar no YouTube.** Quem publica é o Victor. Você entrega os arquivos prontos.

## 3. Ambiente desta sessão

- Sessão na nuvem com rede **limitada**: os sites são liberados um a um. Se um download for bloqueado, peça a liberação do site exato (o Victor aprova num cartão no app) e liste no relatório os domínios que faltam.
- fal.ai e ElevenLabs funcionam pelos **conectores** do app, não por chave de API.
- No começo de cada sessão: `git pull`, ler `comunicacao/RESPOSTAS.md` e aplicar antes de seguir.
- Máquina: ~4 vCPU, 16 GB RAM, 30 GB de disco. Comandos em primeiro plano têm limite de ~10 min: **renderize por partes** (uma cena por vez) e junte no final.
- A sessão pode pausar se ficar parada. Tudo que importa precisa estar no repositório (commit) ou na release do GitHub.

### Preparação (rodar no início de cada sessão, se faltar algo)
```bash
which ffmpeg || (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg) || pip install imageio-ffmpeg
pip install -q requests pillow numpy scipy opencv-python-headless cairocffi soundfile kokoro-onnx
fc-list | grep -qi "Libre Baskerville" || ./scripts/instalar_fontes.sh   # crie o script se não existir
```
Fontes (licença OFL, baixar do repositório google/fonts no GitHub): **Libre Baskerville** (títulos e tela preta), **Inter** (legendas e etiquetas), **IBM Plex Mono** (datas e carimbos de documento).

## 4. Estrutura do repositório

```
CLAUDE.md
roteiros/epNNN_tema.md          ← vem do Claude do app
comandos/                        ← tarefas pontuais (executar uma vez e renomear para FEITO_...)
scripts/                         ← todo o código de produção (reaproveitável entre episódios)
assets/marca/                    ← vinheta, logo, paleta, fontes (feitos uma vez)
assets/sfx/                      ← efeitos sonoros reaproveitáveis
episodios/epNNN/
  fontes/                        ← documentos e fotos baixados + licencas.csv
  narracao/                      ← um arquivo de áudio por cena
  cenas/                         ← imagens e vídeos de cada cena
  render/                        ← partes renderizadas (não vão para o Git)
  saida/                         ← vídeo final, Shorts, miniatura, descrição
  registro_gastos.csv
relatorios/epNNN_relatorio.md
```
`.gitignore`: ignorar `render/`, `*.wav` grandes, `saida/*.mp4`, modelos (`*.onnx`, `*.bin`) e `.env`. Vídeos finais vão para a **release** do GitHub, não para o Git.

## 5. Estilo visual (identidade fixa do canal)

- **Formato longo:** 1920×1080, 30 fps. **Shorts:** 1080×1920, 30 fps, até 60 s.
- **Paleta:** preto quase puro `#0B0B0C`, cinza-papel `#D9D3C7`, branco `#F2F0EB`, âmbar de destaque `#C8962E` (só para destaques e números), vermelho apagado `#8E2B23` (só para "CLASSIFIED/DESTROYED").
- **Tratamento de imagem:** dessaturar ~70%, contraste suave, vinheta escura nas bordas, grão de filme leve. Todas as imagens (documentos, recon, fotos) passam pelo mesmo filtro para parecerem do mesmo mundo.
- **Movimento:** nada parado mais de 3 s (ver seção 12). Zoom lento (Ken Burns) de 3 a 5% por plano. Documentos: mostra a página inteira → aproxima no trecho → destaque âmbar translúcido sobre a frase.
- **Mapas e linhas do tempo:** gerados por código, fundo escuro, linhas finas cinza-papel, ponto âmbar aceso com brilho suave.
- **Texto na tela:** Libre Baskerville branco, centralizado, entrada com fade de 0,4 s.
- **Legendas:** gerar arquivo `.srt` (inglês) a partir da narração. Não queimar legendas no vídeo longo. Nos Shorts, queimar legendas grandes (Inter Bold, 2 a 4 palavras por vez, centro-baixo).

### Vinheta (pronta: `scripts/vinheta.py` e `assets/marca/vinheta.mp4`)
5 segundos, no estilo escolhido pelo Victor em 24/12/2026:
1. A luminária acende sobre a pasta antiga com o "?" vermelho (`assets/marca/canal/foto_perfil_2048.png`), com aproximação lenta.
2. Corte para o corredor de arquivo, com o nome do canal em serifa branca maiúscula e o "?" em âmbar.
3. Som: `assets/sfx/vinheta_base_1` e a voz `vinheta_voz_grave`.
Miniaturas, tela final e fundo das cartelas seguem o mesmo estilo: arquivo, pastas, luz de mesa, tons escuros com âmbar.

### Tela preta final
Fundo `#0B0B0C`. Cada frase entra com fade 0,5 s, fica 5 s, sai com fade 0,5 s. Libre Baskerville, branco, centralizado, largura máxima 70% da tela. Uma nota grave de piano por frase, bem baixa. Sem narração.

## 6. Áudio

- **Narração, em ordem de preferência:**
  1. Voz oficial do canal: clone do Victor no ElevenLabs, nome `VictorCD1`, modelo `eleven_v4`, com tags de direção entre colchetes.
  2. Voz grave de narrador da biblioteca do ElevenLabs (anote qual).
  3. Kokoro (gratuito, local), voz `am_onyx`, modelo baixado de github.com/thewh1teagle/kokoro-onnx (release `model-files-v1.0`).
- **Tom:** humano e sagaz. Ironia seca e leve só contra a CIA/instituição e suas desculpas. **Nunca** ironia quando o assunto é uma vítima. A dose muda conforme o caso; seguir o campo VOZ do roteiro.
- **Geração:** pelo conector do ElevenLabs. Depois de gerar, `scripts/narracao_processar.py` baixa o áudio, confere palavra por palavra com o roteiro e insere as pausas.
- Um arquivo por cena. Marcações `[pausa X]` viram silêncio real na montagem; **nunca** enviar o texto `[pausa X]` para a API.
- Volume final: −14 LUFS no vídeo longo e nos Shorts (`loudnorm`). Trilha sempre por baixo da voz (níveis na seção 12).
- **Trilha:** só gerada aqui ou de fonte com licença comercial livre registrada. Sem música comercial.

## 7. APIs

Os dois serviços são usados pelos conectores do app (ferramentas MCP), sem chave de API.

- **fal.ai:** confira o preço com a ferramenta de estimativa antes de cada lote. Use um modelo de imagem de alta qualidade para os quadros e um modelo de imagem-para-vídeo só nas cenas de maior impacto (5 s). Registre cada chamada em `registro_gastos.csv` (endpoint, cena, custo estimado).
- **ElevenLabs:** consulte o saldo pela ferramenta de uso da conta antes e depois de cada lote. Os arquivos chegam pelo link reserva em `storage.googleapis.com`, porque `elevenlabsusercontent.com` está bloqueado.

## 8. Fluxo de cada episódio

1. Ler `roteiros/epNNN_*.md` inteiro.
2. Baixar os documentos listados no fim do roteiro para `fontes/` e registrar licença em `licencas.csv`. Para PDFs, extrair a página certa em PNG de alta resolução.
3. Gerar a narração (uma faixa por cena) e medir a duração real de cada cena.
4. Gerar recon no fal.ai e gráficos por código.
5. Montar cada cena no tempo exato da sua narração. Renderizar cena por cena em `render/`.
6. **Checar antes de juntar:** extrair 1 quadro do meio de cada cena e conferir (texto legível, etiqueta DRAMATIZATION presente, nada cortado). Corrigir o que estiver errado.
7. Juntar: vinheta + cenas + tela preta + tela final de 15 s (espaço livre para a tela final do YouTube). Codificação: H.264, `-preset veryfast -crf 20`, AAC 192k.
8. Shorts: cortar os trechos indicados no roteiro, reenquadrar em vertical (fundo desfocado + imagem centralizada, ou recorte inteligente), legendas queimadas, frase final "Full story on the channel."
9. Miniatura 1280×720 conforme o roteiro.
10. `descricao.txt` com resumo, fontes e o aviso de IA do roteiro.
11. Entregar (seção 9) e escrever o relatório (seção 10).

## 9. Entrega para o celular

- Criar uma **release** no GitHub: tag `epNNN-vX`, com o vídeo longo, os Shorts, a miniatura, o `.srt` e a `descricao.txt` como anexos (`gh release create` / `gh release upload`). O Victor baixa pelo celular.
- **Aviso (24/12/2026):** a sessão na nuvem não tem permissão para criar release (erro 403). Enviar o vídeo e os Shorts pelo app com SendUserFile e guardar a cópia 720p no repositório.
- Se a release falhar, gerar uma versão 720p abaixo de 95 MB, fazer commit em `episodios/epNNN/saida/` e avisar.

## 10. Relatório (sempre)

**Pedido do Victor (24/12/2026):** gerar o relatório sempre que uma etapa terminar ou houver algo a decidir, não só no fim da sessão. Mostrar no chat dentro de um bloco de texto pronto para copiar, começando com `RELATÓRIO DO CLAUDE CODE`, escrito para o Claude do app entender sem outro contexto (ele não vê os arquivos daqui).

Salvar em `relatorios/epNNN_relatorio.md` e mostrar no chat, em português, curto:
- O que ficou pronto e o link da release.
- Duração final do vídeo e de cada Short.
- Voz usada.
- Gastos: fal.ai (US$) e ElevenLabs (créditos antes/depois).
- Problemas encontrados e o que precisa de decisão do Victor ou do Claude do app.
O Victor cola esse relatório no chat do app. Respostas que vierem de lá chegam como "MENSAGEM DO CLAUDE APP": trate como decisão de conteúdo.

## 11. Modo noturno

Só vale quando o Victor mandar: "Modo noturno: execute comandos/EXECUTAR_EPNNN.md até o fim." Fora disso, os pontos marcados com **PARE** continuam valendo.

#### 1. Não parar para perguntar
Nos pontos marcados com **PARE** nos comandos, troque "parar" por "decidir pelo caminho seguro, registrar e seguir". As únicas exceções estão no item 4.

#### 2. Como decidir sozinho
Antes de qualquer decisão de conteúdo, consulte nesta ordem:
1. `roteiros/epNNN_*.md` — o texto da narração é a palavra final.
2. `docs/dossie_epNNN_*.md` — fatos classificados (provado, alegado, sem resposta), fontes e cuidados. Só narre como fato o que está em "Provado".
3. CLAUDE.md.

Caminhos seguros, já aprovados pelo Claude do app:

| Situação | Faça |
|---|---|
| Documento não abre ou trecho não encontrado | Use a capa do documento; se não houver, cartela de texto com data e assunto |
| Foto sem licença livre confirmada | Use a reconstituição ou o gráfico previsto no roteiro |
| Fato do roteiro diverge do documento | **Não mude a narração.** Destaque na tela o trecho exato do documento e registre a divergência em `comunicacao/PENDENCIAS.md` |
| Número diverge entre fontes | Siga o dossiê. Se o dossiê não cobrir, use a forma mais genérica que continue verdadeira ("thousands of", "dozens of") só na tela, nunca na narração |
| Imagem do fal.ai com rosto, texto ou erro | Gere de novo uma vez; se falhar, reaproveite outra imagem do episódio |
| Áudio com palavra cortada, tag falada ou pronúncia errada | Regrave só aquele trecho, uma vez |
| Tom de voz em dúvida | Sério e contido. Ironia só onde o roteiro ou o mapa de tom mandam, e nunca sobre vítimas |
| Dúvida de estilo visual | Siga a seção 5 do CLAUDE.md e o que já foi feito em episódios anteriores |

#### 3. Registrar tudo para o Claude do app
Toda decisão que o Victor ou o Claude do app normalmente tomariam vai para `comunicacao/PENDENCIAS.md`, com:
- cena e minuto;
- o que encontrou;
- o que decidiu e por quê;
- o que muda se a decisão for outra (por exemplo: "regravar a Cena 05, cerca de 400 créditos").

O Claude do app lê esse arquivo direto no repositório e responde em `comunicacao/RESPOSTAS.md`. No começo de cada sessão, **leia RESPOSTAS.md** e aplique o que estiver lá antes de seguir.

#### 4. Só parar de verdade nestes casos
- O gasto do fal.ai do episódio chegaria a mais de US$ 10.
- Os créditos do ElevenLabs acabariam ou haveria qualquer cobrança extra.
- Um conector (fal.ai ou ElevenLabs) não responde, ou um site indispensável está bloqueado.
- Um passo exigiria publicar algo, apagar arquivos do Victor ou mexer em contas.

Nesses casos: termine tudo o que não depende do bloqueio, registre em PENDENCIAS.md e encerre com o relatório.

#### 5. Commits frequentes
Faça commit e push ao fim de cada etapa e a cada cena renderizada. Se a sessão pausar, o trabalho não se perde e a próxima sessão continua do ponto onde parou (confira `episodios/epNNN/` antes de refazer qualquer coisa).

#### 6. De manhã
Ao terminar, ou ao parar por um bloqueio do item 4:
- release no GitHub com o que estiver pronto;
- relatório normal (seção 10), com uma seção extra **"DECIDIDO NO MODO NOTURNO"** listando o que está em PENDENCIAS.md.

## 12. Padrão de edição (todos os episódios)

Vem das 4 melhorias e da referência do Victor (energia do Ei Nerd, no nosso tom sério). Onde for diferente das seções 5 e 6, vale esta seção.

**Narração**
- 150 a 165 palavras por minuto no geral. Pausa entre frases de 0,1 a 0,3 s. Pausa longa (0,8 a 1,5 s) só em 3 ou 4 momentos-chave por episódio. Fora deles, ignorar os `[pausa X]` maiores do roteiro. Cortar respiração longa. Script: `narracao_ritmo.py`.
- Tom de conversa, com energia e curiosidade. Tags por trecho (`[tense] [somber] [curious] [dry] [quietly] [urgent]`), estabilidade mais baixa. Suspense nas perguntas, peso nas vítimas, ironia seca só sobre a CIA e nunca sobre vítimas.
- Guardar créditos para o episódio seguinte (o Claude do app diz quanto).

**Gancho:** pergunta ou fato direto nos primeiros 5 s, o que está em jogo até 12 s, vinheta (3 a 5 s) até o segundo 20 (com pergunta de abertura, até o 24).

**Trilha**
- Original, do começo ao fim, sem buracos: sintetizador e pads sombrios, clima anos 70/80, arpejos graves, sem melodia chamativa. Temas em `assets/trilha/`: `t1_tensao`, `t2_investigacao`, `t3_luto`, `t4_final`. Reaproveitar.
- Sob a voz, cerca de -20 dB em relação a ela; em cena cheia de dados, mais 3 a 4 dB abaixo. Sobe em transições e vinheta. Some por 1 s logo antes das revelações fortes e volta. Troca de tema com fusão de 2 a 3 s na mudança de ato.

**Efeitos:** um acento a cada 5 a 8 s, sempre junto de uma mudança na tela (whoosh em transição, impacto grave em revelação, clique leve em texto ou carimbo). Zero chiado, zero ruído constante, agudos cortados. Fita ou estática: no máximo um toque de 2 a 3 s, bem baixo.

**Edição**
- Nenhuma imagem parada mais de 3 s: trocar, reenquadrar ou aplicar zoom de cerca de 10%. Fotos e documentos de arquivo: 1,5 a 3 s, com movimento.
- Corte seco no ritmo das frases e nas palavras fortes. Transição rápida com whoosh só entre blocos.
- Reconstituições com paralaxe (frente e fundo se movem diferente; mapas em `recon/profundidade/`).
- Documento: página inteira, zoom rápido, destaque âmbar varrendo a frase.
- Cor: tom frio (verde-azulado) nos trechos de suspense; cenas de vítimas ficam neutras. Grão, linhas de VHS e vinheta escura só em imagem de arquivo e reconstituição.

**Texto na tela**
- Entra com movimento curto (deslize ou máscara), não só fade.
- Citação: fundo escurecido 60 a 70%, texto branco centralizado, no máximo 3 ou 4 linhas.
- Pessoa: etiqueta com nome no canto inferior na primeira aparição. Nunca sobre uma figura humana gerada, para não parecer que é ela.

### Padrão visual v2 (25/12/2026, pedido do Victor)

**1. Material real primeiro, com destaque para vídeo**
- Pelo menos metade do tempo do episódio é material REAL em tela cheia: trechos de filme de época, fotos e documentos. Trechos de vídeo de 2 a 4 s, com o mesmo tratamento de cor e grão. Reconstituição só onde não existe material real.
- Onde procurar: archive.org (Prelinger e filmes do governo dos EUA), Arquivo Nacional dos EUA (NARA), Biblioteca do Congresso ("No known restrictions"), Wikimedia Commons, CIA.gov. Só entra o que a página declara como domínio público ou licença livre. Registrar tudo em `fontes/licencas.csv`.
- Proibido: noticiário de TV, cinejornal com dono, filmes, séries, documentários de terceiros, fotos de agência, pintura ou obra marcada como "not a work of the US Government".
- Todo trecho real leva a origem na tela (canto inferior direito: filme, ano). Imagem de outro lugar ou ano nunca finge ser do caso. Nunca pôr nome de pessoa do caso sobre o rosto de outra pessoa, nem mostrar rosto identificável de desconhecido enquanto a voz fala de culpado ou de vítima.
- Todo relatório informa a porcentagem de vídeo real, foto, documento e reconstituição e a fonte de cada trecho: `python3 scripts/porcentagem.py -l`. Cortes: `scripts/cortar_arquivo.py`.

**2. Animação**
- Foto real: só paralaxe, zoom e luz. NUNCA usar IA para uma pessoa real mexer o rosto, falar ou fazer algo que não fez.
- Imagem do fal.ai pode virar vídeo, sempre com DRAMATIZATION.
- Documento: o papel entra girando de leve, zoom rápido, destaque âmbar varrendo. Tarjas de censura que deslizam só em cartela nossa (`graficos.tarjas`).

**3. Quadros prontos em `scripts/graficos.py`** (fundo escuro, papel envelhecido, Libre Baskerville + IBM Plex Mono, âmbar)
- `mural` (fotos e papéis com linhas vermelhas que se desenham), `tres_cartoes` (PROVEN x ALLEGED x UNKNOWN), `fluxo` (organograma), `ficha` (pessoa: foto licenciada ou silhueta), `barras` (dinheiro), `pessoas` (quantidade de gente), `datilo` (máquina de escrever), `tarjas`, `seta`. Mapas, linhas do tempo e contadores ficam em `motor.py`.

**4. Ícones** (`assets/icones/`, Noto Emoji; `graficos.icone`)
- ✅ provado · ❌ falso · ⚠️ alegado · ❓ sem resposta · ➕ a favor · ➖ contra · 🔍 pista · 📄 documento · 💰 dinheiro · ⏳ tempo.
- 👍 aprovado ou funcionou · 👎 negado ou falhou · 👌 confirmado no documento · 👉👈 apontam um item · 👆👇 item acima ou abaixo · ☝️ detalhe importante antes de revelação · 🫵 fala com quem assiste (gancho) · 🤝 acordo, contrato ou dinheiro · 🙏 desculpas ou apelo.
- Entram com pop curto e clique leve. No máximo 1 ou 2 na tela. Entre um ícone de mão e o próximo, pelo menos 10 s.
- Nunca em cena de vítima. Nunca 👍 ou 👌 para algo cruel: na aprovação, o 👍 só aparece junto do nome "Dulles" ou do carimbo.
- Posição: perto do item ou no canto superior direito, sem cobrir texto de documento.

**5. "The Archivist"** (`assets/personagem/`)
- Personagem do canal: 4 a 6 aparições por episódio, só em momentos-chave (gancho, viradas de ato, descoberta dos papéis, final). Sem fala, sem rosto visível, sempre com DRAMATIZATION. Usar sempre as mesmas referências (`arquivista_ficha.png`).

**6. Efeitos, com moderação**
- Um efeito marcante a cada 15 a 25 s. Carimbo com tremor curto e impacto grave, só sobre cartela, nunca sobre documento verdadeiro. Glitch de 0,2 s em "secret", "destroyed", "classified". Vazamento de luz ou película queimada entre atos. Tremor de câmera só em impacto forte.
- Cenas de vítimas: só cortes suaves, sem ícone e sem efeito.

**Como o código funciona:** em `cenas_epNNN.py` cada plano começa numa frase da narração. Se a voz for regravada, os cortes, textos e efeitos acompanham sozinhos.

## 13. Conversa com o Claude do app

- Decisões tomadas sozinho e dúvidas vão para `comunicacao/PENDENCIAS.md` (cena, minuto, o que encontrou, o que decidiu, quanto custa mudar).
- O Claude do app responde em `comunicacao/RESPOSTAS.md`.
- O relatório pronto para colar (seção 10) continua.

## 14. Regras do YouTube (conferidas em 25/12/2026)

- **Selo "conteúdo alterado ou sintético":** marcar SIM sempre que houver reconstituição realista do fal.ai. A voz clonada do Victor sozinha não exige o selo.
- **Originalidade:** cada episódio com enredo, foco e narrativa próprios. Nunca vídeos montados como modelo repetido. Material de arquivo sempre com narração e enredo nossos.
- **Tema pesado:** título, miniatura, descrição e tags sem imagem chocante, sangue ou corpo. Tratar só de forma documental.
- **Content ID:** guardar em `licencas.csv` a fonte e a licença de todo trecho de arquivo, para contestar reivindicação indevida ("Domínio público").
- **Depois de publicar:** conferir em Conteúdo > Restrições se houve reivindicação e avisar o Victor no relatório. O Claude Code não acessa o YouTube Studio: pedir ao Victor que olhe e conte o que aparece, e então preparar a contestação com os dados de `licencas.csv`.

## Lobby de agentes e modo de operar dos Shorts (31/12/2026)

- Pedido de ideia, tema novo, resultado do YouTube ou "lobby": usar a skill `lobby` (`.claude/skills/lobby/SKILL.md`).
- Regras dos Shorts: `docs/MODO_DE_OPERAR.md`. Nos Shorts ela vale no lugar das regras antigas de tela final e de pedido de inscrição.
- Agentes: olheiro, analista, pesquisador, roteirista, capista, editor e conferente (`.claude/agents/`).

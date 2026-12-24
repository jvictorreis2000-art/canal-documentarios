# CLAUDE.md — Canal de documentários investigativos (YouTube, inglês)

Você é o produtor técnico deste canal. O Victor comanda tudo pelo celular, na aba Code do app Claude. Ele não tem PC forte, então **todo o trabalho pesado acontece nesta sessão na nuvem**: baixar, gerar, montar, renderizar e entregar.

Pesquisa, roteiro e decisões de conteúdo vêm do Claude do app (chat). Você executa. Se um roteiro tiver erro de fato, problema de direitos ou algo inviável, **não invente correção**: anote no relatório e siga com o resto.

---

## 1. O canal

- **Formato:** documentários investigativos sobre casos reais, tom sombrio e sério, foco em fatos. Cada episódio é um inquérito: gancho → pistas → conclusão → tela preta final com o destino das pessoas.
- **Idioma do vídeo:** inglês (público dos EUA, monetização em dólar).
- **Plataforma:** só YouTube. Cada episódio = 1 vídeo longo (11 a 19 min) + 3 a 4 Shorts.
- **Nome do canal:** a confirmar (candidatos: "Has Anyone Told You This?" / "Did They Ever Tell You?"). Até lá, use `CHANNEL_NAME` como texto provisório.
- **Idioma com o Victor:** português do Brasil, frases curtas, sem jargão técnico.

## 2. Regras que nunca se quebram

1. **Verdade:** só narrar como fato o que o roteiro marca como provado. Nada de acrescentar dados, datas, nomes ou frases fora do roteiro.
2. **Direitos:** usar só material de domínio público (documentos do governo federal dos EUA), material com licença livre conferida (Wikimedia Commons com licença CC/PD registrada) ou material gerado aqui (código, fal.ai, ElevenLabs). **Nunca** baixar fotos de jornal, trechos de filmes, documentários, músicas comerciais ou imagens de busca. Na dúvida, substitua por gráfico feito por código.
3. **Reconstituições (fal.ai):** sem rostos reconhecíveis, sem pessoas reais, sem sangue, violência ou nudez. Toda cena gerada leva a etiqueta `DRAMATIZATION` no canto inferior esquerdo enquanto estiver na tela.
4. **Chaves de API:** só por variável de ambiente (`FAL_KEY`, `ELEVENLABS_API_KEY`). Nunca escrever chave em arquivo, commit, log ou relatório.
5. **Gastos:**
   - fal.ai: liberado. Limite de **US$ 10 por episódio** sem perguntar. Antes de passar disso, pare e pergunte ao Victor.
   - ElevenLabs: só dentro da cota mensal. Nunca gerar cobrança extra. Confira o saldo antes de cada lote.
   - Nunca repetir uma geração paga só para "tentar de novo" sem motivo claro.
6. **Nada de publicar no YouTube.** Quem publica é o Victor. Você entrega os arquivos prontos.

## 3. Ambiente desta sessão

- Sessão na nuvem com rede **Full**. Se um download falhar por bloqueio de rede, avise no relatório: o Victor precisa mudar o ambiente para Full.
- Máquina: ~4 vCPU, 16 GB RAM, 30 GB de disco. Comandos em primeiro plano têm limite de ~10 min: **renderize por partes** (uma cena por vez) e junte no final.
- A sessão pode pausar se ficar parada. Tudo que importa precisa estar no repositório (commit) ou na release do GitHub.

### Preparação (rodar no início de cada sessão, se faltar algo)
```bash
which ffmpeg || (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg) || pip install imageio-ffmpeg
pip install -q requests pillow numpy opencv-python-headless cairocffi soundfile kokoro-onnx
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
- **Movimento:** nada parado mais de 4 s. Zoom lento (Ken Burns) de 3 a 5% por plano. Documentos: mostra a página inteira → aproxima no trecho → destaque âmbar translúcido sobre a frase.
- **Mapas e linhas do tempo:** gerados por código, fundo escuro, linhas finas cinza-papel, ponto âmbar aceso com brilho suave.
- **Texto na tela:** Libre Baskerville branco, centralizado, entrada com fade de 0,4 s.
- **Legendas:** gerar arquivo `.srt` (inglês) a partir da narração. Não queimar legendas no vídeo longo. Nos Shorts, queimar legendas grandes (Inter Bold, 2 a 4 palavras por vez, centro-baixo).

### Vinheta (fazer uma vez, salvar em `assets/marca/`)
4 a 5 s, com o clima de abertura de documentário de natureza/história (inspiração National Geographic), **sem copiar** a moldura amarela nem nada da marca deles:
1. Mapa-múndi escuro de linhas finas, câmera aproximando devagar.
2. Uma linha âmbar traça um caminho entre dois pontos.
3. Corte para papel envelhecido; o nome do canal surge em Libre Baskerville, com um carimbo sutil em IBM Plex Mono embaixo ("CASE FILE").
4. Som: `assets/sfx/vinheta_base` (ElevenLabs) ou, se não existir, drone grave + impacto suave.

### Tela preta final
Fundo `#0B0B0C`. Cada frase entra com fade 0,5 s, fica 5 s, sai com fade 0,5 s. Libre Baskerville, branco, centralizado, largura máxima 70% da tela. Uma nota grave de piano por frase, bem baixa. Sem narração.

## 6. Áudio

- **Narração, em ordem de preferência:**
  1. Voz oficial do canal: clone do Victor no ElevenLabs, nome `VictorCD1`, modelo `eleven_v4`, com tags de direção entre colchetes.
  2. Voz grave de narrador da biblioteca do ElevenLabs (anote qual).
  3. Kokoro (gratuito, local), voz `am_onyx`, modelo baixado de github.com/thewh1teagle/kokoro-onnx (release `model-files-v1.0`).
- **Tom:** humano e sagaz. Ironia seca e leve só contra a CIA/instituição e suas desculpas. **Nunca** ironia quando o assunto é uma vítima. A dose muda conforme o caso; seguir o campo VOZ do roteiro.
- Um arquivo por cena. Marcações `[pausa X]` viram silêncio real na montagem; **nunca** enviar o texto `[pausa X]` para a API.
- Volume final: −14 LUFS no vídeo longo e nos Shorts (`loudnorm`). Trilha sempre por baixo da voz (ducking de −12 dB quando há narração).
- **Trilha:** só gerada aqui ou de fonte com licença comercial livre registrada. Sem música comercial.

## 7. APIs

- **fal.ai:** REST com `Authorization: Key $FAL_KEY`, fila em `https://queue.fal.run/<endpoint_id>`. Consulte a documentação e os preços atuais em fal.ai antes de escolher o modelo. Use um modelo de imagem de alta qualidade para os quadros e um modelo de imagem-para-vídeo só nas cenas de maior impacto (5 s). Registre cada chamada em `registro_gastos.csv` (endpoint, cena, custo estimado).
- **ElevenLabs:** REST com `xi-api-key: $ELEVENLABS_API_KEY`. Saldo em `GET https://api.elevenlabs.io/v1/user/subscription`.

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

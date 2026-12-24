# EXECUTAR EP001 — MKUltra (do zero ao vídeo pronto)

Siga o `CLAUDE.md`. Roteiro: `roteiros/ep001_mkultra.md`. Trabalhe em etapas, faça commit ao fim de cada uma e só pare para perguntar ao Victor nos pontos marcados com **PARE**.

## Etapa 0 — Preparação
- [ ] Rodar a preparação da seção 3 do CLAUDE.md (ffmpeg, pacotes, fontes).
- [ ] Criar a estrutura de pastas da seção 4 e o `.gitignore`.
- [ ] Conferir se `FAL_KEY` e `ELEVENLABS_API_KEY` existem (só se existem, sem mostrar o valor). Se faltar alguma, **PARE** e explique ao Victor, em passos simples, como colocar nas variáveis de ambiente da sessão.
- [ ] Testar a rede baixando um documento da lista do roteiro. Se for bloqueado, **PARE** e peça para mudar o ambiente para acesso Full.

## Etapa 1 — Créditos do ElevenLabs (uso único)
- [ ] Executar `comandos/COMANDO_UNICO_gastar_creditos_elevenlabs.md`.
- [ ] Na Etapa 1 dele (clone da voz): procure na conta uma voz chamada `Victor - Narrator EN`. Se não existir, **não espere**: use a melhor voz grave de narrador masculino da biblioteca, anote o nome e siga. A narração pode ser refeita depois com o clone, no mês seguinte.
- [ ] Salvar narração em `episodios/ep001/narracao/` e efeitos em `assets/sfx/`.

## Etapa 2 — Documentos (domínio público)
Baixar para `episodios/ep001/fontes/` os links do fim do roteiro. Para cada um, extrair em PNG (300 dpi) a página com o trecho citado na cena:
- Cena 01 e 16: relatório da destruição dos arquivos (procurar "30 January 1973").
- Cena 02 e 18: capa da audiência de 3 ago 1977.
- Cena 05: memorando do Subprojeto 8 (9 jun 1953).
- Cena 08: pedido de desculpas de Ford e a lei com "$187,500".
- Cena 12: trecho de Kennedy sobre dependentes de heroína.
- Cena 16: frase do relatório de 1963 "Present practice is to maintain no records..." (está na audiência de 1977; procurar no PDF).
- Cena 17: carta de Turner ("seven boxes").
- Cena 18: parecer do DOJ ("destruction of records").
Se um trecho não for encontrado, use a página de capa do documento e anote no relatório.
**Fotos:** só usar com licença livre conferida (Wikimedia Commons). Se não achar com segurança, use a recon ou gráfico previsto no roteiro.

## Etapa 3 — Reconstituições no fal.ai (até US$ 10)
Estilo comum a TODOS os prompts (adicionar ao fim de cada um):
`, 1950s archival look, cinematic still, 35mm film grain, desaturated, low-key lighting, deep shadows, muted amber highlights, no people's faces visible, no text, no logos, photorealistic, 16:9`

| ID | Cena | Prompt base | Movimento (imagem→vídeo 5 s) |
|---|---|---|---|
| R01 | 01 | long corridor of a government records center at night, metal shelves with cardboard file boxes, flickering fluorescent light | sim: câmera avança devagar |
| R02 | 01 | gloved hands carrying a cardboard file box away from a shelf, seen from the side, faces out of frame | sim |
| R03 | 02 | a single dusty cardboard box forgotten on a different shelf, side light | não |
| R04 | 06 | small wooden lakeside cabin in autumn at dusk, Maryland woods, warm window light | não |
| R05 | 06 | close-up of liquor being poured into glasses on a rustic wooden table, only hands visible | sim |
| R06 | 07 | facade of a large 1950s Manhattan hotel at night, light rain, one lit window high up | sim: chuva |
| R07 | 07 | sheer curtain moving in front of an open hotel window at night, empty room | sim: cortina |
| R08 | 09 | cemetery at dawn with thick fog, blurred unreadable headstones | não |
| R09 | 10 | empty 1950s apartment living room, table lamp glow, large mirror on the wall | não |
| R10 | 10 | dark adjacent room with a chair facing a two-way mirror, seen from behind, empty | não |
| R11 | 11 | 1950s San Francisco street at night, blurred neon signs, wet pavement | sim |
| R12 | 11 | close-up of a glass on a bar counter, a drop falling into it, shallow depth of field | não |
| R13 | 13 | grey stone mansion on a hill in Montreal, autumn, overcast sky (generic, not a real building) | não |
| R14 | 14 | old hospital room with an empty iron bed and white sheets, cold window light | não |
| R15 | 14 | reel-to-reel tape recorder spinning on a hospital side table | sim: fitas girando |
| R16 | 17 | hands opening a dusty cardboard box full of old financial folders and receipts | não |
| R17 | 19 | the same records corridor as R01, now empty, light flickering | sim |

- Gere primeiro todas as imagens (1 variação cada). Escolha as boas, e só então gere os vídeos das marcadas com "sim".
- Se uma imagem vier com rosto reconhecível, texto legível ou algo estranho, gere de novo **uma vez**. Se falhar de novo, use outra imagem do episódio.
- Registrar tudo em `registro_gastos.csv`. Ao chegar em US$ 10, **PARE** e pergunte.

## Etapa 4 — Gráficos por código
- Mapas: mundo (EUA × URSS), Maryland/Deep Creek, Maryland → Nova York, Nova York e San Francisco, Montreal.
- Linha do tempo única, reaproveitada em várias cenas (1953 → 1963 → 1964 → 1973 → 1975 → 1977 → 2026).
- Contadores: "150+ subprojects", "30 → 86 institutions".
- Cartelas de texto de todas as cenas (`TEXTO:` no roteiro).
- Vinheta do canal (seção 5 do CLAUDE.md), salva em `assets/marca/` para os próximos episódios.

## Etapa 5 — Montagem e render
- Montar cena por cena no tempo da narração real; aplicar o tratamento visual comum; etiqueta DRAMATIZATION nas recon.
- Conferir 1 quadro do meio de cada cena antes de juntar.
- Juntar tudo, `loudnorm` −14 LUFS, H.264 veryfast CRF 20.
- Gerar `.srt`.

## Etapa 6 — Shorts, miniatura, descrição
- 4 Shorts conforme o roteiro (vertical, legendas queimadas, até 60 s).
- Miniatura: as 3 opções de título do roteiro viram 3 miniaturas; o Victor escolhe.
- `descricao.txt` com fontes e aviso de IA.

## Etapa 7 — Entrega
- Release `ep001-v1` no GitHub com todos os arquivos.
- Relatório da seção 10 do CLAUDE.md.
- Renomear este arquivo para `FEITO_EXECUTAR_EP001.md` e fazer commit.

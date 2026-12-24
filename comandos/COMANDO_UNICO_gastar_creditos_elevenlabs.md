# COMANDO ÚNICO — Usar todos os créditos do ElevenLabs antes de 10/01/2027

> **Uso único.** Execute este arquivo uma vez só. Quando terminar, ou quando os créditos acabarem, renomeie o arquivo para `FEITO_COMANDO_UNICO_gastar_creditos_elevenlabs.md` e volte ao fluxo normal do canal. Não transforme isto em regra do CLAUDE.md.

## Situação em 22/12/2026

- Plano: ElevenLabs Starter
- Usado: 13.271 de 40.000 créditos → **restam cerca de 26.700**
- A cota renova em **10/01/2027**. O que sobrar até lá se perde.
- O Victor autorizou gastar **até o limite da cota mensal, desta vez**.

## Regras de segurança (obrigatórias)

1. **Nunca passar da cota.** Antes de cada etapa, consulte o saldo pela API (`GET /v1/user/subscription`: `character_limit - character_count`). Se o saldo for menor que o custo estimado da etapa, pule para a próxima etapa que caiba. Pare quando sobrarem menos de 300 créditos.
2. **Nada de cobrança extra.** Se a API indicar qualquer uso além da cota ou cobrança adicional, pare na hora e avise o Victor no relatório.
3. **Chave da API** só no arquivo `.env` (`ELEVENLABS_API_KEY=...`). Nunca no código, no Git ou no relatório.
4. **Nunca repetir uma geração só para "tentar de novo"** sem motivo: cada chamada gasta créditos. Só refaça um trecho se o áudio vier com erro claro (palavra cortada, ruído, pronúncia errada).
5. Salve a narração em `episodios/ep001/narracao/` e os efeitos em `assets/sfx/`. Registre cada geração em `episodios/ep001/registro_gastos.csv` (arquivo, etapa, texto ou descrição, créditos gastos, data).

## Ordem de prioridade

Execute na ordem. Cada etapa só começa depois de conferir o saldo.

### Etapa 1 — Clonar a voz do Victor (sem custo de créditos)
- Peça ao Victor 1 a 3 gravações limpas, de 30 s a 2 min no total, lendo em inglês no tom do canal (grave, calmo, com peso). Dicas: quarto com roupas ou cortinas, celular a um palmo da boca, sem ventilador ou TV.
- Crie um clone instantâneo (Instant Voice Clone) com o nome `Victor - Narrator EN`.
- Teste com uma frase curta da Cena 01 (cerca de 150 créditos). Se o Victor aprovar, siga. Se não, use a melhor voz grave de narrador da biblioteca do ElevenLabs e anote qual foi.

### Etapa 2 — Narração completa do EP001 (cerca de 8.900 créditos)
- Fonte: `roteiros/ep001_mkultra.md`, campo **NARRAÇÃO** de cada cena.
- Gere **uma faixa por cena** (`ep001_cena01.mp3` ... `ep001_cena19.mp3`). Isso facilita refazer só um trecho.
- Converta as marcações `[pausa X]` em silêncio real na montagem; não envie o texto `[pausa X]` para a API.
- Modelo: o de maior qualidade e expressividade disponível no plano para narração em inglês. Estabilidade média-baixa, para soar humano e não robótico.
- Esta faixa é o **plano A** do EP001. A versão do programa de voz do Victor vira comparação: o Victor escolhe a melhor.

### Etapa 3 — Ganchos dos Shorts (cerca de 1.500 créditos)
- Para cada um dos 4 Shorts do roteiro, grave uma frase de abertura curta e forte, de até 10 s, em 2 variações cada.
- Exemplos de ponto de partida (o Code pode ajustar, sem inventar fatos fora do dossiê):
  - "In 1973, the CIA tried to erase a secret. They missed a few boxes."
  - "This scientist was drugged by the CIA. Nine days later, he was dead."
  - "They went to a hospital for help. They came out without their memories."
  - "No one was ever charged for MKUltra. Here's why."

### Etapa 4 — Biblioteca de efeitos sonoros do canal (até 9.000 créditos)
Efeitos reaproveitados em **todos** os episódios. Gere com a ferramenta de efeitos sonoros do ElevenLabs, 2 variações de cada, salvando em `assets/sfx/`:

| Arquivo | Descrição para gerar | Duração |
|---|---|---|
| `drone_grave` | low ominous documentary drone, dark ambient, seamless | 20 s |
| `papel_estalo` | single sharp paper crinkle, close mic | 2 s |
| `papel_folhear` | flipping through old documents in a quiet archive | 5 s |
| `caixa_arrastar` | cardboard box dragged across a metal shelf | 3 s |
| `fita_chiado` | reel-to-reel tape hiss and soft mechanical whir, loop | 15 s |
| `maquina_escrever` | old typewriter typing a short line, then carriage return | 5 s |
| `cidade_noite_1950` | distant 1950s city at night, light rain, faint traffic | 20 s |
| `corredor_hospital` | empty old hospital corridor, faint echo, distant door | 15 s |
| `floresta_noite` | quiet forest at night by a lake, crickets, very soft | 15 s |
| `impacto_grave` | deep cinematic impact hit, documentary, no music | 3 s |
| `riser_tensao` | slow tension riser ending in silence | 6 s |
| `whoosh_transicao` | soft dark whoosh for scene transition | 2 s |
| `piano_nota_grave` | single low piano note with long natural decay | 6 s |
| `telefone_antigo` | 1950s rotary phone line click and faint dial tone | 3 s |
| `vinheta_base` | cinematic documentary logo sting, deep brass swell and soft timpani, 5 seconds, original | 5 s |

### Etapa 5 — Voz da vinheta (cerca de 300 créditos)
- Com a voz da Etapa 1, grave o nome do canal (nome definitivo a confirmar com o Victor), em 3 tons: grave e lento, sussurrado, firme.

### Etapa 6 — Sobra (o que restar acima de 300 créditos)
- Use em mais variações das Etapas 3 e 4, na ordem: `drone_grave`, `impacto_grave`, `riser_tensao`, `whoosh_transicao`.
- **Não** gere narração de episódios futuros: os roteiros ainda não existem e não podem ser inventados.

## Relatório final (colar no chat do app)

Ao terminar, gere um relatório com:
- Saldo inicial e final de créditos.
- O que foi gerado em cada etapa (quantidade de arquivos e créditos gastos).
- Qual voz foi usada na narração do EP001 (clone do Victor ou voz da biblioteca, com o nome).
- Trechos que precisaram ser refeitos e por quê.
- Confirmação de que não houve nenhuma cobrança além da cota.

Depois do relatório, renomeie este arquivo para `FEITO_...` e siga o plano normal do canal.

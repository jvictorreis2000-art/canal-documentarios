# MODO NOTURNO — produzir sem o Victor acordado

O Victor quer deixar a produção rodando enquanto dorme. Nesse modo **ninguém responde perguntas**: nem o Victor, nem o Claude do app. Você trabalha até o fim e decide sozinho, seguindo as regras abaixo.

**Primeira coisa a fazer:** copie a seção "Regras do modo noturno" para o CLAUDE.md, como seção 11, e faça commit. A partir daí ela vale para todos os episódios.

## Como começa

O Victor manda, antes de dormir:

> Modo noturno: execute comandos/EXECUTAR_EPNNN.md até o fim.

## Regras do modo noturno

### 1. Não parar para perguntar
Nos pontos marcados com **PARE** nos comandos, troque "parar" por "decidir pelo caminho seguro, registrar e seguir". As únicas exceções estão no item 4.

### 2. Como decidir sozinho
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

### 3. Registrar tudo para o Claude do app
Toda decisão que o Victor ou o Claude do app normalmente tomariam vai para `comunicacao/PENDENCIAS.md`, com:
- cena e minuto;
- o que encontrou;
- o que decidiu e por quê;
- o que muda se a decisão for outra (por exemplo: "regravar a Cena 05, cerca de 400 créditos").

O Claude do app lê esse arquivo direto no repositório e responde em `comunicacao/RESPOSTAS.md`. No começo de cada sessão, **leia RESPOSTAS.md** e aplique o que estiver lá antes de seguir.

### 4. Só parar de verdade nestes casos
- O gasto do fal.ai do episódio chegaria a mais de US$ 10.
- Os créditos do ElevenLabs acabariam ou haveria qualquer cobrança extra.
- Falta uma chave de API ou a rede está bloqueada.
- Um passo exigiria publicar algo, apagar arquivos do Victor ou mexer em contas.

Nesses casos: termine tudo o que não depende do bloqueio, registre em PENDENCIAS.md e encerre com o relatório.

### 5. Commits frequentes
Faça commit e push ao fim de cada etapa e a cada cena renderizada. Se a sessão pausar, o trabalho não se perde e a próxima sessão continua do ponto onde parou (confira `episodios/epNNN/` antes de refazer qualquer coisa).

### 6. De manhã
Ao terminar, ou ao parar por um bloqueio do item 4:
- release no GitHub com o que estiver pronto;
- relatório normal (seção 10), com uma seção extra **"DECIDIDO NO MODO NOTURNO"** listando o que está em PENDENCIAS.md.

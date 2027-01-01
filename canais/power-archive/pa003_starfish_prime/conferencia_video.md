# PA003 · conferência do vídeo `pa003_bomba_v1.mp4` (31/12/2026)

**Resultado: reprovado na 1ª versão; os 4 pontos obrigatórios foram corrigidos pelo Gerente em 01/01/2027 e o vídeo foi refeito (não houve 2ª conferência do Fiscal).** O resto passou.

## Obrigatório
1. **62,7 a 63,3 s (Editor): luz falsa sobre filme real.** Um brilho dourado feito por código foi pintado sobre o céu de Mauna Loa, com o crédito "U.S. GOVERNMENT FILM, 1962". No filme real, o céu fica escuro e o clarão estoura de uma vez. Contradiz a descrição ("The sky you see is real") e enfraquece o selo de IA "NÃO". **Correção:** tirar o brilho (`brilho_` em `rebobina`) e deixar o filme como é; o golpe no quadro 1 já faz a emenda.
2. **33,5 a 34,2 s (Editor): clarão no lugar errado.** No desenho, a bomba estoura a noroeste do Havaí, perto de 27° N. A Ilha Johnston fica a sudoeste do Havaí (cerca de 17° N). **Correção:** em `encontro`, baixar o clarão de y=900 para cerca de y=1015, com x perto de 568.
3. **53,4 a 54,7 s (Editor): foguete saindo do lugar errado.** A linha do teste cancelado nasce junto ao Alasca e ao Ártico; o teste era da Ilha Johnston. **Correção:** girar a Terra para o Pacífico central ficar na base da linha, ou usar o horizonte sem continentes da cena de 19,8 s.
4. **publicacao.txt (Editor): ano errado.** "NASA Technical Note D-1687 (1962)" deve ser **(1963)**: a ficha do documento traz abril de 1963. Corrigir também em `fontes/licencas.csv`.

## Opcional
- **32,4 a 32,7 s:** "TRAAC" encosta em "ILLUSTRATION". Mostrar o nome um pouco depois.
- **44 a 47,6 s:** "PLANNED" e "RECEIVED" ficam colados na legenda. Subir o gráfico um pouco.
- **3,2 a 4,8 s:** a Lua encosta no crédito do filme; ainda se lê.
- **9,0 a 10,9 s:** a ilha está muito ampliada e quase não se reconhece. Abrir o quadro ou pôr "JOHNSTON ISLAND".
- **Créditos e ILLUSTRATION:** letra pequena para celular.
- **Descrição, "The radiation did not.":** mais exato, "The radiation lingered for years."
- **Descrição, fontes:** falta a que sustenta "lingers for years" (NASA 1973 e 2003) e o título do relatório da DTRA de 2010.

## Conferido
- **Fala:** a lista de palavras da narração bate com o roteiro.
- **Números e datas:** JULY 1962; SINCE SEPT 1961; 1.4 megatons; o contador só corre até 250 MILES (82 e 230 são passagem); 9 e 10 de julho; ABOUT 100x só para o sistema de comando do Telstar, na escala certa; JUL 1962 a FEB 1963 (SEP 1962 é passagem); 1962 a 1967 (a NASA fala em cinco anos de domínio).
- **Nomes:** TRAAC, ARIEL 1, TRANSIT 4B e TELSTAR certos. HAWAII, SAMOA e TONGA nos trechos certos do filme.
- **Filme:** o trecho não identificado (31:28 a 31:44) não foi usado.
- **Páginas reais:** destaques nas frases certas (NASA p. 1 e história oficial p. 236). A linha errada "1.4-KT" e a página da Bell não aparecem.
- **Etiquetas:** crédito em todo filme real e ILLUSTRATION nos desenhos; só borram nas transições.
- **Imagem:** sem quadro preto, trecho congelado, vítima ou sangue. Os militares são do filme oficial.
- **Som:** -14,0 LUFS, pico -1,4 dB, sem buraco de silêncio.
- **Texto:** título certo; "July 9, 1962 (UTC)" certo (23h do dia 8 no Havaí).
- **Selo de IA NÃO:** certo, depois de corrigir o item 1. A ajuda do YouTube dispensa o aviso para clone da própria voz em narração e para conteúdo não realista.

## Não conferi
- Não ouvi o som: usei medição e a lista de tempos das palavras.
- A sincronia com o TRAAC segue com uma só fonte (a fala já atribui à NASA).
- A capa não estava na pasta `saida`.

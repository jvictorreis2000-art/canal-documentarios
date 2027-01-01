/**
 * Robô do canal Has Anyone Told You This?
 * 1. Lê os números do canal e grava numa planilha sua, uma vez por dia.
 * 2. Posta os vídeos que estiverem na pasta "Fila do YouTube" do seu Drive, com título, descrição, tags, selo de IA e horário.
 * Não edita e não apaga nada no YouTube. Só confia em pedidos da pasta que ele mesmo criou.
 * Para começar: escolha a função "ligar" e toque em Executar. Para parar: execute "desligar".
 */
const CANAL = 'UCc8-E2wsEmOX2nkgBbqKqnA';
const INICIO = '2026-12-01';
const NOME = 'Numeros do canal - Has Anyone Told You This';
const PASTA = 'Fila do YouTube';
const ORIGEM = /^https:\/\/v3b\.fal\.media\/files\/[\w\/.-]+\.mp4$/; // único lugar de onde baixa vídeo
const POR_DIA = 2;

function ligar() {
  conferirCanal_();
  desligar();
  ScriptApp.newTrigger('atualizar').timeBased().everyDays(1).atHour(8).create();
  ScriptApp.newTrigger('postar').timeBased().everyHours(1).create();
  pasta_();
  atualizar();
}

function desligar() {
  ScriptApp.getProjectTriggers().forEach(t => { if (['atualizar', 'postar'].includes(t.getHandlerFunction())) ScriptApp.deleteTrigger(t); });
}

function atualizar() {
  const canal = conferirCanal_(), erros = [], hoje = Utilities.formatDate(new Date(), 'America/Manaus', 'yyyy-MM-dd');
  const s = canal.statistics;
  grava_('canal', [['atualizado', 'inscritos', 'visualizacoes', 'videos'], [new Date().toISOString(), s.subscriberCount, s.viewCount, s.videoCount]]);

  const itens = videos_(canal.contentDetails.relatedPlaylists.uploads);
  grava_('videos', [['id', 'titulo', 'publicado', 'duracao', 'visibilidade', 'visualizacoes', 'curtidas', 'comentarios']].concat(itens.map(v =>
    [v.id, v.snippet.title, v.snippet.publishedAt, v.contentDetails.duration, v.status.privacyStatus, v.statistics.viewCount || 0, v.statistics.likeCount || 0, v.statistics.commentCount || 0])));

  const base = { ids: 'channel==MINE', startDate: INICIO, endDate: hoje };
  const M = 'views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares';
  relatorio_('por_video', { ...base, dimensions: 'video', metrics: M, sort: '-views', maxResults: 200 }, erros);
  relatorio_('por_dia', { ...base, dimensions: 'day', metrics: 'views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost', sort: 'day' }, erros);
  relatorio_('origem', { ...base, dimensions: 'insightTrafficSourceType', metrics: 'views,estimatedMinutesWatched', sort: '-views' }, erros);
  relatorio_('buscas', { ...base, dimensions: 'insightTrafficSourceDetail', metrics: 'views', filters: 'insightTrafficSourceType==YT_SEARCH', sort: '-views', maxResults: 25 }, erros);
  relatorio_('paises', { ...base, dimensions: 'country', metrics: 'views,averageViewDuration', sort: '-views', maxResults: 25 }, erros);

  // onde as pessoas param de assistir: 100 pontos por vídeo, nos 10 mais novos
  const ret = [['video', 'parte_do_video', 'assistindo', 'comparado_com_parecidos']];
  itens.filter(v => v.status.privacyStatus === 'public').slice(0, 10).forEach(v => {
    try {
      const r = YouTubeAnalytics.Reports.query({ ...base, dimensions: 'elapsedVideoTimeRatio', metrics: 'audienceWatchRatio,relativeRetentionPerformance', filters: 'video==' + v.id });
      (r.rows || []).forEach(l => ret.push([v.id].concat(l)));
    } catch (e) { erros.push(['retencao ' + v.id, String(e)]); }
  });
  grava_('retencao', ret);
  grava_('erros', [['onde', 'mensagem']].concat(erros));
}

function postar() {
  const trava = LockService.getScriptLock(); if (!trava.tryLock(1000)) return;
  try {
    conferirCanal_();
    const g = PropertiesService.getScriptProperties(), hoje = Utilities.formatDate(new Date(), 'America/Manaus', 'yyyy-MM-dd');
    const r = Drive.Files.list({ q: "'" + pasta_() + "' in parents and trashed = false and name contains 'postar'", fields: 'files(id,name)', orderBy: 'name', pageSize: 50 });
    for (const f of r.files || []) {
      const marca = 'post_' + f.id, n = Number(g.getProperty('dia_' + hoje) || 0);
      if (g.getProperty(marca)) continue; // cada pedido é tentado uma vez só, para nunca postar repetido
      if (n >= POR_DIA) break;
      g.setProperty(marca, 'enviando');
      try {
        const p = pedido_(UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + f.id + '?alt=media', { headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() } }).getContentText());
        const blob = UrlFetchApp.fetch(p.url).getBlob().setContentType('video/mp4'), tam = blob.getBytes().length;
        if (tam !== p.bytes) throw new Error('O vídeo chegou com tamanho errado: ' + tam);
        g.setProperty('dia_' + hoje, String(n + 1));
        const v = YouTube.Videos.insert(p.corpo, 'snippet,status', blob);
        g.setProperty(marca, v.id); anota_([new Date().toISOString(), f.name, 'enviado', v.id, v.status.privacyStatus, v.status.publishAt || '', String(v.status.containsSyntheticMedia), '']);
      } catch (e) { g.setProperty(marca, 'erro'); anota_([new Date().toISOString(), f.name, 'erro', '', '', '', '', String(e)]); }
    }
  } finally { trava.releaseLock(); }
}

// confere o pedido inteiro antes de enviar
function pedido_(texto) {
  const p = JSON.parse(texto), erro = m => { throw new Error('Pedido recusado: ' + m); };
  if (p.canal !== CANAL) erro('canal errado');
  if (!ORIGEM.test(p.url || '')) erro('endereço do vídeo');
  if (!(p.bytes > 0 && p.bytes < 48e6)) erro('tamanho do vídeo');
  if (!p.titulo || p.titulo.length > 100 || /[<>]/.test(p.titulo)) erro('título');
  if (!p.descricao || p.descricao.length > 4900 || /[<>]/.test(p.descricao)) erro('descrição');
  if (!Array.isArray(p.tags) || p.tags.join(',').length > 450) erro('tags');
  if (typeof p.selo_ia !== 'boolean') erro('selo de IA');
  const status = { privacyStatus: 'private', selfDeclaredMadeForKids: false, containsSyntheticMedia: p.selo_ia };
  if (p.publicar_em) { // sem data, fica privado (teste)
    const t = Date.parse(p.publicar_em); if (isNaN(t) || t < Date.now() + 9e5) erro('horário já passou');
    status.publishAt = new Date(t).toISOString();
  }
  return { url: p.url, bytes: p.bytes, corpo: { snippet: { title: p.titulo, description: p.descricao, tags: p.tags, categoryId: p.categoria || '27', defaultLanguage: 'en', defaultAudioLanguage: 'en' }, status } };
}

function pasta_() {
  const g = PropertiesService.getScriptProperties(), id = g.getProperty('pasta');
  if (id) return id;
  const f = Drive.Files.create({ name: PASTA, mimeType: 'application/vnd.google-apps.folder' }); g.setProperty('pasta', f.id); return f.id;
}

function anota_(linha) {
  const p = planilha_(); let f = p.getSheetByName('postagens');
  if (!f) { f = p.insertSheet('postagens'); f.appendRow(['quando', 'pedido', 'resultado', 'video', 'visibilidade', 'publica_em', 'selo_ia', 'erro']); }
  f.appendRow(linha.map(x => /^[=+\-@]/.test(x) ? "'" + x : x));
}

function conferirCanal_() {
  const c = (YouTube.Channels.list('id,snippet,statistics,contentDetails', { mine: true }).items || [])[0];
  if (!c) throw new Error('Esta conta do Google não tem canal. Entre com a conta do canal.');
  if (c.id !== CANAL) throw new Error('Conta errada: abriu o canal "' + c.snippet.title + '". Entre com a conta do Has Anyone Told You This?');
  return c;
}

function videos_(lista) {
  const ids = []; let pagina;
  try {
    do {
      const r = YouTube.PlaylistItems.list('contentDetails', { playlistId: lista, maxResults: 50, pageToken: pagina });
      r.items.forEach(i => ids.push(i.contentDetails.videoId)); pagina = r.nextPageToken;
    } while (pagina && ids.length < 200);
  } catch (e) { return []; }
  let out = [];
  for (let i = 0; i < ids.length; i += 50) out = out.concat(YouTube.Videos.list('snippet,contentDetails,status,statistics', { id: ids.slice(i, i + 50).join(',') }).items);
  return out;
}

function relatorio_(aba, pedido, erros) {
  try {
    const r = YouTubeAnalytics.Reports.query(pedido);
    grava_(aba, [r.columnHeaders.map(c => c.name)].concat(r.rows || []));
  } catch (e) { erros.push([aba, String(e)]); }
}

function grava_(aba, linhas) {
  const p = planilha_(), f = p.getSheetByName(aba) || p.insertSheet(aba);
  f.clearContents();
  // texto que começa com = + - @ não pode virar fórmula
  const limpa = linhas.map(l => l.map(x => typeof x === 'string' && /^[=+\-@]/.test(x) ? "'" + x : x));
  f.getRange(1, 1, limpa.length, limpa[0].length).setValues(limpa);
}

function planilha_() {
  const g = PropertiesService.getScriptProperties(), id = g.getProperty('planilha');
  if (id) return SpreadsheetApp.openById(id);
  const p = SpreadsheetApp.create(NOME); g.setProperty('planilha', p.getId()); return p;
}

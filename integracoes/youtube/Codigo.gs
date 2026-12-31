/**
 * Leitor do canal Has Anyone Told You This?
 * Só LÊ os números do canal e grava numa planilha sua. Não publica, não edita e não apaga nada no YouTube.
 * Para começar: escolha a função "ligar" e toque em Executar. Para parar: execute "desligar".
 */
const CANAL = 'UCc8-E2wsEmOX2nkgBbqKqnA';
const INICIO = '2026-12-01';
const NOME = 'Numeros do canal - Has Anyone Told You This';

function ligar() {
  conferirCanal_();
  desligar();
  ScriptApp.newTrigger('atualizar').timeBased().everyDays(1).atHour(8).create();
  atualizar();
}

function desligar() {
  ScriptApp.getProjectTriggers().forEach(t => { if (t.getHandlerFunction() === 'atualizar') ScriptApp.deleteTrigger(t); });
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

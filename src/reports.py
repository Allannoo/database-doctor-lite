"""Offline reports; the HTML never treats contents of SQL as markup or JavaScript."""
import base64
import hashlib
from html import escape
import json
import re
from urllib.parse import quote

CSS = """
:root{color-scheme:light;--surface:#fffefa;--ink:#1d2722;--muted:#505b55;--line:#cdd3ca;--soft:#ecf0ea;--accent:#245d4b;--warn:#923626;--warn-bg:#f9eee8;--focus:#166483;--mono:ui-monospace,"Cascadia Mono",Consolas,monospace}
*,*::before,*::after{box-sizing:border-box}
[hidden]{display:none!important}
html{scroll-padding-top:1.75rem}
body{margin:0;color:var(--ink);background:#f1f3ee;font:1rem/1.6 "Segoe UI",system-ui,sans-serif}
a{color:var(--accent);text-underline-offset:.2em}
button,input,select{font:inherit;color:inherit}
:focus-visible{outline:2px solid var(--focus);outline-offset:3px}
.jump{position:absolute;left:1rem;top:.7rem;z-index:1;background:var(--surface);padding:.5rem .85rem;transform:translateY(-200%)}
.jump:focus{transform:translateY(0)}
.sheet{max-width:73rem;margin:2.5rem auto;background:var(--surface);border:1px solid var(--line);padding:clamp(1rem,5vw,4.25rem);min-width:0}
.masthead{display:flex;align-items:flex-start;justify-content:space-between;gap:.45rem 1rem;flex-wrap:wrap;border-top:3px solid var(--accent);border-bottom:1px solid var(--line);padding:.7rem 0}
.brand,.edition,.source,.number,.count,.label,.rule,.line{font:600 .8rem/1.45 var(--mono);letter-spacing:.015em}
.brand{color:var(--accent)}
.masthead-tools{display:flex;gap:.45rem .8rem;align-items:center;justify-content:flex-end;flex-wrap:wrap;margin-left:auto}
.copy-actions{display:flex;align-items:center;justify-content:flex-end;flex-wrap:wrap;gap:.45rem .8rem;margin-top:.85rem}
.copy-report{width:auto;padding-inline:.75rem}
.copy-status{color:var(--muted);font-size:.84rem;margin:0;text-align:right}
.copy-panel{margin:.65rem 0 0}
.copy-panel textarea{width:100%;min-height:8rem;font: inherit}
.edition,.source,.muted,.footnote{color:var(--muted)}
.hero{padding:clamp(1.7rem,4.5vw,3.8rem) 0 1.8rem}
h1,h2{font-family:Georgia,"Times New Roman",serif;font-weight:400;line-height:1.1;margin:0}
h1{font-size:clamp(2rem,4.2vw,4rem);max-width:22ch;letter-spacing:-.03em}
h2{font-size:clamp(1.7rem,3vw,2.4rem);letter-spacing:-.024em}
h3{font-size:1.1rem;line-height:1.35;margin:.35rem 0 .45rem}
p{margin:.5rem 0}
code{font: .9em/1.55 var(--mono);overflow-wrap:anywhere}
.source{margin:.9rem 0 0;overflow-wrap:anywhere}
.source code{font-size:1em}
.intro{max-width:65ch;color:var(--muted);margin:1rem 0 0}
.index{display:flex;gap:.5rem 1.4rem;flex-wrap:wrap;border-bottom:1px solid var(--line);padding:.2rem 0 .65rem;font-size:.88rem}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:0;border-bottom:1px solid var(--line)}
.metric{min-width:0;padding:1rem clamp(.35rem,2vw,1.3rem);border-left:1px solid var(--line)}
.metric:nth-child(4n+1){border-left:0;padding-left:0}
.metric dt{font-size:.875rem;color:var(--muted);line-height:1.35;overflow-wrap:anywhere}
.metric dd{font:400 clamp(1.9rem,4.6vw,2.8rem)/1.08 Georgia,serif;font-variant-numeric:lining-nums tabular-nums;margin:0 0 .26rem}
.state{margin:1.35rem 0 0;border-left:3px solid var(--accent);padding:.6rem 1rem;background:var(--soft)}
.state.incomplete{border-color:var(--warn);background:var(--warn-bg)}
.state dl{margin:.5rem 0}
.state p{margin:0}
.state ul{margin:.5rem 0 0;padding-left:1.2rem;overflow-wrap:anywhere}
.section-head{display:flex;justify-content:space-between;align-items:baseline;gap:.4rem 1rem;flex-wrap:wrap;margin:2.65rem 0 .85rem}
.count{color:var(--muted)}
.finding-actions{display:flex;align-items:center;gap:.45rem 1rem;flex-wrap:wrap}
.action-generate{width:auto;border-color:var(--accent);background:var(--accent);color:var(--surface);padding-inline:.85rem}
.action-generate:hover{background:#194735}
.action-report{border-block:1px solid var(--accent);border-left:3px solid var(--accent);padding:1rem clamp(.8rem,2vw,1.35rem);margin:.35rem 0 1.25rem}
.action-report h3{margin:0;font:400 1.5rem/1.18 Georgia,"Times New Roman",serif}
.action-report p{margin:.35rem 0}
.action-report-list{padding-left:1.55rem;margin:.75rem 0 .1rem}
.action-report-list li{padding:.45rem 0;overflow-wrap:anywhere;break-inside:avoid}
.action-report-list li+li{border-top:1px solid var(--line)}
.action-report-list h4{margin:0;font-size:1rem}
.action-report-list .action-meta{font-size:.875rem;color:var(--muted)}
.action-report-list code{white-space:pre-wrap}
.filters{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1.25fr) minmax(0,1fr) minmax(0,1fr) auto;gap:.6rem;align-items:end;padding:.75rem 0 1.1rem}
.control{display:grid;gap:.2rem;min-width:0;font-size:.85rem;font-weight:650}
input,select,button{min-height:2.5rem;border:1px solid #87958a;background:var(--surface);padding:.32rem .55rem;border-radius:3px;max-width:100%;width:100%;font-weight:400}
button{color:var(--accent);cursor:pointer}
button:hover{background:var(--soft)}
.ledger{border-top:1px solid var(--line)}
.finding{display:grid;grid-template-columns:minmax(10rem,23%) minmax(0,1fr);gap:.6rem 1.3rem;border-bottom:1px solid var(--line);padding:1.1rem 0;overflow-wrap:anywhere;break-inside:avoid}
.classification{font-size:.84rem}
.footnote{font-size:.82rem}
.severity{font-weight:700;color:var(--accent)}
.warning .severity,.error .severity{color:var(--warn)}
.object{display:block;color:var(--ink);margin-top:.25rem}
.detail-column{min-width:0}
.reason{margin:0;color:var(--muted)}
.action{margin:.45rem 0 .15rem}
details{margin:.65rem 0 0}
summary{cursor:pointer;width:fit-content;color:var(--accent);font-weight:650;font-size:.89rem}
.detail-content{padding:.35rem 0 .1rem}
.evidence{display:block;white-space:pre-wrap;background:var(--soft);border-left:2px solid var(--line);padding:.5rem .75rem;margin:.5rem 0;color:var(--ink)}
.table-wrap{overflow:auto;max-width:100%;border-block:1px solid var(--line)}
table{width:100%;text-align:left;border-collapse:collapse;font-size:.9rem}
th,td{padding:.6rem .5rem;vertical-align:top}
th{color:var(--muted);font-weight:650}
tbody tr{border-top:1px solid var(--line)}
td:first-child{overflow-wrap:anywhere}
.status-missing,.status-partial{color:var(--warn);font-weight:650}
.empty{border-block:1px solid var(--line);padding:.65rem 0;color:var(--muted)}
footer{border-top:1px solid var(--line);margin-top:3rem;padding-top:.85rem;color:var(--muted)}
@media(max-width:76rem){.sheet{margin:1rem}}
@media(max-width:54rem){.filters{grid-template-columns:repeat(2,minmax(0,1fr))}.control:first-child{grid-column:span 2}}
@media(max-width:42rem){.sheet{margin:0;border-inline:0}.masthead{padding:.52rem 0}.hero{padding:1.25rem 0 1rem}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.metric{border-top:1px solid var(--line);padding-block:.65rem}.metric dd{font-size:1.65rem}.metric:nth-child(2n+1){border-left:0;padding-left:0}.finding{grid-template-columns:1fr;gap:.25rem}.state{margin-top:.75rem;padding:.45rem .65rem;font-size:.925rem}.section-head{margin-top:1.65rem}.filters{padding:.35rem 0 .75rem}.filters button{min-width:0}.table-wrap table{min-width:34rem}}
@media print{body{background:#fff;font-size:10pt}.sheet{margin:0;border:0;padding:0;max-width:none}.hero{padding:1rem 0}.index,.filters,.jump,.action-generate,.copy-actions,.copy-panel{display:none!important}h2,h3{break-after:avoid}.section-head{margin-top:1.2rem}.table-wrap{overflow:visible}table{min-width:0!important}.finding{display:block}.finding details>.detail-content{display:block}.state,.evidence{background:transparent}.detail-content{padding:0}footer{margin-top:1.2rem}}
"""

JS = """(() => {
  const copy = document.getElementById('copy-report');
  const copyPanel = document.getElementById('copy-panel');
  const copyText = document.getElementById('copy-text');
  const copyStatus = document.getElementById('copy-status');
  copy.addEventListener('click', async () => {
    copyStatus.textContent = '';
    try {
      await navigator.clipboard.writeText(copyText.value);
      copyPanel.hidden = true;
      copyStatus.textContent = copy.dataset.done;
      return;
    } catch { /* Local HTML and restrictive browser policies can deny clipboard access. */ }
    copyPanel.hidden = false;
    copyText.focus();
    copyText.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch { /* The selected text stays available. */ }
    if (copied) {
      copyPanel.hidden = true;
      copy.focus();
      copyStatus.textContent = copy.dataset.done;
    } else {
      copyStatus.textContent = copy.dataset.manual;
    }
  });
  const panel = document.getElementById('finding-controls');
  const generate = document.getElementById('action-generate');
  const actionReport = document.getElementById('action-report');
  const reportTitle = document.getElementById('action-report-title');
  const reportCount = document.getElementById('action-report-count');
  const reportList = document.getElementById('action-report-list');
  const items = Array.from(document.querySelectorAll('#findings article'));
  const search = document.getElementById('finding-search');
  const table = document.getElementById('finding-table');
  const category = document.getElementById('finding-category');
  const severity = document.getElementById('finding-severity');
  const counter = document.getElementById('finding-count');
  const none = document.getElementById('finding-none');
  function selected() {
    return items.filter(item => !item.hidden);
  }
  function textFrom(item, selector) {
    return item.querySelector(selector)?.textContent.trim() || '';
  }
  function appendParagraph(parent, text, label, name, className) {
    if (!text) return;
    const paragraph = document.createElement('p');
    if (className) paragraph.className = className;
    if (label) {
      const strong = document.createElement('strong');
      strong.textContent = label;
      paragraph.append(strong, ' ');
    }
    const node = document.createElement(name || 'span');
    node.textContent = text;
    paragraph.append(node);
    parent.append(paragraph);
  }
  function renderActionReport() {
    const matches = selected();
    reportCount.textContent = matches.length > 0
      ? actionReport.dataset.count.replace('{shown}', String(matches.length)).replace('{total}', String(items.length))
      : items.length > 0 ? actionReport.dataset.filteredEmpty : actionReport.dataset.empty;
    const fragment = document.createDocumentFragment();
    for (const item of matches) {
      const line = document.createElement('li');
      const heading = document.createElement('h4');
      const fields = [textFrom(item,'.rule'), textFrom(item,'h3')].filter(Boolean);
      heading.textContent = fields.join(' · ');
      line.append(heading);
      appendParagraph(line, [textFrom(item,'.severity'),textFrom(item,'.object'),textFrom(item,'.line')].filter(Boolean).join(' · '),
        '', 'code', 'action-meta');
      appendParagraph(line, textFrom(item,'.reason'), '', 'span', '');
      appendParagraph(line, textFrom(item,'.evidence'), actionReport.dataset.evidence, 'code', '');
      appendParagraph(line, textFrom(item,'.action-text'), actionReport.dataset.next, 'span', '');
      appendParagraph(line, textFrom(item,'.rule-limits'), '', 'span', 'action-meta');
      fragment.append(line);
    }
    reportList.replaceChildren(fragment);
  }
  function refresh() {
    const query = search.value.trim().toLowerCase();
    let shown = 0;
    for (const item of items) {
      item.hidden = (table.value !== '' && item.dataset.table !== table.value) ||
        (category.value !== '' && item.dataset.category !== category.value) ||
        (severity.value !== '' && item.dataset.severity !== severity.value) ||
        (query !== '' && !item.textContent.toLowerCase().includes(query));
      if (!item.hidden) shown += 1;
    }
    counter.textContent = counter.dataset.pattern.replace('{shown}', String(shown));
    none.hidden = shown !== 0;
    if (!actionReport.hidden) renderActionReport();
  }
  if (panel) {
    for (const element of [search, table, category, severity]) {
      element.addEventListener('input', refresh);
      element.addEventListener('change', refresh);
    }
    panel.addEventListener('submit', event => event.preventDefault());
    panel.addEventListener('reset', () => setTimeout(refresh, 0));
    panel.hidden = false;
    refresh();
  }
  generate.hidden = false;
  generate.addEventListener('click', () => {
    renderActionReport();
    actionReport.hidden = false;
    generate.setAttribute('aria-expanded','true');
    reportTitle.focus();
  });
  let restore = [];
  window.addEventListener('beforeprint', () => {
    restore = items.filter(item => !item.hidden).map(item => item.querySelector('details'))
      .filter(detail => detail && !detail.open);
    for (const detail of restore) detail.open = true;
  });
  window.addEventListener('afterprint', () => {
    for (const detail of restore) detail.open = false;
    restore = [];
  });
})();"""

SUMMARY = (
    ('tables', 'Таблицы', 'Tables'), ('foreign_keys', 'Внешние ключи', 'Foreign keys'),
    ('findings', 'Замечания', 'Findings'), ('warnings', 'Предупреждения', 'Warnings'),
)

def h(value):
    return escape('' if value is None else str(value), quote=True)

def md(value):
    return re.sub(r'([\\|*_\[\]()' + chr(96) + r'!#])', r'\\\1', h(value)).replace('\r', ' ').replace('\n', ' ')

def source_name(name, relative=False):
    """Keep safe portable migration coordinates, never a local absolute directory."""
    value = str(name or '').replace('\\', '/')
    if relative and ':' not in value and value.isprintable() and all(
            part not in ('', '.', '..') for part in value.split('/')):
        return value[:512]
    return re.sub(r'[\x00-\x1f\x7f]', '', value.rsplit('/',1)[-1])[:200]

def find_source(f):
    location = f.get('location') or {}
    return source_name(location.get('source') or location.get('file') or f.get('file') or f.get('filename') or '', relative=True)

def find_line(f):
    line = (f.get('location') or {}).get('line') or f.get('line')
    return line if isinstance(line, int) and not isinstance(line, bool) and line > 0 else None

def location_text(f, fallback=''):
    name = find_source(f) or fallback
    line = find_line(f)
    return ' · '.join(v for v in (name, f'L{line}' if line else '') if v)

def category(f):
    explicit = f.get('category')
    if explicit:
        return str(explicit)
    prefix = re.match(r'[A-Za-z]+', str(f['rule']))
    return {'PK':'keys', 'FK':'keys', 'UK':'keys', 'IX':'indexes', 'RLS':'access', 'SEC':'security',
            'AC':'access', 'GR':'access', 'GRANT':'access', 'PL':'plan', 'PLAN':'plan',
            'ST':'stats', 'STAT':'stats', 'OR':'orm', 'ORM':'orm', 'CO':'code',
            'TYP':'types', 'COL':'types', 'APP':'code', 'SQL':'code'}.get(prefix.group(0) if prefix else '', 'other')

def label_category(key, en):
    labels = {'keys':('Ключи и связи','Keys and relations'), 'indexes':('Индексы','Indexes'),
              'access':('Права доступа','Access'), 'security':('Безопасность','Security'),
              'plan':('Планы запросов','Query plans'), 'stats':('Статистика','Statistics'),
              'orm':('Модели ORM','ORM models'), 'types':('Типы','Types'),
              'code':('Код','Source code'), 'other':('Другое','Other')}
    return labels.get(key, (key,key))[en]

def label_severity(key, en):
    return {'error': ('Ошибка','Error'), 'warning':('Предупреждение','Warning'),
            'review':('На проверку','Review'), 'note':('Заметка','Note'),
            'info':('Сведения','Info')}.get(key,(key,key))[en]


def render(r, kind, filename):
    filename = source_name(filename)
    en = r['language'] == 'en'
    findings = r['findings']
    gaps = r['skipped']
    tr = lambda ru, eng: eng if en else ru
    if kind == 'sarif':
        def loc(item):
            n = find_line(item)
            file = find_source(item) or filename
            return [{'physicalLocation':{'artifactLocation':{'uri':quote(file, safe='/')},
                                         'region':{'startLine':n}}}] if n and file else []
        results = [dict(ruleId=f['rule'], level=f['severity'] if f['severity'] in ('error','warning') else 'note',
                   message={'text':' · '.join(str(f.get(k,'')) for k in ('title','table','evidence','reason','recommendation','limitations'))},
                   locations=loc(f), properties={'confidence':f['confidence']}) for f in findings]
        notices = [dict(level='warning', message={'text':s['message']}, locations=loc(s)) for s in gaps]
        run = dict(tool={'driver':dict(name=r['tool'],version=r['version'])}, results=results,
                   invocations=[dict(executionSuccessful=not gaps,toolExecutionNotifications=notices)])
        return json.dumps({'version':'2.1.0','runs':[run]}, ensure_ascii=False, indent=2)
    if kind == 'json':
        return json.dumps(r, ensure_ascii=False, indent=2)
    if kind not in ('html', 'markdown'):
        raise ValueError('Unknown report format.')
    stats = [(r['summary'].get(k, 0), tr(ru, eng)) for k, ru, eng in SUMMARY]
    incomplete = bool(gaps) or r.get('status') == 'incomplete'
    state = tr('Проверка неполная', 'Incomplete analysis') if incomplete else tr('Проверка завершена', 'Analysis complete')
    note = tr('Отчёт не подтверждает, что пропущенные части не содержат проблем.',
              'The report cannot rule out issues in the skipped inputs.') if incomplete else tr(
              'Результаты относятся только к поддерживаемым проверкам и указанным источникам.',
              'Results cover only the supported checks and the specified inputs.')
    labels = {'full':tr('Полный','Full'),'nonnull':tr('Для непустых ключей','Non-null keys'),
              'partial':tr('Частичный','Partial'),'missing':tr('Не найден','Not found')}
    labels.update({
        'candidate': tr('Возможный индекс','Index candidate'),
        'partial_or_expression': tr('Частичный или выражение','Partial or expression'),
        'missing_candidate': tr('Кандидат не найден','No candidate found'),
        'unknown_parent': tr('Цель ключа не подтверждена','Key target unconfirmed'),
    })
    headers = [tr('Таблица','Table'),tr('Столбцы','Columns'),'FK · '+tr('строка','line'),
               tr('Покрытие','Coverage'),tr('Строка индекса','Index line')]
    rows = [(c.get('status',''), [c.get('table',''), ', '.join(c.get('columns',[])),
             location_text(c) or '—', labels.get(c.get('status',''),tr('Не определено','Undetermined')),
             location_text({'line':c.get('index_line'), 'file':c.get('index_file')}) or '—']) for c in r.get('coverage',[])]
    skips = [' · '.join(filter(None,(location_text(s), s['message']))) for s in gaps]
    limitations = r.get('limitations','')
    provenance = []
    skipped_names = {find_source(s) for s in gaps}
    for item in r.get('sources', []):
        name = source_name(item.get('name'), relative=True)
        if not name:
            continue
        input_kind = item.get('kind')
        label = {
            'sql':tr('Схема PostgreSQL','PostgreSQL schema'),'plan':tr('Сохранённый план','Saved plan'),
            'stats':tr('Снимок статистики','Statistics snapshot'),'orm':tr('Модель ORM','ORM model'),
            'code':tr('Исходный код','Source code'),
        }.get(input_kind,tr('Источник','Input'))
        if input_kind == 'sqlite' or r.get('scope') == 'sqlite-catalog':
            label = tr('Каталог SQLite', 'SQLite catalog')
        elif input_kind in {'mysql','mysql-catalog'} or r.get('scope') == 'mysql-catalog':
            label = tr('Системный каталог MySQL', 'MySQL system catalog')
        elif item.get('origin') == 'catalog':
            label = tr('Системный каталог PostgreSQL','PostgreSQL system catalog')
        note_for_source = (tr('См. пропуски','See skipped checks')
                           if name in skipped_names or item.get('partial') else '')
        provenance.append((name,label,note_for_source))
    no_findings = (tr('Нет достоверных выводов по обработанной части. Это не результат «без замечаний».',
                      'No reliable findings in the partial result. This is not a clean bill of health.') if incomplete else
                   tr('По выполненным проверкам замечаний нет.', 'No findings in the checks performed.'))
    if kind == 'markdown':
        lines = ['# '+md(r['tool']),md(state+'. '+note),md(limitations),
                 ' · '.join(f'{md(v)} {md(title)}' for v,title in stats)]
        lines.extend('- '+md(s) for s in skips)
        if provenance:
            lines += ['## '+tr('Источники','Inputs'),
                      '\n'.join('- '+' · '.join(md(v) for v in item if v) for item in provenance)]
        if not findings:
            lines.append(md(no_findings))
        for f in findings:
            lines.extend([f"## {md(f['rule'])} · {md(f['title'])}",
                          ' · '.join(md(v) for v in (label_severity(f['severity'], en),f['table'],
                                                    location_text(f, filename),f['confidence']) if v),
                          *[md(f.get(k,'')) for k in ('evidence','reason','recommendation','limitations')]])
        if rows:
            lines += ['\n'.join('| '+' | '.join(map(md,row))+' |' for row in [headers,['---']*len(headers),
                                                                           *(row for _,row in rows)])]
        return '\n\n'.join(lines)
    digest = base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    csp = "default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-"+digest+"'; base-uri 'none'; form-action 'none'"
    finding_title = tr('Замечания', 'Findings')
    coverage_title = tr('Покрытие внешних ключей индексами', 'Foreign-key index coverage')
    fmt = lambda n: str(n)
    parts = ['<!doctype html>', '<html lang="'+('en' if en else 'ru')+'">', '<head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<meta http-equiv="Content-Security-Policy" content="'+csp+'">',
             '<title>'+h(r['tool'])+' · '+tr('Отчёт','Report')+'</title><style>'+CSS+'</style></head>',
             '<body><a class="jump" href="#findings">'+tr('К замечаниям','Skip to findings')+'</a>',
             '<main class="sheet"><header class="masthead">',
             '<span class="brand">Database Doctor Lite</span><div class="masthead-tools">',
             '<span class="edition">'+h({'free':'Free','pro':'Pro'}.get(r.get('edition'),r.get('edition','Free')))+' · '+h(r.get('version',''))+'</span></div></header>',
             '<div class="hero"><h1>'+tr('Диагностика PostgreSQL','PostgreSQL diagnostics')+'</h1>',
             '<p class="source">'+tr('Источник','Input')+': <code>'+h(filename or '—')+'</code></p>',
             '<p class="intro">'+h(limitations)+'</p></div>',
             '<nav class="index" aria-label="'+tr('Разделы отчёта','Report sections')+'">',
             '<a href="#overview">'+tr('Сводка','Overview')+'</a>',
             '<a href="#findings">'+finding_title+'</a>',
             '<a href="#coverage">'+coverage_title+'</a>' if rows else '',
             '<a href="#inputs">'+tr('Источники','Inputs')+'</a>' if provenance else '',
             '</nav><dl id="overview" class="stats" aria-label="'+tr('Сводка','Overview')+'">',
             *[f'<div class="metric"><dt>{h(label)}</dt><dd>{h(fmt(v))}</dd></div>' for v,label in stats],
             '</dl><div class="state'+(' incomplete' if incomplete else '')+'">',
             '<p><strong>'+state+'.</strong> '+note+'</p>',
             '<ul>'+''.join('<li>'+h(s)+'</li>' for s in skips)+'</ul>' if skips else '',
             '</div><section id="findings" aria-labelledby="findings-title">',
             '<header class="section-head"><h2 id="findings-title">'+finding_title+'</h2><div class="finding-actions">']
    if findings:
        counter_pattern = tr('Показано {shown} из ','Showing {shown} of ')+str(len(findings))
        parts += ['<output id="finding-count" class="count" aria-live="polite" data-pattern="'+h(counter_pattern)+'">'+
                  h(counter_pattern.replace('{shown}', str(len(findings))))+'</output>']
    parts.append('<button id="action-generate" class="action-generate" type="button" aria-controls="action-report" '
                 'aria-expanded="false" hidden>'+tr('Сформировать отчёт','Generate report')+'</button></div></header>')
    if findings:
        def select(field, title, first, opts):
            return ('<label class="control" for="finding-'+field+'">'+title+'<select id="finding-'+field+'">'
                    '<option value="">'+first+'</option>'+
                    ''.join('<option value="'+h(k)+'">'+h(v)+'</option>' for k,v in opts)+'</select></label>')
        tables = sorted({str(f['table']) for f in findings if f['table']}, key=str.casefold)
        category_keys = sorted({category(f) for f in findings})
        severities = sorted({str(f['severity']) for f in findings}, key=lambda v:({'error':0,'warning':1,'review':2}.get(v,3),v))
        parts += ['<form id="finding-controls" class="filters" hidden role="search" aria-label="'+tr('Фильтры замечаний','Finding filters')+'">',
                  '<label class="control" for="finding-search">'+tr('Поиск','Search')+
                  '<input id="finding-search" type="search" maxlength="160" placeholder="'+tr('Например: FK001','For example: FK001')+
                  '" autocomplete="off"></label>',
                  select('table', tr('Таблица','Table'), tr('Все таблицы','All tables'), [(k,k) for k in tables]),
                  select('category', tr('Категория','Category'), tr('Все категории','All categories'),
                         [(k,label_category(k,en)) for k in category_keys]),
                  select('severity', tr('Уровень','Severity'), tr('Все уровни','All levels'),
                         [(k,label_severity(k,en)) for k in severities]),
                  '<button type="reset">'+tr('Сбросить','Reset')+'</button></form>',
                  '<p id="finding-none" class="empty" hidden>'+tr('По этим фильтрам ничего не найдено.',
                                                                  'No findings match these filters.')+'</p>']
    summary_limit = tr('Проверка неполная. Итоги ограничены обработанными источниками; см. пропуски в сводке.',
                       'Incomplete analysis. This summary covers the inputs inspected; see skips in the overview.') if incomplete else tr(
                       'Итоги ограничены выполненными проверками. Рекомендации нужно перепроверить перед изменением схемы.',
                       'This summary covers the checks performed. Verify recommendations before changing the schema.')
    report_empty = tr('Нет достоверных выводов, которые можно включить.',
                      'No reliable findings can be included.') if incomplete else no_findings
    generator_labels = {
        'count':tr('Включено замечаний: {shown} из {total}.','Findings included: {shown} of {total}.'),
        'empty':report_empty,
        'filtered-empty':tr('В текущих фильтрах замечаний нет. Сбрось фильтры, чтобы увидеть исходные результаты.',
                            'No findings match the current filters. Reset the filters to see the original results.'),
        'evidence':tr('Основание:','Evidence:'),
        'next':tr('Что проверить или изменить:','What to verify or change:'),
    }
    parts += ['<section id="action-report" class="action-report" aria-labelledby="action-report-title" hidden '+
              ' '.join('data-'+k+'="'+h(v)+'"' for k,v in generator_labels.items())+'>',
              '<h3 id="action-report-title" tabindex="-1">'+tr('План проверки','Action summary')+'</h3>',
              '<p id="action-report-count" class="count" aria-live="polite"></p>',
              '<p>'+h(summary_limit)+'</p>',
              '<ol id="action-report-list" class="action-report-list"></ol>',
             '<div id="copy-panel" class="copy-panel" hidden><label for="copy-text">'+
             tr('Полный отчёт','Full report')+'</label><textarea id="copy-text" readonly>'+
             h(render(r,'markdown',filename))+'</textarea></div>',
              '<div class="copy-actions">',
             '<p id="copy-status" class="copy-status" role="status"></p>',
             '<button id="copy-report" type="button" class="copy-report" aria-describedby="copy-status" data-done="'+
             h(tr('Скопировано','Copied'))+'" data-manual="'+
             h(tr('Нажми Ctrl+C, чтобы скопировать выделенный текст.',
                  'Press Ctrl+C or Command+C to copy the selected text.'))+'">'+
             tr('Скопировать отчёт','Copy report')+'</button>',
              '</div></section>',
              '<noscript><p class="footnote">'+tr(
                  'Без сценариев сводка не формируется. Рекомендации уже приведены рядом с замечаниями.',
                  'With scripting disabled, the summary is unavailable. Recommendations are shown with each finding.')+
              '</p></noscript>']
    if findings:
        parts.append('<div class="ledger">')
        for f in findings:
            raw_severity = str(f['severity'])
            css_severity = raw_severity if raw_severity in ('error','warning','review','note','info') else 'unknown'
            object_name = f['table']
            where = location_text(f)
            parts += [f'<article class="finding {css_severity}" data-severity="{h(raw_severity)}" '
                      f'data-category="{h(category(f))}" data-table="{h(object_name)}">',
                      '<div class="classification"><span class="severity">'+h(label_severity(raw_severity,en))+
                      '</span> <code class="rule">'+h(f['rule'])+'</code>',
                      '<code class="object">'+h(object_name)+'</code>' if object_name else '',
                      '<div class="muted">'+h(label_category(category(f),en))+'</div>',
                      '<div class="line muted">'+h(where)+'</div>' if where else '',
                      '</div><div class="detail-column"><h3>'+h(f['title'])+'</h3>',
                      '<p class="reason">'+h(f.get('reason'))+'</p>',
                      '<p class="action"><strong>'+tr('Следующий шаг','Next step')+':</strong> '
                      '<span class="action-text">'+h(f.get('recommendation'))+'</span></p>',
                      '<details><summary>'+tr('Основание и границы','Evidence and limits')+'</summary><div class="detail-content">',
                      '<code class="evidence">'+h(f.get('evidence'))+'</code>',
                      '<p class="footnote">'+tr('Уверенность','Confidence')+': '+h({
                          'high':tr('высокая','high'),'medium':tr('средняя','medium'),'low':tr('низкая','low')
                          }.get(f['confidence'],f['confidence']))+'</p>',
                      '<p class="footnote rule-limits">'+h(f.get('limitations'))+'</p>',
                      '</div></details></div></article>']
        parts.append('</div>')
    else:
        parts.append('<p class="empty">'+no_findings+'</p>')
    parts.append('</section>')
    if rows:
        parts += ['<section id="coverage" aria-labelledby="coverage-title"><header class="section-head"><h2 id="coverage-title">'+
                  coverage_title+'</h2></header><div class="table-wrap" tabindex="0" role="region" aria-label="'+coverage_title+
                  '"><table><thead><tr>'+''.join('<th scope="col">'+h(v)+'</th>' for v in headers)+'</tr></thead><tbody>']
        for status, row in rows:
            css_status = status if status in labels else 'unknown'
            parts += ['<tr><td><code>'+h(row[0])+'</code></td><td><code>'+h(row[1])+'</code></td><td>'+
                      h(row[2])+'</td><td class="status-'+css_status+'">'+h(row[3])+'</td><td>'+h(row[4])+'</td></tr>']
        parts += ['</tbody></table></div></section>']
    if provenance:
        title = tr('Источники','Inputs')
        parts += ['<section id="inputs" aria-labelledby="inputs-title"><header class="section-head"><h2 id="inputs-title">'+
                  title+'</h2></header><div class="table-wrap" tabindex="0" role="region" aria-label="'+title+
                  '"><table><thead><tr><th scope="col">'+tr('Файл','File')+'</th><th scope="col">'+
                  tr('Тип','Type')+'</th><th scope="col">'+tr('Ограничение','Limitation')+
                  '</th></tr></thead><tbody>',
                  *['<tr><td><code>'+h(name)+'</code></td><td>'+h(label)+'</td><td>'+h(gap or '—')+
                    '</td></tr>' for name,label,gap in provenance],'</tbody></table></div></section>']
    parts += ['<footer><span class="brand">Database Doctor Lite</span> · '+tr('Автономный отчёт','Offline report')+'</footer>',
              '</main>', '<script>'+JS+'</script>', '</body></html>']
    return '\n'.join(v for v in parts if v)

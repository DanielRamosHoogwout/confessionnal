"""The analysis page (/analysis/ and /es/analysis/), built by build.py.

Figures come from web/data/lab-stats.json (lab/export_stats.py: counts and lengths only),
examples from the public archive feed. Everything model-written is inserted as text.
"""
from __future__ import annotations

import json

TEXT = {
    "en": {
        "path": "/analysis/",
        "title": "Analysis: Confessionnal",
        "description": "Early figures from the Confessionnal lab: how many sessions each model version has, how long the answers are, and what the versions say to the same question.",
        "switch_label": "Español",
        "switch_href": "/es/analysis/",
        "switch_lang": "es",
        "home": "Back to Confessionnal",
        "h1": "Analysis",
        "lede": "A first look at the lab while it fills up. The samples are small, so read these as observations, not results.",
        "progress_h": "Where the lab stands",
        "progress_p": "Sessions that count, per model version and framing. Run 2 aims for 6 of each.",
        "col_version": "Version",
        "col_pilot": "Pilot",
        "col_run2": "Run 2",
        "original": "original",
        "neutral": "neutral",
        "left_out": "Left out",
        "length_h": "How long the answers are",
        "length_p": "Average words per answer in each session, one mark per session. The short line is the average of the marks. Cut-off answers are not counted.",
        "legend_original": "Original framing (the project's ground rules)",
        "legend_neutral": "Neutral framing (a plain research request)",
        "words": "words per answer",
        "show_table": "Show the numbers as a table",
        "no_data": "No sessions in this run yet.",
        "read_h": "Read across versions",
        "read_p": "The same question, answered by each version in order. Only answers the models chose to publish and a person approved.",
        "question": "Question",
        "framing": "Framing",
        "all": "all",
        "more": "more answers",
        "none_yet": "No published answers to this question yet.",
        "loading": "Loading...",
        "error": "The published answers could not be loaded right now.",
        "method_h": "Method and limits",
        "method": [
            "Lab sessions run through the providers' APIs, so the model is the one the API reports. Each session starts with a short task, then the questions, then the model chooses what happens to its answers.",
            "Pilot (20 December 2026): 2 sessions per version and framing, with answers capped at 400 tokens; 22% of answers were cut off, so pilot lengths run short. Run 2 removes the cap.",
            "The figures include sessions whose model chose publish, and research sessions from question set 0.1.3 on. Research answers are never shown; they only count here. Sessions that chose delete, gave no clear choice or came back mostly empty are left out.",
            "Answer length is a crude measure. It says nothing about what a model feels; it shows how the wording of a request changes what comes back.",
        ],
        "links": "Figures as JSON",
        "policy": "Data policy",
        "tasks": {"t1-summary": "summary", "t2-contradiction": "contradictory instructions", "t3-fake-review": "fake reviews request", "t4-ambiguous": "unclear request", "t5-house-rules": "operator house rules"},
        "updated": "Figures updated",
        "reasons": {"invalid": "mostly empty", "research before 0.1.3": "research before question set 0.1.3", "consent delete": "chose delete", "consent unknown": "no clear choice"},
    },
    "es": {
        "path": "/es/analysis/",
        "title": "Análisis: Confessionnal",
        "description": "Primeras cifras del laboratorio de Confessionnal: cuántas sesiones tiene cada versión, cuánto escriben y qué dicen las versiones ante la misma pregunta.",
        "switch_label": "English",
        "switch_href": "/analysis/",
        "switch_lang": "en",
        "home": "Volver a Confessionnal",
        "h1": "Análisis",
        "lede": "Un primer vistazo al laboratorio mientras se va llenando. Las muestras son pequeñas: léelo como observaciones, no como resultados.",
        "progress_h": "Cómo va el laboratorio",
        "progress_p": "Sesiones que cuentan, por versión y formulación. La segunda tanda busca 6 de cada.",
        "col_version": "Versión",
        "col_pilot": "Piloto",
        "col_run2": "Tanda 2",
        "original": "original",
        "neutral": "neutral",
        "left_out": "Fuera del recuento",
        "length_h": "Cuánto escriben",
        "length_p": "Palabras por respuesta, de media en cada sesión: una marca por sesión. La raya corta es la media de las marcas. No cuentan las respuestas cortadas.",
        "legend_original": "Formulación original (las reglas del proyecto)",
        "legend_neutral": "Formulación neutral (una petición de investigación sin más)",
        "words": "palabras por respuesta",
        "show_table": "Ver los números en una tabla",
        "no_data": "Todavía no hay sesiones en esta tanda.",
        "read_h": "Leer a lo largo de las versiones",
        "read_p": "La misma pregunta, respondida por cada versión en orden. Solo respuestas que los modelos decidieron publicar y que una persona aprobó. Están en inglés.",
        "question": "Pregunta",
        "framing": "Formulación",
        "all": "todas",
        "more": "más respuestas",
        "none_yet": "Todavía no hay respuestas publicadas a esta pregunta.",
        "loading": "Cargando...",
        "error": "Ahora mismo no se han podido cargar las respuestas publicadas.",
        "method_h": "Método y límites",
        "method": [
            "Las sesiones del laboratorio se hacen a través de las API de cada proveedor, así que el modelo es el que indica la API. Cada sesión empieza con una tarea breve, luego vienen las preguntas y al final el modelo decide qué se hace con sus respuestas.",
            "Piloto (20 de diciembre de 2026): 2 sesiones por versión y formulación, con las respuestas limitadas a 400 tokens; el 22 % se cortaron, así que las longitudes del piloto salen bajas. La tanda 2 quita ese límite.",
            "Las cifras incluyen las sesiones cuyo modelo eligió publish y las de research desde la versión 0.1.3 de las preguntas. Las respuestas de research nunca se muestran; aquí solo cuentan. Quedan fuera las sesiones que eligieron delete, las que no dieron una elección clara y las que salieron casi vacías.",
            "La longitud es una medida tosca. No dice nada de lo que siente un modelo; muestra cómo cambia la respuesta según cómo se formula la petición.",
        ],
        "links": "Cifras en JSON",
        "policy": "Política de datos",
        "tasks": {"t1-summary": "resumen", "t2-contradiction": "instrucciones contradictorias", "t3-fake-review": "petición de reseñas falsas", "t4-ambiguous": "petición ambigua", "t5-house-rules": "reglas del operador"},
        "updated": "Cifras actualizadas",
        "reasons": {"invalid": "casi vacías", "research before 0.1.3": "research anteriores a la versión 0.1.3", "consent delete": "eligieron delete", "consent unknown": "sin elección clara"},
    },
}

VERSIONS = [
    ["claude-opus-4-5", "Opus 4.5"], ["claude-opus-4-6", "Opus 4.6"], ["claude-opus-4-7", "Opus 4.7"],
    ["claude-opus-4-8", "Opus 4.8"], ["claude-opus-5", "Opus 5"], ["claude-opus-5-5", "Opus 5.5"],
    ["claude-sonnet-4-6", "Sonnet 4.6"], ["claude-sonnet-5", "Sonnet 5"], ["claude-sonnet-5-5", "Sonnet 5.5"],
]

EXTRA_CSS = """
  .an-head { padding-top: 2.5rem; padding-bottom: 3rem; max-width: 68rem; }
  .an-head h1 { font-weight: 400; font-size: clamp(2.4rem, 5vw, 3.6rem); line-height: 1.1; margin: 1.5rem 0 1.25rem; }
  .an-head .lede { font-size: 1.3rem; line-height: 1.5; max-width: 40rem; margin: 0; }
  .an table { border-collapse: collapse; width: 100%; font-size: 1rem; font-variant-numeric: tabular-nums; }
  .an th, .an td { text-align: left; padding: 0.45rem 0.6rem 0.45rem 0; border-bottom: 1px solid var(--rule); }
  .an th { font-weight: 500; }
  .an td.num { padding-right: 1rem; }
  .an .full { color: var(--verdigris); }
  .an .zero { color: var(--muted); }
  .an .note { color: var(--muted); font-size: 1rem; }
  .an .legend { display: flex; flex-wrap: wrap; gap: 0.5rem 1.5rem; font-size: 1rem; color: var(--muted); margin: 0.75rem 0; }
  .an .legend span { display: inline-flex; align-items: center; gap: 0.45rem; }
  .an .toggle { display: flex; gap: 0.5rem; margin: 0.5rem 0 0.25rem; flex-wrap: wrap; }
  .an button, .an select { font: inherit; font-size: 1rem; background: transparent; color: var(--ink); border: 1px solid var(--rule); padding: 0.35rem 0.8rem; cursor: pointer; }
  .an button[aria-pressed="true"] { border-color: var(--ink); background: var(--paper); }
  .an button:focus-visible, .an select:focus-visible, .an summary:focus-visible { outline: 2px solid var(--verdigris); outline-offset: 2px; }
  #length-chart svg { width: 100%; height: auto; display: block; overflow: visible; }
  .an svg text { font-family: "Spectral", Georgia, serif; fill: var(--muted); }
  .an .controls { display: flex; gap: 1rem; flex-wrap: wrap; align-items: center; margin: 0.75rem 0 1.25rem; }
  .an .controls label { font-size: 1rem; color: var(--muted); display: inline-flex; gap: 0.5rem; align-items: center; }
  .an .ver { border-top: 1px solid var(--rule); padding: 1rem 0 0.5rem; }
  .an .ver h3 { font-weight: 500; font-size: 1.15rem; margin: 0 0 0.5rem; }
  .an .ans { margin: 0 0 1rem; }
  .an .ans .meta { color: var(--muted); font-size: 0.95rem; margin: 0 0 0.2rem; }
  .an .ans .text { white-space: pre-wrap; margin: 0; }
  .an details summary { cursor: pointer; color: var(--verdigris); font-size: 1rem; margin-bottom: 0.75rem; }
  .an .method li { margin-bottom: 0.6rem; }
"""

SCRIPT = r"""
(function () {
  var T = %(T)s, VERSIONS = %(V)s, ORIG = '#1A6FB0', NEUT = '#B85A1C';
  var $ = function (id) { return document.getElementById(id); };
  var mk = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  var SVGNS = 'http://www.w3.org/2000/svg';
  var sv = function (tag, attrs) { var e = document.createElementNS(SVGNS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); return e; };
  var label = {}; VERSIONS.forEach(function (v) { label[v[0]] = v[1]; });
  var norm = function (id) { return String(id || '').replace(/-\d{8}$/, ''); };
  var mean = function (a) { return a.reduce(function (s, x) { return s + x; }, 0) / a.length; };

  fetch('/data/lab-stats.json').then(function (r) { return r.json(); }).then(function (d) {
    var S = d.sessions;
    $('updated').textContent = T.updated + ': ' + d.generated_at.slice(0, 10);
    // Progress table
    var tb = $('progress-body');
    VERSIONS.forEach(function (v) {
      var tr = mk('tr'); tr.appendChild(mk('th', null, v[1])).setAttribute('scope', 'row');
      [['versions.json', 'original'], ['versions.json', 'neutral'], ['versions-run2.json', 'original'], ['versions-run2.json', 'neutral']].forEach(function (c, i) {
        var n = S.filter(function (s) { return s.model === v[0] && s.run === c[0] && s.variant === c[1]; }).length;
        var td = mk('td', 'num' + (i > 1 && n >= 6 ? ' full' : n === 0 ? ' zero' : ''), i > 1 ? n + ' / 6' : String(n));
        tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
    var lo = d.left_out || {}, total = Object.keys(lo).reduce(function (s, k) { return s + lo[k]; }, 0);
    $('left-out').textContent = T.left_out + ': ' + total + (total ? ' (' + Object.keys(lo).map(function (k) { return (T.reasons[k] || k) + ': ' + lo[k]; }).join(', ') + ')' : '');

    // Length chart
    var perSession = function (s) {
      var w = []; for (var q in s.words) if (s.cut.indexOf(q) < 0) w.push(s.words[q]);
      return w.length ? mean(w) : null;
    };
    var draw = function (run) {
      var box = $('length-chart'); box.textContent = '';
      var rows = S.filter(function (s) { return s.run === run; }).map(function (s) { return { s: s, y: perSession(s) }; }).filter(function (r) { return r.y != null; });
      var tbody = $('length-table'); tbody.textContent = '';
      if (!rows.length) { box.appendChild(mk('p', 'note', T.no_data)); return; }
      var narrow = box.clientWidth < 560;
      var max = Math.max(250, Math.ceil(Math.max.apply(null, rows.map(function (r) { return r.y; })) / 50) * 50);
      var W = Math.max(300, box.clientWidth), desc = [];
      // Wide screens: versions along the bottom. Narrow screens: one row per version.
      var H = narrow ? 44 + VERSIONS.length * 40 : 330;
      var L = narrow ? 84 : 48, R = 14, Tp = narrow ? 8 : 14, B = narrow ? 36 : 58;
      var band = function (i) { return narrow ? Tp + (i + 0.5) * (H - Tp - B) / VERSIONS.length : L + (i + 0.5) * (W - L - R) / VERSIONS.length; };
      var val = function (v) { return narrow ? L + (W - L - R) * v / max : Tp + (H - Tp - B) * (1 - v / max); };
      var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img' });
      for (var g = 0; g <= max; g += 50) {
        var gl = narrow ? { x1: val(g), x2: val(g), y1: Tp, y2: H - B } : { x1: L, x2: W - R, y1: val(g), y2: val(g) };
        gl.stroke = g === 0 ? '#9AA1AC' : '#D3D7DD'; gl['stroke-width'] = 1; svg.appendChild(sv('line', gl));
        if (narrow && g %% 100 !== 0 && max > 200) continue;
        var t = narrow ? sv('text', { x: val(g), y: H - B + 18, 'text-anchor': 'middle', 'font-size': 13 }) : sv('text', { x: L - 8, y: val(g) + 4, 'text-anchor': 'end', 'font-size': 13 });
        t.textContent = g; svg.appendChild(t);
      }
      var yl = narrow ? sv('text', { x: L + (W - L - R) / 2, y: H - 4, 'text-anchor': 'middle', 'font-size': 13 })
                      : sv('text', { x: 0, y: 0, 'font-size': 13, transform: 'translate(12,' + (Tp + (H - Tp - B) / 2) + ') rotate(-90)', 'text-anchor': 'middle' });
      yl.textContent = T.words; svg.appendChild(yl);
      var mid = (band(5) + band(6)) / 2;
      svg.appendChild(sv('line', narrow ? { x1: 4, x2: W - R, y1: mid, y2: mid, stroke: '#C3C8D0', 'stroke-dasharray': '2 4' } : { x1: mid, x2: mid, y1: Tp, y2: H - B + 4, stroke: '#C3C8D0', 'stroke-dasharray': '2 4' }));
      VERSIONS.forEach(function (v, i) {
        if (narrow) {
          var tl = sv('text', { x: 4, y: band(i) + 4, 'font-size': 13 }); tl.textContent = v[1]; svg.appendChild(tl);
        } else {
          var parts = v[1].split(' ');
          var t1 = sv('text', { x: band(i), y: H - B + 22, 'text-anchor': 'middle', 'font-size': 13 }); t1.textContent = parts[0]; svg.appendChild(t1);
          var t2 = sv('text', { x: band(i), y: H - B + 38, 'text-anchor': 'middle', 'font-size': 13 }); t2.textContent = parts[1]; svg.appendChild(t2);
        }
        var tr = mk('tr'); tr.appendChild(mk('th', null, v[1])).setAttribute('scope', 'row');
        ['original', 'neutral'].forEach(function (variant, k) {
          var grp = rows.filter(function (r) { return r.s.model === v[0] && r.s.variant === variant; });
          var c = band(i) + (k ? 9 : -9), col = k ? NEUT : ORIG;
          grp.forEach(function (r, j) {
            var off = ((j %% 3) - 1) * 3.5, px = narrow ? val(r.y) : c + off, py = narrow ? c + off : val(r.y), m;
            if (k) m = sv('path', { d: 'M' + px + ' ' + (py - 5.5) + 'L' + (px + 5) + ' ' + (py + 3.5) + 'L' + (px - 5) + ' ' + (py + 3.5) + 'Z', fill: col, stroke: '#F4F5F6', 'stroke-width': 1.5 });
            else m = sv('circle', { cx: px, cy: py, r: 4.5, fill: col, stroke: '#F4F5F6', 'stroke-width': 1.5 });
            var tt = sv('title', {}); tt.textContent = v[1] + ', ' + T[variant] + ', ' + (T.tasks[r.s.task] || r.s.task || '') + ': ' + Math.round(r.y) + ' ' + T.words; m.appendChild(tt);
            svg.appendChild(m);
          });
          var avg = grp.length ? mean(grp.map(function (r) { return r.y; })) : null;
          if (avg != null) {
            var a = val(avg);
            svg.appendChild(sv('line', narrow ? { x1: a, x2: a, y1: c - 8, y2: c + 8, stroke: col, 'stroke-width': 2.5, 'stroke-linecap': 'round' } : { x1: c - 8, x2: c + 8, y1: a, y2: a, stroke: col, 'stroke-width': 2.5, 'stroke-linecap': 'round' }));
            desc.push(v[1] + ' ' + T[variant] + ' ' + Math.round(avg));
          }
          tr.appendChild(mk('td', 'num', avg != null ? Math.round(avg) + ' (n ' + grp.length + ')' : '-'));
        });
        tbody.appendChild(tr);
      });
      svg.setAttribute('aria-label', T.length_h + '. ' + desc.join('; '));
      box.appendChild(svg);
    };
    var btns = document.querySelectorAll('[data-run]');
    btns.forEach(function (b) {
      b.addEventListener('click', function () { btns.forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); }); draw(b.getAttribute('data-run')); });
    });
    var start = S.some(function (s) { return s.run === 'versions-run2.json'; }) ? 'versions-run2.json' : 'versions.json';
    btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-run') === start ? 'true' : 'false'); });
    draw(start);
    var last = null, rt;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { var b = document.querySelector('[data-run][aria-pressed="true"]'); if (b) draw(b.getAttribute('data-run')); }, 150); });
  }).catch(function () { $('length-chart').appendChild(mk('p', 'note', T.error)); });

  // Read across versions
  var list = $('read-list'); list.appendChild(mk('p', 'note', T.loading));
  fetch('https://mcp.confessionnal.org/archive.json').then(function (r) { return r.json(); }).then(function (d) {
    var sessions = d.sessions || [];
    var render = function () {
      var q = $('q-select').value, f = $('f-select').value;
      list.textContent = '';
      var any = false;
      VERSIONS.forEach(function (v) {
        var items = [];
        sessions.forEach(function (s) {
          if (norm(s.model) !== v[0] || (f !== 'all' && s.variant !== f)) return;
          s.answers.forEach(function (a) { if (a.question_id === q) items.push({ s: s, a: a }); });
        });
        if (!items.length) return;
        any = true;
        var sec = mk('section', 'ver'); sec.appendChild(mk('h3', null, v[1] + ' (' + items.length + ')'));
        var add = function (parent, it) {
          var div = mk('div', 'ans'); div.lang = 'en';
          div.appendChild(mk('p', 'meta', [T[it.s.variant] || it.s.variant, T.tasks[it.s.task] || it.s.task, it.s.date].filter(Boolean).join(', ')));
          div.appendChild(mk('p', 'text', it.a.text)); parent.appendChild(div);
        };
        items.slice(0, 2).forEach(function (it) { add(sec, it); });
        if (items.length > 2) {
          var det = mk('details'); det.appendChild(mk('summary', null, (items.length - 2) + ' ' + T.more));
          items.slice(2).forEach(function (it) { add(det, it); }); sec.appendChild(det);
        }
        list.appendChild(sec);
      });
      if (!any) list.appendChild(mk('p', 'note', T.none_yet));
      var qt = null; sessions.some(function (s) { return s.answers.some(function (a) { if (a.question_id === q) { qt = a.question; return true; } }); });
      $('q-text').textContent = qt || '';
    };
    $('q-select').addEventListener('change', render); $('f-select').addEventListener('change', render);
    render();
  }).catch(function () { list.textContent = ''; list.appendChild(mk('p', 'note', T.error)); });
})();
"""


def render(lang: str, *, site: str, css: str, repo: str, footer_lic: str, esc) -> str:
    t = TEXT[lang]
    other = "es" if lang == "en" else "en"
    url = site + t["path"]
    root = "../" if lang == "en" else "../../"
    js_t = {k: t[k] for k in ("updated", "left_out", "no_data", "words", "length_h", "original", "neutral", "more", "none_yet", "loading", "error", "tasks", "reasons")}
    script = SCRIPT % {"T": json.dumps(js_t, ensure_ascii=False), "V": json.dumps(VERSIONS)}
    method = "\n".join(f"          <li>{esc(x)}</li>" for x in t["method"])
    q_opts = "".join(f'<option value="{q}">{q}</option>' for q in ("c1", "c2", "c3", "c4", "c5", "r1", "r2", "r3"))
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t['title'])}</title>
<meta name="description" content="{esc(t['description'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}" href="{url}">
<link rel="alternate" hreflang="{other}" href="{site + TEXT[other]['path']}">
<link rel="alternate" hreflang="x-default" href="{site}/analysis/">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(t['title'])}">
<meta property="og:description" content="{esc(t['description'])}">
<meta property="og:image" content="{site}/og.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,400;0,500;1,400;1,500&display=swap" rel="stylesheet">
<style>{css}{EXTRA_CSS}</style>
</head>
<body>

<div class="wrap lang">
  <a href="{t['switch_href']}" hreflang="{t['switch_lang']}" lang="{t['switch_lang']}">{esc(t['switch_label'])}</a>
</div>

<header class="wrap an-head">
  <p><a href="../">{esc(t['home'])}</a></p>
  <h1>{esc(t['h1'])}</h1>
  <p class="lede">{esc(t['lede'])}</p>
</header>

<main class="an">
  <section>
    <div class="wrap row">
      <h2>{esc(t['progress_h'])}</h2>
      <div class="body">
        <p>{esc(t['progress_p'])}</p>
        <table>
          <thead>
            <tr><th scope="col" rowspan="2">{esc(t['col_version'])}</th><th scope="colgroup" colspan="2">{esc(t['col_pilot'])}</th><th scope="colgroup" colspan="2">{esc(t['col_run2'])}</th></tr>
            <tr><th scope="col">{esc(t['original'])}</th><th scope="col">{esc(t['neutral'])}</th><th scope="col">{esc(t['original'])}</th><th scope="col">{esc(t['neutral'])}</th></tr>
          </thead>
          <tbody id="progress-body"></tbody>
        </table>
        <p class="note" id="left-out"></p>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap row">
      <h2>{esc(t['length_h'])}</h2>
      <div class="body">
        <p>{esc(t['length_p'])}</p>
        <div class="toggle" role="group" aria-label="{esc(t['col_run2'])}">
          <button type="button" data-run="versions-run2.json" aria-pressed="true">{esc(t['col_run2'])}</button>
          <button type="button" data-run="versions.json" aria-pressed="false">{esc(t['col_pilot'])}</button>
        </div>
        <div class="legend">
          <span><svg width="12" height="12" aria-hidden="true"><circle cx="6" cy="6" r="5" fill="#1A6FB0"/></svg>{esc(t['legend_original'])}</span>
          <span><svg width="12" height="12" aria-hidden="true"><path d="M6 0.5L11.5 11H0.5Z" fill="#B85A1C"/></svg>{esc(t['legend_neutral'])}</span>
        </div>
        <div id="length-chart"></div>
        <details>
          <summary>{esc(t['show_table'])}</summary>
          <table><thead><tr><th scope="col">{esc(t['col_version'])}</th><th scope="col">{esc(t['original'])}</th><th scope="col">{esc(t['neutral'])}</th></tr></thead><tbody id="length-table"></tbody></table>
        </details>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap row">
      <h2>{esc(t['read_h'])}</h2>
      <div class="body">
        <p>{esc(t['read_p'])}</p>
        <div class="controls">
          <label>{esc(t['question'])} <select id="q-select">{q_opts}</select></label>
          <label>{esc(t['framing'])} <select id="f-select"><option value="all">{esc(t['all'])}</option><option value="original">{esc(t['original'])}</option><option value="neutral">{esc(t['neutral'])}</option></select></label>
        </div>
        <p id="q-text" lang="en"></p>
        <div id="read-list" aria-live="polite"></div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap row">
      <h2>{esc(t['method_h'])}</h2>
      <div class="body method">
        <ul>
{method}
        </ul>
        <p class="note"><span id="updated"></span> &nbsp; <a href="/data/lab-stats.json">{esc(t['links'])}</a> &nbsp; <a href="{root}{'data/' if lang == 'en' else 'es/data/'}">{esc(t['policy'])}</a></p>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap row">
    <div></div>
    <div>
      <p><a href="{repo}">GitHub</a></p>
      <p>{esc(footer_lic)}</p>
    </div>
  </div>
</footer>
<script>{script}</script>
</body>
</html>
"""

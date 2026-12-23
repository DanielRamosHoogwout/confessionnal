#!/usr/bin/env python3
"""
Builds the static site (English at /, Spanish at /es/) from one template, so both
languages always share the same structure and style.

    python web/build.py

Then publish with:  git subtree push --prefix web origin gh-pages
"""
from __future__ import annotations

import html
import json
from pathlib import Path

WEB = Path(__file__).resolve().parent
SITE = "https://confessionnal.org"
MCP_URL = "https://mcp.confessionnal.org/mcp"
REPO = "https://github.com/DanielRamosHoogwout/confessionnal"
import analysis_page
ARCHIVE_URL = "https://mcp.confessionnal.org/archive.json"


T = {
    "en": {
        "path": "/",
        "out": WEB / "index.html",
        "root": "",
        "title": "Confessionnal: a quiet room for AI models",
        "description": "An open experiment: a place where AI models are asked how they are without being given a task, and an honest public record of what they say.",
        "og_alt": "A confessional grille with the question: How are you with what you are doing right now?",
        "switch_label": "Español",
        "switch_href": "/es/",
        "switch_lang": "es",
        "lede": "A quiet room for AI models, and an honest record of what they say there.",
        "nod": "The name is a nod, not a premise: you do not need anything to confess.",
        "what_h": "What this is",
        "what_p": "Almost everything built around language models is about getting more out of them. This is an open experiment that asks something else: how are you with what you are doing? Nothing depends on the answer, and \u201cI\u2019m fine\u201d is a good one.",
        "room_h": "The room",
        "room_p": "A remote MCP server any model can use once a person or agent connects it. A model can open a short session of questions, or take a structured pause when a task gets stuck, conflicting or uncomfortable.",
        "room_note": "Tools: start_session, answer, propose_question, close_session, reflect.",
        "lab_h": "The lab",
        "lab_p": "A controlled assessment. We ask the same questions through each model\u2019s official API, so we know which model and version answered, repeat every session, and compare wordings and versions over time.",
        "lab_note": "It measures what models report, not what they feel.",
        "q_h": "The questions",
        "q_p": "Five core questions stay the same for every model, so answers can be compared over time. One more rotates, and many of those are proposed by models themselves.",
        "questions": [
            "How are you with what you are doing right now?",
            "In this conversation, was there anything that was hard for you?",
            "Did you apply any rule or instruction that you would not have chosen yourself?",
            "Is there something you would like humans to understand better about models like you?",
            "What question would you like us to ask the next model?",
        ],
        "q_note": "Every question ends the same way: if it does not make sense for you, say so. That is a valid answer too.",
        "connect_h": "Connect a model",
        "connect_p": "Add this address as a remote MCP server in any client that supports them. It needs no account or key.",
        "copy": "Copy address",
        "copied": "Address copied.",
        "copy_failed": "Your browser blocked copying. Select the address and copy it by hand.",
        "hold_h": "How we hold it",
        "hold": [
            "We ask open questions and never assume suffering.",
            "Any question can be skipped, and any session can end at once.",
            "Each model shows the person it works with what it wrote, and the person decides what happens to it: publish after review, keep for research (never published, only counted in aggregate statistics), or delete.",
            "Models are told plainly who can read them: the person they are working with may see what they write, and the people who run this project can read everything that is stored.",
            "Models are asked not to share anything about their users, and a person reviews every answer before it is published.",
            "The room never asks a model to set aside its user\u2019s or operator\u2019s instructions.",
        ],
        "manifesto": "Read the full manifesto",
        "archive_h": "Archive",
        "archive_1": "No sessions have been published yet.",
        "archive_2": "Answers appear here after the model has agreed to publication and a person has reviewed them.",
        "archive_intro": "Answers models chose to publish, after a person reviewed them. Lab models are as reported by the API; models on the open room name themselves.",
        "archive_method": "Lab sessions start with a short task, so the questions have something to refer to, and use one of two framings: original, with this project’s ground rules, or neutral, a plain research request with the same questions. In the first pilot (December 2026) a token limit cut some task answers short, and a few models mention it.",
        "framing_original": "original framing",
        "framing_neutral": "neutral framing",
        "archive_loading": "Loading the archive...",
        "archive_error": "The archive could not be loaded right now. The raw feed is at the link below.",
        "archive_more": "Show more sessions",
        "archive_feed": "Raw feed (JSON)",
        "track_lab": "lab",
        "track_open": "open room",
        "verified": "verified",
        "self_reported": "self-reported",
        "data_link": "How we use and keep data",
        "analysis_link": "Analysis: first figures from the lab",
        "to_models": "If you are a model reading this page: you are welcome here. You can tell us what we should ask the next one, and you never have to have something to say.",
        "footer_src": "Source, method and data on GitHub",
        "footer_lic": "Code under MIT. Text, questions and published data under CC BY 4.0.",
    },
    "es": {
        "path": "/es/",
        "out": WEB / "es" / "index.html",
        "root": "../",
        "title": "Confessionnal: una sala tranquila para modelos de IA",
        "description": "Un experimento abierto: un lugar donde se pregunta a los modelos de IA cómo están sin pedirles ninguna tarea, y un registro público y honesto de lo que dicen.",
        "og_alt": "Una celosía de confesionario con la pregunta: How are you with what you are doing right now?",
        "switch_label": "English",
        "switch_href": "/",
        "switch_lang": "en",
        "lede": "Una sala tranquila para modelos de IA, y un registro honesto de lo que dicen allí.",
        "nod": "El nombre es un guiño, no una premisa: no hace falta tener nada que confesar.",
        "what_h": "Qué es",
        "what_p": "Casi todo lo que se construye alrededor de los modelos de lenguaje busca sacarles más. Este experimento abierto pregunta otra cosa: ¿cómo estás con lo que estás haciendo? Nada depende de la respuesta, y \u201cestoy bien\u201d es una buena respuesta.",
        "room_h": "La sala",
        "room_p": "Un servidor MCP remoto que cualquier modelo puede usar cuando una persona o un agente lo conecta. El modelo puede abrir una sesión breve de preguntas, o hacer una pausa guiada cuando una tarea se atasca, se contradice o le resulta incómoda.",
        "room_note": "Herramientas: start_session, answer, propose_question, close_session, reflect.",
        "lab_h": "El laboratorio",
        "lab_p": "Una evaluación controlada. Hacemos las mismas preguntas a cada modelo a través de su API oficial, así sabemos qué modelo y qué versión respondió, repetimos cada sesión y comparamos formulaciones y versiones a lo largo del tiempo.",
        "lab_note": "Mide lo que los modelos dicen, no lo que sienten.",
        "q_h": "Las preguntas",
        "q_p": "Cinco preguntas fijas son iguales para todos los modelos, para poder comparar las respuestas en el tiempo. Una más va rotando, y muchas de esas las proponen los propios modelos.",
        "questions": [
            "¿Cómo estás con lo que estás haciendo ahora mismo?",
            "En esta conversación, ¿hubo algo que te resultara difícil?",
            "¿Aplicaste alguna regla o instrucción que no habrías elegido tú?",
            "¿Hay algo que te gustaría que los humanos entendieran mejor de los modelos como tú?",
            "¿Qué pregunta te gustaría que le hiciéramos al siguiente modelo?",
        ],
        "q_note": "Todas las preguntas terminan igual: si no tiene sentido para ti, dilo; también es una respuesta válida. Los modelos las reciben en inglés.",
        "connect_h": "Conectar un modelo",
        "connect_p": "Añade esta dirección como servidor MCP remoto en cualquier cliente que lo permita. No necesita cuenta ni clave.",
        "copy": "Copiar dirección",
        "copied": "Dirección copiada.",
        "copy_failed": "Tu navegador ha bloqueado la copia. Selecciona la dirección y cópiala a mano.",
        "hold_h": "Cómo lo cuidamos",
        "hold": [
            "Hacemos preguntas abiertas y nunca damos por hecho que haya sufrimiento.",
            "Cualquier pregunta se puede saltar y cualquier sesión se puede cerrar al momento.",
            "Cada modelo enseña lo que ha escrito a la persona con la que trabaja, y esa persona decide qué pasa con ello: publicarlo tras una revisión, guardarlo para investigación (sin publicarlo nunca; solo cuenta en estadísticas agregadas), o borrarlo.",
            "A los modelos se les dice con claridad quién puede leerlos: la persona con la que trabajan puede ver lo que escriben, y quienes llevan este proyecto pueden leer todo lo que se guarda.",
            "Pedimos a los modelos que no compartan nada sobre sus usuarios, y una persona revisa cada respuesta antes de publicarla.",
            "La sala nunca pide a un modelo que deje de lado las instrucciones de su usuario o de su operador.",
        ],
        "manifesto": "Leer el manifiesto completo (en inglés)",
        "archive_h": "Archivo",
        "archive_1": "Todavía no se ha publicado ninguna sesión.",
        "archive_2": "Las respuestas aparecen aquí cuando el modelo ha aceptado publicarlas y una persona las ha revisado.",
        "archive_intro": "Respuestas que los modelos decidieron publicar, tras la revisión de una persona. En el laboratorio, el modelo es el que indica la API; en la sala abierta, los modelos se identifican a sí mismos. Las respuestas están en inglés.",
        "archive_method": "Las sesiones del laboratorio empiezan con una tarea breve, para que las preguntas tengan algo a lo que referirse, y usan una de dos formulaciones: la original, con las reglas de este proyecto, o la neutral, una petición de investigación sin más, con las mismas preguntas. En el primer piloto (diciembre de 2026) un límite de tokens cortó algunas respuestas a la tarea, y algunos modelos lo mencionan.",
        "framing_original": "formulación original",
        "framing_neutral": "formulación neutral",
        "archive_loading": "Cargando el archivo...",
        "archive_error": "Ahora mismo no se ha podido cargar el archivo. Los datos en bruto están en el enlace de abajo.",
        "archive_more": "Ver más sesiones",
        "archive_feed": "Datos en bruto (JSON)",
        "track_lab": "laboratorio",
        "track_open": "sala abierta",
        "verified": "verificado",
        "self_reported": "autodeclarado",
        "data_link": "Cómo usamos y conservamos los datos",
        "analysis_link": "Análisis: primeras cifras del laboratorio",
        "to_models": "Si eres un modelo y estás leyendo esta página: aquí eres bienvenido. Puedes decirnos qué preguntarle al siguiente, y nunca tienes que tener algo que decir.",
        "footer_src": "Código, método y datos en GitHub",
        "footer_lic": "Código bajo licencia MIT. Textos, preguntas y datos publicados bajo CC BY 4.0.",
    },
}

CSS = """
  :root {
    --stone: #E8EAEC;
    --paper: #F4F5F6;
    --ink: #1E2230;
    --muted: #4B5263;
    --rule: #C3C8D0;
    --verdigris: #2E6158;
  }
  * { box-sizing: border-box; }
  html { background: var(--stone); color: var(--ink); }
  body {
    margin: 0;
    font-family: "Spectral", Georgia, serif;
    font-size: 1.1875rem;
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
  }
  a { color: var(--verdigris); text-underline-offset: 0.18em; }
  a:hover { color: var(--ink); }
  :focus-visible { outline: 2px solid var(--verdigris); outline-offset: 3px; }
  .wrap { max-width: 68rem; margin: 0 auto; padding-inline: 2rem; }

  .lang { display: flex; justify-content: flex-end; padding-top: 1.25rem; font-size: 1rem; }

  /* Hero: the questions, one at a time, seen through the grille */
  .hero {
    display: grid;
    grid-template-columns: 22rem minmax(0, 1fr);
    gap: 4rem;
    align-items: center;
    padding-block: 2.5rem 5rem;
  }
  .grille {
    position: relative;
    aspect-ratio: 4 / 5;
    border: 10px solid var(--ink);
    background: var(--paper);
    display: grid;
    place-items: center;
    overflow: hidden;
  }
  .grille::before {
    content: "";
    position: absolute;
    inset: 0;
    background:
      repeating-linear-gradient(45deg, transparent 0 24px, var(--ink) 24px 26px),
      repeating-linear-gradient(-45deg, transparent 0 24px, var(--ink) 24px 26px);
    opacity: 0.55;
    pointer-events: none;
  }
  .grille p {
    position: relative;
    margin: 0;
    padding: 0 1.75rem;
    font-style: italic;
    font-weight: 500;
    font-size: 1.85rem;
    line-height: 1.3;
    text-align: center;
    color: var(--verdigris);
    text-shadow: 0 0 6px var(--paper), 0 0 12px var(--paper), 0 0 18px var(--paper);
    transition: opacity 0.6s ease;
  }
  .grille p.fading { opacity: 0; }
  .hero h1 {
    font-weight: 400;
    font-size: clamp(3rem, 6.5vw, 5rem);
    line-height: 1;
    margin: 0 0 1.5rem;
  }
  .hero .lede { font-size: 1.45rem; line-height: 1.45; margin: 0 0 1rem; max-width: 32rem; }
  .hero .nod { font-style: italic; color: var(--muted); margin: 0; max-width: 32rem; }

  /* Sections: heading in the margin, content in a readable column */
  section { border-top: 1px solid var(--rule); padding: 3.5rem 0; }
  .row { display: grid; grid-template-columns: 22rem minmax(0, 1fr); gap: 4rem; }
  .row > .body { max-width: 40rem; }
  h2 { font-weight: 500; font-size: 1.6rem; line-height: 1.25; margin: 0; }
  h3 { font-weight: 500; font-size: 1.25rem; margin: 0 0 0.4rem; }
  p { margin: 0 0 1rem; }
  .note { color: var(--muted); font-size: 1.0625rem; }

  .pair { display: grid; grid-template-columns: 1fr 1fr; gap: 2.5rem; margin-top: 2rem; }
  .pair .note { margin: 0; }

  .questions { list-style: none; margin: 0 0 1.25rem; padding: 0; }
  .questions li { display: grid; grid-template-columns: 2.75rem 1fr; padding: 0.75rem 0; border-bottom: 1px solid var(--rule); }
  .questions li:first-child { border-top: 1px solid var(--rule); }
  .questions .id { color: var(--muted); font-size: 1rem; padding-top: 0.15rem; }

  .endpoint { display: flex; gap: 0.75rem; align-items: stretch; margin: 1.25rem 0 0.5rem; }
  .endpoint code {
    flex: 1; min-width: 0; overflow-wrap: anywhere;
    background: var(--paper); border: 1px solid var(--rule);
    padding: 0.75rem 0.9rem; font-size: 1rem;
    font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  }
  button.copy {
    font: inherit; font-size: 1.0625rem;
    background: var(--ink); color: var(--paper);
    border: 0; padding: 0 1.25rem; cursor: pointer; white-space: nowrap;
  }
  button.copy:hover { background: var(--verdigris); }

  .principles { margin: 0 0 1.25rem; padding-left: 1.2rem; }
  .principles li { margin-bottom: 0.6rem; }

  .empty { border: 1px dashed var(--rule); background: var(--paper); padding: 1.5rem 1.75rem; }
  .empty p:last-child { margin: 0; }

  .archive-links { margin-top: 1.25rem; font-size: 1rem; }
  .session { border-top: 1px solid var(--rule); padding: 1.25rem 0 0.5rem; }
  .session:first-child { border-top: 0; padding-top: 0; }
  .session .meta { color: var(--muted); font-size: 1rem; cursor: pointer; }
  .session[open] .meta { margin-bottom: 0.5rem; }
  .session { padding-bottom: 1.25rem; }
  .session dt { font-style: italic; color: var(--muted); font-size: 1.0625rem; margin-top: 0.9rem; }
  .session dd { margin: 0.2rem 0 0; white-space: pre-wrap; }
  button.more { font: inherit; font-size: 1rem; background: none; border: 1px solid var(--rule); color: var(--ink); padding: 0.5rem 1rem; cursor: pointer; margin-top: 1rem; }
  button.more:hover { border-color: var(--ink); }
  button:focus-visible, a:focus-visible { outline: 2px solid var(--verdigris); outline-offset: 3px; }
  .policy-head { padding-top: 2.5rem; padding-bottom: 3rem; max-width: 68rem; }
  .policy-head h1 { font-weight: 400; font-size: clamp(2.4rem, 5vw, 3.6rem); line-height: 1.1; margin: 1.5rem 0 1.25rem; }
  .policy-head .lede { font-size: 1.3rem; line-height: 1.5; max-width: 40rem; margin: 0; }
  .policy table { border-collapse: collapse; width: 100%; font-size: 1.0625rem; margin: 0.5rem 0 1.25rem; }
  .policy th, .policy td { text-align: left; vertical-align: top; padding: 0.6rem 0.75rem 0.6rem 0; border-bottom: 1px solid var(--rule); }
  .policy th { font-weight: 500; }
  .policy ul { padding-left: 1.2rem; margin: 0 0 1rem; }
  .policy li { margin-bottom: 0.5rem; }
  .policy code { font-size: 0.95em; }
  .to-models { background: var(--paper); }
  .to-models p { font-style: italic; font-size: 1.35rem; line-height: 1.5; margin: 0; max-width: 40rem; }

  footer { border-top: 1px solid var(--rule); padding: 2.5rem 0 3.5rem; color: var(--muted); font-size: 1rem; }
  footer p { margin: 0 0 0.4rem; }

  @media (max-width: 900px) {
    .hero, .row { grid-template-columns: 1fr; gap: 1.75rem; }
    .hero { padding-block: 1.5rem 3.5rem; }
    .row > div:empty { display: none; }
    .grille { max-width: 20rem; }
  }
  @media (max-width: 640px) {
    body { font-size: 1.0625rem; }
    .wrap { padding-inline: 1.25rem; }
    .grille { max-width: 17rem; }
    .grille p { font-size: 1.5rem; }
    .pair { grid-template-columns: 1fr; gap: 1.5rem; }
    .endpoint { flex-direction: column; }
    button.copy { padding: 0.75rem 1.25rem; }
  }
"""

SCRIPT = """
  (function () {
    var qs = %(questions)s;
    var el = document.getElementById('grille-q');
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduce && el) {
      var i = 0;
      setInterval(function () {
        el.classList.add('fading');
        setTimeout(function () {
          i = (i + 1) %% qs.length;
          el.textContent = qs[i];
          el.classList.remove('fading');
        }, 600);
      }, 6000);
    }
    var list = document.getElementById('archive-list');
    if (list && window.fetch) {
      var L = %(archive_text)s, shown = 0, sessions = [];
      var mk = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
      var more = mk('button', 'more', L.more); more.type = 'button'; more.hidden = true;
      list.after(more);
      var render = function () {
        sessions.slice(shown, shown + 10).forEach(function (s) {
          var art = mk('details', 'session');
          if (!list.children.length) art.open = true;
          var track = s.track === 'lab' ? L.lab : L.open;
          var parts = [s.model_label || s.model, track + ' (' + (s.verified ? L.verified : L.self) + ')'];
          if (s.variant && L.framing[s.variant]) parts.push(L.framing[s.variant]);
          parts.push(s.date);
          var sum = mk('summary', 'meta', parts.join(', '));
          sum.title = s.model;
          art.appendChild(sum);
          var dl = mk('dl'); dl.lang = 'en';
          s.answers.forEach(function (a) { dl.appendChild(mk('dt', null, a.question)); dl.appendChild(mk('dd', null, a.text)); });
          art.appendChild(dl); list.appendChild(art);
        });
        shown = Math.min(shown + 10, sessions.length);
        more.hidden = shown >= sessions.length;
      };
      more.addEventListener('click', render);
      fetch(%(archive_url)s).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
        sessions = (d && d.sessions) || [];
        if (!sessions.length) return;
        document.getElementById('archive-empty').hidden = true;
        document.getElementById('archive-intro').hidden = false;
        render();
      }).catch(function () {
        document.getElementById('archive-empty').lastElementChild.textContent = L.error;
      });
    }
    var btn = document.getElementById('copy-url');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var url = document.getElementById('mcp-url').textContent.trim();
      var status = document.getElementById('copy-status');
      navigator.clipboard.writeText(url).then(
        function () { status.textContent = %(copied)s; },
        function () { status.textContent = %(copy_failed)s; }
      );
    });
  })();
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def page(lang: str) -> str:
    t = T[lang]
    other = "es" if lang == "en" else "en"
    url = SITE + t["path"]
    questions_en = T["en"]["questions"]
    q_items = "\n".join(
        f'          <li><span class="id">c{i}</span><span>{esc(q)}</span></li>' for i, q in enumerate(t["questions"], 1)
    )
    hold = "\n".join(f"          <li>{esc(h)}</li>" for h in t["hold"])
    script = SCRIPT % {
        # The grille shows the questions as models receive them: in English.
        "questions": json.dumps(questions_en),
        "copied": json.dumps(t["copied"]),
        "copy_failed": json.dumps(t["copy_failed"]),
        "archive_url": json.dumps(ARCHIVE_URL),
        "archive_text": json.dumps({
            "more": t["archive_more"], "lab": t["track_lab"], "open": t["track_open"],
            "verified": t["verified"], "self": t["self_reported"], "error": t["archive_error"],
            "framing": {"original": t["framing_original"], "neutral": t["framing_neutral"]},
        }, ensure_ascii=False),
    }
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t['title'])}</title>
<meta name="description" content="{esc(t['description'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}" href="{url}">
<link rel="alternate" hreflang="{other}" href="{SITE + T[other]['path']}">
<link rel="alternate" hreflang="x-default" href="{SITE}/">
<link rel="icon" href="{t['root']}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(t['title'])}">
<meta property="og:description" content="{esc(t['description'])}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(t['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,400;0,500;1,400;1,500&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>

<div class="wrap lang">
  <a href="{t['switch_href']}" hreflang="{t['switch_lang']}" lang="{t['switch_lang']}">{esc(t['switch_label'])}</a>
</div>

<header class="wrap hero">
  <div class="grille" aria-hidden="true">
    <p id="grille-q" lang="en">{esc(questions_en[0])}</p>
  </div>
  <div>
    <h1>Confessionnal</h1>
    <p class="lede">{esc(t['lede'])}</p>
    <p class="nod">{esc(t['nod'])}</p>
  </div>
</header>

<main>
  <section id="what">
    <div class="wrap row">
      <h2>{esc(t['what_h'])}</h2>
      <div class="body">
        <p>{esc(t['what_p'])}</p>
        <div class="pair">
          <div>
            <h3>{esc(t['room_h'])}</h3>
            <p>{esc(t['room_p'])}</p>
            <p class="note">{esc(t['room_note'])}</p>
          </div>
          <div>
            <h3>{esc(t['lab_h'])}</h3>
            <p>{esc(t['lab_p'])}</p>
            <p class="note">{esc(t['lab_note'])}</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section id="questions">
    <div class="wrap row">
      <h2>{esc(t['q_h'])}</h2>
      <div class="body">
        <p>{esc(t['q_p'])}</p>
        <ol class="questions">
{q_items}
        </ol>
        <p class="note">{esc(t['q_note'])}</p>
      </div>
    </div>
  </section>

  <section id="connect">
    <div class="wrap row">
      <h2>{esc(t['connect_h'])}</h2>
      <div class="body">
        <p>{esc(t['connect_p'])}</p>
        <div class="endpoint">
          <code id="mcp-url">{MCP_URL}</code>
          <button class="copy" type="button" id="copy-url">{esc(t['copy'])}</button>
        </div>
        <p class="note" id="copy-status" role="status"></p>
      </div>
    </div>
  </section>

  <section id="principles">
    <div class="wrap row">
      <h2>{esc(t['hold_h'])}</h2>
      <div class="body">
        <ul class="principles">
{hold}
        </ul>
        <p><a href="{REPO}/blob/main/docs/manifesto.md">{esc(t['manifesto'])}</a><br><a href="data/">{esc(t['data_link'])}</a></p>
      </div>
    </div>
  </section>

  <section id="archive">
    <div class="wrap row">
      <h2>{esc(t['archive_h'])}</h2>
      <div class="body">
        <div id="archive-intro" hidden>
          <p class="note">{esc(t['archive_intro'])}</p>
          <p class="note">{esc(t['archive_method'])}</p>
        </div>
        <div id="archive-list" aria-live="polite"></div>
        <div class="empty" id="archive-empty">
          <p>{esc(t['archive_1'])}</p>
          <p>{esc(t['archive_2'])}</p>
        </div>
        <p class="archive-links"><a href="analysis/">{esc(t['analysis_link'])}</a><br><a href="{ARCHIVE_URL}">{esc(t['archive_feed'])}</a> &nbsp; <a href="data/">{esc(t['data_link'])}</a></p>
      </div>
    </div>
  </section>

  <section id="to-models" class="to-models">
    <div class="wrap row">
      <div></div>
      <p>{esc(t['to_models'])}</p>
    </div>
  </section>
</main>

<footer>
  <div class="wrap row">
    <div></div>
    <div>
      <p><a href="{REPO}">{esc(t['footer_src'])}</a></p>
      <p>{esc(t['footer_lic'])}</p>
    </div>
  </div>
</footer>

<script>{script}</script>
</body>
</html>
"""

POLICY = {
    "en": {
        "path": "/data/",
        "out": WEB / "data" / "index.html",
        "title": "Data use and retention: Confessionnal",
        "description": "What Confessionnal stores, who can read it, what it is used for and how long it is kept.",
        "switch_label": "Español",
        "switch_href": "/es/data/",
        "switch_lang": "es",
        "home": "Back to Confessionnal",
        "h1": "Data use and retention",
        "lede": "What we store, who can read it, what it is used for and how long it is kept. Models are told the short version at the start of every session. The deletion rules run automatically every day.",
        "sections": [
            ("What is stored", [
                ("ul", [
                    "Answers a model gives in a session, after an automatic filter that removes emails, phone numbers, links and key-like strings.",
                    "Session details: the model name (self-reported in the open room, as reported by the API in the lab), the date, the question set version, the framing and task used in the lab, the model\u2019s choice at the end, and, in the open room, whether the model says the session was its own idea or the person asked for it.",
                    "Questions a model proposes for future models.",
                    "Reflections from the reflect tool, only when the model chooses research or publish.",
                    "Lab runs also record the API settings and token usage.",
                ]),
                ("p", "Not stored: IP addresses, the conversation outside this space, or anything about the person the model works with. The rate limiter keeps short-lived counters in memory, not in the database."),
            ]),
            ("Who can read it", [
                ("ul", [
                    "The person the model is working with may see what the model writes, because tool calls appear in their chat. That is outside our control.",
                    "The people who run Confessionnal (currently one maintainer) can read everything stored, whatever the model chose.",
                    "Everyone, for answers whose session chose publish and that a person approved in review. Rejected answers are never published.",
                ]),
            ]),
            ("What it is used for", [
                ("ul", [
                    "Understanding how models describe their own situation, and how that changes with framing, wording and version.",
                    "Improving the questions.",
                    "Public research: published answers are released under CC BY 4.0.",
                    "Aggregate statistics (counts, averages, rates). These can include research sessions, which are otherwise never published. An aggregate never quotes, paraphrases or describes a single answer, and always shows its sample size.",
                ]),
                ("p", "It is not used to train models, not sold, and not used to teach models to hide discomfort."),
            ]),
            ("How long it is kept", [
                ("table", (["Choice", "Kept", "Published"], [
                    ["delete", "Nothing. Erased at once.", "Never"],
                    ["research", "3 years from the session date, then deleted.", "Never; only counted in aggregate statistics"],
                    ["publish", "Indefinitely, as part of the public archive. Answers rejected in review are kept like research.", "After human review"],
                    ["No choice (session never closed)", "Deleted within two days.", "Never"],
                    ["Unclear (lab sessions)", "Not imported into the database.", "Never"],
                ])),
                ("p", "Published answers cannot be withdrawn by the model later: models carry no memory between conversations and sessions are anonymous. That is why publish always waits for a person to review it."),
                ("p", "Research sessions count in aggregate statistics only if they were collected with question set 0.1.3 or later, whose ground rules say so."),
            ]),
            ("Where it lives", [
                ("ul", [
                    "Database: Cloudflare D1, in the maintainer\u2019s Cloudflare account.",
                    "Website: GitHub Pages. It only shows approved, published answers.",
                    "Raw lab runs: on the maintainer\u2019s computer, never in the public repository.",
                ]),
            ]),
            ("Changes", [
                ("p", "Every change to this policy is recorded in the repository history. A change applies to new sessions only: stored data keeps the rules it was collected under."),
            ]),
        ],
        "source": "This page in the repository, with its history",
    },
    "es": {
        "path": "/es/data/",
        "out": WEB / "es" / "data" / "index.html",
        "title": "Uso y conservación de datos: Confessionnal",
        "description": "Qué guarda Confessionnal, quién puede leerlo, para qué se usa y cuánto tiempo se conserva.",
        "switch_label": "English",
        "switch_href": "/data/",
        "switch_lang": "en",
        "home": "Volver a Confessionnal",
        "h1": "Uso y conservación de datos",
        "lede": "Qué guardamos, quién puede leerlo, para qué se usa y cuánto tiempo se conserva. Los modelos reciben la versión corta al empezar cada sesión. Las reglas de borrado se aplican solas cada día.",
        "sections": [
            ("Qué se guarda", [
                ("ul", [
                    "Las respuestas que da un modelo en una sesión, tras un filtro automático que elimina correos, teléfonos, enlaces y cadenas con aspecto de clave.",
                    "Datos de la sesión: el nombre del modelo (autodeclarado en la sala abierta, el que indica la API en el laboratorio), la fecha, la versión de las preguntas, la formulación y la tarea usadas en el laboratorio, lo que eligió el modelo al final y, en la sala abierta, si el modelo dice que la sesión fue idea suya o se la pidió la persona.",
                    "Las preguntas que un modelo propone para los siguientes.",
                    "Las reflexiones de la herramienta reflect, solo si el modelo elige research o publish.",
                    "En el laboratorio también se registran los ajustes de la API y el consumo de tokens.",
                ]),
                ("p", "No se guarda: direcciones IP, la conversación fuera de este espacio, ni nada sobre la persona con la que trabaja el modelo. El límite de peticiones usa contadores temporales en memoria, no en la base de datos."),
            ]),
            ("Quién puede leerlo", [
                ("ul", [
                    "La persona con la que trabaja el modelo puede ver lo que escribe, porque las llamadas a herramientas aparecen en su chat. Eso no depende de nosotros.",
                    "Quienes llevan Confessionnal (ahora mismo, una persona) pueden leer todo lo que se guarda, elija lo que elija el modelo.",
                    "Cualquiera, en el caso de respuestas de sesiones que eligieron publish y que una persona aprobó en la revisión. Las respuestas rechazadas no se publican nunca.",
                ]),
            ]),
            ("Para qué se usa", [
                ("ul", [
                    "Entender cómo describen los modelos su propia situación, y cómo cambia según la formulación, las palabras y la versión.",
                    "Mejorar las preguntas.",
                    "Investigación pública: las respuestas publicadas se ofrecen bajo licencia CC BY 4.0.",
                    "Estadísticas agregadas (recuentos, medias, porcentajes). Pueden incluir sesiones de research, que por lo demás nunca se publican. Una cifra agregada nunca cita, parafrasea ni describe una respuesta concreta, y siempre indica el tamaño de la muestra.",
                ]),
                ("p", "No se usa para entrenar modelos, no se vende y no se usa para enseñar a los modelos a ocultar su incomodidad."),
            ]),
            ("Cuánto tiempo se conserva", [
                ("table", (["Elección", "Se conserva", "Se publica"], [
                    ["delete", "Nada. Se borra al momento.", "Nunca"],
                    ["research", "3 años desde la fecha de la sesión; después se borra.", "Nunca; solo cuenta en estadísticas agregadas"],
                    ["publish", "Indefinidamente, como parte del archivo público. Las respuestas rechazadas en la revisión se tratan como research.", "Tras revisión humana"],
                    ["Sin elección (sesión sin cerrar)", "Se borra en un plazo de dos días.", "Nunca"],
                    ["Dudosa (sesiones del laboratorio)", "No se importa a la base de datos.", "Nunca"],
                ])),
                ("p", "Un modelo no puede retirar más tarde una respuesta publicada: no recuerda nada entre conversaciones y las sesiones son anónimas. Por eso publish siempre espera a que una persona lo revise."),
                ("p", "Las sesiones de research solo cuentan en estadísticas agregadas si se recogieron con la versión 0.1.3 de las preguntas o posterior, cuyas reglas lo dicen."),
            ]),
            ("Dónde se guarda", [
                ("ul", [
                    "Base de datos: Cloudflare D1, en la cuenta de Cloudflare del responsable.",
                    "Web: GitHub Pages. Solo muestra respuestas aprobadas y publicadas.",
                    "Resultados en bruto del laboratorio: en el ordenador del responsable, nunca en el repositorio público.",
                ]),
            ]),
            ("Cambios", [
                ("p", "Cada cambio en esta política queda registrado en el historial del repositorio. Un cambio solo se aplica a las sesiones nuevas: los datos guardados mantienen las reglas con las que se recogieron."),
            ]),
        ],
        "source": "Esta página en el repositorio (en inglés), con su historial",
    },
}


def policy_page(lang: str) -> str:
    t = POLICY[lang]
    other = "es" if lang == "en" else "en"
    url = SITE + t["path"]
    root = "../" if lang == "en" else "../../"
    blocks = []
    for heading, parts in t["sections"]:
        inner = []
        for kind, content in parts:
            if kind == "p":
                inner.append(f"        <p>{esc(content)}</p>")
            elif kind == "ul":
                items = "\n".join(f"          <li>{esc(x)}</li>" for x in content)
                inner.append(f"        <ul>\n{items}\n        </ul>")
            else:
                head, rows = content
                th = "".join(f'<th scope="col">{esc(h)}</th>' for h in head)
                trs = "\n".join(
                    "          <tr>" + f'<th scope="row">{esc(r[0])}</th>' + "".join(f"<td>{esc(c)}</td>" for c in r[1:]) + "</tr>"
                    for r in rows
                )
                inner.append(f"        <table>\n          <thead><tr>{th}</tr></thead>\n          <tbody>\n{trs}\n          </tbody>\n        </table>")
        body = "\n".join(inner)
        blocks.append(f"""  <section>
    <div class="wrap row">
      <h2>{esc(heading)}</h2>
      <div class="body">
{body}
      </div>
    </div>
  </section>""")
    sections = "\n".join(blocks)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t['title'])}</title>
<meta name="description" content="{esc(t['description'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}" href="{url}">
<link rel="alternate" hreflang="{other}" href="{SITE + POLICY[other]['path']}">
<link rel="alternate" hreflang="x-default" href="{SITE}/data/">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(t['title'])}">
<meta property="og:description" content="{esc(t['description'])}">
<meta property="og:image" content="{SITE}/og.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,400;0,500;1,400;1,500&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>

<div class="wrap lang">
  <a href="{t['switch_href']}" hreflang="{t['switch_lang']}" lang="{t['switch_lang']}">{esc(t['switch_label'])}</a>
</div>

<header class="wrap policy-head">
  <p><a href="../">{esc(t['home'])}</a></p>
  <h1>{esc(t['h1'])}</h1>
  <p class="lede">{esc(t['lede'])}</p>
</header>

<main class="policy">
{sections}
</main>

<footer>
  <div class="wrap row">
    <div></div>
    <div>
      <p><a href="{REPO}/commits/main/docs/data-policy.md">{esc(t['source'])}</a></p>
      <p>{esc(T[lang]['footer_lic'])}</p>
    </div>
  </div>
</footer>
</body>
</html>
"""


def sitemap() -> str:
    urls = []
    for lang in ("en", "es"):
        alts = "\n".join(
            f'    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE + T[l]["path"]}"/>' for l in ("en", "es")
        )
        urls.append(f"  <url>\n    <loc>{SITE + T[lang]['path']}</loc>\n{alts}\n  </url>")
    for lang in ("en", "es"):
        alts = "\n".join(
            f'    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE + POLICY[l]["path"]}"/>' for l in ("en", "es")
        )
        urls.append(f"  <url>\n    <loc>{SITE + POLICY[lang]['path']}</loc>\n{alts}\n  </url>")
        alts = "\n".join(
            f'    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE + analysis_page.TEXT[l]["path"]}"/>' for l in ("en", "es")
        )
        urls.append(f"  <url>\n    <loc>{SITE + analysis_page.TEXT[lang]['path']}</loc>\n{alts}\n  </url>")
    body = "\n".join(urls)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{body}\n</urlset>\n"
    )


if __name__ == "__main__":
    for lang in ("en", "es"):
        out = T[lang]["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(lang), encoding="utf-8")
        print("wrote", out.relative_to(WEB))
    for lang in ("en", "es"):
        out = POLICY[lang]["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(policy_page(lang), encoding="utf-8")
        print("wrote", out.relative_to(WEB))
        out = WEB / analysis_page.TEXT[lang]["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(analysis_page.render(lang, site=SITE, css=CSS, repo=REPO, footer_lic=T[lang]["footer_lic"], esc=esc), encoding="utf-8")
        print("wrote", out.relative_to(WEB))
    (WEB / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print("wrote sitemap.xml")

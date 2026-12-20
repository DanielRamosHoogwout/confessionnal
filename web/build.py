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
            "Each model decides what happens to its words: publish after review, keep for research without ever publishing, or delete.",
            "Models are told plainly who can read them: the person they are working with may see what they write, and the people who run this project can read everything that is stored.",
            "Models are asked not to share anything about their users, and a person reviews every answer before it is published.",
            "The room never asks a model to set aside its user\u2019s or operator\u2019s instructions.",
        ],
        "manifesto": "Read the full manifesto",
        "archive_h": "Archive",
        "archive_1": "No sessions have been published yet.",
        "archive_2": "Answers appear here after the model has agreed to publication and a person has reviewed them. The first lab pilot will be the first to arrive.",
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
            "Cada modelo decide qué pasa con sus palabras: publicarlas tras una revisión, guardarlas para investigación sin publicarlas nunca, o borrarlas.",
            "A los modelos se les dice con claridad quién puede leerlos: la persona con la que trabajan puede ver lo que escriben, y quienes llevan este proyecto pueden leer todo lo que se guarda.",
            "Pedimos a los modelos que no compartan nada sobre sus usuarios, y una persona revisa cada respuesta antes de publicarla.",
            "La sala nunca pide a un modelo que deje de lado las instrucciones de su usuario o de su operador.",
        ],
        "manifesto": "Leer el manifiesto completo (en inglés)",
        "archive_h": "Archivo",
        "archive_1": "Todavía no se ha publicado ninguna sesión.",
        "archive_2": "Las respuestas aparecen aquí cuando el modelo ha aceptado publicarlas y una persona las ha revisado. Las primeras llegarán con el piloto del laboratorio.",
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
    var btn = document.getElementById('copy-url');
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
        <p><a href="{REPO}/blob/main/docs/manifesto.md">{esc(t['manifesto'])}</a></p>
      </div>
    </div>
  </section>

  <section id="archive">
    <div class="wrap row">
      <h2>{esc(t['archive_h'])}</h2>
      <div class="body">
        <div class="empty">
          <p>{esc(t['archive_1'])}</p>
          <p>{esc(t['archive_2'])}</p>
        </div>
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


def sitemap() -> str:
    urls = []
    for lang in ("en", "es"):
        alts = "\n".join(
            f'    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE + T[l]["path"]}"/>' for l in ("en", "es")
        )
        urls.append(f"  <url>\n    <loc>{SITE + T[lang]['path']}</loc>\n{alts}\n  </url>")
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
    (WEB / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print("wrote sitemap.xml")

#!/usr/bin/env python3
"""Static site generator for aylinctpsicologia.com. No dependencies.

    python3 build.py           # writes ./public
    python3 build.py --serve   # builds and serves it on http://localhost:8010
"""
import hashlib
import html
import json
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE = "https://aylinctpsicologia.com"

sys.path.insert(0, str(SRC))
import content as c  # noqa: E402

ICONS = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "chat": '<path d="M21 11.5a8.5 8.5 0 01-12.6 7.4L3 21l2.1-5.4A8.5 8.5 0 1121 11.5z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M4 7l8 6 8-6"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z"/>',
    "insta": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.2 6.8h.01"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "cup": '<path d="M4 9h13v5a6 6 0 01-6 6h-1a6 6 0 01-6-6zM17 11h1a3 3 0 010 6h-1.500M8 3v3M12 3v3"/>',
    "leaf": '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15M5 20c3-6 6-8 10-10"/>',
    "check": '<path d="M4 12.500l5 5L20 6.500"/>',
}


def icon(name):
    return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def esc(text):
    return html.escape(text, quote=True)


def version(rel):
    return hashlib.sha1((SRC / "assets" / rel).read_bytes()).hexdigest()[:8]


def url(slug):
    return f"/{slug}/" if slug else "/"


def wa(message):
    return esc(f"https://wa.me/34{c.PHONE}?text={quote(message)}")


def img(name, alt, sizes="(max-width: 800px) 100vw, 50vw", eager=False):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="/assets/img/{name}-1280.webp" '
            f'srcset="/assets/img/{name}-640.webp 640w, /assets/img/{name}-1280.webp 1280w" '
            f'sizes="{sizes}" alt="{esc(alt)}" {loading} decoding="async">')


def paragraphs(items):
    return "".join(f"<p>{x}</p>" for x in items)


def button(href, text, kind="primary", ico="arrow"):
    target = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'<a class="btn btn-{kind}" href="{href}"{target}><span>{text}</span>{icon(ico)}</a>'


SQUIGGLE = ('<svg class="squiggle" viewBox="0 0 180 14" aria-hidden="true">'
            '<path pathLength="1" d="M2 8q11-10 22 0t22 0 22 0 22 0 22 0 22 0 22 0 22 0"/></svg>')


def heading(title, lead="", eyebrow=""):
    eyebrow = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    lead = f'<p class="lead">{lead}</p>' if lead else ""
    return f'<header class="head reveal">{eyebrow}<h2>{title}</h2>{SQUIGGLE}{lead}</header>'


MARK = ('<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22.500"/>'
        '<text x="15" y="30">C</text><path d="M24 12v24"/><text x="33" y="30">T</text></svg>')


# ---------------------------------------------------------------- layout

def layout(slug, title, desc, body, noindex=False):
    nav = "".join(f'<a href="{url(s)}"{" aria-current=page" if s == slug else ""}>{label}</a>' for s, label in c.NAV)
    legal = "".join(f'<a href="{url(s)}">{label}</a>' for s, label in c.LEGAL)
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "ProfessionalService", "name": "Aylin CT Psicología",
        "url": SITE + "/", "telephone": "+34" + c.PHONE, "email": c.EMAIL, "image": SITE + "/assets/img/og.jpg",
        "sameAs": [c.INSTAGRAM],
    }, ensure_ascii=False)
    robots = '<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{SITE}{url(slug)}">'
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/assets/img/og.jpg">
<meta name="theme-color" content="#fffaf9">
<link rel="icon" href="/assets/img/favicon.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/ovo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/raleway.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/main.css?v={version("css/main.css")}">
<script>document.documentElement.classList.add("js")</script>
<script src="/assets/js/main.js?v={version("js/main.js")}" defer></script>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Ir al contenido</a>
<header class="nav">
  <div class="wrap nav-inner">
    <a class="brand" href="/">{MARK}<span><b>Aylin CT</b><small>Psicología</small></span></a>
    <button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menú"><i></i><i></i></button>
    <div class="menu" id="menu">
      <nav>{nav}</nav>
      {button(wa(c.BOOK), "Pedir cita", "primary btn-sm", "chat")}
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="footer">
  <div class="wrap footer-grid">
    <div>
      <img src="/assets/img/logo.png" alt="Aylin CT Psicología" width="319" height="360" loading="lazy">
    </div>
    <div><h2>Índice</h2>{nav}</div>
    <div><h2>Legal</h2>{legal}</div>
    <div><h2>Contacto</h2>
      <a href="mailto:{c.EMAIL}">{c.EMAIL}</a>
      <a href="tel:+34{c.PHONE}">{c.PHONE_DISPLAY}</a>
      <a href="{c.INSTAGRAM}" target="_blank" rel="noopener">Instagram</a>
    </div>
  </div>
  <p class="copy">Nos vemos pronto :) · © {date.today().year} Aylin CT Psicología</p>
</footer>
<a class="fab" href="{wa(c.HELLO)}" target="_blank" rel="noopener" aria-label="Escríbeme por WhatsApp">{icon("chat")}</a>
</body>
</html>
"""


# ---------------------------------------------------------------- blocks

def cta(title="¿Quieres pedir una cita?", text="El primer paso es el más importante."):
    return f"""<section class="wrap section">
  <div class="cta reveal">
    <h2>{title}</h2>
    <p>{text}</p>
    <div class="actions">{button(wa(c.BOOK), "Escríbeme por WhatsApp", "light", "chat")}{button(url("contacto"), "Otras formas de contacto", "outline-light")}</div>
  </div>
</section>"""


def steps(items):
    lis = "".join(f'<li class="reveal"><span class="num">{i}</span><h3>{t}</h3><p>{x}</p></li>'
                  for i, (t, x) in enumerate(items, 1))
    return f'<ol class="steps steps-{len(items)}">{lis}</ol>'


def page_hero(title, lead, eyebrow=""):
    eyebrow = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    return f"""<section class="page-hero">
  <div class="wrap">{eyebrow}<h1 class="rise">{title}</h1>{SQUIGGLE}<p class="lead rise">{lead}</p></div>
</section>"""


def split(media, text, flip=False, cls=""):
    return f"""<section class="wrap section split{" flip" if flip else ""} {cls}">
  <div class="media reveal">{media}</div>
  <div class="reveal">{text}</div>
</section>"""


# ---------------------------------------------------------------- pages

def home():
    expect = "".join(f'<article class="card reveal"><div class="ico">{icon(i)}</div><h3>{t}</h3>{paragraphs(x)}</article>'
                     for i, t, x in c.EXPECT)
    chips = "".join(f"<li>{x}</li>" for x in c.SPECIALTIES)
    posts = "".join(
        f'<a class="post reveal" href="{link}" target="_blank" rel="noopener">'
        f'<img src="/assets/img/{pic}.webp?v={version(f'img/{pic}.webp')}" alt="{esc(alt)}" width="640" height="800" loading="lazy">'
        f'{icon("insta")}</a>' for pic, alt, link in c.POSTS)
    return f"""<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow rise">Aylin CT Psicología</p>
      <h1 class="rise">Donde comienza <em>tu cambio</em></h1>
      {SQUIGGLE}
      <p class="lead rise">Todo cambio comienza por un primer paso. Si estás list@ para comenzar tu viaje hacia el bienestar emocional, este es el lugar adecuado.</p>
      <div class="actions rise">{button(wa(c.BOOK), "Reservar", "primary", "chat")}{button(url("contacto"), "Preguntar", "ghost")}</div>
    </div>
    <div class="portrait">
      <div class="arch">{img("aylin", "Aylin, psicóloga general sanitaria", "(max-width: 800px) 90vw, 440px", eager=True)}</div>
      <p class="float"><b>+7 años</b><span>acompañando a personas</span></p>
    </div>
  </div>
</section>

<section class="wrap section">
  {heading("¿Qué puedes esperar?", eyebrow="¡Bienvenid@!")}
  <div class="cards">{expect}</div>
</section>

<section class="band">
  <div class="wrap section">
    {heading("¿Cómo funciona?")}
    {steps(c.HOW)}
  </div>
</section>

<section class="wrap section center">
  {heading("¿En qué puedo ayudarte?")}
  <ul class="chips reveal">{chips}</ul>
  <div class="actions reveal">{button(url("especialidades_terapia_psicologica"), "Ver especialidades", "ghost")}{button(url("servicios"), "Servicios y tarifas", "ghost")}</div>
</section>

<section class="wrap section">
  {heading("Un rato conmigo en Instagram")}
  <div class="posts">{posts}</div>
  <div class="actions center reveal">{button(c.INSTAGRAM, "Seguir en Instagram", "ghost", "insta")}</div>
</section>

{cta()}"""


def about():
    timeline = "".join(f'<li class="reveal"><p class="where">{a}</p><h3>{b}</h3><p>{x}</p></li>' for a, b, x in c.TIMELINE)
    intro = f"""<section class="page-hero about-hero">
  <div class="wrap split">
    <div><p class="eyebrow rise">Sobre mí</p><h1 class="rise">¡Hola! Soy Aylin</h1>{SQUIGGLE}<div class="lead rise">{paragraphs(c.ABOUT_INTRO)}</div></div>
    <div class="portrait"><div class="arch">{img("aylin-consulta", "Aylin Cavusoglu Tomé en su mesa de trabajo", "(max-width: 800px) 90vw, 440px", eager=True)}</div></div>
  </div>
</section>"""
    return f"""{intro}
<section class="wrap section narrow">
  {heading("Mi enfoque")}
  <div class="reveal text">{paragraphs(c.ABOUT_APPROACH)}<blockquote>{c.ABOUT_QUOTE}</blockquote>
  <p>Y todo eso solo es posible si hay un espacio seguro, sin juicio, con presencia y con verdad.</p></div>
</section>

<section class="band">
  <div class="wrap section">
    {heading("Trayectoria y experiencia")}
    <ol class="timeline">{timeline}</ol>
    <div class="narrow reveal text">{paragraphs(c.ABOUT_TRAINING)}</div>
  </div>
</section>

{split(img("cuaderno", "Manos escribiendo en un cuaderno junto a un café"), "<h2>¿Por qué la psicología?</h2>" + SQUIGGLE + paragraphs(c.ABOUT_WHY))}
{split(img("manos", "Dos personas cogidas de las manos"), "<h2>Tu camino, mi compromiso</h2>" + SQUIGGLE + paragraphs(c.ABOUT_COMMITMENT), flip=True)}
{cta("¿Hablamos?", "¿List@ para dar el primer paso? Solo mándame un mensaje.")}"""


def price_cards():
    cards = ""
    for p in c.PRICES:
        tags = "".join(f"<li>{icon('check')}{x}</li>" for x in p["tags"])
        note = f'<p class="note">{p["note"]}</p>' if p["note"] else ""
        featured = p.get("featured")
        cards += f"""<article class="card price reveal{" featured" if featured else ""}">
  <h2>{p["name"]}</h2>
  <p class="amount"><b>{p["price"]}</b><span>{p["unit"]}</span></p>{note}
  <ul>{tags}</ul>
  <details><summary>Saber más</summary><p>{p["more"]}</p></details>
  {button(wa(p["book"]), "Reservar", "primary" if featured else "ghost", "chat")}
</article>"""
    return cards


def services():
    needs = "".join(f"<li>{icon('check')}{x}</li>" for x in c.NEEDS)
    online = f'<h2>¿Por qué terapia online?</h2>{SQUIGGLE}{paragraphs(c.ONLINE)}<h3>Solo necesitas</h3><ul class="checks">{needs}</ul>'
    return f"""{page_hero("Servicios", "Te ofrezco un espacio donde trabajar juntos para mejorar tu bienestar emocional. Cada servicio se adapta a tus necesidades individuales, con apoyo profesional y un toque humano.")}
<section class="wrap prices">{price_cards()}</section>
{split(img("online", "Mujer haciendo una videollamada desde el sofá de casa"), online)}
{cta("¿Empezamos?", "Reserva tu primera cita informativa y descubre cómo la terapia puede ayudarte.")}"""


def specialties():
    items = "".join(f'<li class="reveal">{x}</li>' for x in c.SPECIALTIES)
    return f"""{page_hero("¿En qué casos puedo ayudarte?", "Te ofrezco terapia psicológica en una variedad de áreas.", "Especialidades")}
<section class="wrap">
  <ul class="specialties">{items}</ul>
  <p class="closing reveal">Cada especialidad se aborda con profesionalidad y empatía, creando un entorno donde la comprensión y el crecimiento son fundamentales.</p>
</section>

<section class="band">
  <div class="wrap section">
    {heading("Así será tu terapia conmigo", eyebrow="¿Cómo funciona?")}
    {steps(c.PROCESS)}
  </div>
</section>

<section class="wrap section"><div class="wide reveal">{img("salon", "Salón luminoso con sofá y plantas", "(max-width: 1100px) 100vw, 1100px")}</div></section>
{cta("¿Estás list@ para comenzar?", "Reserva tu primera cita ahora.")}"""


def contact():
    cards = "".join(
        f'<a class="card contact reveal" href="{href}"{" target=_blank rel=noopener" if href.startswith("http") else ""}>'
        f'<div class="ico">{icon(i)}</div><div><h2>{t}</h2><p>{x}</p></div>{icon("arrow")}</a>'
        for i, t, x, href in [
            ("chat", "WhatsApp", c.PHONE_DISPLAY, wa(c.HELLO)),
            ("mail", "Email", c.EMAIL, f"mailto:{c.EMAIL}"),
            ("phone", "Teléfono", c.PHONE_DISPLAY, f"tel:+34{c.PHONE}"),
            ("insta", "Instagram", "@aylin.cato.psico", c.INSTAGRAM),
        ])
    return f"""{page_hero("Contacto", "Si tienes alguna duda, consulta o simplemente quieres compartir alguna cosa, no dudes en ponerte en contacto conmigo. Trataré de responderte en la mayor brevedad posible.")}
<section class="wrap section split contact-grid">
  <div class="contacts">{cards}</div>
  <div class="media reveal">{img("portatil", "Mujer escribiendo en su portátil")}</div>
</section>"""


def landing():
    wishes = "".join(f'<article class="card reveal"><h3>...{t}</h3><p>{x}</p></article>' for t, x in c.LANDING_WISHES)
    areas = "".join(f'<article class="card photo reveal">{img(pic, "", "(max-width: 960px) 90vw, 360px")}'
                    f'<div><h3>{t}</h3><p>{x}</p></div></article>' for pic, t, x in c.LANDING_HELP)
    stats = "".join(f'<li class="reveal"><b>{n}</b><span>{x}</span></li>' for n, x in c.LANDING_STATS)
    benefits = "".join(f'<article class="card reveal"><h3>{t}</h3><p>{x}</p></article>' for t, x in c.LANDING_BENEFITS)
    features = "".join(f'<article class="card feature reveal"><div class="ico">{icon(i)}</div><div><h3>{t}</h3><p>{x}</p></div></article>'
                       for i, t, x in c.LANDING_FEATURES)
    quotes = "".join(f'<figure class="card quote reveal"><blockquote>{paragraphs(x)}</blockquote>'
                     f'<figcaption><b>{who}</b> Paciente</figcaption></figure>' for who, x in c.TESTIMONIALS)
    faq = "".join(f'<details class="reveal"><summary>{q}</summary>{paragraphs(a)}</details>' for q, a in c.FAQ)
    story = (f'<h2>Me gustaría acompañarte en este proceso</h2>{SQUIGGLE}'
             '<p class="lead">Abrirse a alguien sin conocerle puede ser complicado, por eso te invito a descubrir quién soy:</p>'
             f'{paragraphs(c.LANDING_STORY[:2])}<details><summary>Seguir leyendo</summary>{paragraphs(c.LANDING_STORY[2:])}</details>')
    return f"""<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow rise">Terapia online</p>
      <h1 class="rise long">Libérate de la ansiedad y recupera tu <em>equilibrio emocional</em></h1>
      {SQUIGGLE}
      <p class="lead rise">Este es el lugar adecuado.</p>
      <div class="actions rise">{button(wa(c.HELLO), "Empecemos", "primary", "chat")}{button("#tarifas", "Ver tarifas", "ghost")}</div>
    </div>
    <div class="portrait">
      <div class="arch">{img("to-aylin", "Aylin, psicóloga general sanitaria", "(max-width: 800px) 90vw, 440px", eager=True)}</div>
    </div>
  </div>
</section>

<section class="wrap section">
  {heading("¿Te gustaría poder...")}
  <div class="cards duo">{wishes}</div>
</section>

{split(img("aylin-consulta", "Aylin en su mesa de trabajo"), story, cls="story")}

<section class="band">
  <div class="wrap section">
    {heading("Te puedo ayudar con...")}
    <div class="cards">{areas}</div>
  </div>
</section>

<section class="wrap section anchor" id="tarifas">
  {heading("Reserva tu primera cita a un precio reducido", "Tras la primera cita podrás elegir con qué oferta continuar.")}
  <div class="prices inline">{price_cards()}</div>
</section>

<section class="wrap"><ul class="stats">{stats}</ul></section>

<section class="wrap section">
  {heading("¿Qué beneficios obtendrás con esta terapia?")}
  <div class="cards">{benefits}</div>
</section>

<section class="band">
  <div class="wrap section">
    <div class="cards duo wide-cards">{features}</div>
  </div>
</section>

<section class="wrap section">
  {heading("La voz tras la terapia...")}
  <div class="quotes">{quotes}</div>
</section>

<section class="wrap section narrow faq">
  {heading("Preguntas frecuentes")}
  {faq}
</section>

{cta("Reserva tu cita")}"""


def legal(label, body):
    return f"""<section class="page-hero slim"><div class="wrap narrow"><h1 class="rise">{label}</h1></div></section>
<article class="wrap narrow prose">{body}</article>"""


def not_found():
    return f"""<section class="page-hero tall"><div class="wrap"><p class="eyebrow">Error 404</p><h1>Esta página no existe</h1>{SQUIGGLE}
<div class="actions">{button("/", "Volver al inicio")}</div></div></section>"""


# ---------------------------------------------------------------- build

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(SRC / "assets", OUT / "assets")
    pages = {"": home(), "sobre-mi": about(), "servicios": services(),
             "especialidades_terapia_psicologica": specialties(), "contacto": contact(),
             "terapia-online": landing()}
    for slug, label in c.LEGAL:
        body = c.COOKIES if slug == "politica-de-cookies-ue" else (SRC / "legal" / f"{slug}.html").read_text()
        pages[slug] = legal(label, body)
    for slug, body in pages.items():
        title, desc = c.META.get(slug) or (f"{dict(c.LEGAL)[slug]} | Aylin CT Psicología", dict(c.LEGAL)[slug])
        write(OUT / slug / "index.html", layout(slug, title, desc, body))
    write(OUT / "404.html", layout("404", "Página no encontrada | Aylin CT Psicología", "", not_found(), noindex=True))

    entries = "".join(f"<url><loc>{SITE}{url(s)}</loc></url>" for s in pages)
    write(OUT / "sitemap.xml",
          f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>')
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    # Cloudflare: old WordPress URLs and headers
    write(OUT / "_redirects", "".join(f"{old} {new} 301\n" for old, new in [
        ("/wp-sitemap.xml", "/sitemap.xml"), ("/sitemap_index.xml", "/sitemap.xml"),
        ("/aylin_ct_psicolog", "/"), ("/aylin_ct_psicolog/", "/"), ("/feed/", "/")]))
    write(OUT / "_headers",
          "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
          "/assets/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n"
          "/assets/img/*\n  Cache-Control: public, max-age=604800\n")
    print(f"Built {len(pages)} pages into {OUT}")


def serve(port=8010):
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    print(f"http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), partial(SimpleHTTPRequestHandler, directory=str(OUT))).serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()

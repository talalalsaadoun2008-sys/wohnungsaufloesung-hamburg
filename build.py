#!/usr/bin/env python3
"""Baut wohnungsauflösung-hamburg.de (statisch). Aufruf: python3 build.py"""
import json, html, pathlib

ROOT = pathlib.Path(__file__).parent
DOMAIN = "https://xn--wohnungsauflsung-hamburg-woc.de"
SHOWN = "wohnungsauflösung-hamburg.de"
HAUPT = "https://ta-abriss-hamburg.de"
F = {
    "name": "T&A Abriss, Rückbau & Entrümpelung",
    "inhaber": "Talal Alsaadoun",
    "strasse": "Dosestraße 11", "plz": "22767", "ort": "Hamburg",
    "tel": "0176 32896617", "tel_link": "+4917632896617",
    "wa": "4917632896617", "mail": "info@ta-abriss-hamburg.de",
}
# Preise: aus ta-abriss-hamburg/src/preise.json (Endpreise inkl. USt)
PREISE = [
    ("Wohnung mit 2 Zimmern", "800–1.800 €", ""),
    ("Wohnung mit 3 Zimmern", "1.200–3.000 €", ""),
    ("Haus mit Keller und Dachboden", "2.500–6.000 €", ""),
    ("Keller bis 8 m²", "150–300 €", ""),
    ("Keller 8–20 m²", "280–650 €", ""),
    ("Großer Keller oder Garage (20–40 m²)", "550–1.200 €", ""),
]

FAQ = [
    ("Was kostet eine Wohnungsauflösung in Hamburg?",
     "Eine Wohnung mit 2 Zimmern kostet bei uns in der Regel 800 bis 1.800 Euro, mit 3 Zimmern 1.200 bis 3.000 Euro, inklusive Abtransport und Entsorgung. Wie viel es genau wird, hängt davon ab, wie voll die Wohnung ist, in welchem Stock sie liegt und ob es einen Aufzug gibt. Den verbindlichen Festpreis bekommen Sie nach der kostenlosen Besichtigung."),
    ("Muss ich bei der Besichtigung vor Ort sein?",
     "Nein. Die Besichtigung geht auch per Video: Sie gehen mit dem Handy durch die Räume, wir sehen zu und nennen Ihnen danach den Festpreis. Das hilft vor allem Angehörigen, die nicht in Hamburg wohnen."),
    ("Was passiert mit den Möbeln und dem Hausrat?",
     "Sie legen vorher beiseite, was Sie behalten möchten. Alles andere nehmen wir mit und bringen es zu einem Entsorgungsfachbetrieb. Auf Wunsch bekommen Sie den Wiegeschein als Nachweis, was abgegeben wurde."),
    ("In welchem Zustand bekomme ich die Wohnung zurück?",
     "Leer und besenrein: Möbel, Hausrat, Teppiche und alles Lose sind raus, die Böden sind gefegt. So kann die Wohnung an den Vermieter oder an Käufer übergeben werden."),
    ("Wann haben Sie Zeit?",
     "Besichtigungen machen wir montags bis freitags ab 16:30 Uhr und samstags ab 9 Uhr. Den Termin für die Räumung stimmen wir mit Ihnen ab, zum Beispiel passend zur Übergabe an den Vermieter."),
    ("Was ist mit Asbest oder Sondermüll?",
     "Den Ausbau von Asbest machen wir nicht selbst. Fällt uns bei der Besichtigung etwas Verdächtiges auf, wird es geprüft und von einem zugelassenen Fachbetrieb entfernt. Farben, Öle oder Chemikalien nennen Sie uns bitte vorher, dann planen wir sie getrennt ein."),
]

LOGO = open(ROOT / "logo.svg").read().replace("<svg ", '<svg aria-hidden="true" ', 1) if (ROOT / "logo.svg").exists() else ""

CSS = """
:root{--bg:#faf7f2;--ink:#1f1d1a;--mut:#5d574f;--line:#e4ddd2;--acc:#d9480f;--acc2:#b83a0a;--card:#fff;--ok:#2f6b3a}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--acc2)}img{max-width:100%;height:auto;display:block}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
header{position:sticky;top:0;z-index:10;background:rgba(250,247,242,.96);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
.bar{display:flex;align-items:center;justify-content:space-between;gap:12px;height:64px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:700;line-height:1.15}
.brand img{width:38px;height:38px;border-radius:8px}
.brand small{display:block;font-weight:500;color:var(--mut);font-size:13px}
@media(max-width:480px){.brand small{display:none}.brand{font-size:16px}}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 20px;border-radius:10px;font-weight:700;text-decoration:none;border:2px solid transparent;font-size:16px;white-space:nowrap}
.btn-acc{background:var(--acc);color:#fff}.btn-acc:hover{background:var(--acc2)}
.btn-out{border-color:var(--ink);color:var(--ink);background:transparent}
.btn-wa{background:#1f8f4e;color:#fff}
.hdr-tel span{display:none}
@media(min-width:760px){.hdr-tel span{display:inline}}
.hero{padding:40px 0 28px}
.hero-grid{display:grid;gap:28px;align-items:center}
@media(min-width:900px){.hero-grid{grid-template-columns:1.1fr .9fr}}
.kicker{color:var(--acc2);font-weight:700;letter-spacing:.02em;margin:0 0 8px}
h1{font-size:clamp(30px,5vw,46px);line-height:1.12;margin:0 0 16px;letter-spacing:-.01em}
.lead{font-size:19px;color:var(--mut);margin:0 0 22px;max-width:36em}
.ctas{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:18px}
.facts{list-style:none;padding:0;margin:0;display:grid;gap:6px}
.facts li{padding-left:28px;position:relative}
.facts li:before{content:"✓";position:absolute;left:0;color:var(--ok);font-weight:800}
.hero figure{margin:0}
.hero figure img{border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
figcaption{font-size:14px;color:var(--mut);margin-top:8px}
section{padding:44px 0;border-top:1px solid var(--line)}
h2{font-size:clamp(24px,3.4vw,32px);line-height:1.2;margin:0 0 18px}
h3{font-size:19px;margin:0 0 6px}
.steps{counter-reset:s;display:grid;gap:14px;padding:0;margin:0;list-style:none}
@media(min-width:760px){.steps{grid-template-columns:repeat(5,1fr)}}
.steps li{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 16px;counter-increment:s}
.steps li:before{content:counter(s);display:inline-grid;place-items:center;width:32px;height:32px;border-radius:50%;background:var(--acc);color:#fff;font-weight:800;margin-bottom:10px}
.steps p{margin:0;color:var(--mut);font-size:15px}
.cards{display:grid;gap:14px}
@media(min-width:760px){.cards{grid-template-columns:repeat(3,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px}
.card p{margin:0;color:var(--mut)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:13px 16px;border-bottom:1px solid var(--line);vertical-align:top}
td.p{white-space:nowrap;font-weight:700;text-align:right}
tr:last-child td{border-bottom:0}
.note{font-size:15px;color:var(--mut);margin-top:12px}
.gal{display:grid;gap:14px}
@media(min-width:760px){.gal{grid-template-columns:1fr 1fr}}
.gal figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px}
.gal img{border-radius:8px}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:0 18px;margin-bottom:10px}
summary{cursor:pointer;font-weight:700;padding:16px 0;list-style:none}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";float:right;color:var(--acc2);font-size:22px;line-height:1}
details[open] summary:after{content:"–"}
details p{margin:0 0 16px;color:var(--mut)}
.kontakt{background:var(--ink);color:#fff;border-radius:16px;padding:28px;display:grid;gap:18px}
@media(min-width:860px){.kontakt{grid-template-columns:1.2fr .8fr;align-items:center}}
.kontakt h2{color:#fff}.kontakt p{color:#d9d3ca;margin:0 0 6px}
.kontakt .btn-out{border-color:#fff;color:#fff}
.kontakt .ctas{margin:0}
footer{padding:30px 0 110px;color:var(--mut);font-size:15px}
footer a{color:var(--mut)}
.foot{display:grid;gap:14px}
@media(min-width:760px){.foot{grid-template-columns:1fr 1fr 1fr}}
.mbar{position:fixed;left:0;right:0;bottom:0;z-index:20;display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:10px;background:rgba(250,247,242,.97);border-top:1px solid var(--line)}
@media(min-width:760px){.mbar{display:none}footer{padding-bottom:40px}}
.legal{max-width:760px;padding:36px 20px 60px;margin:0 auto}
/* Design B Standard */
:root{--bg:#ffffff;--ink:#16202b;--mut:#4f5b66;--line:#e3e8ee;--acc:#e8590c;--acc2:#c2410c;--card:#f5f7fa;--ok:#1f8f4e}
header{background:#16202b;border:0}
.brand{color:#fff}.brand small{color:#aab4bf}
.hero{position:relative;padding:0;color:#fff;overflow:hidden;max-width:none;background:#16202b}
.hero .hero-grid{display:block;max-width:1080px;margin:0 auto;padding:100px 20px 90px}
.hero-grid>div{position:relative;z-index:1;max-width:640px}
.hero figure{position:absolute;inset:0;z-index:0;max-width:none}
.hero figure picture,.hero figure img{width:100%;height:100%}
.hero figure img{object-fit:cover;object-position:center 80%;border-radius:0;box-shadow:none;opacity:.32}
.hero figcaption{display:none}
.hero .lead,.hero .facts li{color:#e8edf2}
.hero .kicker{color:#ffb38a}
.hero .btn-out{border-color:#fff;color:#fff}
.hero .facts li:before{color:#7ee2a8}
.wrap.hero{max-width:none;padding:0}
section:nth-of-type(even){background:var(--card)}
.steps li,.card,details,table,.gal figure{background:#fff}
.steps li:before{border-radius:8px}
h2{text-align:left}

.legal h1{font-size:34px}.legal h2{font-size:22px;margin-top:28px}

/* Social-Media-Knöpfe */
.social{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.soz{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-width:42px;height:42px;border-radius:999px;color:#fff;text-decoration:none;font-weight:700}
.soz svg{width:20px;height:20px;fill:currentColor}
.soz-google{background:#fff;color:#4285F4;border:1px solid #dadce0}
.soz-facebook{background:#0866FF}
.soz-tiktok{background:#000;box-shadow:-2px -2px 0 #25F4EE inset,2px 2px 0 #FE2C55 inset}
.soz-x{background:#000;color:#fff;border:1px solid #555}
.soz-instagram{background:radial-gradient(circle at 30% 107%,#fdf497 0%,#fdf497 5%,#fd5949 45%,#d6249f 60%,#285AEB 90%)}
.social-gross .soz{padding:0 16px 0 12px}
footer .soz{width:42px;padding:0}
/* Farbe Giftgrün auf Dunkel */
:root{--ink:#0c110e;--acc:#9cff2e;--acc2:#2f7a0a;--ok:#2f7a0a}
a{color:#2f7a0a}
header{background:#0c110e}
.brand{gap:12px}.brand svg{width:42px;height:42px;flex:0 0 auto}
.btn-acc{background:#9cff2e;color:#0c110e}.btn-acc:hover{background:#b6ff63}
.btn-wa{background:#0c110e;color:#fff}
.hero{background:#0c110e}
.hero .kicker{color:#9cff2e}
.hero .facts li:before{color:#9cff2e}
.hero figure img{opacity:.30}
.steps li:before{background:#0c110e;color:#9cff2e}
.kontakt{background:#0c110e}
.kontakt .btn-wa{background:#fff;color:#0c110e}
summary:after{color:#2f7a0a}
footer a{color:#4b5650}
"""

SOCIAL_SVG = {
    "google": "M12.48 10.92v3.28h7.84c-.24 1.84-.853 3.187-1.787 4.133-1.147 1.147-2.933 2.4-6.053 2.4-4.827 0-8.6-3.893-8.6-8.72s3.773-8.72 8.6-8.72c2.6 0 4.507 1.027 5.907 2.347l2.307-2.307C18.747 1.44 16.133 0 12.48 0 5.867 0 .307 5.387.307 12s5.56 12 12.173 12c3.573 0 6.267-1.173 8.373-3.36 2.16-2.16 2.84-5.213 2.84-7.667 0-.76-.053-1.467-.173-2.053H12.48z",
    "facebook": "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z",
    "x": "M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z",
    "tiktok": "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z",
}

SOCIAL = [  # Reihenfolge der Knöpfe; Instagram folgt
    ("google", "https://maps.google.com/?cid=16462115453009829232", "Google"),
    ("facebook", "https://www.facebook.com/profile.php?id=61596222056458", "Facebook"),
    ("tiktok", "https://www.tiktok.com/@ta.abriss.entrmplu", "TikTok"),
    ("instagram", "https://www.instagram.com/ta.abriss/", "Instagram"),
    ("x", "https://x.com/taabrisshamburg", "X"),
]
BEWERTEN = "https://g.page/r/CXCdHtTILnXkEBM/review"

IG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" style="fill:none;stroke:currentColor;stroke-width:2.2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1.1" style="fill:currentColor;stroke:none"/></svg>'

def icon(n):
    if n == "instagram":
        return IG_SVG
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{SOCIAL_SVG[n]}"/></svg>'

def social_row(big=False):
    out = []
    for n, u, t in SOCIAL:
        lab = f"<span>{t}</span>" if big else ""
        out.append(f'<a class="soz soz-{n}" href="{u}" target="_blank" rel="noopener" aria-label="T&amp;A auf {t}" title="{t}">{icon(n)}{lab}</a>')
    return f'<div class="social{" social-gross" if big else ""}">' + "".join(out) + "</div>"

def esc(s): return html.escape(s, quote=True)

def head(title, desc, path, extra=""):
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{DOMAIN}{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:locale" content="de_DE">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{DOMAIN}{path}"><meta property="og:image" content="{DOMAIN}/img/wohnung-wohnzimmer-vorher-nachher.jpg">
<meta name="theme-color" content="#0c110e">
<style>{CSS}</style>
<script data-goatcounter="https://ta-wohnungsaufloesung.goatcounter.com/count" async src="/goatcounter-count.js"></script>
<script>document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.goatcounter||!window.goatcounter.count)return;var h=a.getAttribute('href'),n='';if(h.indexOf('tel:')===0)n='klick-telefon';else if(h.indexOf('https://wa.me/')===0)n='klick-whatsapp';else if(h.indexOf('mailto:')===0)n='klick-email';if(n)window.goatcounter.count({{path:n,title:location.pathname,event:true}});}});</script>
{extra}
</head>
<body>
<header><div class="wrap bar">
<a class="brand" href="/" aria-label="Startseite">{LOGO}<span>Wohnungsauflösung Hamburg<small>von {esc(F['name'])}</small></span></a>
<a class="btn btn-acc hdr-tel" href="tel:{F['tel_link']}" aria-label="Anrufen: {F['tel']}">☎ <span>{F['tel']}</span></a>
</div></header>
"""

def foot():
    return f"""<footer><div class="wrap foot">
<div><strong>{esc(F['name'])}</strong><br>Inhaber {esc(F['inhaber'])}<br>{F['strasse']}, {F['plz']} {F['ort']}</div>
<div>Telefon und WhatsApp: <a href="tel:{F['tel_link']}">{F['tel']}</a><br>E-Mail: <a href="mailto:{F['mail']}">{F['mail']}</a><br>Mo–Sa 8–20 Uhr</div>
<div>Abriss, Entkernung und mehr: <a href="{HAUPT}/">ta-abriss-hamburg.de</a><br><a href="{BEWERTEN}" target="_blank" rel="noopener">Auf Google bewerten</a><br><a href="/impressum.html">Impressum</a> · <a href="/datenschutz.html">Datenschutz</a>{social_row()}</div>
</div></footer>
<nav class="mbar" aria-label="Schnellkontakt">
<a class="btn btn-acc" href="tel:{F['tel_link']}">☎ Anrufen</a>
<a class="btn btn-wa" href="https://wa.me/{F['wa']}?text={esc('Hallo, ich brauche eine Wohnungsauflösung in Hamburg.')}">WhatsApp</a>
</nav>
</body></html>
"""

def schema():
    biz = {
        "@context": "https://schema.org", "@type": "LocalBusiness",
        "@id": DOMAIN + "/#firma", "name": F["name"], "url": DOMAIN + "/",
        "image": DOMAIN + "/img/wohnung-wohnzimmer-vorher-nachher.jpg",         "telephone": "+49 176 32896617", "email": F["mail"], "priceRange": "€€",
        "address": {"@type": "PostalAddress", "streetAddress": F["strasse"], "postalCode": F["plz"],
                    "addressLocality": F["ort"], "addressCountry": "DE"},
        "areaServed": [{"@type": "City", "name": "Hamburg"}],
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],
            "opens": "08:00", "closes": "20:00"}],
        "sameAs": [HAUPT + "/", "https://maps.google.com/?cid=16462115453009829232",
                   "https://www.facebook.com/profile.php?id=61596222056458",
                   "https://www.tiktok.com/@ta.abriss.entrmplu", "https://www.instagram.com/ta.abriss/", "https://x.com/taabrisshamburg"],
        "makesOffer": {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Wohnungsauflösung",
                       "areaServed": "Hamburg"}},
    }
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q,
                           "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    return "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (biz, faq))

def index():
    rows = "".join(f"<tr><td>{esc(n)}{('<br><small>'+esc(h)+'</small>') if h else ''}</td><td class=p>{p}</td></tr>" for n, p, h in PREISE)
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in FAQ)
    body = f"""<main>
<div class="wrap hero"><div class="hero-grid">
<div>
<p class="kicker">Wohnungsauflösung in Hamburg und Umland</p>
<h1>Wohnung auflösen in Hamburg – zum Festpreis, besenrein übergeben</h1>
<p class="lead">Wir räumen Wohnungen, Häuser, Keller und Dachböden komplett leer und entsorgen alles fachgerecht. Sie bekommen vorher einen Festpreis und am Ende eine besenreine Wohnung.</p>
<div class="ctas">
<a class="btn btn-acc" href="tel:{F['tel_link']}">☎ {F['tel']} anrufen</a>
<a class="btn btn-out" href="#anfrage">Kostenlose Besichtigung</a>
</div>
<ul class="facts">
<li>Kostenlose Besichtigung vor Ort oder per Video</li>
<li>Festpreis inklusive Abtransport und Entsorgung</li>
<li>Entsorgung über Fachbetrieb, Wiegeschein auf Wunsch</li>
<li>Besichtigung auch abends und samstags</li>
</ul>
</div>
<figure>
<picture><source srcset="/img/wohnung-wohnzimmer-vorher-nachher.webp" type="image/webp"><img src="/img/wohnung-wohnzimmer-vorher-nachher.jpg" width="900" height="1125" alt="Wohnzimmer vor und nach der Wohnungsauflösung: oben voll mit Möbeln und Hausrat, unten leer und besenrein" fetchpriority="high"></picture>
<figcaption>Eigener Auftrag: Wohnzimmer vorher und nachher</figcaption>
</figure>
</div></div>

<section id="ablauf"><div class="wrap">
<h2>So läuft Ihre Wohnungsauflösung ab</h2>
<ol class="steps">
<li><h3>Anfrage</h3><p>Anrufen, WhatsApp oder E-Mail. Kurz sagen, wo die Wohnung ist und wie groß.</p></li>
<li><h3>Besichtigung</h3><p>Kostenlos, vor Ort oder per Video, auch abends und samstags.</p></li>
<li><h3>Festpreis</h3><p>Sie bekommen einen schriftlichen Festpreis. Ohne versteckte Kosten.</p></li>
<li><h3>Räumung</h3><p>Wir tragen alles raus, laden auf und bringen es zum Entsorgungsfachbetrieb.</p></li>
<li><h3>Übergabe</h3><p>Die Wohnung ist leer und besenrein. Bereit für Vermieter oder Käufer.</p></li>
</ol>
</div></section>

<section id="leistungen"><div class="wrap">
<h2>Was wir für Sie räumen</h2>
<div class="cards">
<div class="card"><h3>Wohnung nach Todesfall</h3><p>Sie legen beiseite, was in der Familie bleiben soll. Den Rest räumen wir, damit die Wohnung rechtzeitig an den Vermieter zurückgeht. Was Erben vorher klären sollten, steht in unserem <a href="{HAUPT}/wohnung-aufloesen-todesfall-hamburg.html">Ratgeber zum Todesfall</a>.</p></div>
<div class="card"><h3>Umzug ins Pflegeheim</h3><p>Wenn Eltern in eine kleinere Wohnung oder ins Heim ziehen, bleibt oft ein ganzer Haushalt zurück. Wir räumen, was nicht mitkommt.</p></div>
<div class="card"><h3>Haus, Keller und Dachboden</h3><p>Vom vollen Dachboden bis zum Kellerabteil: Wir räumen auch einzelne Räume, Garagen und Nebengebäude.</p></div>
</div>
</div></section>

<section id="preise"><div class="wrap">
<h2>Was kostet eine Wohnungsauflösung?</h2>
<table><tbody>{rows}</tbody></table>
<p class="note">Richtpreise inklusive Umsatzsteuer, Arbeit, Abtransport und Entsorgung. Der Preis hängt davon ab, wie voll die Räume sind, in welchem Stock sie liegen und ob es einen Aufzug gibt. Den verbindlichen Festpreis bekommen Sie nach der kostenlosen Besichtigung.</p>
</div></section>

<section id="vorher-nachher"><div class="wrap">
<h2>Vorher und nachher: echte Aufträge</h2>
<div class="gal">
<figure><picture><source srcset="/img/wohnung-kueche-vorher-nachher.webp" type="image/webp"><img src="/img/wohnung-kueche-vorher-nachher.jpg" width="700" height="622" alt="Küche vor und nach der Räumung" loading="lazy"></picture><figcaption>Küche: vorher voll, nachher leer</figcaption></figure>
<figure><picture><source srcset="/img/wohnung-keller-vorher-nachher.webp" type="image/webp"><img src="/img/wohnung-keller-vorher-nachher.jpg" width="900" height="600" alt="Keller vor und nach der Entrümpelung" loading="lazy"></picture><figcaption>Keller: vorher vollgestellt, nachher besenrein</figcaption></figure>
</div>
</div></section>

<section id="fragen"><div class="wrap">
<h2>Häufige Fragen</h2>
{faq}
</div></section>

<section id="anfrage"><div class="wrap">
<div class="kontakt">
<div>
<h2>Kostenlose Besichtigung anfragen</h2>
<p>Rufen Sie an oder schreiben Sie uns per WhatsApp. Sagen Sie kurz, wo die Wohnung ist, wie viele Zimmer sie hat und bis wann sie leer sein muss.</p>
<p>Erreichbar Montag bis Samstag, 8 bis 20 Uhr.</p>
<p>Videos und Bilder von unseren Einsätzen:</p>{social_row(True)}
</div>
<div class="ctas">
<a class="btn btn-acc" href="tel:{F['tel_link']}">☎ {F['tel']}</a>
<a class="btn btn-wa" href="https://wa.me/{F['wa']}?text={esc('Hallo, ich brauche eine Wohnungsauflösung in Hamburg.')}">WhatsApp</a>
<a class="btn btn-out" href="mailto:{F['mail']}?subject={esc('Anfrage Wohnungsauflösung')}">E-Mail</a>
</div>
</div>
<p class="note">Wir sind ein Betrieb aus Hamburg-Altona. Außer Wohnungsauflösungen machen wir auch Abriss, Entkernung und Innenabbruch: <a href="{HAUPT}/">ta-abriss-hamburg.de</a>.</p>
</div></section>
</main>
"""
    return head("Wohnungsauflösung Hamburg zum Festpreis | T&A",
                "Wohnungsauflösung in Hamburg: kostenlose Besichtigung vor Ort oder per Video, Festpreis inkl. Entsorgung, besenreine Übergabe. 2-Zimmer-Wohnung 800–1.800 €.",
                "/", schema()) + body + foot()

IMPRESSUM = f"""<h1>Impressum</h1>
<h2>Angaben gemäß § 5 DDG</h2>
<p>{esc(F['name'])}<br>Inhaber: {esc(F['inhaber'])}<br>{F['strasse']}<br>{F['plz']} {F['ort']}</p>
<h2>Kontakt</h2>
<p>Telefon: {F['tel']}<br>E-Mail: {F['mail']}</p>
<h2>Verbraucherstreitbeilegung</h2>
<p>Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
"""

DATENSCHUTZ = f"""<h1>Datenschutzerklärung</h1>
<h2>1. Verantwortlicher</h2>
<p>{esc(F['name'])}, Inhaber {esc(F['inhaber'])}, {F['strasse']}, {F['plz']} {F['ort']}<br>Telefon: {F['tel']} · E-Mail: {F['mail']}</p>
<h2>2. Hosting</h2>
<p>Diese Website wird bei GitHub Pages gehostet, einem Dienst der GitHub Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA. Beim Aufruf der Seite verarbeitet GitHub technisch notwendige Daten wie Ihre IP-Adresse, Datum und Uhrzeit des Abrufs sowie Browser-Informationen, um die Seite auszuliefern und vor Angriffen zu schützen. Rechtsgrundlage ist unser berechtigtes Interesse an einer sicheren und zuverlässigen Bereitstellung der Website (Art. 6 Abs. 1 lit. f DSGVO). GitHub ist eine Tochter der Microsoft Corporation; Microsoft ist nach dem EU-US Data Privacy Framework zertifiziert, auf dessen Grundlage Daten in die USA übermittelt werden dürfen.</p>
<h2>3. Schriften, keine Cookies, Besucherzählung mit GoatCounter</h2>
<p>Diese Website nutzt die Schriften Ihres Geräts und lädt keine Schriften von fremden Servern. Sie setzt keine Cookies und verwendet keine Werbedienste.</p>
<p>Um zu sehen, wie viele Menschen unsere Seite aufrufen und wie oft jemand auf „Anrufen“, „WhatsApp“ oder „E-Mail“ klickt, nutzen wir den Zähldienst GoatCounter (<a href="https://www.goatcounter.com" target="_blank" rel="noopener">goatcounter.com</a>). Dabei werden beim Aufruf einer Seite die Adresse der Seite, die Seite, von der Sie kommen, Browser, Betriebssystem, Bildschirmbreite und das Land übermittelt. Das Land wird aus Ihrer IP-Adresse abgeleitet. GoatCounter speichert diese Angaben nur zusammengefasst als Zählerstände, setzt keine Cookies und legt keine Nutzerprofile an. Rückschlüsse auf Ihre Person sind uns damit nicht möglich. Rechtsgrundlage ist unser berechtigtes Interesse, unser Angebot und die Erreichbarkeit zu verbessern (Art. 6 Abs. 1 lit. f DSGVO). Sie können widersprechen, zum Beispiel indem Sie die Adresse goatcounter.com in Ihrem Browser oder Werbeblocker sperren. Mehr dazu: <a href="https://www.goatcounter.com/help/privacy" target="_blank" rel="noopener">Datenschutz bei GoatCounter</a>.</p>
<h2>4. Kontakt per Telefon, E-Mail und WhatsApp</h2>
<p>Wenn Sie uns anrufen oder schreiben, verarbeiten wir Ihre Angaben (z. B. Name, Telefonnummer, Adresse der Wohnung, Wunschtermin), um Ihre Anfrage zu bearbeiten und ein Angebot zu erstellen. Rechtsgrundlage ist die Anbahnung oder Erfüllung eines Vertrags (Art. 6 Abs. 1 lit. b DSGVO). Wir löschen die Daten, wenn sie nicht mehr benötigt werden, spätestens nach Ablauf gesetzlicher Aufbewahrungsfristen. Unser E-Mail-Postfach wird von der checkdomain GmbH in Lübeck (Deutschland) betrieben.</p>
<p>Der Knopf „WhatsApp“ ist ein einfacher Link: Erst wenn Sie darauf tippen, öffnet sich WhatsApp mit einer vorbereiteten Nachricht, und erst wenn Sie dort auf Senden tippen, wird sie übermittelt. Anbieter von WhatsApp ist die WhatsApp Ireland Limited, Merrion Road, Dublin 4, Irland. Dabei gelten zusätzlich die Datenschutzbestimmungen von WhatsApp. Wenn Sie das nicht möchten, erreichen Sie uns per Telefon oder E-Mail.</p>
<h2>5. Ihre Rechte</h2>
<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung und Einschränkung der Verarbeitung Ihrer Daten, auf Datenübertragbarkeit sowie auf Widerspruch gegen eine Verarbeitung auf Grundlage von Art. 6 Abs. 1 lit. f DSGVO. Wenden Sie sich dafür an die oben genannten Kontaktdaten.</p>
<p>Sie können sich außerdem bei einer Datenschutz-Aufsichtsbehörde beschweren, zum Beispiel beim Hamburgischen Beauftragten für Datenschutz und Informationsfreiheit, Ludwig-Erhard-Straße 22, 20459 Hamburg.</p>
<p class="note">Stand: Dezember 2026</p>
"""

def legal(title, path, content):
    return head(title, title + " – " + F["name"], path, '<meta name="robots" content="noindex">') + f'<main class="legal">{content}</main>' + foot()

def main():
    (ROOT / "index.html").write_text(index())
    (ROOT / "impressum.html").write_text(legal("Impressum", "/impressum.html", IMPRESSUM))
    (ROOT / "datenschutz.html").write_text(legal("Datenschutzerklärung", "/datenschutz.html", DATENSCHUTZ))
    (ROOT / "404.html").write_text(legal("Seite nicht gefunden", "/404.html",
        '<h1>Seite nicht gefunden</h1><p>Zur <a href="/">Startseite</a> oder direkt anrufen: <a href="tel:' + F['tel_link'] + '">' + F['tel'] + '</a></p>'))
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{DOMAIN}/</loc></url></urlset>\n')
    (ROOT / "CNAME").write_text("xn--wohnungsauflsung-hamburg-woc.de\n")
    (ROOT / ".nojekyll").write_text("")
    print("ok")

if __name__ == "__main__":
    main()

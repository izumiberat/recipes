"""Build recipe.izutech.fr into docs/ (standard library only): python tools/build.py"""
import os, sys, html, json, shutil
sys.path.insert(0, os.path.dirname(__file__))
from recipes_data import RECIPES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://recipe.izutech.fr"
CATS = ["Entrées", "Plats", "Accompagnements", "Desserts"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
e = html.escape


def img(url):
    return "img/" + os.path.basename(url) if url else None


def fdate(d):
    y, m, j = d.split("-")
    return f"{int(j)} {MOIS[int(m) - 1]} {y}"


def page(title, body, desc, path, og_img=None, extra_head=""):
    canon = SITE + "/" + (path if path != "index.html" else "")
    og = f'<meta property="og:image" content="{SITE}/{og_img}">' if og_img else ""
    r = "/" if path == "404.html" else ""  # 404.html is served at any missing path: no relative links
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
{og}
<meta name="theme-color" content="#b5532f">
<link rel="icon" href="data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%20100%20100'%3E%3Ctext%20y='.9em'%20font-size='90'%3E%F0%9F%8D%B2%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="{r}style.css">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="site-head"><div class="wrap">
<a class="brand" href="{r or './'}"><span class="kanji" aria-hidden="true">泉</span><span>Les recettes d’Izumi</span></a>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-foot"><div class="wrap">
<p>Recettes écrites en 2005 et 2006, remises en forme en 2026.</p>
<p>Izumi, à Pau · <a href="mailto:contact@izutech.fr">M’écrire</a> · <a href="https://travels.izutech.fr/fr/">Nos voyages</a> · <a href="https://inspirations.izutech.fr/">Ce qui m’a aidé</a> · <a href="https://izutech.fr/">izutech.fr</a></p>
</div></footer>
</body>
</html>
"""


def card(r):
    pic = img(r["photo"])
    media = (f'<img src="{pic}" alt="" loading="lazy" decoding="async" width="1024" height="768">' if pic
             else f'<div class="ph ph-{CATS.index(r["cat"])}" aria-hidden="true"><span>{e(r["title"][0])}</span></div>')
    return f"""<li class="card" data-cat="{e(r['cat'])}" data-q="{e((r['title'] + ' ' + ' '.join(r['ingredients'])).lower())}">
<a href="{r['slug']}.html">{media}<div class="card-body"><span class="tag">{e(r['cat'][:-1] if r['cat'].endswith('s') else r['cat'])}</span>
<h3>{e(r['title'])}</h3><p class="meta">{e(r['serves'])} · {e(r['time'])}</p></div></a></li>"""


def build():
    os.makedirs(DOCS, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "tools", "style.css"), os.path.join(DOCS, "style.css"))
    menu = [r for r in RECIPES if r.get("menu")]
    chips = '<button type="button" class="chip" aria-pressed="true" data-cat="">Toutes</button>' + "".join(
        f'<button type="button" class="chip" aria-pressed="false" data-cat="{c}">{c}</button>' for c in CATS)
    menu_html = "".join(f'<li><a href="{r["slug"]}.html"><span>{["Entrée", "Plat", "Dessert"][i]}</span>{e(r["title"])}</a></li>' for i, r in enumerate(menu))
    body = f"""
<section class="hero"><div class="wrap">
<h1>Les recettes d’Izumi</h1>
<p class="lead">{len(RECIPES)} recettes que j’aime : des plats de tous les jours, des gâteaux de famille et un menu de fête. Je les ai écrites en 2005 et 2006, et remises au propre en 2026.</p>
</div></section>
<section class="wrap feature" aria-labelledby="menu-t">
<div class="feature-img"><img src="{img(menu[0]['photo'])}" alt="Cœur de saumon mariné au gingembre" width="1024" height="768"></div>
<div class="feature-text">
<p class="kicker">Menu de fête · publié le 14 février 2006</p>
<h2 id="menu-t">Menu de la Saint-Valentin</h2>
<ol class="menu-list">{menu_html}</ol>
</div>
</section>
<section class="wrap" aria-labelledby="all-t">
<div class="list-head">
<h2 id="all-t">Toutes les recettes</h2>
<div class="tools">
<label class="search"><span class="sr">Rechercher une recette ou un ingrédient</span>
<input type="search" id="q" placeholder="Rechercher (ex. chocolat, aubergine…)" autocomplete="off"></label>
<div class="chips" role="group" aria-label="Filtrer par catégorie">{chips}</div>
</div>
</div>
<ul class="grid" id="grid">{''.join(card(r) for r in RECIPES)}</ul>
<p class="empty" id="empty" hidden>Aucune recette ne correspond.</p>
</section>
<script>
(function(){{
 var q=document.getElementById('q'),cards=[].slice.call(document.querySelectorAll('.card')),chips=[].slice.call(document.querySelectorAll('.chip')),cat='';
 function norm(s){{return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();}}
 function run(){{var t=norm(q.value.trim()),n=0;cards.forEach(function(c){{var ok=(!cat||c.dataset.cat===cat)&&(!t||norm(c.dataset.q).indexOf(t)>-1);c.hidden=!ok;if(ok)n++;}});document.getElementById('empty').hidden=n>0;}}
 q.addEventListener('input',run);
 chips.forEach(function(b){{b.addEventListener('click',function(){{cat=b.dataset.cat;chips.forEach(function(x){{x.setAttribute('aria-pressed',x===b?'true':'false');}});run();}});}});
}})();
</script>"""
    with open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("Les recettes d’Izumi : plats, gâteaux et menu de fête", body, "Les recettes préférées d’Izumi : plats de tous les jours, gâteaux de famille et un menu de fête, avec ingrédients et étapes.", "index.html", img(menu[0]["photo"])))

    for i, r in enumerate(RECIPES):
        prev_r, next_r = RECIPES[i - 1] if i else None, RECIPES[i + 1] if i + 1 < len(RECIPES) else None
        pic = img(r["photo"])
        hero = f'<figure class="r-photo"><img src="{pic}" alt="{e(r["title"])}" width="1024" height="768"></figure>' if pic else ""
        ings = "".join(f'<li><label><input type="checkbox"> <span>{e(x)}</span></label></li>' for x in r["ingredients"])
        steps = "".join(f"<li>{e(s)}</li>" for s in r["steps"])
        tip = f'<p class="tip"><strong>Conseil :</strong> {e(r["tip"])}</p>' if r.get("tip") else ""
        gal = ""
        if r["gallery"]:
            figs = "".join(f'<li><a href="{img(u)}" class="zoom"><img src="{img(u)}" alt="{e(r["title"])}, étape en photo {k + 1} sur {len(r["gallery"])}" loading="lazy" decoding="async" width="1024" height="768"></a></li>' for k, u in enumerate(r["gallery"]))
            gal = f'<section class="steps-gallery" aria-labelledby="g-t"><h2 id="g-t">Étapes en photos</h2><ul>{figs}</ul></section>'
        nav = '<nav class="pn" aria-label="Autres recettes">' + \
            (f'<a href="{prev_r["slug"]}.html" rel="prev"><span>← Précédente</span>{e(prev_r["title"])}</a>' if prev_r else "<span></span>") + \
            (f'<a href="{next_r["slug"]}.html" rel="next" class="next"><span>Suivante →</span>{e(next_r["title"])}</a>' if next_r else "<span></span>") + "</nav>"
        ld = {"@context": "https://schema.org", "@type": "Recipe", "name": r["title"], "recipeCategory": r["cat"],
              "recipeYield": r["serves"], "recipeIngredient": r["ingredients"], "datePublished": r["date"],
              "author": {"@type": "Person", "name": "Izumi"},
              "recipeInstructions": [{"@type": "HowToStep", "text": s} for s in r["steps"]]}
        if pic:
            ld["image"] = SITE + "/" + pic
        body = f"""
<article class="wrap recipe">
<nav class="crumbs" aria-label="Fil d’Ariane"><a href="./">Recettes</a> <span aria-hidden="true">›</span> {e(r['cat'])}</nav>
<header class="r-head">
<h1>{e(r['title'])}</h1>
<ul class="facts">
<li><span>Pour</span>{e(r['serves'])}</li><li><span>Temps</span>{e(r['time'])}</li><li><span>Catégorie</span>{e(r['cat'])}</li>
</ul>
<button type="button" class="print" onclick="window.print()">Imprimer la recette</button>
</header>
{hero}
<div class="r-cols">
<section class="ingredients" aria-labelledby="i-t"><h2 id="i-t">Ingrédients</h2><ul>{ings}</ul></section>
<section class="method" aria-labelledby="m-t"><h2 id="m-t">Préparation</h2><ol>{steps}</ol>{tip}</section>
</div>
{gal}
<p class="posted">Recette publiée le {fdate(r['date'])}.</p>
{nav}
</article>
<dialog id="lb" class="lb"><button type="button" class="lb-close" aria-label="Fermer">×</button><img alt=""></dialog>
<script>
(function(){{var d=document.getElementById('lb');if(!d||!d.showModal)return;var im=d.querySelector('img');
[].forEach.call(document.querySelectorAll('a.zoom'),function(a){{a.addEventListener('click',function(ev){{ev.preventDefault();im.src=a.getAttribute('href');im.alt=a.querySelector('img').alt;d.showModal();}});}});
d.addEventListener('click',function(ev){{if(ev.target===d||ev.target.classList.contains('lb-close'))d.close();}});}})();
</script>"""
        extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
        desc = f"{r['title']} : {r['serves']}, {r['time']}. " + r["steps"][0][:110]
        with open(os.path.join(DOCS, r["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(page(r["title"] + " · Les recettes d’Izumi", body, desc, r["slug"] + ".html", pic, extra))

    with open(os.path.join(DOCS, "404.html"), "w", encoding="utf-8") as f:
        f.write(page("Page introuvable · Les recettes d’Izumi", '<section class="wrap hero"><h1>Page introuvable</h1><p><a href="/">Voir toutes les recettes</a></p></section>', "Page introuvable", "404.html"))
    urls = [SITE + "/"] + [f"{SITE}/{r['slug']}.html" for r in RECIPES]
    with open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>\n")
    with open(os.path.join(DOCS, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(RECIPES)} recipes into docs/")


if __name__ == "__main__":
    build()

"""Build recipe.izutech.fr into docs/ (standard library only): python tools/build.py

Languages: French at the root (source), English in docs/en/, Japanese in docs/ja/, same file names, shared photos.
"""
import os, sys, html, json, shutil
sys.path.insert(0, os.path.dirname(__file__))
from recipes_data import RECIPES as SOURCE
from translations import EN, JA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://recipe.izutech.fr"
CATS = ["Entrées", "Plats", "Accompagnements", "Desserts"]
LANGS = ["fr", "en", "ja"]
LANG_LABELS = {"fr": ("FR", "Français"), "en": ("EN", "English"), "ja": ("日本語", "日本語")}
LANG = "fr"
MONTHS = {"fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}
# Category labels: (plural, singular). The French plural is also the key used in recipes_data.py.
CAT_LABELS = {
    "fr": {"Entrées": ("Entrées", "Entrée"), "Plats": ("Plats", "Plat"), "Accompagnements": ("Accompagnements", "Accompagnement"), "Desserts": ("Desserts", "Dessert")},
    "en": {"Entrées": ("Starters", "Starter"), "Plats": ("Mains", "Main"), "Accompagnements": ("Sides", "Side"), "Desserts": ("Desserts", "Dessert")},
    "ja": {"Entrées": ("前菜", "前菜"), "Plats": ("メイン", "メイン"), "Accompagnements": ("副菜", "副菜"), "Desserts": ("デザート", "デザート")},
}
FOOT = {
    "fr": '<p>Recettes écrites depuis 2005, remises en forme en 2026.</p>\n<p>Izumi, à Pau · <a href="mailto:contact@izutech.fr">M’écrire</a> · <a href="https://travels.izutech.fr/fr/">Nos voyages</a> · <a href="https://inspirations.izutech.fr/">Ce qui m’a aidé</a> · <a href="https://izutech.fr/">izutech.fr</a></p>',
    "en": '<p>Recipes written since 2005, tidied up in 2026.</p>\n<p>Izumi, in Pau · <a href="mailto:contact@izutech.fr">Write to me</a> · <a href="https://travels.izutech.fr/">Our travels</a> · <a href="https://inspirations.izutech.fr/en.html">What helped me</a> · <a href="https://izutech.fr/?lang=en">izutech.fr</a></p>',
    "ja": '<p>2005年から書いてきたレシピを、2026年に整理しました。</p>\n<p>Izumi（フランス・ポー在住） · <a href="mailto:contact@izutech.fr">メールを送る</a> · <a href="https://travels.izutech.fr/ja/">家族旅行</a> · <a href="https://inspirations.izutech.fr/ja.html">助けになったもの</a> · <a href="https://izutech.fr/?lang=ja">izutech.fr</a></p>',
}
UI = {
    "site": {"fr": "Les recettes d’Izumi", "en": "Izumi’s recipes", "ja": "Izumiのレシピ"},
    "skip": {"fr": "Aller au contenu", "en": "Skip to content", "ja": "本文へ"},
    "lang_nav": {"fr": "Langue", "en": "Language", "ja": "言語"},
    "home_title": {"fr": "Les recettes d’Izumi : plats, gâteaux et menu de fête", "en": "Izumi’s recipes: everyday dishes, cakes and a festive menu", "ja": "Izumiのレシピ：普段の料理、ケーキ、特別な日のメニュー"},
    "home_desc": {"fr": "Les recettes préférées d’Izumi : plats de tous les jours, gâteaux de famille et un menu de fête, avec ingrédients et étapes.",
                  "en": "Izumi’s favourite recipes: everyday dishes, family cakes and a festive menu, with ingredients and steps.",
                  "ja": "Izumiのお気に入りレシピ。普段の料理、家族のケーキ、特別な日のメニューを、材料と作り方つきで紹介します。"},
    "lead": {"fr": "{n} recettes que j’aime : des plats de tous les jours, des gâteaux de famille et un menu de fête. J’ai écrit la plupart en 2005 et 2006, je les ai remises au propre en 2026 et j’en ajoute de nouvelles.",
             "en": "{n} recipes I love: everyday dishes, family cakes and a festive menu. I wrote most of them in 2005 and 2006, tidied them up in 2026, and add new ones.",
             "ja": "私の好きなレシピを{n}品集めました。普段の料理、家族のケーキ、そして特別な日のメニューです。ほとんどは2005年と2006年に書いたもので、2026年に整理し、新しいレシピも加えています。"},
    "menu_kicker": {"fr": "Menu de fête · publié le 14 février 2006", "en": "Festive menu · published 14 February 2006", "ja": "特別な日のメニュー · 2006年2月14日公開"},
    "menu_title": {"fr": "Menu de la Saint-Valentin", "en": "Valentine’s Day menu", "ja": "バレンタインのメニュー"},
    "all": {"fr": "Toutes les recettes", "en": "All the recipes", "ja": "すべてのレシピ"},
    "every": {"fr": "Toutes", "en": "All", "ja": "すべて"},
    "search": {"fr": "Rechercher une recette ou un ingrédient", "en": "Search for a recipe or an ingredient", "ja": "レシピや材料を検索"},
    "search_ph": {"fr": "Rechercher (ex. chocolat, aubergine…)", "en": "Search (e.g. chocolate, aubergine…)", "ja": "検索（例：チョコレート、なす）"},
    "filter": {"fr": "Filtrer par catégorie", "en": "Filter by category", "ja": "カテゴリーで絞り込む"},
    "empty": {"fr": "Aucune recette ne correspond.", "en": "No recipe matches.", "ja": "該当するレシピがありません。"},
    "tip": {"fr": "Conseil :", "en": "Tip:", "ja": "ひとこと："},
    "photo_alt": {"fr": "{t}, étape en photo {k} sur {n}", "en": "{t}, step photo {k} of {n}", "ja": "{t}、手順の写真 {k}／{n}"},
    "photos": {"fr": "Étapes en photos", "en": "Steps in photos", "ja": "写真で見る手順"},
    "others": {"fr": "Autres recettes", "en": "Other recipes", "ja": "ほかのレシピ"},
    "prev": {"fr": "← Précédente", "en": "← Previous", "ja": "← 前のレシピ"},
    "next": {"fr": "Suivante →", "en": "Next →", "ja": "次のレシピ →"},
    "crumbs": {"fr": "Fil d’Ariane", "en": "Breadcrumb", "ja": "現在の位置"},
    "recipes": {"fr": "Recettes", "en": "Recipes", "ja": "レシピ"},
    "serves": {"fr": "Pour", "en": "Quantity", "ja": "分量"},
    "time": {"fr": "Temps", "en": "Time", "ja": "時間"},
    "cat": {"fr": "Catégorie", "en": "Category", "ja": "カテゴリー"},
    "print": {"fr": "Imprimer la recette", "en": "Print the recipe", "ja": "レシピを印刷"},
    "ingredients": {"fr": "Ingrédients", "en": "Ingredients", "ja": "材料"},
    "method": {"fr": "Préparation", "en": "Method", "ja": "作り方"},
    "posted": {"fr": "Recette publiée le {d}.", "en": "Recipe published on {d}.", "ja": "{d}公開"},
    "close": {"fr": "Fermer", "en": "Close", "ja": "閉じる"},
    "desc": {"fr": "{t} : {s}, {m}. ", "en": "{t}: {s}, {m}. ", "ja": "{t}（{s}、{m}）。"},
}
e = html.escape


def T(key, **kw):
    s = UI[key][LANG]
    return s.format(**kw) if kw else s


def recipes():
    """The recipes in the current language. Stops the build if a translation is missing or out of step with the French."""
    if LANG == "fr":
        return SOURCE
    out = []
    for r in SOURCE:
        t = {"en": EN, "ja": JA}[LANG][r["slug"]]
        for k in ("ingredients", "steps"):
            if len(t[k]) != len(r[k]):
                sys.exit(f"{LANG}: {r['slug']} has {len(t[k])} {k}, French has {len(r[k])}")
        if bool(t["tip"]) != bool(r.get("tip")):
            sys.exit(f"{LANG}: {r['slug']}: tip does not match the French")
        out.append({**r, **t})
    return out


def prefix(lang):
    return "" if lang == "fr" else lang + "/"


def root():
    """Relative path from a page in the current language to the site root (photos, stylesheet)."""
    return "" if LANG == "fr" else "../"


def img(url):
    return "img/" + os.path.basename(url) if url else None


def fdate(d):
    y, m, j = (int(x) for x in d.split("-"))
    return f"{y}年{m}月{j}日" if LANG == "ja" else f"{j} {MONTHS[LANG][m - 1]} {y}"


def write(name, content):
    path = os.path.join(DOCS, *(prefix(LANG) + name).split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def page(title, body, desc, path, og_img=None, extra_head=""):
    clean = path if path != "index.html" else ""
    canon = SITE + "/" + prefix(LANG) + clean
    alts = langs = ""
    if path != "404.html":
        alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/{prefix(l)}{clean}">\n' for l in LANGS)
        alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}/{clean}">'
        langs = "".join(
            f'<a href="{(root() + prefix(l) + clean) or "./"}" hreflang="{l}" lang="{l}" title="{LANG_LABELS[l][1]}"'
            + (' aria-current="true"' if l == LANG else "") + f">{LANG_LABELS[l][0]}</a>" for l in LANGS)
        langs = f'\n<nav class="langs" aria-label="{T("lang_nav")}">{langs}</nav>'
    og = f'<meta property="og:image" content="{SITE}/{og_img}">' if og_img else ""
    r = "/" if path == "404.html" else root()  # 404.html is served at any missing path: no relative links
    return f"""<!doctype html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
{alts}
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
<a class="skip" href="#main">{T("skip")}</a>
<header class="site-head"><div class="wrap">
<a class="brand" href="{"/" if path == "404.html" else "./"}"><span class="kanji" aria-hidden="true">泉</span><span>{T("site")}</span></a>{langs}
</div></header>
<main id="main">
{body}
</main>
<footer class="site-foot"><div class="wrap">
{FOOT[LANG]}
</div></footer>
</body>
</html>
"""


def card(r):
    pic = img(r["photo"])
    media = (f'<img src="{root()}{pic}" alt="" loading="lazy" decoding="async" width="1024" height="768">' if pic
             else f'<div class="ph ph-{CATS.index(r["cat"])}" aria-hidden="true"><span>{e(r["title"][0])}</span></div>')
    return f"""<li class="card" data-cat="{e(r['cat'])}" data-q="{e((r['title'] + ' ' + ' '.join(r['ingredients'])).lower())}">
<a href="{r['slug']}.html">{media}<div class="card-body"><span class="tag">{e(CAT_LABELS[LANG][r['cat']][1])}</span>
<h3>{e(r['title'])}</h3><p class="meta">{e(r['serves'])} · {e(r['time'])}</p></div></a></li>"""


def build_lang():
    RECIPES = recipes()
    menu = [r for r in RECIPES if r.get("menu")]
    chips = f'<button type="button" class="chip" aria-pressed="true" data-cat="">{T("every")}</button>' + "".join(
        f'<button type="button" class="chip" aria-pressed="false" data-cat="{c}">{CAT_LABELS[LANG][c][0]}</button>' for c in CATS)
    menu_html = "".join(f'<li><a href="{r["slug"]}.html"><span>{CAT_LABELS[LANG][r["cat"]][1]}</span>{e(r["title"])}</a></li>' for r in menu)
    body = f"""
<section class="hero"><div class="wrap">
<h1>{T("site")}</h1>
<p class="lead">{T("lead", n=len(RECIPES))}</p>
</div></section>
<section class="wrap feature" aria-labelledby="menu-t">
<div class="feature-img"><img src="{root()}{img(menu[0]['photo'])}" alt="{e(menu[0]['title'])}" width="1024" height="768"></div>
<div class="feature-text">
<p class="kicker">{T("menu_kicker")}</p>
<h2 id="menu-t">{T("menu_title")}</h2>
<ol class="menu-list">{menu_html}</ol>
</div>
</section>
<section class="wrap" aria-labelledby="all-t">
<div class="list-head">
<h2 id="all-t">{T("all")}</h2>
<div class="tools">
<label class="search"><span class="sr">{T("search")}</span>
<input type="search" id="q" placeholder="{T("search_ph")}" autocomplete="off"></label>
<div class="chips" role="group" aria-label="{T("filter")}">{chips}</div>
</div>
</div>
<ul class="grid" id="grid">{''.join(card(r) for r in RECIPES)}</ul>
<p class="empty" id="empty" hidden>{T("empty")}</p>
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
    write("index.html", page(T("home_title"), body, T("home_desc"), "index.html", img(menu[0]["photo"])))

    for i, r in enumerate(RECIPES):
        prev_r, next_r = RECIPES[i - 1] if i else None, RECIPES[i + 1] if i + 1 < len(RECIPES) else None
        pic = img(r["photo"])
        hero = f'<figure class="r-photo"><img src="{root()}{pic}" alt="{e(r["title"])}" width="1024" height="768"></figure>' if pic else ""
        ings = "".join(f'<li><label><input type="checkbox"> <span>{e(x)}</span></label></li>' for x in r["ingredients"])
        steps = "".join(f"<li>{e(s)}</li>" for s in r["steps"])
        tip = f'<p class="tip"><strong>{T("tip")}</strong> {e(r["tip"])}</p>' if r.get("tip") else ""
        gal = ""
        if r["gallery"]:
            figs = "".join(f'<li><a href="{root()}{img(u)}" class="zoom"><img src="{root()}{img(u)}" alt="{e(T("photo_alt", t=r["title"], k=k + 1, n=len(r["gallery"])))}" loading="lazy" decoding="async" width="1024" height="768"></a></li>' for k, u in enumerate(r["gallery"]))
            gal = f'<section class="steps-gallery" aria-labelledby="g-t"><h2 id="g-t">{T("photos")}</h2><ul>{figs}</ul></section>'
        nav = f'<nav class="pn" aria-label="{T("others")}">' + \
            (f'<a href="{prev_r["slug"]}.html" rel="prev"><span>{T("prev")}</span>{e(prev_r["title"])}</a>' if prev_r else "<span></span>") + \
            (f'<a href="{next_r["slug"]}.html" rel="next" class="next"><span>{T("next")}</span>{e(next_r["title"])}</a>' if next_r else "<span></span>") + "</nav>"
        ld = {"@context": "https://schema.org", "@type": "Recipe", "name": r["title"], "inLanguage": LANG, "recipeCategory": CAT_LABELS[LANG][r["cat"]][0],
              "recipeYield": r["serves"], "recipeIngredient": r["ingredients"], "datePublished": r["date"],
              "author": {"@type": "Person", "name": "Izumi"},
              "recipeInstructions": [{"@type": "HowToStep", "text": s} for s in r["steps"]]}
        if pic:
            ld["image"] = SITE + "/" + pic
        body = f"""
<article class="wrap recipe">
<nav class="crumbs" aria-label="{T("crumbs")}"><a href="./">{T("recipes")}</a> <span aria-hidden="true">›</span> {CAT_LABELS[LANG][r['cat']][0]}</nav>
<header class="r-head">
<h1>{e(r['title'])}</h1>
<ul class="facts">
<li><span>{T("serves")}</span>{e(r['serves'])}</li><li><span>{T("time")}</span>{e(r['time'])}</li><li><span>{T("cat")}</span>{CAT_LABELS[LANG][r['cat']][0]}</li>
</ul>
<button type="button" class="print" onclick="window.print()">{T("print")}</button>
</header>
{hero}
<div class="r-cols">
<section class="ingredients" aria-labelledby="i-t"><h2 id="i-t">{T("ingredients")}</h2><ul>{ings}</ul></section>
<section class="method" aria-labelledby="m-t"><h2 id="m-t">{T("method")}</h2><ol>{steps}</ol>{tip}</section>
</div>
{gal}
<p class="posted">{T("posted", d=fdate(r['date']))}</p>
{nav}
</article>
<dialog id="lb" class="lb"><button type="button" class="lb-close" aria-label="{T("close")}">×</button><img alt=""></dialog>
<script>
(function(){{var d=document.getElementById('lb');if(!d||!d.showModal)return;var im=d.querySelector('img');
[].forEach.call(document.querySelectorAll('a.zoom'),function(a){{a.addEventListener('click',function(ev){{ev.preventDefault();im.src=a.getAttribute('href');im.alt=a.querySelector('img').alt;d.showModal();}});}});
d.addEventListener('click',function(ev){{if(ev.target===d||ev.target.classList.contains('lb-close'))d.close();}});}})();
</script>"""
        extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
        desc = T("desc", t=r["title"], s=r["serves"], m=r["time"]) + r["steps"][0][:110]
        write(r["slug"] + ".html", page(r["title"] + " · " + T("site"), body, desc, r["slug"] + ".html", pic, extra))


def build():
    global LANG
    os.makedirs(DOCS, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "tools", "style.css"), os.path.join(DOCS, "style.css"))
    for LANG in LANGS:
        build_lang()
    LANG = "fr"
    write("404.html", page("Page introuvable · Les recettes d’Izumi", """<section class="wrap hero"><h1>Page introuvable</h1>
<p><a href="/">Voir toutes les recettes</a></p>
<p lang="en">Page not found · <a href="/en/">See all the recipes</a></p>
<p lang="ja">ページが見つかりません · <a href="/ja/">すべてのレシピを見る</a></p></section>""", "Page introuvable", "404.html"))
    urls = [f"{SITE}/{prefix(l)}{p}" for l in LANGS for p in [""] + [r["slug"] + ".html" for r in SOURCE]]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(SOURCE)} recipes in {len(LANGS)} languages into docs/")


if __name__ == "__main__":
    build()

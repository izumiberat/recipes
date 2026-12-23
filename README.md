# Les recettes d'Izumi — recipe.izutech.fr

Static site (GitHub Pages, served from `docs/`). Recipes from the 2005–2006 Blogger blog, reformatted.

- Recipes live in `tools/recipes_data.py`.
- French is the source. English and Japanese texts are in `tools/translations.py`: when a recipe changes or is added, update both there (the build stops if one is missing).
- French pages are at the root, English in `docs/en/`, Japanese in `docs/ja/`.
- `python tools/fetch_media.py` downloads the photos into `docs/img/` (run once; already done).
- `python tools/build.py` regenerates `docs/`.

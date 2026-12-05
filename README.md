# Les recettes d'Izumi — recipe.izutech.fr

Static site (GitHub Pages, served from `docs/`). Recipes from the 2005–2006 Blogger blog, reformatted.

- Recipes live in `tools/recipes_data.py`.
- `python tools/fetch_media.py` downloads the photos into `docs/img/` (run once; already done).
- `python tools/build.py` regenerates `docs/`.

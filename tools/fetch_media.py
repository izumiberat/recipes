"""Download the recipe photos from the old Blogger blog into docs/img/ (run once, standard library only)."""
import os, sys, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from recipes_data import RECIPES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "img")
os.makedirs(OUT, exist_ok=True)
urls = [u for r in RECIPES for u in ([r["photo"]] if r["photo"] else []) + r["gallery"]]
bad = 0
for u in urls:
    dest = os.path.join(OUT, os.path.basename(u))
    if os.path.exists(dest):
        continue
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=60).read()
        open(dest, "wb").write(data)
        print("ok", os.path.basename(u))
    except Exception as e:
        bad += 1
        print("FAILED", u, e)
print(f"{len(urls)} photos, {bad} failed")

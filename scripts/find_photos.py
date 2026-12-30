"""Look up a freely licensed Wikimedia photo for each sample. Downloads no images."""

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ARTICLES = {
    "vanilla": "Vanilla", "banana": "Banana", "rose": "Rose", "lemon": "Lemon",
    "mint": "Mentha", "almond": "Almond", "cinnamon": "Cinnamon", "clove": "Clove",
    "coconut": "Coconut", "pineapple": "Pineapple", "garlic": "Garlic", "butter": "Butter",
    "vinegar": "Vinegar", "fish": "Fish as food", "mushroom": "Mushroom",
    "violet": "Viola odorata", "popcorn": "Popcorn", "grape": "Grape",
    "camphor": "Camphor", "peach": "Peach",
}


# Where the article's lead picture is a drawing, a diagram or the wrong subject.
OVERRIDES = {
    "lemon": "Lemon - whole and split.jpg",
    "clove": "Cloves.JPG",
    "coconut": "Coconut halves.JPG",
    "garlic": "Garlic.jpg",
    "butter": "Butter and Knive.jpg",
    "peach": "Ripe peach.jpg",
    "camphor": "Cinnamomum camphora 3zz.jpg",
}


def api(host: str, **params) -> dict:
    url = f"https://{host}/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    request = urllib.request.Request(url, headers={"User-Agent": "FakeNoseDemo/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def lookup(host: str, titles: list[str], **params) -> dict:
    """One request for many titles; results keyed by the title asked for."""
    query = api(host, action="query", titles="|".join(titles), redirects=1, **params)["query"]
    renamed = {r["from"]: r["to"] for key in ("normalized", "redirects") for r in query.get(key, [])}
    pages = {page["title"]: page for page in query["pages"].values()}
    out = {}
    for title in titles:
        final = title
        while final in renamed:
            final = renamed[final]
        out[title] = pages.get(final, {})
    return out


articles = lookup("en.wikipedia.org", list(ARTICLES.values()),
                  prop="pageimages", piprop="name", pilimit=50)
files = {name: articles[t].get("pageimage", "").replace("_", " ") for name, t in ARTICLES.items()}
files.update(OVERRIDES)
time.sleep(5)
images = lookup("commons.wikimedia.org", [f"File:{f}" for f in files.values() if f],
                prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=500)

found = {}
for name, file in files.items():
    info = images.get(f"File:{file}", {})
    if "imageinfo" not in info:
        print(f"{name}: no usable photo ({file})")
        continue
    image = info["imageinfo"][0]
    meta = image["extmetadata"]
    author = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "unknown"))
    found[name] = {
        "file": file,
        "url": image["thumburl"],
        "page": image["descriptionurl"],
        "licence": meta.get("LicenseShortName", {}).get("value", "unknown"),
        "author": " ".join(author.split())[:80],
    }
    print(f"{name} | {found[name]['licence']} | {file}")

Path("scripts/photos.json").write_text(json.dumps(found, indent=1), encoding="utf-8")
print(len(found), "found")

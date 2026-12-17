"""Rebuild the local catalog and static HTML from the published stories and TXT files."""
from html import escape
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
stories = json.loads((ROOT / "data/stories.json").read_text(encoding="utf-8"))
changes = {}


def insert(page, start, end, content):
    text = changes.get(page) or (ROOT / page).read_text(encoding="utf-8")
    a = text.index(start) + len(start)
    b = text.index(end, a)
    changes[page] = text[:a] + content + text[b:]


def chapter(story):
    page = story["previewUrl"]
    assert re.fullmatch(r"chapter-[0-9]{2,3}\.html", page)
    markup = (ROOT / page).read_text(encoding="utf-8")
    path = re.search(r'href="(data/chapter-[a-z0-9-]+\.txt)" download', markup)[1]
    assert path.startswith("data/" + page[:-5])
    text = (ROOT / path).read_text(encoding="utf-8").strip()
    assert text.startswith("СВЕТ В СОТОМ ОКНЕ") and story["title"] in text
    if page == "chapter-01.html":
        text = text[text.index("В Люсхольме существовала одна странная традиция."):]
        parts = re.split(r"\n\s*\n", text)
    else:
        header, text = text.split("\n\n", 1)
        assert story["author"] in header
        parts = [line.strip() for line in text.splitlines() if line.strip()]
    assert len(parts) > 1
    result = []
    for index, part in enumerate(parts):
        if part == "***":
            result.append('<hr aria-label="Разделитель сцен">')
        else:
            style = ' class="chapter-last"' if index == len(parts) - 1 else ''
            result.append(f'<p{style}>{escape(part, quote=False)}</p>')
    insert(page, '<div id="chapter-content" class="chapter-content">', '</div>',
           '\n' + '\n'.join(result) + '\n')


def check_author_link(story, path):
    """Keep author profiles separate from links to individual works."""
    url = story.get("authorUrl")
    text = changes.get(path) or (ROOT / path).read_text(encoding="utf-8")
    profiles = re.findall(r'href="(https://ficbook[.]net/authors/[^"]*)"', text)
    if profiles != ([url] if url else []):
        raise ValueError(f"{path}: author links {profiles!r} differ from authorUrl {url!r}")


tiles, booklet, links = [], [], []
seen, pages = set(), set()
profile_pages = {}
for story in stories:
    hero = story.get("characterId", story["id"])
    assert re.fullmatch("[a-z0-9-]+", hero)
    number = story["window"]
    if number is not None:
        assert 1 <= number <= 99
        assert story.get("floor", (number-1)//11+1) == (number-1)//11+1
    name, author, title, summary = [escape(story[k]) for k in ("name", "author", "title", "description")]
    label = f'№{number}' if number else "Люсхольм"
    author_url = story.get("authorUrl")
    if author_url and not re.fullmatch(r"https://ficbook[.]net/authors/[a-zA-Z0-9-]+/?(?:#content)?", author_url):
        raise ValueError(f"{hero}: invalid Ficbook author URL")
    if "/authors/" in (story.get("ficbookUrl") or ""):
        raise ValueError(f"{hero}: use authorUrl for Ficbook profiles")
    page = story.get("previewUrl")
    if page:
        assert page not in pages
        pages.add(page)
        chapter(story)
        check_author_link(story, page)
        links.append(f'<p><a href="{page}">{title} · {name} · {author} ↗</a></p>')
    location = f'квартира {label}' if number else label
    booklet.append(f'<article><span class="story-number">{number or "—"}</span><div><h3>{name}</h3>'
                   f'<small>{author} · {location}</small><p>{title}. {summary}</p></div></article>')
    if hero in seen:
        continue
    seen.add(hero)
    url = story.get("profilePage", "characters.html")
    assert re.fullmatch(r'[a-z0-9-]+\.html', url)
    if url != "characters.html":
        profile_pages[hero] = url
        check_author_link(story, url)
        profile = (ROOT / url).read_text(encoding="utf-8")
        assert f'id="profile-name">{name}<' in profile and f'href="{page}"' in profile
        assert f'href="./#window-{number}"' in profile and author in profile
    byline = author + (" · ИКФ" if story.get("ikfMember") else "")
    if author_url:
        credit = (f'<a class="ikf-member-inline" href="{author_url}" target="_blank" '
                  f'rel="noopener noreferrer">{author} на Фикбуке ↗</a>')
        if story.get("ikfMember"):
            credit += '<span class="ikf-member-inline">Участница ИКФ</span>'
    else:
        credit = f'<span class="ikf-member-inline">Автор: {byline}</span>'
    tagline = escape(story.get("profile", {}).get("tagline", story["description"]))
    tiles.append(f'<article class="character-tile" data-character="{hero}">'
                 f'<div class="tile-top"><div class="tile-initial">{name[0]}</div><span class="tile-number">{label}</span></div>'
                 f'<div class="tile-body"><h3>{name}</h3><p>{tagline}</p>'
                 f'{credit}'
                 f'<a class="tile-cta" href="{url}#profile-view" aria-label="Открыть досье {name}">Открыть досье ↗</a></div></article>')
insert("characters.html", "const profilePages=", ";", json.dumps(profile_pages, separators=(",", ":")))
insert("characters.html", 'id="character-grid" aria-live="polite">', '</div>\n </div>\n</section>', '\n'+'\n'.join(tiles)+'\n')
insert("print.html", 'id="print-stories" aria-live="polite">', '</div>\n', '\n'+'\n'.join(booklet)+'\n')
insert("index.html", 'id="story-grid">', '</div>', '<noscript>'+'\n'.join(links)+'</noscript>')
changes["assets/catalog.js"] = '''"use strict";
// Generated by scripts/render.py from data/stories.json.
const IKF = (() => {
 const stories = ''' + json.dumps(stories, ensure_ascii=False, separators=(",", ":")) + ''';
 function profile(id) {
  const page = stories.find(s => (s.characterId || s.id) === id && s.profilePage)?.profilePage;
  return (page || "characters.html?id=" + encodeURIComponent(id)) + "#profile-view";
 }
 function isChapter(url) {
  return typeof url === "string" && /^chapter-[0-9]{2,3}\\.html$/.test(url);
 }
 return {stories, profile, isChapter};
})();
'''
for path, content in changes.items():
    file = ROOT / path
    if file.exists() and file.read_text(encoding="utf-8") == content:
        continue
    if "--check" in sys.argv:
        sys.exit(f"Needs rebuild: {path}")
    file.write_text(content, encoding="utf-8")
    print(path)
